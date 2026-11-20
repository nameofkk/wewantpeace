"""
/auth/* 인증·프로필 API

POST /auth/register      — Firebase 가입 후 서버 등록 (닉네임, 약관 동의)
POST /auth/toss-login    — 토스 앱인토스 로그인 (authorizationCode → Firebase Custom Token)
GET  /auth/check-nickname — 닉네임 중복 확인
GET  /auth/find-email     — 닉네임+생년도로 이메일 찾기
PATCH /auth/profile       — 프로필 수정
DELETE /auth/account      — 회원 탈퇴
"""
import re
import uuid
import logging
from datetime import datetime, timezone, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, field_validator
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.auth import get_current_user, get_db, _verify_firebase_token, _get_or_create_user
from backend.app.core.limiter import limiter
from backend.app.core.config import settings
from backend.app.models.user import User, UserPreference
from backend.app.models.terms import UserConsent
from backend.app.models.community import Feedback

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth", tags=["auth"])

CURRENT_TERMS_VERSION = "2.0"
CURRENT_PRIVACY_VERSION = "2.0"
from datetime import datetime as _dt
CURRENT_YEAR = _dt.now().year

# ── 닉네임 검증 (공통) ─────────────────────────────────────────────────────

_FORBIDDEN_NICKNAMES = [
    # 관리자 사칭
    "admin", "administrator", "관리자", "운영자", "운영진", "매니저",
    "support", "system", "moderator", "mod", "staff", "official",
    "wewantpeace", "wwp", "공식", "어드민",
    # 기본 욕설·비속어
    "시발", "씨발", "병신", "지랄", "닥쳐", "꺼져", "fuck", "shit",
    "bitch", "asshole", "bastard", "damn",
]


def _validate_nickname_value(v: str) -> str:
    """닉네임 공통 검증: 길이, 문자, 금칙어(부분 일치)."""
    v = v.strip()
    if len(v) < 2 or len(v) > 20:
        raise ValueError("닉네임은 2~20자여야 합니다.")
    if not re.match(r"^[가-힣a-zA-Z0-9_]+$", v):
        raise ValueError("닉네임은 한글, 영문, 숫자, 언더스코어만 가능합니다.")
    low = v.lower()
    for word in _FORBIDDEN_NICKNAMES:
        if word in low:
            raise ValueError("사용할 수 없는 닉네임입니다.")
    return v


# ── 스키마 ──────────────────────────────────────────────────────────────────

class RegisterBody(BaseModel):
    firebase_token: str
    nickname: str
    birth_year: int
    agreed_terms: bool
    agreed_privacy: bool
    marketing_agreed: bool = False
    display_name: Optional[str] = None
    email: Optional[str] = None
    referral_code: Optional[str] = None

    @field_validator("nickname")
    @classmethod
    def validate_nickname(cls, v: str) -> str:
        return _validate_nickname_value(v)


class ProfilePatch(BaseModel):
    nickname: Optional[str] = None
    display_name: Optional[str] = None
    bio: Optional[str] = None
    profile_image_url: Optional[str] = None
    marketing_agreed_at: Optional[str] = None  # ISO datetime or "" to revoke

    @field_validator("nickname")
    @classmethod
    def validate_nickname(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        return _validate_nickname_value(v)


class UserOut(BaseModel):
    id: str
    firebase_uid: str
    email: Optional[str]
    nickname: Optional[str]
    display_name: Optional[str]
    bio: Optional[str]
    profile_image_url: Optional[str]
    plan: str
    role: str
    status: str
    birth_year: Optional[int]
    agreed_terms_at: Optional[str]
    agreed_privacy_at: Optional[str]
    marketing_agreed_at: Optional[str]


def _user_to_out(u: User) -> UserOut:
    return UserOut(
        id=str(u.id),
        firebase_uid=u.firebase_uid,
        email=u.email,
        nickname=u.nickname,
        display_name=u.display_name,
        bio=u.bio,
        profile_image_url=u.profile_image_url,
        plan=u.plan,
        role=u.role,
        status=u.status,
        birth_year=u.birth_year,
        agreed_terms_at=u.agreed_terms_at.isoformat() if u.agreed_terms_at else None,
        agreed_privacy_at=u.agreed_privacy_at.isoformat() if u.agreed_privacy_at else None,
        marketing_agreed_at=u.marketing_agreed_at.isoformat() if u.marketing_agreed_at else None,
    )


# ── 토스 로그인 ─────────────────────────────────────────────────────────────

class TossLoginBody(BaseModel):
    authorization_code: str
    referrer: str = "DEFAULT"


class TossLoginOut(BaseModel):
    firebase_custom_token: str
    is_new_user: bool
    user_id: Optional[str] = None


TOSS_API_BASE = "https://apps-in-toss-api.toss.im"


def _get_toss_cert() -> tuple[str, str]:
    """mTLS 인증서 파일 경로 반환. base64 환경변수 우선, 없으면 파일 경로 사용."""
    import base64
    import tempfile
    import os

    # base64 환경변수 (Railway 배포용)
    if settings.toss_client_cert_b64 and settings.toss_client_key_b64:
        cert_dir = os.path.join(tempfile.gettempdir(), "toss_certs")
        os.makedirs(cert_dir, mode=0o700, exist_ok=True)
        cert_path = os.path.join(cert_dir, "client.crt")
        key_path = os.path.join(cert_dir, "client.key")
        if not os.path.exists(cert_path):
            try:
                with open(cert_path, "wb") as f:
                    f.write(base64.b64decode(settings.toss_client_cert_b64))
                with open(key_path, "wb") as f:
                    f.write(base64.b64decode(settings.toss_client_key_b64))
                os.chmod(key_path, 0o600)
            except Exception as e:
                import logging
                logging.getLogger(__name__).error("토스 mTLS 인증서 디코딩 실패: %s", e)
                raise HTTPException(503, detail="토스 mTLS 인증서 설정 오류")
        return cert_path, key_path

    # 파일 경로 (로컬 개발용)
    cert_path = settings.toss_client_cert_path or "backend/certs/wewantpeace_public.crt"
    key_path = settings.toss_client_key_path or "backend/certs/wewantpeace_private.key"
    if not os.path.exists(cert_path):
        raise HTTPException(503, detail="토스 mTLS 인증서가 설정되지 않았습니다.")
    return cert_path, key_path


async def _exchange_toss_code(authorization_code: str, referrer: str = "DEFAULT") -> dict:
    """Toss authorizationCode → accessToken 교환 (mTLS 인증)."""
    import json as _json
    import httpx

    cert = _get_toss_cert()

    try:
        async with httpx.AsyncClient(cert=cert, timeout=10) as client:
            resp = await client.post(
                f"{TOSS_API_BASE}/api-partner/v1/apps-in-toss/user/oauth2/generate-token",
                json={"authorizationCode": authorization_code, "referrer": referrer},
                headers={"Content-Type": "application/json"},
            )
            resp.raise_for_status()
            return resp.json()
    except httpx.TimeoutException:
        logger.error("토스 토큰 교환 타임아웃")
        raise HTTPException(502, detail="토스 API 응답 시간 초과")
    except httpx.HTTPStatusError as e:
        logger.error("토스 토큰 교환 실패: %s %s", e.response.status_code, e.response.text)
        raise HTTPException(502, detail="토스 인증에 실패했습니다.")
    except (_json.JSONDecodeError, KeyError) as e:
        logger.error("토스 토큰 응답 파싱 오류: %s", e)
        raise HTTPException(502, detail="토스 응답을 처리할 수 없습니다.")


async def _get_toss_user_key(access_token: str) -> str:
    """Toss accessToken → userKey 조회 (mTLS 인증)."""
    import json as _json
    import httpx

    cert = _get_toss_cert()

    try:
        async with httpx.AsyncClient(cert=cert, timeout=10) as client:
            resp = await client.get(
                f"{TOSS_API_BASE}/api-partner/v1/apps-in-toss/user/oauth2/login-me",
                headers={"Authorization": f"Bearer {access_token}"},
            )
            resp.raise_for_status()
            data = resp.json()
    except httpx.TimeoutException:
        logger.error("토스 유저 정보 조회 타임아웃")
        raise HTTPException(502, detail="토스 API 응답 시간 초과")
    except httpx.HTTPStatusError as e:
        logger.error("토스 유저 정보 조회 실패: %s %s", e.response.status_code, e.response.text)
        raise HTTPException(502, detail="토스 유저 정보를 가져올 수 없습니다.")
    except (_json.JSONDecodeError, KeyError) as e:
        logger.error("토스 유저 정보 응답 파싱 오류: %s", e)
        raise HTTPException(502, detail="토스 응답을 처리할 수 없습니다.")

    logger.info("토스 login-me 응답 키: %s", list(data.keys()))

    # 응답이 {"resultType":"SUCCESS","success":{...}} 구조일 수 있음
    if "success" in data and isinstance(data["success"], dict):
        data = data["success"]

    # 응답이 암호화된 경우 복호화 시도
    if "encryptedData" in data and settings.toss_decryption_key:
        try:
            data = _decrypt_toss_user_data(data["encryptedData"])
        except Exception as e:
            logger.error("토스 유저 데이터 복호화 실패: %s", e)
            raise HTTPException(502, detail="토스 유저 정보 복호화에 실패했습니다.")

    user_key = data.get("userKey") or data.get("user_key")
    if not user_key:
        logger.error("토스 응답에 userKey 없음: %s (data=%s)", list(data.keys()), data)
        raise HTTPException(502, detail=f"토스 유저 식별 실패 (keys: {list(data.keys())})")
    return user_key


def _decrypt_toss_user_data(encrypted_data: str) -> dict:
    """AES-256-GCM으로 암호화된 토스 유저 데이터 복호화."""
    import base64
    import json
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM

    key = base64.b64decode(settings.toss_decryption_key)
    aad = settings.toss_decryption_aad.encode() if settings.toss_decryption_aad else None

    raw = base64.b64decode(encrypted_data)
    # 첫 12바이트: nonce(IV), 나머지: ciphertext + tag
    nonce, ciphertext = raw[:12], raw[12:]

    aesgcm = AESGCM(key)
    plaintext = aesgcm.decrypt(nonce, ciphertext, aad)
    return json.loads(plaintext)


@router.post("/toss-login", response_model=TossLoginOut)
@limiter.limit("10/minute")
async def toss_login(
    request: Request,
    body: TossLoginBody,
    db: AsyncSession = Depends(get_db),
):
    """토스 앱인토스 로그인.

    1. authorizationCode → Toss API에서 accessToken 교환
    2. accessToken으로 userKey 조회
    3. firebase_uid = "toss:{userKey}" 로 유저 조회/생성
    4. Firebase Custom Token 발급 → 프론트에서 signInWithCustomToken()
    """
    # 1. 코드 → 토큰 교환
    token_data = await _exchange_toss_code(body.authorization_code, body.referrer)
    # 응답이 {"resultType":"SUCCESS","success":{...}} 구조일 수 있음
    if "success" in token_data and isinstance(token_data["success"], dict):
        token_data = token_data["success"]
    access_token = token_data.get("accessToken") or token_data.get("access_token")
    if not access_token:
        logger.error("토스 토큰 응답에 accessToken 없음: %s", list(token_data.keys()))
        raise HTTPException(502, detail="토스 토큰 응답에 accessToken 없음")

    # 2. userKey 조회
    user_key = await _get_toss_user_key(access_token)
    firebase_uid = f"toss:{user_key}"

    # 3. 유저 조회 (기존 유저인지 확인)
    result = await db.execute(select(User).where(User.firebase_uid == firebase_uid))
    existing_user = result.scalar_one_or_none()
    is_new = existing_user is None

    if not is_new:
        # 기존 유저 — 활동 시간 갱신
        existing_user.last_active = datetime.now(timezone.utc)
        await db.flush()

    # 4. Firebase Custom Token 발급
    try:
        import firebase_admin.auth as fb_auth
        custom_token = fb_auth.create_custom_token(firebase_uid)
        if isinstance(custom_token, bytes):
            custom_token = custom_token.decode("utf-8")
    except Exception as e:
        logger.error("Firebase Custom Token 생성 실패: %s", e)
        raise HTTPException(500, detail="인증 토큰 생성에 실패했습니다.")

    return TossLoginOut(
        firebase_custom_token=custom_token,
        is_new_user=is_new,
        user_id=str(existing_user.id) if existing_user else None,
    )


# ── 엔드포인트 ────────────────────────────────────────────────────────────────

@router.post("/register", response_model=UserOut, status_code=201)
@limiter.limit("5/minute")
async def register(
    request: Request,
    response: Response,
    body: RegisterBody,
    db: AsyncSession = Depends(get_db),
):
    """Firebase 가입 후 서버 등록. 닉네임 설정 + 약관 동의 기록."""
    # 약관 필수 동의 확인
    if not body.agreed_terms:
        raise HTTPException(422, detail="이용약관에 동의해야 합니다.")
    if not body.agreed_privacy:
        raise HTTPException(422, detail="개인정보처리방침에 동의해야 합니다.")

    # 만 14세 미만 거부
    if CURRENT_YEAR - body.birth_year < 14:
        raise HTTPException(400, detail="만 14세 미만은 가입이 불가능합니다.")

    # Firebase 토큰 검증
    token_info = _verify_firebase_token(body.firebase_token)
    if not token_info:
        raise HTTPException(401, detail="유효하지 않은 Firebase 토큰입니다.")
    firebase_uid = token_info["uid"]
    token_email = token_info.get("email")

    # 닉네임 중복 확인
    existing = await db.execute(select(User).where(User.nickname == body.nickname))
    if existing.scalar_one_or_none():
        raise HTTPException(409, detail="이미 사용 중인 닉네임입니다.")

    # 이메일: body에서 명시적으로 전달된 값 > 토큰에서 추출된 값
    user_email = body.email or token_email

    # 사용자 생성 또는 조회
    user = await _get_or_create_user(firebase_uid, db, email=user_email)

    # 프로필 업데이트
    now = datetime.now(timezone.utc)
    user.nickname = body.nickname
    user.birth_year = body.birth_year
    user.display_name = body.display_name or body.nickname
    if user_email:
        user.email = user_email
    user.agreed_terms_at = now
    user.agreed_privacy_at = now
    if body.marketing_agreed:
        user.marketing_agreed_at = now

    # 어드민 이메일 자동 승격
    import os
    admin_email = os.getenv("ADMIN_EMAIL", "")
    if admin_email and user.email and user.email.lower() == admin_email.lower():
        user.role = "admin"

    await db.flush()

    # 레퍼럴 코드 처리
    if body.referral_code:
        referrer_q = await db.execute(
            select(User).where(User.referral_code == body.referral_code.strip().upper())
        )
        referrer = referrer_q.scalar_one_or_none()
        if referrer and referrer.id != user.id:
            from sqlalchemy import text as sa_text
            user.referred_by_code = body.referral_code.strip().upper()

            # 피추천인에게 즉시 Pro 7일 부여
            user.referral_pro_expires_at = now + timedelta(days=7)
            if user.plan == "free":
                user.plan = "pro"
                from backend.app.services.area_activation import sync_area_activation
                await sync_area_activation(user.id, "pro", db)

            # referral_rewards 기록 (추천인 보상은 onboarding_complete 이벤트 후)
            await db.execute(sa_text("""
                INSERT INTO referral_rewards (referrer_id, referee_id, code, reward_type, referee_activated_at)
                VALUES (:referrer_id, :referee_id, :code, 'pro_7d', now())
            """), {
                "referrer_id": str(referrer.id),
                "referee_id": str(user.id),
                "code": body.referral_code.strip().upper(),
            })

            # 추천인에게도 즉시 Pro 7일 보상 (최대 30일 상한)
            MAX_REFERRAL_PRO_DAYS = 30
            if not referrer.referral_pro_expires_at or referrer.referral_pro_expires_at < now:
                referrer.referral_pro_expires_at = now + timedelta(days=7)
            else:
                max_allowed = now + timedelta(days=MAX_REFERRAL_PRO_DAYS)
                new_expires = min(
                    referrer.referral_pro_expires_at + timedelta(days=7),
                    max_allowed,
                )
                referrer.referral_pro_expires_at = new_expires
            if referrer.plan == "free":
                referrer.plan = "pro"
                from backend.app.services.area_activation import sync_area_activation
                await sync_area_activation(referrer.id, "pro", db)

            await db.execute(sa_text("""
                UPDATE referral_rewards SET rewarded_at = now()
                WHERE referrer_id = :referrer_id AND referee_id = :referee_id
            """), {
                "referrer_id": str(referrer.id),
                "referee_id": str(user.id),
            })

    await db.flush()

    # 약관 동의 기록
    ip = request.client.host if request.client else None
    ua = request.headers.get("user-agent", "")[:500]

    for term_type, term_ver in [("terms", CURRENT_TERMS_VERSION), ("privacy", CURRENT_PRIVACY_VERSION)]:
        consent = UserConsent(
            user_id=user.id,
            term_type=term_type,
            term_version=term_ver,
            ip_address=ip,
            user_agent=ua,
        )
        db.add(consent)

    if body.marketing_agreed:
        db.add(UserConsent(
            user_id=user.id,
            term_type="marketing",
            term_version="1.0",
            ip_address=ip,
            user_agent=ua,
        ))

    await db.flush()
    return _user_to_out(user)


@router.get("/check-nickname")
@limiter.limit("20/minute")
async def check_nickname(request: Request, response: Response, nickname: str, db: AsyncSession = Depends(get_db)):
    """닉네임 중복 확인."""
    result = await db.execute(select(User).where(User.nickname == nickname.strip()))
    exists = result.scalar_one_or_none() is not None
    return {"available": not exists, "nickname": nickname.strip()}


@router.get("/find-email")
@limiter.limit("5/minute")
async def find_email(request: Request, response: Response, nickname: str, birth_year: int, db: AsyncSession = Depends(get_db)):
    """닉네임+생년도로 이메일 찾기."""
    import asyncio as _asyncio
    result = await db.execute(
        select(User).where(User.nickname == nickname.strip(), User.birth_year == birth_year)
    )
    user = result.scalar_one_or_none()
    if not user or not user.email:
        # 타이밍 공격 방지: 존재하지 않아도 동일한 지연 + 동일한 응답 구조
        await _asyncio.sleep(0.05)
        return {"found": False, "email": None}
    email = user.email
    # 이메일 마스킹: abc@gmail.com → a**@gmail.com
    local, domain = email.split("@", 1)
    masked = local[0] + "*" * (len(local) - 1) + "@" + domain
    return {"found": True, "email": masked}


# ── 피드백 ──────────────────────────────────────────────────────────────────

class FeedbackBody(BaseModel):
    message: str
    category: str = "general"

    @field_validator("message")
    @classmethod
    def validate_message(cls, v: str) -> str:
        v = v.strip()
        if len(v) < 5:
            raise ValueError("피드백은 5자 이상 입력해주세요.")
        if len(v) > 2000:
            raise ValueError("피드백은 2000자 이내로 입력해주세요.")
        return v


@router.post("/feedback", status_code=201)
async def submit_feedback(
    body: FeedbackBody,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """앱 의견 보내기."""
    fb = Feedback(
        user_id=current_user.id,
        message=body.message,
        category=body.category,
    )
    db.add(fb)
    await db.flush()
    return {"status": "ok", "id": fb.id}


@router.patch("/profile", response_model=UserOut)
async def update_profile(
    body: ProfilePatch,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """프로필 수정."""
    if body.nickname is not None:
        body.nickname = body.nickname.strip()
        if body.nickname != current_user.nickname:
            existing = await db.execute(select(User).where(User.nickname == body.nickname))
            if existing.scalar_one_or_none():
                raise HTTPException(409, detail="이미 사용 중인 닉네임입니다.")
        current_user.nickname = body.nickname
    if body.display_name is not None:
        current_user.display_name = body.display_name
    if body.bio is not None:
        if len(body.bio) > 200:
            raise HTTPException(422, detail="자기소개는 200자 이내로 입력해주세요.")
        current_user.bio = body.bio
    if body.profile_image_url is not None:
        current_user.profile_image_url = body.profile_image_url
    if body.marketing_agreed_at is not None:
        if body.marketing_agreed_at == "":
            # 마케팅 동의 철회
            current_user.marketing_agreed_at = None
        else:
            # 마케팅 동의: ISO datetime 문자열 또는 "now"
            from datetime import datetime, timezone
            if body.marketing_agreed_at.lower() == "now":
                current_user.marketing_agreed_at = datetime.now(timezone.utc)
            else:
                try:
                    current_user.marketing_agreed_at = datetime.fromisoformat(
                        body.marketing_agreed_at.replace("Z", "+00:00")
                    )
                except (ValueError, AttributeError):
                    raise HTTPException(422, detail="marketing_agreed_at: 올바른 ISO datetime 형식이 아닙니다.")
    await db.flush()
    return _user_to_out(current_user)


@router.delete("/account", status_code=204)
async def delete_account(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """회원 탈퇴: 개인정보 익명화 + Firebase 사용자 삭제."""
    uid_prefix = str(current_user.id)[:8]
    firebase_uid = current_user.firebase_uid

    current_user.email = f"deleted_{uid_prefix}@deleted.invalid"
    current_user.nickname = None
    current_user.display_name = None
    current_user.bio = None
    current_user.profile_image_url = None
    current_user.birth_year = None
    current_user.marketing_agreed_at = None
    current_user.agreed_terms_at = None
    current_user.agreed_privacy_at = None
    current_user.status = "deleted"
    # 계정에 딸린 기기·관심 지역 데이터도 지운다 (Google Play 계정 삭제 요구사항: 계정 관련 데이터 삭제)
    from sqlalchemy import delete as _delete
    from backend.app.models.user import UserPushToken, UserArea
    await db.execute(_delete(UserPushToken).where(UserPushToken.user_id == current_user.id))
    await db.execute(_delete(UserArea).where(UserArea.user_id == current_user.id))
    await db.flush()

    # Firebase에서도 사용자 삭제 시도 (실패해도 무시)
    try:
        import firebase_admin.auth as fb_auth
        fb_auth.delete_user(firebase_uid)
    except Exception:
        pass

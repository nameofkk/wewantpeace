"use client";

/**
 * 점검 안내 (#178, 디자인 12-18). 관리 콘솔에서 점검 모드를 켜면 GET /public/site-config 의 maintenance_mode 가 참이 되고,
 * 첫 진입 덮개(셔터가 닫힌 캐빈 창)가 걷히지 않은 채 "점검 중" 안내를 보인다. 지시문: docs/handoff-design-site-status-1218.md 2-3
 *
 * - 그림·CSS 는 덮개와 같다 (design/prototype/wait.html → waitCover.ts). 덮개에 mt 클래스를 붙이면 표시등이 주황 한 칸(점검 중)이 되고
 *   창틀 손잡이에 정비 꼬리표가 걸린다. 다시 확인하는 동안은 chk 클래스(주황 불 한 번 깜빡임, 흐르는 선).
 * - 문구는 wait.html 의 WAIT_MT 를 그대로 옮겼다. 그리는 순서도 wait.html 의 drawMt() 와 같다.
 * - 관리자가 쓴 공지 글은 React 가 글자로만 넣는다(태그로 해석하지 않음). dir=auto, translate=no.
 * - 캐빈(V2App)과 남는 페이지(V2Pages)가 같이 쓴다. 약관·개인정보·환불·계정 삭제와 /admin 은 덮지 않는다.
 */
import { useCallback, useEffect, useRef, useState } from "react";
import { WWP_API, type SiteConfig } from "@/lib/v2/bridge";
import { UI_LANGS, type AppLang } from "@/lib/languages";
import { waitLangCss } from "@/lib/v2/boot";
import { WAIT_ART, WAIT_CSS_BASE } from "./waitCover";

declare global {
  interface Window {
    /** 캐빈(public/v2/app.js)이 공지 띠·가입 중단 화면을 바로 바꾸는 입구. 시안 design/prototype/index.html "SITE SETTINGS" */
    __site?: (c: Partial<SiteConfig>) => void;
  }
}

// 덮개 CSS: 안내 글·표시등 글자는 10개 언어를 다 넣어 두고 첫 스크립트가 정한 <html data-lang> 것만 보인다
const WAIT_CSS = `${WAIT_CSS_BASE}
${waitLangCss(UI_LANGS, "v2-wait")}`;
// dangerouslySetInnerHTML 에 넘기는 객체는 모듈에 한 번만 만든다. 렌더마다 새 객체를 넘기면 React 가 같은 글이어도
// innerHTML 을 다시 넣는다(12-18 실측: 처음 언어를 정할 때와 준비가 끝날 때 두 번). 그러면 창 그림이 새로 만들어져
// 켜질 때 깜빡임이 다시 돌고, 열리는 연출이 opacity 0 에서 시작해 셔터가 열리지 않고 창이 바로 사라졌다
export const WAIT_CSS_HTML = { __html: WAIT_CSS };
export const WAIT_ART_HTML = { __html: WAIT_ART };
export const CONTENTS = { display: "contents" } as const;

/** 점검 문구: [제목, 공지문이 없을 때 설명, 단추, 확인하는 중, 확인 결과({t} = 마지막으로 확인한 시각), 공지문 상자 이름] */
export const WAIT_MT: Record<AppLang, [string, string, string, string, string, string]> = {
  en: ["Under maintenance", "We are working on WeWantPeace right now. Please check again in a little while.", "Check again", "Checking…", "Still under maintenance. Checked at {t}.", "Notice from the team"],
  ko: ["점검 중입니다", "지금 WeWantPeace를 손보고 있습니다. 잠시 뒤에 다시 확인해 주세요.", "다시 확인", "확인하는 중…", "아직 점검 중입니다. {t}에 확인했습니다.", "운영팀 공지"],
  zh: ["正在维护", "我们正在维护 WeWantPeace。请稍后再来查看。", "再次检查", "正在检查…", "仍在维护中。检查时间 {t}。", "团队公告"],
  ja: ["メンテナンス中です", "ただいま WeWantPeace のメンテナンスを行っています。しばらくしてからもう一度ご確認ください。", "もう一度確認", "確認中…", "まだメンテナンス中です。{t} に確認しました。", "運営からのお知らせ"],
  es: ["En mantenimiento", "Estamos trabajando en WeWantPeace. Vuelve a comprobarlo dentro de un rato.", "Comprobar de nuevo", "Comprobando…", "Sigue en mantenimiento. Comprobado a las {t}.", "Aviso del equipo"],
  pt: ["Em manutenção", "Estamos trabalhando no WeWantPeace agora. Verifique de novo daqui a pouco.", "Verificar de novo", "Verificando…", "Ainda em manutenção. Verificado às {t}.", "Aviso da equipe"],
  fr: ["Maintenance en cours", "Nous travaillons sur WeWantPeace en ce moment. Revenez vérifier dans un moment.", "Vérifier à nouveau", "Vérification…", "Toujours en maintenance. Vérifié à {t}.", "Message de l’équipe"],
  ru: ["Идут технические работы", "Сейчас мы обновляем WeWantPeace. Проверьте ещё раз чуть позже.", "Проверить снова", "Проверяем…", "Работы ещё идут. Проверено в {t}.", "Сообщение команды"],
  ar: ["قيد الصيانة", "نعمل على WeWantPeace الآن. يُرجى التحقق مرة أخرى بعد قليل.", "تحقق مرة أخرى", "جارٍ التحقق…", "لا تزال الصيانة جارية. تم التحقق في {t}.", "إشعار من الفريق"],
  id: ["Sedang dalam pemeliharaan", "Kami sedang memperbaiki WeWantPeace. Silakan cek lagi sebentar lagi.", "Cek lagi", "Mengecek…", "Masih dalam pemeliharaan. Dicek pukul {t}.", "Pemberitahuan dari tim"],
};

/** 그 언어의 시각 표기 (한국어 "오후 2:02", 영어 "2:02 PM"). 2자리 시(02:02)가 되지 않게 hour 는 numeric */
function hm(l: string, d: Date): string {
  try {
    return new Intl.DateTimeFormat(l, { hour: "numeric", minute: "2-digit" }).format(d);
  } catch {
    return `${d.getHours()}:${String(d.getMinutes()).padStart(2, "0")}`;
  }
}

function within<T>(p: Promise<T>, ms: number, dflt: T): Promise<T> {
  return Promise.race([p.catch(() => dflt), new Promise<T>((r) => setTimeout(() => r(dflt), ms))]);
}

/**
 * 맨 처음 설정 읽기. 4초 안에 답이 없거나 실패하면 null (= 점검이 아닌 것으로 보고 평소대로 불러온다.
 * 설정 주소가 죽어서 사이트 전체가 막히면 안 된다). 읽은 값은 bridge 가 30초 들고 있어서 캐빈이 시작하며 다시 물어도 요청은 한 번이다
 */
export function siteConfigFirst(ms = 4000): Promise<SiteConfig | null> {
  return within(
    WWP_API.siteConfig().then((r) => (r.ok ? r.data : null)),
    ms,
    null,
  );
}

/**
 * 점검 중일 때 다시 확인: 단추를 누를 때, 그리고 화면이 보이는 동안 1분마다(다시 보이게 될 때도 한 번) 설정을 새로 읽는다.
 * 확인하는 동안 chk(단추 잠금, 주황 불 깜빡임). 끝났으면 onEnd, 아직이면 확인한 시각을 적는다.
 * 확인에 실패하면(서버가 아예 내려간 경우 등) 점검이 계속되는 것으로 본다: 서버가 점검이라고 말한 뒤로 다른 답을 받지 못했다
 */
export function useMaintCheck(on: boolean, onEnd: (c: SiteConfig) => void, onNote: (note: string) => void) {
  const [chk, setChk] = useState(false);
  const [last, setLast] = useState<Date | null>(null);
  const busy = useRef(false);
  const cb = useRef({ onEnd, onNote });
  cb.current = { onEnd, onNote };

  const check = useCallback(async () => {
    if (busy.current) return;
    busy.current = true;
    setChk(true);
    const t0 = Date.now();
    const r = await within(WWP_API.siteConfig({ fresh: true }), 8000, null);
    // 주황 불 깜빡임(0.5초)과 흐르는 선이 보이게 적어도 0.9초는 "확인하는 중"
    const rest = 900 - (Date.now() - t0);
    if (rest > 0) await new Promise((res) => setTimeout(res, rest));
    busy.current = false;
    setChk(false);
    if (r && r.ok && !r.data.maintenance_mode) {
      setLast(null);
      cb.current.onEnd(r.data);
      return;
    }
    if (r && r.ok) cb.current.onNote(r.data.notice_banner);
    setLast(new Date());
  }, []);

  useEffect(() => {
    if (!on) return;
    const seen = () => {
      if (document.visibilityState === "visible") void check();
    };
    const iv = setInterval(seen, 60_000);
    document.addEventListener("visibilitychange", seen);
    return () => {
      clearInterval(iv);
      document.removeEventListener("visibilitychange", seen);
    };
  }, [on, check]);

  return { chk, last, check };
}

/**
 * 덮개 안 글 (.v2w-t 안에 들어간다). wait.html drawMt() 순서: 언어마다 [제목 + 설명], 공지문이 있으면 공지 상자 하나(설명 대신),
 * 언어마다 [다시 확인 단추 + 확인 결과]. 언어는 <html data-lang> 것만 보인다(waitLangCss)
 */
export function MaintText({ note, chk, last, onCheck }: { note: string; chk: boolean; last: Date | null; onCheck: () => void }) {
  const n = note.trim().slice(0, 120);
  return (
    <>
      {UI_LANGS.map((l) => (
        <span key={`h-${l}`} data-l={l} lang={l}>
          <b className="v2w-h">{WAIT_MT[l][0]}</b>
          {!n && <span className="v2w-d">{WAIT_MT[l][1]}</span>}
        </span>
      ))}
      {n && (
        <span className="v2w-n">
          {UI_LANGS.map((l) => (
            <small key={l} data-l={l} lang={l}>
              {WAIT_MT[l][5]}
            </small>
          ))}
          <span className="v2w-nt" dir="auto" translate="no">
            {n}
          </span>
        </span>
      )}
      {UI_LANGS.map((l) => (
        <span key={`b-${l}`} data-l={l} lang={l}>
          <button type="button" disabled={chk} onClick={onCheck}>
            {WAIT_MT[l][chk ? 3 : 2]}
          </button>
          <small className="v2w-st">{last ? WAIT_MT[l][4].replace("{t}", hm(l, last)) : ""}</small>
        </span>
      ))}
    </>
  );
}

/** 남는 페이지(V2Pages)용 점검 덮개: 불러오기 단계 없이 점검 안내만 */
export function MaintCover({ note, chk, last, onCheck }: { note: string; chk: boolean; last: Date | null; onCheck: () => void }) {
  return (
    <>
      <style dangerouslySetInnerHTML={WAIT_CSS_HTML} />
      <div className={`v2-wait mt${chk ? " chk" : ""}`} role="status" aria-live="polite" data-stage="start">
        <div style={CONTENTS} dangerouslySetInnerHTML={WAIT_ART_HTML} />
        <p className="v2w-t">
          <MaintText note={note} chk={chk} last={last} onCheck={onCheck} />
        </p>
        <i className="v2w-sw" aria-hidden="true" />
      </div>
    </>
  );
}

"""
요금제 개편 기능이 보내는 짧은 메일 (PRD H-2, H-4, B-1).

- 연락처 확인 메일 (안부 연락처, 업무용 팀 받는 사람): 확인 링크를 누른 사람에게만 이후 메일이 간다.
- 안부 메일 ("나 안전해요", "도움이 필요해요")
- 업무용 팀 알림, 팀 공지
- 업무용 문의: 받은편지함(CONTACT_INBOX) 알림, 문의한 사람에게 자동 답장

언어: 받는 사람(또는 보낸 사람)의 언어 10개 중 하나, 없으면 영어 (12/13 결정).
모든 메일 끝에 받지 않기 링크(연락처 메일) 또는 보낸 곳 안내를 넣는다.
글은 쉬운 말로, 꾸밈 없이 쓴다.
"""
from __future__ import annotations

import html as _html
import os
from datetime import datetime
from typing import Optional

from backend.app.core.mailer import API, SITE, send_email

CONTACT_INBOX_DEFAULT = "hello@wewantpeace.live"


def contact_inbox() -> str:
    return os.getenv("CONTACT_INBOX", CONTACT_INBOX_DEFAULT).strip() or CONTACT_INBOX_DEFAULT


# 고정 문구. {name} = 보낸 사람 이름, {place} = 장소 이름, {time} = 보낸 시각(UTC)
S: dict[str, dict[str, str]] = {
    "ko": {
        "inv_subj_safety": "{name}님이 안부 연락처로 등록했어요",
        "inv_subj_team": "{name}님이 팀 알림 받는 사람으로 등록했어요",
        "inv_p1_safety": "{name}님이 WeWantPeace에서 \"나 안전해요\" 같은 안부 메시지를 받을 사람으로 이 메일 주소를 적었어요.",
        "inv_p1_team": "{name}님이 WeWantPeace 업무용 알림(관심 지역 사건 알림과 팀 공지)을 받을 사람으로 이 메일 주소를 적었어요.",
        "inv_p2": "받으려면 아래 버튼을 눌러 주세요. 누르지 않으면 이 메일 말고는 아무것도 가지 않아요.",
        "inv_btn": "받기로 하기",
        "inv_foot": "모르는 분이면 이 메일을 그냥 두셔도 됩니다.",
        "unsub": "받지 않기",
        "ci_subj_safe": "{name}님: 나 안전해요",
        "ci_subj_help": "{name}님: 도움이 필요해요",
        "ci_p1": "{name}님이 {time}에 보낸 안부입니다.",
        "ci_place": "장소: {place}",
        "ci_safe": "나 안전해요",
        "ci_help": "도움이 필요해요",
        "ci_emergency": "이 메시지는 경찰이나 구급대 같은 긴급 기관에 가지 않습니다. 위급하면 현지 긴급 번호(112, 911 등)로 먼저 연락하세요.",
        "ci_nogps": "이 메일에는 휴대폰 위치(GPS)가 들어 있지 않습니다. 장소는 보낸 사람이 고른 이름입니다.",
        "ci_foot": "{name}님이 안부 연락처로 등록해서 받으셨어요.",
        "team_foot": "{name}님의 업무용 팀 알림이라서 받으셨어요.",
        "team_verified": "확인됨: 독립 매체 3곳 이상이 보도",
        "team_unverified": "미확인: 아직 독립 매체 3곳이 확인하기 전",
        "team_open": "자세히 보기",
        "bc_subj": "{name}님 팀 공지",
        "ar_subj": "업무용 문의를 받았습니다",
        "ar_p1": "받았습니다. 이 메일에 답장하시면 바로 이어집니다.",
        "ar_copy": "보내 주신 내용",
        "sent_by": "WeWantPeace가 보낸 메일입니다.",
    },
    "en": {
        "inv_subj_safety": "{name} added you as a safety contact",
        "inv_subj_team": "{name} added you to their team alerts",
        "inv_p1_safety": "{name} entered this email address on WeWantPeace to receive check-in messages such as \"I'm safe\".",
        "inv_p1_team": "{name} entered this email address on WeWantPeace to receive business alerts (event alerts for their places and team notices).",
        "inv_p2": "To receive them, press the button below. If you don't, nothing else will be sent to you.",
        "inv_btn": "Confirm",
        "inv_foot": "If you don't know this person, you can ignore this email.",
        "unsub": "Unsubscribe",
        "ci_subj_safe": "{name}: I'm safe",
        "ci_subj_help": "{name}: I need help",
        "ci_p1": "A check-in from {name}, sent at {time}.",
        "ci_place": "Place: {place}",
        "ci_safe": "I'm safe",
        "ci_help": "I need help",
        "ci_emergency": "This message does not go to the police, ambulance or any emergency service. In an emergency, call the local emergency number (112, 911 and so on) first.",
        "ci_nogps": "This email does not contain phone location (GPS). The place is a name the sender chose.",
        "ci_foot": "You received this because {name} added you as a safety contact.",
        "team_foot": "You received this because you are on {name}'s team alerts.",
        "team_verified": "Verified: reported by 3 or more independent outlets",
        "team_unverified": "Unverified: not yet confirmed by 3 independent outlets",
        "team_open": "Open",
        "bc_subj": "Team notice from {name}",
        "ar_subj": "We received your business inquiry",
        "ar_p1": "Thank you, we received it. Reply to this email to continue the conversation.",
        "ar_copy": "What you sent",
        "sent_by": "Sent by WeWantPeace.",
    },
    "ja": {
        "inv_subj_safety": "{name}さんがあなたを安否連絡先に登録しました",
        "inv_subj_team": "{name}さんがあなたをチーム通知の受信者に登録しました",
        "inv_p1_safety": "{name}さんがWeWantPeaceで「無事です」などの安否メッセージを受け取る人として、このメールアドレスを入力しました。",
        "inv_p1_team": "{name}さんがWeWantPeaceの業務用通知(登録地域の出来事の通知とチームのお知らせ)を受け取る人として、このメールアドレスを入力しました。",
        "inv_p2": "受け取る場合は下のボタンを押してください。押さなければ、このメール以外は何も届きません。",
        "inv_btn": "受け取る",
        "inv_foot": "心当たりがなければ、このメールはそのままで構いません。",
        "unsub": "配信停止",
        "ci_subj_safe": "{name}さん: 無事です",
        "ci_subj_help": "{name}さん: 助けが必要です",
        "ci_p1": "{name}さんが{time}に送った安否連絡です。",
        "ci_place": "場所: {place}",
        "ci_safe": "無事です",
        "ci_help": "助けが必要です",
        "ci_emergency": "このメッセージは警察や救急などの緊急機関には届きません。緊急の場合は、まず現地の緊急番号(112、911など)に連絡してください。",
        "ci_nogps": "このメールに携帯電話の位置情報(GPS)は含まれていません。場所は送信者が選んだ名前です。",
        "ci_foot": "{name}さんの安否連絡先に登録されているため届きました。",
        "team_foot": "{name}さんの業務用チーム通知のため届きました。",
        "team_verified": "確認済み: 独立した3つ以上の報道機関が報道",
        "team_unverified": "未確認: 独立した3つの報道機関による確認前",
        "team_open": "詳しく見る",
        "bc_subj": "{name}さんからのチームのお知らせ",
        "ar_subj": "業務用のお問い合わせを受け付けました",
        "ar_p1": "受け付けました。このメールに返信すると、そのままやり取りを続けられます。",
        "ar_copy": "お送りいただいた内容",
        "sent_by": "WeWantPeaceから送信しました。",
    },
    "zh": {
        "inv_subj_safety": "{name}将你添加为平安联系人",
        "inv_subj_team": "{name}将你添加为团队提醒接收人",
        "inv_p1_safety": "{name}在WeWantPeace上填写了这个邮箱地址，用来接收“我很安全”这类平安消息。",
        "inv_p1_team": "{name}在WeWantPeace上填写了这个邮箱地址，用来接收商业版提醒(关注地点的事件提醒和团队通知)。",
        "inv_p2": "如果愿意接收，请点击下面的按钮。不点击的话，除了这封邮件不会再收到任何邮件。",
        "inv_btn": "确认接收",
        "inv_foot": "如果你不认识此人，可以忽略这封邮件。",
        "unsub": "退订",
        "ci_subj_safe": "{name}：我很安全",
        "ci_subj_help": "{name}：我需要帮助",
        "ci_p1": "{name}于{time}发送的平安消息。",
        "ci_place": "地点：{place}",
        "ci_safe": "我很安全",
        "ci_help": "我需要帮助",
        "ci_emergency": "此消息不会发送给警察或急救等紧急机构。如遇紧急情况，请先拨打当地紧急电话(112、911等)。",
        "ci_nogps": "此邮件不包含手机定位(GPS)。地点是发送人选择的名称。",
        "ci_foot": "你收到此邮件是因为{name}将你添加为平安联系人。",
        "team_foot": "你收到此邮件是因为你在{name}的团队提醒名单中。",
        "team_verified": "已证实：3家以上独立媒体报道",
        "team_unverified": "尚未证实：还没有3家独立媒体证实",
        "team_open": "查看详情",
        "bc_subj": "{name}的团队通知",
        "ar_subj": "我们已收到你的商业版咨询",
        "ar_p1": "已收到。回复这封邮件即可继续沟通。",
        "ar_copy": "你发送的内容",
        "sent_by": "由WeWantPeace发送。",
    },
    "es": {
        "inv_subj_safety": "{name} te agregó como contacto de seguridad",
        "inv_subj_team": "{name} te agregó a sus alertas de equipo",
        "inv_p1_safety": "{name} escribió esta dirección en WeWantPeace para recibir mensajes como \"Estoy bien\".",
        "inv_p1_team": "{name} escribió esta dirección en WeWantPeace para recibir alertas de empresa (alertas de sus lugares y avisos del equipo).",
        "inv_p2": "Para recibirlos, pulsa el botón de abajo. Si no lo haces, no te enviaremos nada más.",
        "inv_btn": "Confirmar",
        "inv_foot": "Si no conoces a esta persona, puedes ignorar este correo.",
        "unsub": "Darse de baja",
        "ci_subj_safe": "{name}: Estoy bien",
        "ci_subj_help": "{name}: Necesito ayuda",
        "ci_p1": "Mensaje de {name}, enviado el {time}.",
        "ci_place": "Lugar: {place}",
        "ci_safe": "Estoy bien",
        "ci_help": "Necesito ayuda",
        "ci_emergency": "Este mensaje no llega a la policía, ambulancias ni servicios de emergencia. En una emergencia, llama primero al número de emergencia local (112, 911, etc.).",
        "ci_nogps": "Este correo no incluye la ubicación del teléfono (GPS). El lugar es un nombre que eligió quien lo envía.",
        "ci_foot": "Recibiste esto porque {name} te agregó como contacto de seguridad.",
        "team_foot": "Recibiste esto porque estás en las alertas de equipo de {name}.",
        "team_verified": "Verificado: publicado por 3 o más medios independientes",
        "team_unverified": "Sin verificar: aún no lo confirman 3 medios independientes",
        "team_open": "Ver más",
        "bc_subj": "Aviso de equipo de {name}",
        "ar_subj": "Recibimos tu consulta de empresa",
        "ar_p1": "La recibimos. Responde a este correo para seguir la conversación.",
        "ar_copy": "Lo que enviaste",
        "sent_by": "Enviado por WeWantPeace.",
    },
    "pt": {
        "inv_subj_safety": "{name} adicionou você como contato de segurança",
        "inv_subj_team": "{name} adicionou você aos alertas da equipe",
        "inv_p1_safety": "{name} informou este e-mail no WeWantPeace para receber mensagens como \"Estou bem\".",
        "inv_p1_team": "{name} informou este e-mail no WeWantPeace para receber alertas empresariais (alertas dos lugares e avisos da equipe).",
        "inv_p2": "Para receber, toque no botão abaixo. Se não tocar, nada mais será enviado.",
        "inv_btn": "Confirmar",
        "inv_foot": "Se você não conhece essa pessoa, pode ignorar este e-mail.",
        "unsub": "Cancelar inscrição",
        "ci_subj_safe": "{name}: Estou bem",
        "ci_subj_help": "{name}: Preciso de ajuda",
        "ci_p1": "Mensagem de {name}, enviada em {time}.",
        "ci_place": "Local: {place}",
        "ci_safe": "Estou bem",
        "ci_help": "Preciso de ajuda",
        "ci_emergency": "Esta mensagem não vai para a polícia, ambulância ou serviços de emergência. Em uma emergência, ligue primeiro para o número de emergência local (112, 911 etc.).",
        "ci_nogps": "Este e-mail não contém a localização do celular (GPS). O local é um nome escolhido por quem enviou.",
        "ci_foot": "Você recebeu isto porque {name} adicionou você como contato de segurança.",
        "team_foot": "Você recebeu isto porque está nos alertas da equipe de {name}.",
        "team_verified": "Verificado: noticiado por 3 ou mais veículos independentes",
        "team_unverified": "Não verificado: ainda não confirmado por 3 veículos independentes",
        "team_open": "Ver mais",
        "bc_subj": "Aviso da equipe de {name}",
        "ar_subj": "Recebemos sua consulta empresarial",
        "ar_p1": "Recebemos. Responda a este e-mail para continuar a conversa.",
        "ar_copy": "O que você enviou",
        "sent_by": "Enviado pelo WeWantPeace.",
    },
    "fr": {
        "inv_subj_safety": "{name} vous a ajouté comme contact de sécurité",
        "inv_subj_team": "{name} vous a ajouté à ses alertes d'équipe",
        "inv_p1_safety": "{name} a saisi cette adresse sur WeWantPeace pour recevoir des messages comme « Je suis en sécurité ».",
        "inv_p1_team": "{name} a saisi cette adresse sur WeWantPeace pour recevoir des alertes professionnelles (alertes sur ses lieux et annonces d'équipe).",
        "inv_p2": "Pour les recevoir, appuyez sur le bouton ci-dessous. Sinon, rien d'autre ne vous sera envoyé.",
        "inv_btn": "Confirmer",
        "inv_foot": "Si vous ne connaissez pas cette personne, vous pouvez ignorer ce message.",
        "unsub": "Se désabonner",
        "ci_subj_safe": "{name} : Je suis en sécurité",
        "ci_subj_help": "{name} : J'ai besoin d'aide",
        "ci_p1": "Message de {name}, envoyé le {time}.",
        "ci_place": "Lieu : {place}",
        "ci_safe": "Je suis en sécurité",
        "ci_help": "J'ai besoin d'aide",
        "ci_emergency": "Ce message ne va ni à la police, ni aux secours, ni à aucun service d'urgence. En cas d'urgence, appelez d'abord le numéro d'urgence local (112, 911, etc.).",
        "ci_nogps": "Ce message ne contient pas la position du téléphone (GPS). Le lieu est un nom choisi par l'expéditeur.",
        "ci_foot": "Vous recevez ce message car {name} vous a ajouté comme contact de sécurité.",
        "team_foot": "Vous recevez ce message car vous êtes dans les alertes d'équipe de {name}.",
        "team_verified": "Vérifié : rapporté par 3 médias indépendants ou plus",
        "team_unverified": "Non vérifié : pas encore confirmé par 3 médias indépendants",
        "team_open": "Voir le détail",
        "bc_subj": "Annonce d'équipe de {name}",
        "ar_subj": "Nous avons reçu votre demande professionnelle",
        "ar_p1": "Nous l'avons reçue. Répondez à ce message pour poursuivre l'échange.",
        "ar_copy": "Votre message",
        "sent_by": "Envoyé par WeWantPeace.",
    },
    "ru": {
        "inv_subj_safety": "{name} добавил(а) вас как контакт для связи",
        "inv_subj_team": "{name} добавил(а) вас в командные оповещения",
        "inv_p1_safety": "{name} указал(а) этот адрес в WeWantPeace, чтобы вы получали сообщения вроде «Я в безопасности».",
        "inv_p1_team": "{name} указал(а) этот адрес в WeWantPeace, чтобы вы получали рабочие оповещения (о событиях в выбранных местах и объявления команды).",
        "inv_p2": "Чтобы получать их, нажмите кнопку ниже. Если не нажмёте, больше ничего не придёт.",
        "inv_btn": "Подтвердить",
        "inv_foot": "Если вы не знаете этого человека, просто не отвечайте на письмо.",
        "unsub": "Отписаться",
        "ci_subj_safe": "{name}: Я в безопасности",
        "ci_subj_help": "{name}: Мне нужна помощь",
        "ci_p1": "Сообщение от {name}, отправлено {time}.",
        "ci_place": "Место: {place}",
        "ci_safe": "Я в безопасности",
        "ci_help": "Мне нужна помощь",
        "ci_emergency": "Это сообщение не уходит в полицию, скорую помощь или другие экстренные службы. В экстренной ситуации сначала позвоните по местному номеру (112, 911 и т. п.).",
        "ci_nogps": "В письме нет местоположения телефона (GPS). Место выбрал отправитель.",
        "ci_foot": "Вы получили это письмо, потому что {name} добавил(а) вас как контакт для связи.",
        "team_foot": "Вы получили это письмо, потому что вы в командных оповещениях {name}.",
        "team_verified": "Подтверждено: сообщили 3 или больше независимых СМИ",
        "team_unverified": "Не подтверждено: ещё нет подтверждения от 3 независимых СМИ",
        "team_open": "Подробнее",
        "bc_subj": "Объявление команды от {name}",
        "ar_subj": "Мы получили ваш запрос",
        "ar_p1": "Мы получили его. Ответьте на это письмо, чтобы продолжить разговор.",
        "ar_copy": "Ваше сообщение",
        "sent_by": "Отправлено WeWantPeace.",
    },
    "id": {
        "inv_subj_safety": "{name} menambahkan Anda sebagai kontak keselamatan",
        "inv_subj_team": "{name} menambahkan Anda ke peringatan tim",
        "inv_p1_safety": "{name} memasukkan alamat email ini di WeWantPeace untuk menerima pesan seperti \"Saya aman\".",
        "inv_p1_team": "{name} memasukkan alamat email ini di WeWantPeace untuk menerima peringatan bisnis (peringatan kejadian di tempat pilihan dan pengumuman tim).",
        "inv_p2": "Untuk menerimanya, tekan tombol di bawah. Jika tidak, tidak ada email lain yang dikirim.",
        "inv_btn": "Konfirmasi",
        "inv_foot": "Jika Anda tidak mengenal orang ini, abaikan saja email ini.",
        "unsub": "Berhenti berlangganan",
        "ci_subj_safe": "{name}: Saya aman",
        "ci_subj_help": "{name}: Saya butuh bantuan",
        "ci_p1": "Pesan dari {name}, dikirim pada {time}.",
        "ci_place": "Tempat: {place}",
        "ci_safe": "Saya aman",
        "ci_help": "Saya butuh bantuan",
        "ci_emergency": "Pesan ini tidak dikirim ke polisi, ambulans, atau layanan darurat. Dalam keadaan darurat, hubungi nomor darurat setempat (112, 911, dan lainnya) terlebih dahulu.",
        "ci_nogps": "Email ini tidak berisi lokasi ponsel (GPS). Tempat adalah nama yang dipilih pengirim.",
        "ci_foot": "Anda menerima ini karena {name} menambahkan Anda sebagai kontak keselamatan.",
        "team_foot": "Anda menerima ini karena Anda ada di peringatan tim {name}.",
        "team_verified": "Terverifikasi: diberitakan 3 media independen atau lebih",
        "team_unverified": "Belum terverifikasi: belum dikonfirmasi 3 media independen",
        "team_open": "Lihat detail",
        "bc_subj": "Pengumuman tim dari {name}",
        "ar_subj": "Kami menerima pertanyaan bisnis Anda",
        "ar_p1": "Sudah kami terima. Balas email ini untuk melanjutkan percakapan.",
        "ar_copy": "Yang Anda kirim",
        "sent_by": "Dikirim oleh WeWantPeace.",
    },
    "ar": {
        "inv_subj_safety": "أضافك {name} كجهة اتصال للاطمئنان",
        "inv_subj_team": "أضافك {name} إلى تنبيهات الفريق",
        "inv_p1_safety": "أدخل {name} عنوان البريد هذا في WeWantPeace لتصلك رسائل مثل \"أنا بخير\".",
        "inv_p1_team": "أدخل {name} عنوان البريد هذا في WeWantPeace لتصلك تنبيهات العمل (تنبيهات الأحداث في الأماكن المختارة وإعلانات الفريق).",
        "inv_p2": "لاستلامها اضغط الزر أدناه. إذا لم تضغط فلن يصلك أي شيء آخر.",
        "inv_btn": "تأكيد",
        "inv_foot": "إذا كنت لا تعرف هذا الشخص فيمكنك تجاهل هذه الرسالة.",
        "unsub": "إلغاء الاشتراك",
        "ci_subj_safe": "{name}: أنا بخير",
        "ci_subj_help": "{name}: أحتاج إلى مساعدة",
        "ci_p1": "رسالة من {name} أُرسلت في {time}.",
        "ci_place": "المكان: {place}",
        "ci_safe": "أنا بخير",
        "ci_help": "أحتاج إلى مساعدة",
        "ci_emergency": "هذه الرسالة لا تصل إلى الشرطة أو الإسعاف أو أي جهة طوارئ. في حالة الطوارئ اتصل أولاً برقم الطوارئ المحلي (112 أو 911 وغيرهما).",
        "ci_nogps": "لا تحتوي هذه الرسالة على موقع الهاتف (GPS). المكان اسم اختاره المرسل.",
        "ci_foot": "وصلتك هذه الرسالة لأن {name} أضافك كجهة اتصال للاطمئنان.",
        "team_foot": "وصلتك هذه الرسالة لأنك ضمن تنبيهات فريق {name}.",
        "team_verified": "مؤكد: نشرته 3 وسائل إعلام مستقلة أو أكثر",
        "team_unverified": "غير مؤكد: لم تؤكده 3 وسائل إعلام مستقلة بعد",
        "team_open": "عرض التفاصيل",
        "bc_subj": "إعلان الفريق من {name}",
        "ar_subj": "استلمنا استفسارك",
        "ar_p1": "استلمناه. رد على هذه الرسالة لمتابعة المحادثة.",
        "ar_copy": "ما أرسلته",
        "sent_by": "أرسلتها WeWantPeace.",
    },
}

RTL = {"ar"}


def mail_lang(lang: Optional[str]) -> str:
    code = (lang or "").strip().lower().replace("_", "-").split("-")[0]
    return code if code in S else "en"


def t(lang: str, key: str, **kw) -> str:
    table = S.get(mail_lang(lang), S["en"])
    text = table.get(key) or S["en"][key]
    return text.format(**kw) if kw else text


def _esc(x: str) -> str:
    return _html.escape(x or "", quote=True)


def render(lang: str, title: str, paragraphs: list[str], button: Optional[tuple[str, str]] = None,
           quote: Optional[str] = None, notice: Optional[str] = None,
           footer: Optional[str] = None, unsub_url: Optional[str] = None) -> tuple[str, str]:
    """짧은 안내 메일 한 장. (html, text). 꾸밈 없는 흰 바탕 글 메일 (메일 앱마다 같은 모양이 나오게)."""
    lang = mail_lang(lang)
    dir_attr = ' dir="rtl"' if lang in RTL else ""
    align = "right" if lang in RTL else "left"
    parts = [
        f'<div{dir_attr} style="font-family:-apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif;'
        f'max-width:560px;margin:0 auto;padding:24px 20px;color:#1d2125;font-size:16px;line-height:1.6;text-align:{align};">',
        f'<h1 style="font-size:20px;line-height:1.35;margin:0 0 16px;">{_esc(title)}</h1>',
    ]
    text_lines = [title, ""]
    for p in paragraphs:
        parts.append(f'<p style="margin:0 0 12px;">{_esc(p)}</p>')
        text_lines += [p, ""]
    if quote:
        parts.append(
            '<p style="margin:0 0 12px;padding:10px 12px;background:#f3f4f5;border-radius:6px;white-space:pre-wrap;">'
            f'{_esc(quote)}</p>'
        )
        text_lines += [quote, ""]
    if notice:
        parts.append(
            '<p style="margin:0 0 12px;padding:10px 12px;border:1px solid #c0392b;border-radius:6px;color:#7d1f15;">'
            f'{_esc(notice)}</p>'
        )
        text_lines += [notice, ""]
    if button:
        label, url = button
        parts.append(
            f'<p style="margin:20px 0;"><a href="{_esc(url)}" style="display:inline-block;padding:12px 18px;'
            f'background:#1d2125;color:#ffffff;text-decoration:none;border-radius:6px;font-weight:600;">{_esc(label)}</a></p>'
        )
        text_lines += [f"{label}: {url}", ""]
    foot = [x for x in (footer, t(lang, "sent_by")) if x]
    parts.append(f'<p style="margin:24px 0 0;font-size:13px;color:#5b6168;">{_esc(" ".join(foot))}')
    text_lines.append(" ".join(foot))
    if unsub_url:
        parts.append(f' <a href="{_esc(unsub_url)}" style="color:#5b6168;">{_esc(t(lang, "unsub"))}</a>')
        text_lines.append(f'{t(lang, "unsub")}: {unsub_url}')
    parts.append("</p></div>")
    return "".join(parts), "\n".join(text_lines)


def confirm_url(token: str) -> str:
    return f"{API}/contacts/confirm?token={token}"


def unsubscribe_url(token: str) -> str:
    return f"{API}/contacts/unsubscribe?token={token}"


def unsub_headers(token: str) -> dict:
    # 원클릭 수신거부 (RFC 8058). POST 도 받는다(routers/contacts.py)
    return {"List-Unsubscribe": f"<{unsubscribe_url(token)}>",
            "List-Unsubscribe-Post": "List-Unsubscribe=One-Click"}


def send_contact_invite(email: str, token: str, kind: str, owner_name: str, lang: str) -> bool:
    k = "team" if kind == "team" else "safety"
    title = t(lang, f"inv_subj_{k}", name=owner_name)
    html, text = render(
        lang, title,
        [t(lang, f"inv_p1_{k}", name=owner_name), t(lang, "inv_p2")],
        button=(t(lang, "inv_btn"), confirm_url(token)),
        footer=t(lang, "inv_foot"), unsub_url=unsubscribe_url(token),
    )
    return send_email(email, title, html, text, headers=unsub_headers(token))


def send_checkin_mail(email: str, token: str, sender_name: str, status: str, note: Optional[str],
                      place_label: Optional[str], sent_at: datetime, lang: str) -> bool:
    help_ = status == "need_help"
    title = t(lang, "ci_subj_help" if help_ else "ci_subj_safe", name=sender_name)
    when = sent_at.strftime("%Y-%m-%d %H:%M UTC")
    paras = [t(lang, "ci_help" if help_ else "ci_safe"), t(lang, "ci_p1", name=sender_name, time=when)]
    if place_label:
        paras.append(t(lang, "ci_place", place=place_label))
    paras.append(t(lang, "ci_nogps"))
    html, text = render(
        lang, title, paras, quote=note or None,
        notice=t(lang, "ci_emergency") if help_ else None,
        footer=t(lang, "ci_foot", name=sender_name), unsub_url=unsubscribe_url(token),
    )
    return send_email(email, title, html, text, headers=unsub_headers(token))


def send_team_alert_mail(email: str, token: str, owner_name: str, title: str, lines: list[str],
                         link: Optional[str], lang: str) -> bool:
    subject = f"[WeWantPeace] {title}"
    html, text = render(
        lang, title, lines,
        button=(t(lang, "team_open"), link) if link else None,
        footer=t(lang, "team_foot", name=owner_name), unsub_url=unsubscribe_url(token),
    )
    return send_email(email, subject, html, text, headers=unsub_headers(token))


def send_broadcast_mail(email: str, token: str, owner_name: str, message: str, lang: str) -> bool:
    subject = f"[WeWantPeace] {t(lang, 'bc_subj', name=owner_name)}"
    html, text = render(
        lang, t(lang, "bc_subj", name=owner_name), [], quote=message,
        footer=t(lang, "team_foot", name=owner_name), unsub_url=unsubscribe_url(token),
    )
    return send_email(email, subject, html, text, headers=unsub_headers(token))


def send_inquiry_notice(inq) -> bool:
    """받은편지함(hello@)에 새 문의 전체. 답장하면 문의한 사람에게 바로 가도록 reply_to 를 문의한 사람으로."""
    subject = f"[업무용 문의] {inq.company or inq.email} ({inq.team_size or '-'})"
    rows = [
        ("이름", inq.name), ("메일", inq.email), ("회사", inq.company), ("역할", inq.role),
        ("인원", inq.team_size), ("관심 기능", ", ".join(inq.interests or [])), ("나라", inq.country),
        ("언어", inq.lang), ("들어온 곳", inq.source), ("문의 번호", str(inq.id)),
    ]
    lines = [f"{k}: {v}" for k, v in rows if v]
    html, text = render("ko", "새 업무용 문의", lines, quote=inq.use_case,
                        footer=f"{SITE}/admin/business 에서 상태를 바꿀 수 있습니다.")
    return send_email(contact_inbox(), subject, html, text, reply_to=inq.email)


def send_inquiry_autoreply(inq) -> bool:
    lang = inq.lang or "en"
    title = t(lang, "ar_subj")
    html, text = render(lang, title, [t(lang, "ar_p1"), t(lang, "ar_copy")], quote=inq.use_case)
    return send_email(inq.email, title, html, text, reply_to=contact_inbox())

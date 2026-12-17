"""매일판 8개 언어(zh es ar pt fr ja ru id) — 고정 문구·글자 체계·나라 이름·날짜 (12/13 전수 검토 S8).

서비스 10개 언어 결정(12/13): 메일도 사용자 언어로, 없으면 영어. 영어·한국어 문구는 render.py 의 T 에 있다.
- 고정 문구는 아래 T_EXTRA 에 언어마다 직접 둔다 (매일 같은 글이라 매일 번역할 까닭이 없다).
  자리표시자({n} {rank} {was})는 영어판과 같고, 복수형이 까다로운 러시아어·아랍어는 "…: {n}" 꼴로 피했다.
- 기사 제목은 edition.py 가 content_translations(기계 번역 저장소, PR #32)에서 붙이고,
  없으면 send.py 가 그날 필요한 제목만 Claude 로 옮긴다. 둘 다 없으면 영어 제목이 나간다.
  기계 번역 제목이 들어간 메일에는 끝에 mt_note 한 줄을 붙인다 (EU AI법 50조, 화면의 "기계 번역" 표시와 같은 뜻).
- 나라 이름·요일·달 이름은 names.json. 화면(frontend/lib/countries.ts)과 같은 출처인 Intl(ICU)에서 뽑았다
  (Node 로 다시 뽑는 법은 names.json 의 _source 참고, 스크립트는 PR 본문).
"""
from __future__ import annotations

import json
from datetime import datetime
from functools import lru_cache
from pathlib import Path

EXTRA = ("zh", "es", "ar", "pt", "fr", "ja", "ru", "id")
RTL = {"ar"}
CJK = {"zh", "ja"}          # 띄어쓰기가 없어 word-break:keep-all 을 쓰면 줄이 안 바뀐다

# 각 언어 운영체제 기본 글꼴 순서 (메일 앱은 웹 글꼴을 거의 못 쓴다)
SANS_ZH = "'PingFang SC','Hiragino Sans GB','Microsoft YaHei','Noto Sans SC',sans-serif"
SANS_JA = "'Hiragino Kaku Gothic ProN','Hiragino Sans','Yu Gothic','Meiryo','Noto Sans JP',sans-serif"
SANS_AR = "Tahoma,'Geeza Pro','Segoe UI','Noto Naskh Arabic',Arial,sans-serif"


def type_extra(base: dict) -> dict:
    """render.TYPE(en·ko)에서 8개 언어 글자 체계를 만든다. 라틴·키릴 문자는 영어판(Georgia 는 키릴 문자도 있다),
    중국어·일본어는 한국어판 크기, 아랍어는 영어판 크기에 줄 간격만 넓게."""
    en, ko = base["en"], base["ko"]
    out = {x: dict(en) for x in ("es", "pt", "fr", "ru", "id")}
    out["zh"] = {**ko, "font": SANS_ZH, "label": SANS_ZH}
    out["ja"] = {**ko, "font": SANS_JA, "label": SANS_JA}
    out["ar"] = {**en, "font": SANS_AR, "label": SANS_AR, "body": (17, 28), "list": (17, 28)}
    return out


T_EXTRA: dict[str, dict] = {
    "zh": {
        "title": "每日简报", "today": "今日变化", "yours": "你关注的国家",
        "corr": "更正", "moves": "已证实报道：30天内变化最大的国家",
        "worse": "上升", "ease": "回落",
        "verified": "已证实", "unverified": "尚未证实",
        "sources": "{n}家独立来源", "source1": "1家来源",
        "n_today": "过去24小时{n}条报道", "n_today1": "过去24小时1条报道",
        "quiet": "过去24小时没有新报道。",
        "rank": "已证实报道第{rank}位", "rank_was": "30天前第{was}位",
        "dir": {"worse": "报道多于平常", "ease": "报道少于平常", "flat": "与平常相近"},
        "f_title": "标题已更正", "f_topic": "分类已更改", "f_severity": "重要程度已调整",
        "f_country_code": "国家已更正", "f_location": "地点已更正",
        "f_independent_sources": "媒体数量已更正", "f_is_verified": "证实状态已更改",
        "done": "今天的内容就到这里。", "next": "下一期明天早上送达。",
        "how": "我们如何挑选：",
        "how_body": "这里的新闻在过去24小时内至少有三家独立媒体报道，每个国家一条。"
                    "我们不给国家打分，而是按过去七天证实其变化的独立媒体数量排序。",
        "why_get": "你收到这封邮件，是因为你开启了每日简报（WeWantPeace Pro）。",
        "settings": "邮件设置", "unsub": "关闭每日简报",
        "intro": "以下是过去24小时的变化。",
        "mt_note": "新闻标题由机器从英文翻译。",
    },
    "es": {
        "title": "El resumen diario", "today": "LOS CAMBIOS DE HOY", "yours": "PAÍSES QUE SIGUES",
        "corr": "CORRECCIONES", "moves": "INFORMACIÓN VERIFICADA: LOS MAYORES CAMBIOS EN 30 DÍAS",
        "worse": "En aumento", "ease": "A la baja",
        "verified": "verificado", "unverified": "aún sin verificar",
        "sources": "{n} fuentes independientes", "source1": "1 fuente",
        "n_today": "{n} informaciones en las últimas 24 horas", "n_today1": "1 información en las últimas 24 horas",
        "quiet": "No hay informaciones nuevas en las últimas 24 horas.",
        "rank": "Puesto {rank} en información verificada", "rank_was": "puesto {was} hace 30 días",
        "dir": {"worse": "más cobertura de lo habitual", "ease": "menos cobertura de lo habitual",
                "flat": "cobertura habitual"},
        "f_title": "Titular corregido", "f_topic": "Categoría cambiada", "f_severity": "Importancia ajustada",
        "f_country_code": "País corregido", "f_location": "Ubicación corregida",
        "f_independent_sources": "Número de medios corregido", "f_is_verified": "Verificación cambiada",
        "done": "Ya estás al día.", "next": "La próxima edición llega mañana por la mañana.",
        "how": "Cómo elegimos:",
        "how_body": "Estas noticias las publicaron al menos tres medios independientes en las últimas 24 horas, una por país. "
                    "No damos puntuaciones a los países; se ordenan según cuántos medios independientes confirmaron sus cambios en los últimos siete días.",
        "why_get": "Recibes este correo porque activaste la edición diaria (WeWantPeace Pro).",
        "settings": "Ajustes de correo", "unsub": "Desactivar la edición diaria",
        "intro": "Esto es lo que cambió en las últimas 24 horas.",
        "mt_note": "Los titulares están traducidos automáticamente del inglés.",
    },
    "ar": {
        "title": "الموجز اليومي", "today": "ما تغيّر اليوم", "yours": "الدول التي تتابعها",
        "corr": "تصحيحات", "moves": "التغطية المؤكدة: أكبر التحولات خلال 30 يومًا",
        "worse": "في ازدياد", "ease": "في تراجع",
        "verified": "مؤكَّد", "unverified": "لم يتأكد بعد",
        "sources": "عدد المصادر المستقلة: {n}", "source1": "مصدر واحد",
        "n_today": "عدد التقارير في آخر 24 ساعة: {n}", "n_today1": "تقرير واحد في آخر 24 ساعة",
        "quiet": "لا تقارير جديدة في آخر 24 ساعة.",
        "rank": "المرتبة {rank} في التغطية المؤكدة", "rank_was": "المرتبة {was} قبل 30 يومًا",
        "dir": {"worse": "تغطية أكثر من المعتاد", "ease": "تغطية أقل من المعتاد", "flat": "كالمعتاد"},
        "f_title": "تصحيح العنوان", "f_topic": "تغيير التصنيف", "f_severity": "تعديل الأهمية",
        "f_country_code": "تصحيح البلد", "f_location": "تصحيح الموقع",
        "f_independent_sources": "تصحيح عدد وسائل الإعلام", "f_is_verified": "تغيير حالة التأكيد",
        "done": "هذا كل شيء لليوم.", "next": "العدد التالي صباح الغد.",
        "how": "كيف نختار:",
        "how_body": "الأخبار هنا نشرتها ثلاث وسائل إعلام مستقلة على الأقل خلال آخر 24 ساعة، خبر واحد لكل بلد. "
                    "لا نمنح الدول درجات، بل نرتبها حسب عدد وسائل الإعلام المستقلة التي أكدت التغيرات فيها خلال الأيام السبعة الماضية.",
        "why_get": "تصلك هذه الرسالة لأنك فعّلت الإصدار اليومي (WeWantPeace Pro).",
        "settings": "إعدادات البريد", "unsub": "إيقاف الإصدار اليومي",
        "intro": "إليك ما تغيّر خلال آخر 24 ساعة.",
        "mt_note": "العناوين مترجمة آليًا من الإنجليزية.",
    },
    "pt": {
        "title": "O resumo diário", "today": "O QUE MUDOU HOJE", "yours": "PAÍSES QUE VOCÊ SEGUE",
        "corr": "CORREÇÕES", "moves": "COBERTURA VERIFICADA: AS MAIORES MUDANÇAS EM 30 DIAS",
        "worse": "Em alta", "ease": "Em queda",
        "verified": "verificado", "unverified": "ainda não verificado",
        "sources": "{n} fontes independentes", "source1": "1 fonte",
        "n_today": "{n} notícias nas últimas 24 horas", "n_today1": "1 notícia nas últimas 24 horas",
        "quiet": "Nenhuma notícia nova nas últimas 24 horas.",
        "rank": "Posição {rank} em cobertura verificada", "rank_was": "posição {was} há 30 dias",
        "dir": {"worse": "mais cobertura que o normal", "ease": "menos cobertura que o normal",
                "flat": "cobertura normal"},
        "f_title": "Título corrigido", "f_topic": "Categoria alterada", "f_severity": "Importância ajustada",
        "f_country_code": "País corrigido", "f_location": "Local corrigido",
        "f_independent_sources": "Número de veículos corrigido", "f_is_verified": "Verificação alterada",
        "done": "Você está em dia.", "next": "A próxima edição chega amanhã de manhã.",
        "how": "Como escolhemos:",
        "how_body": "As notícias aqui foram publicadas por pelo menos três veículos independentes nas últimas 24 horas, uma por país. "
                    "Não damos nota aos países; eles são ordenados pelo número de veículos independentes que confirmaram suas mudanças nos últimos sete dias.",
        "why_get": "Você recebe este e-mail porque ativou a edição diária (WeWantPeace Pro).",
        "settings": "Configurações de e-mail", "unsub": "Desativar a edição diária",
        "intro": "Veja o que mudou nas últimas 24 horas.",
        "mt_note": "Os títulos foram traduzidos automaticamente do inglês.",
    },
    "fr": {
        "title": "Le point quotidien", "today": "CE QUI A CHANGÉ AUJOURD'HUI", "yours": "PAYS QUE VOUS SUIVEZ",
        "corr": "CORRECTIONS", "moves": "INFORMATION VÉRIFIÉE : LES PLUS FORTES ÉVOLUTIONS SUR 30 JOURS",
        "worse": "En hausse", "ease": "En baisse",
        "verified": "vérifié", "unverified": "pas encore vérifié",
        "sources": "{n} sources indépendantes", "source1": "1 source",
        "n_today": "{n} articles ces dernières 24 heures", "n_today1": "1 article ces dernières 24 heures",
        "quiet": "Aucune nouvelle information ces dernières 24 heures.",
        "rank": "Rang {rank} en information vérifiée", "rank_was": "rang {was} il y a 30 jours",
        "dir": {"worse": "plus couvert que d'habitude", "ease": "moins couvert que d'habitude",
                "flat": "comme d'habitude"},
        "f_title": "Titre corrigé", "f_topic": "Catégorie modifiée", "f_severity": "Importance ajustée",
        "f_country_code": "Pays corrigé", "f_location": "Lieu corrigé",
        "f_independent_sources": "Nombre de médias corrigé", "f_is_verified": "Vérification modifiée",
        "done": "Vous êtes à jour.", "next": "Prochaine édition demain matin.",
        "how": "Notre sélection :",
        "how_body": "Ces informations ont été rapportées par au moins trois médias indépendants au cours des dernières 24 heures, une par pays. "
                    "Nous ne donnons pas de note aux pays ; ils sont classés selon le nombre de médias indépendants qui ont confirmé leurs évolutions au cours des sept derniers jours.",
        "why_get": "Vous recevez ce message parce que vous avez activé l'édition quotidienne (WeWantPeace Pro).",
        "settings": "Réglages e-mail", "unsub": "Désactiver l'édition quotidienne",
        "intro": "Voici ce qui a changé ces dernières 24 heures.",
        "mt_note": "Les titres sont traduits automatiquement de l'anglais.",
    },
    "ja": {
        "title": "デイリーブリーフ", "today": "今日の変化", "yours": "フォロー中の国",
        "corr": "訂正", "moves": "確認済み報道：30日間で大きく動いた国",
        "worse": "増加", "ease": "減少",
        "verified": "確認済み", "unverified": "未確認",
        "sources": "独立した情報源{n}件", "source1": "情報源1件",
        "n_today": "過去24時間に{n}件", "n_today1": "過去24時間に1件",
        "quiet": "過去24時間に新しい報道はありません。",
        "rank": "確認済み報道{rank}位", "rank_was": "30日前は{was}位",
        "dir": {"worse": "報道が平常より多い", "ease": "報道が平常より少ない", "flat": "平常並み"},
        "f_title": "見出しを訂正", "f_topic": "分類を変更", "f_severity": "重要度を調整",
        "f_country_code": "国を訂正", "f_location": "場所を訂正",
        "f_independent_sources": "媒体数を訂正", "f_is_verified": "確認状態を変更",
        "done": "今日の分は以上です。", "next": "次号は明日の朝にお届けします。",
        "how": "選び方：",
        "how_body": "ここに載せるのは、過去24時間に独立した3つ以上の媒体が報じた出来事だけで、国ごとに1件です。"
                    "国に点数はつけず、過去7日間にその国の変化を確認した独立媒体の数で順位を決めています。",
        "why_get": "デイリー版の受信をオンにしたため、このメールをお送りしています（WeWantPeace Pro）。",
        "settings": "メール設定", "unsub": "デイリー版を停止",
        "intro": "過去24時間の変化をまとめました。",
        "mt_note": "見出しは英語から機械翻訳しています。",
    },
    "ru": {
        "title": "Ежедневная сводка", "today": "ЧТО ИЗМЕНИЛОСЬ СЕГОДНЯ", "yours": "СТРАНЫ, ЗА КОТОРЫМИ ВЫ СЛЕДИТЕ",
        "corr": "ИСПРАВЛЕНИЯ", "moves": "ПОДТВЕРЖДЁННЫЕ СООБЩЕНИЯ: САМЫЕ БОЛЬШИЕ ИЗМЕНЕНИЯ ЗА 30 ДНЕЙ",
        "worse": "Рост", "ease": "Спад",
        "verified": "подтверждено", "unverified": "пока не подтверждено",
        "sources": "независимых источников: {n}", "source1": "1 источник",
        "n_today": "сообщений за последние 24 часа: {n}", "n_today1": "1 сообщение за последние 24 часа",
        "quiet": "За последние 24 часа новых сообщений нет.",
        "rank": "{rank}-е место по подтверждённым сообщениям", "rank_was": "{was}-е место 30 дней назад",
        "dir": {"worse": "сообщений больше обычного", "ease": "сообщений меньше обычного", "flat": "как обычно"},
        "f_title": "Заголовок исправлен", "f_topic": "Категория изменена", "f_severity": "Важность изменена",
        "f_country_code": "Страна исправлена", "f_location": "Место исправлено",
        "f_independent_sources": "Число СМИ исправлено", "f_is_verified": "Статус проверки изменён",
        "done": "На сегодня всё.", "next": "Следующий выпуск завтра утром.",
        "how": "Как мы отбираем:",
        "how_body": "Здесь только события, о которых за последние 24 часа сообщили не менее трёх независимых СМИ, по одному на страну. "
                    "Мы не ставим странам баллы: они упорядочены по числу независимых СМИ, подтвердивших изменения за последние семь дней.",
        "why_get": "Вы получаете это письмо, потому что включили ежедневный выпуск (WeWantPeace Pro).",
        "settings": "Настройки почты", "unsub": "Отключить ежедневный выпуск",
        "intro": "Вот что изменилось за последние 24 часа.",
        "mt_note": "Заголовки переведены с английского машинным переводом.",
    },
    "id": {
        "title": "Ringkasan Harian", "today": "PERUBAHAN HARI INI", "yours": "NEGARA YANG ANDA IKUTI",
        "corr": "KOREKSI", "moves": "LIPUTAN TERVERIFIKASI: PERUBAHAN TERBESAR DALAM 30 HARI",
        "worse": "Naik", "ease": "Mereda",
        "verified": "terverifikasi", "unverified": "belum terverifikasi",
        "sources": "{n} sumber independen", "source1": "1 sumber",
        "n_today": "{n} laporan dalam 24 jam terakhir", "n_today1": "1 laporan dalam 24 jam terakhir",
        "quiet": "Tidak ada laporan baru dalam 24 jam terakhir.",
        "rank": "Peringkat {rank} liputan terverifikasi", "rank_was": "peringkat {was} 30 hari lalu",
        "dir": {"worse": "liputan lebih banyak dari biasanya", "ease": "liputan lebih sedikit dari biasanya",
                "flat": "seperti biasa"},
        "f_title": "Judul dikoreksi", "f_topic": "Kategori diubah", "f_severity": "Tingkat kepentingan disesuaikan",
        "f_country_code": "Negara dikoreksi", "f_location": "Lokasi dikoreksi",
        "f_independent_sources": "Jumlah media dikoreksi", "f_is_verified": "Status verifikasi diubah",
        "done": "Anda sudah membaca semuanya.", "next": "Edisi berikutnya besok pagi.",
        "how": "Cara kami memilih:",
        "how_body": "Berita di sini dilaporkan oleh sedikitnya tiga media independen dalam 24 jam terakhir, satu per negara. "
                    "Kami tidak memberi skor pada negara; urutannya berdasarkan jumlah media independen yang mengonfirmasi perubahannya dalam tujuh hari terakhir.",
        "why_get": "Anda menerima email ini karena mengaktifkan edisi harian (WeWantPeace Pro).",
        "settings": "Pengaturan email", "unsub": "Matikan edisi harian",
        "intro": "Berikut perubahan dalam 24 jam terakhir.",
        "mt_note": "Judul diterjemahkan secara otomatis dari bahasa Inggris.",
    },
}


@lru_cache(maxsize=1)
def _names() -> dict:
    return json.loads((Path(__file__).parent / "names.json").read_text(encoding="utf-8"))


def country_name(cc: str | None, lang: str) -> str | None:
    """8개 언어 나라 이름. 모르는 코드면 None (부르는 쪽이 영어 이름으로 대신한다)."""
    if not cc:
        return None
    code = {"UK": "GB"}.get(cc.upper(), cc.upper())
    return _names()["countries"].get(lang, {}).get(code)


def issue_date(date: str, lang: str) -> str:
    """발행일 줄. 숫자는 0-9 로 쓴다 (아랍어도 뉴스 사이트 날짜 줄은 0-9 가 흔하다)."""
    d = datetime.fromisoformat(date)
    n = _names()
    wd = n["weekdays"][lang][d.weekday()]
    mo = n["months"][lang][d.month - 1]
    if lang in ("zh", "ja"):
        return f"{d.year}年{d.month}月{d.day}日 {wd}"
    if lang in ("es", "pt"):
        return f"{wd}, {d.day} de {mo} de {d.year}"
    if lang == "fr":
        return f"{wd} {'1er' if d.day == 1 else d.day} {mo} {d.year}"
    if lang == "ru":
        return f"{wd}, {d.day} {mo} {d.year} г."
    if lang == "ar":
        return f"{wd}، {d.day} {mo} {d.year}"
    return f"{wd}, {d.day} {mo} {d.year}"   # id

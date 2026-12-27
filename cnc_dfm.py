SLUG = {"en": "cnc-dfm", "tr": "cnc-dfm"}
JS = "/assets/cnc_dfm.js?v=1"


def yol(lang):
    return f"{'/tr' if lang == 'tr' else ''}/tools/{SLUG[lang]}/"


STYLE = """
<style>
.workbench{--ok:#73dfbc;--warn:#ffc662;--bad:#ff9690;color:var(--ink);font:16px/1.55 var(--sans);padding:32px 0}
[data-theme="light"] .workbench{--ok:#00664b;--warn:#834800;--bad:#ae2316}
.workbench h1{font:600 clamp(2rem,5vw,4rem)/1.06 var(--display);letter-spacing:-.03em;margin:16px 0}
.workbench p{color:var(--text);margin:8px 0 16px;max-width:72ch}
.workbench .panels{display:grid;grid-template-columns:1fr 1.12fr;gap:24px;margin:28px 0}
.workbench :is(fieldset,section,aside){min-width:0;margin:0 0 16px;padding:20px;border:1px solid var(--edge);background:var(--surface);border-radius:10px}
.workbench legend{font-weight:600;padding:0 8px}
.workbench .fields{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,164px),1fr));gap:12px}
.workbench label{display:flex;flex-direction:column;justify-content:end;font-size:14px;color:var(--text)}
.workbench :is(input,select,button){background:var(--raised);color:var(--ink);border:1px solid var(--edge);border-radius:6px;padding:10px;font:inherit;min-width:0;margin-top:4px}
.workbench button{cursor:pointer;padding:10px 20px;margin-right:8px}
.workbench :is(button:hover,:focus-visible){outline:2px solid var(--hot)}
.workbench svg{display:block;width:100%;background:var(--blueprint);font:14px var(--sans);margin:12px 0}
.workbench .metric{display:flex;flex-wrap:wrap;justify-content:space-between;gap:6px;padding:7px 0;border-bottom:1px solid var(--line);font-variant-numeric:tabular-nums}
.workbench .metric:first-child{font-size:1.25rem}
.workbench .flag{display:inline-block;border:1px solid;border-radius:4px;font:600 13px var(--sans);padding:3px 8px;margin-right:8px}
.workbench .PASS{color:var(--ok)}.workbench .WARN{color:var(--warn)}.workbench .FAIL{color:var(--bad)}
.workbench section{align-self:start}
@media(max-width:820px){.workbench .panels{grid-template-columns:minmax(0,1fr);gap:0}}
@media(prefers-reduced-motion:reduce){.workbench *{transition:none;animation:none}}
</style>
"""


def sayfa(lang, head, nav, foot, mail):
    tr = lang == "tr"
    alt = yol("en" if tr else "tr")

    def t(en, turkish):
        return turkish if tr else en

    title = t("CNC milling & DFM", "CNC frezeleme ve DFM")
    summary = t("Check pocket access, wall thickness and drilling. Estimate cutting time only, excluding setup and tool changes.",
                "Cep erişimini, et kalınlığını ve delikleri kontrol edin. Yalnız kesme süresi hesaplanır, bağlama ve takım değiştirme hariçtir.")
    choices = {"material"}
    groups = [
        (t("01 / Stock", "01 / Kütük"), [
            ("material", t("Material", "Malzeme")), ("L", "L · mm"), ("W", "W · mm"), ("H", "H · mm"),
            ("fill", t("Solid fraction · %", "Dolu hacim · %"))]),
        (t("02 / Carbide end mill", "02 / Karbür parmak freze"), [
            ("D", t("Diameter D · mm", "Çap D · mm")), ("z", t("Teeth z", "Ağız sayısı z")),
            ("vc", t("Speed Vc · m/min", "Hız Vc · m/dk")), ("fz", t("Feed · mm/tooth", "İlerleme · mm/diş")),
            ("ap", t("Axial ap · mm", "Eksenel ap · mm")), ("ae", t("Radial ae · mm", "Yanal ae · mm")),
            ("limit", t("RPM cap (0 disables)", "Devir sınırı · rpm (0 kapalı)"))]),
        (t("03 / Geometry", "03 / Geometri"), [
            ("pocket", t("Pocket depth · mm", "Cep derinliği · mm")),
            ("radius", t("Inside radius · mm", "İç radyüs · mm")),
            ("wall", t("Thinnest wall · mm", "En ince et · mm")),
            ("hole", t("Drill Ø · mm", "Delik Ø · mm")), ("depth", t("Hole depth · mm", "Delik derinliği · mm"))])]
    limits = t("Illustrative carbide data near Ø10 mm. Verify speed, chip load and specific force with the tool supplier. Constant engagement, 80% efficiency. Roughing uses removed volume / MRR, finishing adds an assumed 20% of roughing time. No rapid moves, setup or tool changes. Geometry checks are independent and assume a flat end mill.",
               "Örnek karbür verileri Ø10 mm civarı içindir. Hızı, diş başı ilerlemeyi ve özgül kuvveti takım üreticisiyle doğrulayın. Sabit kavrama ve %80 verim kabul edilir. Kaba süre çıkarılan hacim / MRR, finiş ek süresi kaba sürenin tahminen %20’sidir. Boş hareket, bağlama ve takım değişimi hariçtir. Geometri kontrolleri bağımsızdır ve düz parmak freze varsayar.")
    form = ""
    for heading, items in groups:
        form += f'<fieldset><legend>{heading}</legend><div class="fields">'
        for name, label in items:
            control = (f'<select name="{name}"></select>' if name in choices else
                       f'<input name="{name}" type="number" step="any" required>')
            form += f'<label>{label}{control}</label>'
        form += '</div></fieldset>'
    body = f"""
{STYLE}
<main id="main" class="detail"><div class="wrap">
<a class="crumb mono" href="{"/tr" if tr else ""}/tools/">← {t("Tools","Araçlar")}</a>
<article id="cnc_dfm" class="workbench" lang="{lang}">
<p class="kicker mono">{t("Browser calculator","Tarayıcıda hesap")} / 03</p>
<h1>{title}</h1><p>{summary}</p>
<noscript>{t("Enable JavaScript to calculate.","Hesap için JavaScript’i açın.")}</noscript>
<div class="panels"><form autocomplete="off">{form}</form>
<section aria-label="{t('Results','Sonuçlar')}"><div aria-live="polite"></div>
<button type="button" disabled>JSON ↓</button><button type="button" disabled>CSV ↓</button></section></div>
<aside><h2>{t("Limits and assumptions","Sınırlar ve varsayımlar")}</h2><p>{limits}</p></aside>
</article></div></main><script src="{JS}" defer></script>"""
    return (head(lang, title + " · Şeref Kaya", summary, yol(lang), alt=alt)
            + nav(lang, yol(lang), alt=alt) + body + foot(lang))

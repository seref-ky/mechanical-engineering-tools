SLUG = {"en": "weld-sizing", "tr": "kaynak-hesabi"}
JS = "/assets/kaynak.js?v=1"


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
.workbench form{min-width:0}.workbench label[hidden]{display:none}
</style>
"""


def sayfa(lang, head, nav, foot, mail):
    tr = lang == "tr"
    alt = yol("en" if tr else "tr")

    def t(en, turkish):
        return turkish if tr else en

    title = t("Fillet weld sizing", "Köşe kaynağı hesabı")
    summary = t("Check a weld group under combined loads and estimate the required throat and deposited metal.",
                "Birleşik yükler altında kaynak grubunu kontrol edin, gerekli boğaz kalınlığını ve kaynak metali miktarını hesaplayın.")
    choices = {"grade", "joint"}
    groups = [
        (t("01 / Material", "01 / Malzeme"), [
            ("grade", t("Weaker steel", "Düşük dayanımlı çelik")), ("gamma_M2", "γM2 · 1–2"),
            ("a", t("Throat a · mm", "Boğaz kalınlığı a · mm")),
            ("t_min", t("Thinner plate tmin · mm", "İnce levha tmin · mm"))]),
        (t("02 / Weld group", "02 / Kaynak grubu"), [
            ("joint", t("Joint", "Birleşim")), ("L", t("Length per weld L · mm", "Tek dikiş boyu L · mm")),
            ("b", t("Width b · mm", "Genişlik b · mm")), ("h", t("Line spacing h · mm", "Dikiş aralığı h · mm")),
            ("D", t("Outer diameter D · mm", "Dış çap D · mm"))]),
        (t("03 / Design loads", "03 / Tasarım yükleri"), [
            ("N", t("Tension N · kN", "Çekme N · kN")), ("V", t("Shear V · kN", "Kesme V · kN")),
            ("M", t("Bending M · kN·m", "Eğilme M · kN·m")), ("T", t("Torsion T · kN·m", "Burulma T · kN·m"))])]
    limits = t("Preliminary check using EN 1993-1-8:2005 §4.5.3.2 and Table 4.1. Verify nominal fu, thickness range and national annex. Use effective line lengths and load magnitudes. Bending acts across h or D. Peak normal and parallel shear stresses are added separately on a 45° throat. Check local force directions, effective lengths, fatigue and long joints separately. The 0.7 tmin limit is practical guidance. Metal includes 15% reinforcement at 7.85 g/cm³.",
               "EN 1993-1-8:2005 §4.5.3.2 ve Tablo 4.1 ile ön kontrol. Nominal fu değerini, kalınlık aralığını ve ulusal eki doğrulayın. Etkin dikiş boylarını ve yük büyüklüklerini girin. Eğilme gerilmesi h veya D boyunca değişir. 45° boğazda en büyük normal ve paralel kayma gerilmeleri kendi içlerinde toplanır. Yerel kuvvet yönlerini, etkin boyları, yorulmayı ve uzun birleşimleri ayrıca kontrol edin. 0,7 tmin pratik üst sınırdır. Metal hesabında %15 takviye ve 7,85 g/cm³ yoğunluk kullanılır.")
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
<article id="kaynak" class="workbench" lang="{lang}">
<p class="kicker mono">{t("Browser calculator","Tarayıcıda hesap")} / 07</p>
<h1>{title}</h1><p>{summary}</p>
<noscript>{t("Enable JavaScript to calculate.","Hesap için JavaScript’i açın.")}</noscript>
<div class="panels"><form autocomplete="off">{form}</form>
<section aria-label="{t('Results','Sonuçlar')}"><div aria-live="polite"></div>
<button type="button" disabled>JSON ↓</button><button type="button" disabled>CSV ↓</button></section></div>
<aside><h2>{t("Limits and assumptions","Sınırlar ve varsayımlar")}</h2><p>{limits}</p></aside>
</article></div></main><script src="{JS}" defer></script>"""
    return (head(lang, title + " · Şeref Kaya", summary, yol(lang), alt=alt)
            + nav(lang, yol(lang), alt=alt) + body + foot(lang))

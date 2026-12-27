SLUG = {"en": "spring-designer", "tr": "yay-hesabi"}
JS = "/assets/yay.js?v=1"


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

    title = t("Helical compression spring", "Helisel basma yayı")
    summary = t("Compare free, working and solid heights. Check shear stress, travel and buckling under an axial load.",
                "Serbest, çalışma ve blok boylarını karşılaştırın. Eksenel yük altında kayma gerilmesini, stroku ve burkulmayı kontrol edin.")
    choices = {"material", "end", "nu_b"}
    groups = [
        (t("01 / Wire", "01 / Tel"), [
            ("material", t("Grade", "Tel sınıfı")), ("d", t("Wire Ø d · mm", "Tel çapı d · mm"))]),
        (t("02 / Geometry", "02 / Geometri"), [
            ("D", t("Mean Ø D · mm", "Ortalama çap D · mm")),
            ("na", t("Active coils", "Aktif sarım sayısı")),
            ("end", t("Ends", "Uç biçimi")), ("L0", t("Free length L₀ · mm", "Serbest boy L₀ · mm"))]),
        (t("03 / Service", "03 / Çalışma"), [
            ("F", t("Working load F · N", "Çalışma yükü F · N")),
            ("nu_b", t("End restraint ν", "Mesnet katsayısı ν"))])]
    limits = t("EN 13906-1 / DIN 2089 preliminary sizing at room temperature. Round wire, small pitch, linear up to contact. Approximate wire length excludes pitch. EN 10270 reference minima use the next whole mm (0.6–7 mm), NS strength and heat-treated moduli for stainless and FDSiCr as a proxy for 54SiCr6. Screening limits for Wahl stress are 45% of Rm in service and 56% at solid. Reserve 10% of travel. Ideal buckling per EN 13906-1 Eq. 29, surge with both ends fixed. Verify wire certificate and supports. Fatigue and relaxation excluded.",
               "EN 13906-1 / DIN 2089 esaslı, oda sıcaklığında ön boyutlandırma. Yuvarlak tel, küçük adım ve temasa kadar doğrusal davranış varsayılır. Tel boyunda adım ihmal edilir. EN 10270 alt dayanım değerleri için çap üst tam mm’ye yuvarlanır (0,6–7 mm). Paslanmaz telde NS dayanımı ve ısıl işlem sonrası modüller, 54SiCr6 için yaklaşık olarak FDSiCr alınır. Wahl gerilmesi için ön kontrol sınırı çalışmada Rm’nin %45’i, blokta %56’sıdır. Strokun %10’u boşluk payıdır. İdeal burkulma EN 13906-1 denklem 29’a, doğal frekans iki sabit uca göredir. Tel sertifikasını ve mesnetleri doğrulayın. Yorulma ve gevşeme kapsam dışıdır.")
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
<article id="yay" class="workbench" lang="{lang}">
<p class="kicker mono">{t("Browser calculator","Tarayıcıda hesap")} / 05</p>
<h1>{title}</h1><p>{summary}</p>
<noscript>{t("Enable JavaScript to calculate.","Hesap için JavaScript’i açın.")}</noscript>
<div class="panels"><form autocomplete="off">{form}</form>
<section aria-label="{t('Results','Sonuçlar')}"><div aria-live="polite"></div>
<button type="button" disabled>JSON ↓</button><button type="button" disabled>CSV ↓</button></section></div>
<aside><h2>{t("Limits and assumptions","Sınırlar ve varsayımlar")}</h2><p>{limits}</p></aside>
</article></div></main><script src="{JS}" defer></script>"""
    return (head(lang, title + " · Şeref Kaya", summary, yol(lang), alt=alt)
            + nav(lang, yol(lang), alt=alt) + body + foot(lang))

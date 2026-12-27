SLUG = {"en": "bolted-joint", "tr": "civata-hesabi"}
JS = "/assets/civata.js?v=1"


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

    title = t("Bolt preload & torque", "Cıvata ön germesi ve sıkma torku")
    summary = t("Estimate tightening torque per bolt and check the flange under total tensile and transverse loads.",
                "Cıvata başına sıkma torkunu hesaplayın, flanşı toplam çekme ve kesme yükleri altında kontrol edin.")
    choices = {"size", "grade", "head", "preset"}
    groups = [
        (t("01 / Fastener", "01 / Cıvata"), [
            ("size", t("ISO 261 coarse", "ISO 261 kaba diş")), ("grade", t("Property class", "Mukavemet sınıfı")),
            ("head", t("Head", "Baş tipi")), ("n", t("Bolt count", "Cıvata sayısı")),
            ("nu", t("Yield utilisation ν", "Akma kullanımı ν"))]),
        (t("02 / Friction", "02 / Sürtünme"), [
            ("preset", t("Surface", "Yüzey")), ("muG", t("Thread μG", "Diş μG")),
            ("muK", t("Bearing μK", "Baş altı μK")), ("muT", t("Flange μT", "Flanş μT"))]),
        (t("03 / Joint loads", "03 / Bağlantı yükleri"), [
            ("FA", t("Total tension FA · kN", "Toplam çekme FA · kN")),
            ("FQ", t("Total shear FQ · kN", "Toplam kesme FQ · kN")),
            ("phi", t("Load fraction Φ", "Yük payı Φ"))])]
    limits = t("Preliminary VDI 2230 sizing with nominal ISO 898-1 / ISO 3506 strengths. No fatigue, stiffness calculation, embedding or tightening scatter. Verify actual material, friction and bearing geometry before use. Dkm approximates the mean of normal clearance and nominal hex width or socket head diameter. Kellermann–Klein torque uses thread torsion with Wp = πds³/16. Equal load sharing, stiff flange (Φ = 0.20), one interface, full residual torsion. Linear forces apply only before separation. Separate single-shear check assumes full load on unthreaded shanks. Margins below 1.2 trigger review.",
               "Nominal ISO 898-1 / ISO 3506 dayanımlarıyla VDI 2230 ön boyutlandırmasıdır. Yorulma, rijitlik hesabı, gömülme ve sıkma saçılımı kapsam dışıdır. Malzeme, sürtünme ve temas ölçülerini kullanmadan önce doğrulayın. Dkm normal boşluk deliğiyle nominal anahtar ağzı veya silindirik baş çapının ortalamasıdır. Kellermann–Klein hesabında diş burulması için Wp = πds³/16 alınır. Eşit yük dağılımı, rijit flanş (Φ = 0,20), tek yüzey ve tam kalıntı burulması varsayılır. Doğrusal kuvvetler ayrılmaya kadar geçerlidir. Ayrı tek kesme kontrolünde tüm yük dişsiz gövdelere verilir. 1,2 altındaki emniyetler inceleme gerektirir.")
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
<article id="civata" class="workbench" lang="{lang}">
<p class="kicker mono">{t("Browser calculator","Tarayıcıda hesap")} / 04</p>
<h1>{title}</h1><p>{summary}</p>
<noscript>{t("Enable JavaScript to calculate.","Hesap için JavaScript’i açın.")}</noscript>
<div class="panels"><form autocomplete="off">{form}</form>
<section aria-label="{t('Results','Sonuçlar')}"><div aria-live="polite"></div>
<button type="button" disabled>JSON ↓</button><button type="button" disabled>CSV ↓</button></section></div>
<aside><h2>{t("Limits and assumptions","Sınırlar ve varsayımlar")}</h2><p>{limits}</p></aside>
</article></div></main><script src="{JS}" defer></script>"""
    return (head(lang, title + " · Şeref Kaya", summary, yol(lang), alt=alt)
            + nav(lang, yol(lang), alt=alt) + body + foot(lang))

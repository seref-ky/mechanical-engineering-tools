SLUG = {"en": "shaft-bearing", "tr": "mil-ve-rulman"}
JS = "/assets/mil_rulman.js?v=1"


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

    title = t("Shaft, key & bearing life", "Mil, kama ve rulman ömrü")
    summary = t("Size a solid shaft, check a DIN 6885-A parallel key and estimate ISO 281 life for a deep groove ball bearing.",
                "Dolu mili boyutlandırın, DIN 6885-A paralel kamayı kontrol edin ve sabit bilyalı rulmanın ISO 281 ömrünü hesaplayın.")
    choices = {"material", "bearing", "reliability", "hub"}
    groups = [
        (t("01 / Shaft", "01 / Mil"), [
            ("P", t("Power · kW", "Güç · kW")), ("n", t("Speed · rpm", "Devir · dev/dk")),
            ("Mb", t("Bending · N·m", "Eğilme momenti · N·m")), ("d", t("Shaft Ø · mm", "Mil çapı · mm")),
            ("material", t("Material", "Malzeme")), ("Kt", t("Stress factor Kt", "Gerilme katsayısı Kt"))]),
        (t("02 / Key", "02 / Kama"), [
            ("L_key", t("Effective length · mm", "Etkin boy · mm")), ("hub", t("Hub", "Göbek")),
            ("p_zul", t("Pressure limit · MPa", "Ezilme sınırı · MPa")),
            ("tau_zul", t("Shear limit · MPa", "Kesme sınırı · MPa"))]),
        (t("03 / Bearing", "03 / Rulman"), [
            ("bearing", t("Designation", "Rulman kodu")), ("reliability", t("Reliability", "Güvenilirlik")),
            ("C", t("Dynamic C · kN", "Dinamik C · kN")), ("C0", t("Static C₀ · kN", "Statik C₀ · kN")),
            ("Fr", t("Radial Fr · kN", "Radyal Fr · kN")), ("Fa", t("Axial Fa · kN", "Eksenel Fa · kN")),
            ("f0", t("Load factor f₀", "Yük katsayısı f₀"))])]
    limits = t("Static yield screen with one Kt for both stresses. Target safety 2. No fatigue or deflection. Use effective key length excluding round ends. At 6 mm the first size is extrapolated. Key and static bearing margins below 1.2 need review. Bearing seat may differ from shaft section. Verify example strengths and SKF ratings. Normal clearance, linear interpolation of e and Y against f₀Fa/C₀ with endpoints held. Replace approximate f₀ with catalogue data. Constant loads, reliability adjustment only. Check speed, lubrication and minimum load separately.",
               "Her iki gerilmede aynı Kt ile statik akma kontrolü yapılır. Hedef emniyet 2’dir. Yorulma ve sehim kapsam dışıdır. Kama boyundan yuvarlak uçları çıkarın. 6 mm için ilk ölçü yaklaşık alınır. Kama ve rulman statik emniyeti 1,2 altındaysa inceleyin. Yatak çapı mil kesitinden farklı olabilir. Örnek dayanımları ve SKF yük değerlerini doğrulayın. Normal boşlukta e ve Y, f₀Fa/C₀ ile doğrusal olarak ara değerlenir. Tablo dışında uç değerler korunur. Yaklaşık f₀ yerine katalog değerini girin. Sabit yükte yalnız güvenilirlik düzeltmesi uygulanır. Hızı, yağlamayı ve asgari yükü ayrıca kontrol edin.")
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
<article id="mil_rulman" class="workbench" lang="{lang}">
<p class="kicker mono">{t("Browser calculator","Tarayıcıda hesap")} / 06</p>
<h1>{title}</h1><p>{summary}</p>
<noscript>{t("Enable JavaScript to calculate.","Hesap için JavaScript’i açın.")}</noscript>
<div class="panels"><form autocomplete="off">{form}</form>
<section aria-label="{t('Results','Sonuçlar')}"><div aria-live="polite"></div>
<button type="button" disabled>JSON ↓</button><button type="button" disabled>CSV ↓</button></section></div>
<aside><h2>{t("Limits and assumptions","Sınırlar ve varsayımlar")}</h2><p>{limits}</p></aside>
</article></div></main><script src="{JS}" defer></script>"""
    return (head(lang, title + " · Şeref Kaya", summary, yol(lang), alt=alt)
            + nav(lang, yol(lang), alt=alt) + body + foot(lang))

SLUG = {"en": "tolerance-stackup", "tr": "tolerans-zinciri"}
JS = "/assets/tolerans_zinciri.js?v=1"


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
.workbench .loop{overflow:auto}.workbench table{width:100%;font-size:14px;text-align:left}
.workbench td :is(input,select,button){box-sizing:border-box;width:100%;padding:7px 4px;margin:0}
.workbench td input{min-width:74px}.workbench td input[type=text]{min-width:108px}
.workbench td select{min-width:44px}.workbench td button{min-width:32px}
.workbench .metric{overflow-wrap:anywhere}
</style>
"""


def sayfa(lang, head, nav, foot, mail):
    tr = lang == "tr"
    alt = yol("en" if tr else "tr")

    def t(en, turkish):
        return turkish if tr else en

    title = t("Tolerance stack-up", "Tolerans zinciri")
    summary = t("Compare worst-case clearance with RSS and find which dimension contributes most to variation.",
                "En kötü durum ile kareler toplamının karekökü (RSS) yöntemini karşılaştırın. Boşluk değişimini en çok etkileyen ölçüyü bulun.")
    limits = t("One-dimensional chain in mm. Enter both deviations with their signs. Independent normal processes are centred at tolerance midpoints with a common assumed Cp. RSS uses drawing half-widths. Modified RSS scales these by k. Yield and DPMO use process σ, one opportunity per assembly. Zero variation gives a fixed gap and undefined capability. Validate assumptions with measured data.",
               "Tek boyutlu zincirde tüm ölçüler mm cinsindendir. İki sapmayı da işaretiyle girin. Süreçler bağımsız ve normal dağılımlı, ortalamaları tolerans aralıklarının ortasında ve Cp değerleri ortak kabul edilir. RSS çizimdeki yarı aralıkları kullanır. Düzeltilmiş RSS için sonuç k ile çarpılır. Uygunluk ve DPMO hesabında süreç σ değeri ve montaj başına tek hata olasılığı kullanılır. Değişim sıfırsa boşluk sabittir ve yeterlilik tanımsızdır. Varsayımları ölçümle doğrulayın.")
    form = f"""
<fieldset><legend>01 / {t("Closing gap","Kapanış boşluğu")}</legend><div class="fields">
<label>LSL · mm<input name="LSL" type="number" step="any" required></label>
<label>USL · mm<input name="USL" type="number" step="any" required></label>
<label>{t("Assumed Cp","Varsayılan Cp")}<select name="cp_assumed"></select></label>
<label>Bender k · 1–1.7<input name="k_mod" type="number" step="any" min="1" max="1.7" required></label>
</div></fieldset>
<fieldset><legend>02 / {t("Dimension chain","Ölçü zinciri")} · mm</legend>
<label>{t("Example","Örnek")}<select name="preset"></select></label>
<p>{t("Enter signed deviations, e.g. −0.02 and +0.05.","İşaretli sapmaları girin. Örneğin −0,02 ve +0,05.")}</p>
<div class="loop"><table><thead><tr><th>{t("Link","Ölçü")}</th><th>±</th><th>Nom.</th>
<th>{t("Lower","Alt")}</th><th>{t("Upper","Üst")}</th><th></th></tr></thead><tbody></tbody></table></div>
<button type="button" id="add">+ {t("Add link","Ölçü ekle")}</button></fieldset>"""
    body = f"""
{STYLE}
<main id="main" class="detail"><div class="wrap">
<a class="crumb mono" href="{"/tr" if tr else ""}/tools/">← {t("Tools","Araçlar")}</a>
<article id="tolerans_zinciri" class="workbench" lang="{lang}">
<p class="kicker mono">{t("Browser calculator","Tarayıcıda hesap")} / 08</p>
<h1>{title}</h1><p>{summary}</p>
<noscript>{t("Enable JavaScript to calculate.","Hesap için JavaScript’i açın.")}</noscript>
<div class="panels"><form autocomplete="off">{form}</form>
<section aria-label="{t('Results','Sonuçlar')}"><div aria-live="polite"></div>
<button type="button" disabled>JSON ↓</button><button type="button" disabled>CSV ↓</button></section></div>
<aside><h2>{t("Limits and assumptions","Sınırlar ve varsayımlar")}</h2><p>{limits}</p></aside>
</article></div></main><script src="{JS}" defer></script>"""
    return (head(lang, title + " · Şeref Kaya", summary, yol(lang), alt=alt)
            + nav(lang, yol(lang), alt=alt) + body + foot(lang))

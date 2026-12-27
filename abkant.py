SLUG = {"en": "press-brake", "tr": "abkant-bukum"}
JS = "/assets/abkant.js?v=1"
STYLE = """<style>
.studio{max-width:1200px;margin:auto;padding:clamp(96px,12vw,150px) var(--gutter,5vw) 72px;color:var(--ink);font-size:16px;line-height:1.55;font-variant-numeric:tabular-nums}
.studio h1{font-size:clamp(32px,5vw,62px);line-height:1.05;letter-spacing:-.035em;margin:12px 0 18px}
.studio h2{font-size:clamp(22px,3vw,32px);line-height:1.2;letter-spacing:-.02em;margin:0 0 20px}
.studio p,.studio label,.studio dt,.studio figcaption{color:var(--muted)}
.studio p{max-width:84ch;margin:12px 0}
.studio section,.studio aside{background:var(--surface);padding:clamp(14px,3vw,32px);border:1px solid var(--line);border-radius:16px;margin:24px 0}
.studio .fields,.studio .pair{display:grid;gap:16px;grid-template-columns:repeat(auto-fit,minmax(min(145px,100%),1fr))}
.studio .pair{grid-template-columns:1fr 1fr;align-items:center;margin-top:18px;gap:24px}
.studio label{font-size:14px;display:grid;align-content:end;gap:6px;min-width:0}
.studio [hidden]{display:none}
.studio input,.studio select,.studio button{box-sizing:border-box;color:var(--ink);background:var(--bg);padding:11px;border:1px solid var(--edge,var(--line));font:inherit;font-size:16px;border-radius:8px;width:100%;min-width:0}
.studio button{width:auto;cursor:pointer;border-color:var(--accent);margin:6px 8px 0 0;padding-inline:20px}
.studio button:hover,.studio :focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.studio button:disabled{opacity:.45;cursor:default}
.studio strong{font-size:clamp(21px,2.5vw,30px);line-height:1.25;display:block;margin:14px 0}
.studio small{letter-spacing:.09em;font:14px var(--mono,monospace);color:var(--hot,var(--accent))}
.studio dl>div{display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;border-top:1px solid var(--line);padding:9px 0;font-size:15px}
.studio dd,.studio figure,.studio dl{margin:0}
.studio dd{font-weight:600;overflow-wrap:anywhere}
.studio svg{width:100%;display:block;background:var(--bg);border-radius:10px;color:var(--ink)}
.studio svg text{fill:currentColor;text-anchor:middle;font:15px var(--sans,sans-serif)}
.studio figcaption{font-size:14px;text-align:center;margin-top:8px}
.studio .notice{color:var(--ink);border-left:3px solid var(--accent);padding-left:12px}
[data-theme="light"] .studio small{color:var(--ink)}
@media(max-width:760px){.studio .pair{grid-template-columns:100%;gap:12px}.studio .fields{grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}.studio dl>div{font-size:14px}}
</style>"""


def yol(lang):
    return f"{'/tr' if lang=='tr' else ''}/tools/{SLUG[lang]}/"


def sayfa(lang, head, nav, foot, mail):
    def t(en, tr):
        return tr if lang == "tr" else en

    diger = "tr" if lang == "en" else "en"
    baslik = t("Press brake and flat pattern", "Abkant büküm ve açınım")
    ozet = t("Estimate air bending force, check flanges and export bend lines in millimetres.", "Hava büküm kuvvetini hesaplayın, flanşları kontrol edin ve büküm çizgilerini milimetre cinsinden indirin.")
    govde = f"""{STYLE}
<main id="main" class="studio">
<article id="pb" lang="{lang}">
<small>V · BA / BD · DXF</small>
<h1>{baslik}</h1><p>{ozet}</p>
<section>
<h2>01 · {t("Sheet and tooling","Sac ve takım")}</h2>
<div class="fields">
<label>{t("Material","Malzeme")}<select id="pb-material"></select></label>
<label>{t("Profile","Profil")}<select id="pb-profile"><option>L</option><option>U</option><option>Z</option><option value="Hat">{t("Hat","Şapka")}</option></select></label>
<label>{t("Thickness","Kalınlık")} t · mm<input type="number" step="any" min="0" value="2" id="pb-t"></label>
<label>{t("Bend length","Büküm boyu")} L · mm<input type="number" step="any" min="0" value="1000" id="pb-L"></label>
<label>{t("Bend angle","Büküm açısı")} θ · °<input type="number" step="any" min="0" max="180" value="90" id="pb-angle"></label>
</div><p>{t("Measure the rotation from flat. Use the same angle and radius for every bend.", "Açıyı düz sacdan itibaren ölçün. Tüm bükümlerde aynı açı ve radyüsü kullanın.")}</p>
<div class="fields">
<label>{t("Die opening","Kalıp açıklığı")} V<select id="pb-factor"><option value="8">8t</option><option value="6">6t</option><option value="10">10t</option><option value="12">12t</option><option value="custom">{t("Custom","Özel")}</option></select></label>
<label hidden>V · mm<input type="number" step="any" min="0" value="16" id="pb-V"></label>
<label>{t("Inside radius","İç radyüs")} R<select id="pb-mode"><option value="auto">0.16 V</option><option value="manual">{t("Custom","Özel")}</option></select></label>
<label hidden>R · mm<input type="number" step="any" min="0" value="2" id="pb-R"></label>
</div>
<p>{t("Outside dimensions to virtual sharp corners, in order from the start of the strip.", "Şeridin başlangıcından itibaren teorik sivri köşelere kadar dıştan dışa kenar ölçülerini sırayla girin.")}</p>
<div class="fields">
{''.join(f'<label>{t("Edge","Kenar")} {i+1} · mm<input type="number" step="any" min="0" value="{v}" id="pb-e{i}"></label>' for i,v in enumerate([40,60,80,60,40]))}
</div></section>
<section>
<h2>02 · {t("Bending and development","Büküm ve açınım")}</h2>
<p class="notice" id="pb-warnings" role="alert"></p><strong id="pb-result" aria-live="polite"></strong>
<div class="pair">
<figure><svg id="pb-formed" viewBox="0 0 380 240"></svg><figcaption>{t("Formed section · mm","Bükülmüş kesit · mm")}</figcaption></figure>
<figure><svg id="pb-flat" viewBox="0 0 380 240"></svg><figcaption>{t("Blank · bend centres from left","Açınım · soldan büküm merkezleri")}</figcaption></figure>
</div>
<div class="pair"><dl id="pb-force"></dl><dl id="pb-bends"></dl></div>
<button id="pb-save" type="button">{t("Download flat pattern","Açınımı indir")} · DXF ↓</button>
<p>{t("R12 · mm. Cut OUTER only. BEND marks centre lines.", "R12 · mm. Yalnız OUTER katmanını kesin. BEND katmanı büküm merkezlerini gösterir.")}</p>
</section>
<aside><h2>{t("Limits and assumptions","Sınırlar ve varsayımlar")}</h2>
<p>{t("Air bending near 90°. Force per stroke assumes one bend at a time. Press class includes a 25% margin. Check machine and tooling load charts, working length, grain direction and collisions before use.", "90° civarı hava bükümünde her vuruşta tek büküm varsayılır. Pres sınıfına %25 pay dahildir. Makine ve takım yük tablolarını, çalışma boyunu, hadde yönünü ve çarpışmaları kontrol edin.")}</p>
<p>{t("Flange screen 0.7V at 90°. Additional support check V / (2 sin(θ/2)) + 1.5t. Material and radius limits are estimates. Calibrate K and radius on a trial bend.", "90° için flanş alt sınırı 0,7V. Ek destek kontrolü V / (2 sin(θ/2)) + 1,5t. Malzeme ve radyüs sınırları tahminidir. K ve radyüsü deneme bükümüyle doğrulayın.")}</p>
<p>{t("Springback is an illustrative elastic unloading range using 50–100% of Rm as flow stress. Verify by trial before compensating.", "Geri yaylanma aralığı, akış gerilmesi Rm’nin %50–100’ü varsayılarak elastik boşalmadan tahmin edilir. Telafi açısı vermeden önce deneme bükümü yapın.")}</p>
<p>BA = θ × (R + Kt) · θ [rad] &nbsp; / &nbsp; OSSB = (R + t) tan(θ/2) &nbsp; / &nbsp; BD = 2 OSSB − BA</p></aside>
</article></main>
<script src="{JS}" defer></script>"""
    return head(lang, baslik, ozet, yol(lang), alt=yol(diger)) + nav(lang, yol(lang), alt=yol(diger)) + govde + foot(lang)

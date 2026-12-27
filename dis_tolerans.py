SLUG = {"en": "thread-tolerance", "tr": "dis-ve-tolerans"}
JS = "/assets/dis_tolerans.js?v=1"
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
    baslik = t("Fits, threads and tap drills", "Geçme, diş ve kılavuz matkapları")
    ozet = t("Check hole and shaft limits, then choose a pilot drill or screw clearance. Both calculations run locally.", "Delik ve mil sınırlarını kontrol edin, ardından ön matkap veya geçme deliği seçin. İki hesap da tarayıcınızda çalışır.")
    govde = f"""{STYLE}
<main id="main" class="studio">
<article id="dt" lang="{lang}">
<small>ISO 286-2 · ISO 261 · NPT / G</small>
<h1>{baslik}</h1><p>{ozet}</p>
<section>
<h2>01 · {t("Hole and shaft fit", "Delik ve mil geçmesi")}</h2>
<div class="fields">
<label>{t("Nominal Ø", "Anma Ø")} · mm<input type="number" id="dt-d" min="1" max="500" step="any" value="16"></label>
<label>{t("Hole", "Delik")}<select id="dt-hole"></select></label>
<label>{t("Shaft", "Mil")}<select id="dt-shaft"></select></label>
</div>
<div class="pair">
<div aria-live="polite"><strong id="dt-type"></strong><dl id="dt-fit"></dl></div>
<figure><svg id="dt-zones" viewBox="0 0 380 240"></svg><figcaption>{t("Deviation from nominal · negative gap means interference", "Anma ölçüsünden sapma · negatif boşluk sıkılık gösterir")}</figcaption></figure>
</div></section>
<section>
<h2>02 · {t("Tap drill and counterbore", "Kılavuz matkabı ve silindirik havşa")}</h2>
<div class="fields">
<label>{t("Series", "Seri")}<select id="dt-family">
<option value="M">ISO 261 · {t("Coarse","Kaba")}</option>
<option value="MF">ISO 261 · {t("Fine","İnce")}</option>
<option value="NPT">ASME B1.20.1 · NPT</option><option value="G">ISO 228 · G (BSPP)</option>
</select></label><label>{t("Thread","Diş")}<select id="dt-size"></select></label></div>
<div class="pair">
<div aria-live="polite"><p>{t("Straight pilot for cutting tap","Kesme kılavuzu için düz ön delik")}</p><strong id="dt-drill"></strong><dl id="dt-thread"></dl></div>
<figure><svg id="dt-section" viewBox="0 0 380 240"></svg><figcaption>{t("Schematic section · dashed outside Ø, solid drill Ø. Counterbore shown separately where applicable.", "Şematik kesit · kesikli çizgi dış çapı, sürekli çizgi matkabı gösterir. Varsa havşa ayrı gösterilir.")}</figcaption></figure>
</div>
<p class="notice" id="dt-sti">{t("Heli-Coil STI requires its own drill and tap. The finished minor diameter in the model is not the STI drill size.","Heli-Coil STI için özel matkap ve kılavuz gerekir. Modeldeki bitmiş diş dibi çapını STI matkap çapı olarak kullanmayın.")}</p>
<p class="notice" id="dt-step" hidden>{t("For STEP without taper reaming, model a straight pilot hole. Specify the 1:16 thread separately. L₁ is hand-tight engagement, not drill depth.","Konik rayba kullanılmıyorsa STEP modelinde konik ağız yerine düz ön delik açın. 1:16 konik dişi ayrıca belirtin. L₁ elle sıkma boyudur, delme derinliği değildir.")}</p>
</section>
<button type="button" data-ext="csv">{t("Download","İndir")} CSV ↓</button>
<button type="button" data-ext="json">{t("Download","İndir")} JSON ↓</button>
<aside><h2>{t("Limits and assumptions","Sınırlar ve varsayımlar")}</h2>
<p>{t("ISO 286-2, 1–500 mm. Upper limits belong to the smaller band. The two tools are independent. Downloads include both selections.", "ISO 286-2, 1–500 mm. Üst sınır küçük banda dahildir. İki hesap bağımsızdır. İndirilen özette iki seçim de yer alır.")}</p>
<p>{t("Selected metric sizes. Cutting drills follow common d − P choices. Forming estimate d − 0.442 P. Confirm both with the tap supplier. ISO 273 clearances and DIN 974-1 series 1 recesses assume ISO 4762 head geometry without a washer. Depth assumes head height d plus 0.4 mm through M6 or 0.6 mm above.", "Seçili metrik ölçülerde kesme matkabı d − P yakınındaki yaygın ölçüdür. Ovalama tahmini d − 0,442 P’dir. İkisini de kılavuz üreticisinden doğrulayın. ISO 273 delikleri ve DIN 974-1 seri 1 yuvaları için pulsuz ISO 4762 baş geometrisi varsayılır. Derinlik, d baş yüksekliğine M6 dahil 0,4 mm, üzerinde 0,6 mm eklenerek hesaplanır.")}</p>
<p>{t("NPT outside Ø refers to the pipe. Check taper, gauge position and sealing requirements on the drawing.", "NPT dış çapı boruya aittir. Konikliği, mastar konumunu ve sızdırmazlık gereksinimlerini çizimden kontrol edin.")}</p></aside>
</article></main>
<script src="{JS}" defer></script>"""
    return head(lang, baslik, ozet, yol(lang), alt=yol(diger)) + nav(lang, yol(lang), alt=yol(diger)) + govde + foot(lang)

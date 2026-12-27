(() => {
'use strict';
function presets(tr=false) {
  const link = (en,turkish,sign,nominal,lower,upper) =>
    ({label:tr?turkish:en,sign,nominal,lower,upper});
  return {
    shaft:{LSL:.05,USL:.35,rows:[
      link('Housing','Gövde',1,40,0,.08),link('Spacer','Ara bilezik',-1,22.3,-.04,.04),
      link('Bearing','Rulman',-1,16,-.08,0),link('Snap ring','Segman',-1,1.5,-.02,.02)]},
    pcb:{LSL:.2,USL:1.2,rows:[
      link('Enclosure','Kutu',1,20,-.15,.15),link('Standoff','Yükseltici',-1,6,-.05,.05),
      link('PCB','Kart',-1,1.6,-.16,.16),link('Connector','Konnektör',-1,11.7,-.1,.1)]}
  };
}
const defaults = {...presets().shaft,cp_assumed:1,k_mod:1.5};

// A&S 7.1.26 evaluated as erfc to preserve small tails.
function tail(z) {
  if (z===0) return .5;
  const x = Math.abs(z)/Math.SQRT2, t = 1/(1+.3275911*x);
  const p = ((((1.061405429*t-1.453152027)*t+1.421413741)*t-.284496736)*t+.254829592)*t;
  const q = .5*p*Math.exp(-x*x);
  return z<0 ? 1-q : q;
}

function calculate(values={}) {
  if (!values || typeof values!=='object' || Array.isArray(values)) throw RangeError();
  const {rows,LSL,USL,cp_assumed,k_mod} = {...defaults,...values};
  if (!Array.isArray(rows) || !rows.length || rows.length>12 || ![LSL,USL,k_mod].every(Number.isFinite)
      || LSL>=USL || k_mod<1 || k_mod>1.7 || ![1,1.33,1.67].includes(cp_assumed)) throw RangeError();
  let mean = 0, T_wc = 0, variance = 0, nominalGap = 0;
  const links = Array.from(rows,(row,index) => {
    const {label,sign,nominal,lower,upper} = row || {};
    if (typeof label!=='string' || !label.trim() || ![1,-1].includes(sign)
        || ![nominal,lower,upper].every(Number.isFinite) || nominal<0 || upper<lower) throw RangeError();
    const mid = nominal+(upper+lower)/2, t = (upper-lower)/2;
    nominalGap += sign*nominal;
    mean += sign*mid;
    T_wc += t;
    variance += t*t;
    return {index:index+1,label,mid,t,sigma:t/(3*cp_assumed)};
  });
  const T_rss = Math.sqrt(variance), T_mod = k_mod*T_rss, sigma = T_rss/(3*cp_assumed);
  const WC_min = mean-T_wc, WC_max = mean+T_wc;
  const Cp = sigma ? (USL-LSL)/(6*sigma) : null;
  const Cpk = sigma ? Math.min(USL-mean,mean-LSL)/(3*sigma) : null;
  // Allow rounding from cancellation in long signed chains at inclusive boundaries.
  const eps = 4*Number.EPSILON*links.reduce((s,l) => s+Math.abs(l.mid)+l.t,0);
  const wcStatus = WC_min>=LSL-eps && WC_max<=USL+eps?'PASS':'FAIL';
  const rssStatus = sigma ? (Cpk>=1.33-1e-12?'PASS':Cpk>=1-1e-12?'WARN':'FAIL') : wcStatus;
  const outside = sigma ? Math.min(1,tail((mean-LSL)/sigma)+tail((USL-mean)/sigma))
                        : Number(wcStatus==='FAIL');
  const pareto = links.map(l => ({...l,pct:variance?100*l.t**2/variance:0,
    wc_pct:T_wc?100*l.t/T_wc:0})).sort((a,b) => b.pct-a.pct);
  const result = {nominalGap,mean,T_wc,WC_min,WC_max,T_rss,RSS_min:mean-T_rss,RSS_max:mean+T_rss,
    T_mod,Mod_min:mean-T_mod,Mod_max:mean+T_mod,sigma,Cp,Cpk,P_in:1-outside,DPMO:outside*1e6,
    pareto,bottleneck:variance?pareto[0].label:null,wcStatus,rssStatus};
  for (const obj of [result,...pareto])
    if (Object.values(obj).some(v => typeof v==='number' && !Number.isFinite(v))) throw RangeError();
  return result;
}

function csv(report) {
  const lines = ['group,key,value'];
  function emit(group,obj) {
    for (const [key,value] of Object.entries(obj)) {
      if (Array.isArray(value)) value.forEach((item,i) => emit(group+'.'+key+'.'+(i+1),item));
      else {
        let cell = value ?? '';
        if (typeof cell==='string') {
          if (/^\s*[=+@-]/.test(cell)) cell = "'"+cell;
          cell = '"'+cell.replaceAll('"','""')+'"';
        }
        lines.push([group,key,cell].join(','));
      }
    }
  }
  for (const [group,obj] of Object.entries(report)) emit(group,obj);
  return lines.join('\r\n');
}

if (typeof module !== 'undefined' && module.exports)
  module.exports = {calculate, defaults, csv, presets};
if (typeof document === 'undefined') return;
const root = document.getElementById('tolerans_zinciri');
if (!root) return;
const t = (en, tr) => root.lang === 'tr' ? tr : en;
const fmt = new Intl.NumberFormat(root.lang, {maximumSignificantDigits: 5});
const f = v => v == null ? '—' : fmt.format(v);
const form = root.querySelector('form'), fields = form.elements;
const panel = root.querySelector('[aria-live]'), buttons = root.querySelectorAll('section button');
const flag = s => `<b class="flag ${s}">${s}</b>`;
const metric = (label, value, unit='') =>
  `<div class="metric"><span>${label}</span><strong>${f(value)} ${unit}</strong></div>`;
const check = (status, label) => `<p>${flag(status)}${label}</p>`;
function options(name, items) {
  for (const [value, label] of Object.entries(items)) fields[name].add(new Option(label, value));
}

const examples = presets(root.lang==='tr');
options('cp_assumed',{'1':'1.00','1.33':'1.33','1.67':'1.67'});
options('preset',{shaft:t('Axial shaft clearance','Mil eksenel boşluğu'),pcb:t('Enclosure PCB gap','Kutu içi kart boşluğu'),
  custom:t('Custom','Özel')});
fields.preset.lastElementChild.disabled = true;
const tbody = form.querySelector('tbody'), add = form.querySelector('#add');
const names = ['label','sign','nominal','lower','upper'];
const labels = [t('Link','Ölçü'),t('Sign','İşaret'),t('Nominal','Anma ölçüsü'),t('Lower','Alt sapma'),t('Upper','Üst sapma')];
function append(row) {
  const line = tbody.insertRow();
  names.forEach((name,i) => {
    const el = document.createElement(i===1?'select':'input');
    if (i===1) el.append(new Option('+','1'),new Option('−','-1'));
    else if (i>1) { el.type='number'; el.step='any'; }
    el.name = name;
    el.required = true;
    el.value = row[name];
    line.insertCell().append(el);
  });
  const remove = document.createElement('button');
  remove.type = 'button';
  remove.textContent = '×';
  remove.onclick = () => {
    line.remove();
    fields.preset.value = 'custom';
    update();
  };
  line.insertCell().append(remove);
}
function loadPreset() {
  const preset = examples[fields.preset.value];
  fields.LSL.value = preset.LSL;
  fields.USL.value = preset.USL;
  tbody.replaceChildren();
  preset.rows.forEach(append);
}
add.onclick = () => {
  if (tbody.rows.length>=12) return;
  append({label:t('Link ','Ölçü ')+(tbody.rows.length+1),sign:-1,nominal:1,lower:-.01,upper:.01});
  fields.preset.value = 'custom';
  update();
  tbody.lastElementChild.querySelector('input').select();
};
function escapeLabel(label) {
  const span = document.createElement('span');
  span.textContent = label;
  return span.innerHTML;
}
function render(x,r) {
  const lo = Math.min(r.WC_min,r.Mod_min,x.LSL,r.mean-4*r.sigma);
  const hi = Math.max(r.WC_max,r.Mod_max,x.USL,r.mean+4*r.sigma);
  const pos = v => 54+330*(v-lo)/(hi-lo);
  const curve = Array.from({length:121},(_,i) => {
    const z = (i-60)/15;
    return pos(r.mean+z*r.sigma)+','+(120-90*Math.exp(-z*z/2));
  }).join(' ');
  const bracket = (label,y,a,b) => `
    <text x="10" y="${y+5}">${label}</text>
    <path stroke="currentColor" d="M${pos(a)} ${y-5}v10m0 -5H${pos(b)}m0 -5v10"/>`;
  const bars = r.pareto.map((l,i) => `
    <g transform="translate(0 ${248+i*26})"><title>${escapeLabel(l.label)}</title>
    <text x="10">#${l.index} ${escapeLabel(l.label.length>12?l.label.slice(0,11)+'…':l.label)}</text>
    <rect x="156" y="-10" width="${1.88*l.pct}" height="10" fill="var(--hot)"/>
    <text x="412" text-anchor="end">${f(l.pct)}%</text></g>`).join('');
  const band = (label,a,b) => `<div class="metric"><span>${label}</span><strong>${f(a)} … ${f(b)} mm</strong></div>`;
  return check(r.wcStatus,t('Worst case','En kötü durum')) + check(r.rssStatus,'RSS · Cpk') + `
  <svg viewBox="0 0 424 ${245+r.pareto.length*26}" role="img" aria-label="${t('Gap distribution and variance','Boşluk dağılımı ve varyans')}">
    <g fill="currentColor">
    <rect x="${pos(x.LSL)}" y="24" width="${pos(x.USL)-pos(x.LSL)}" height="177" fill="var(--glow)"/>
    <path d="M54 120H384" stroke="currentColor"/>
    <polyline points="${curve}" fill="none" stroke="var(--hot)" stroke-width="2.5"/>
    <path d="M${pos(x.LSL)} 22V201M${pos(x.USL)} 22V201" stroke="var(--warn)" stroke-dasharray="4 3"/>
    <text x="${pos(x.LSL)-3}" y="17" text-anchor="end">LSL</text>
    <text x="${pos(x.USL)+3}" y="17" text-anchor="start">USL</text>
    ${bracket('WC',140,r.WC_min,r.WC_max)}
    ${bracket('RSS',165,r.RSS_min,r.RSS_max)}
    ${bracket('k·RSS',190,r.Mod_min,r.Mod_max)}
    <text x="10" y="220">${t('Variance contribution','Varyans payı')}</text>${bars}</g>
  </svg>` +
  metric(t('Nominal gap','Nominal boşluk'),r.nominalGap,'mm') +
  metric(t('Mean gap','Ortalama boşluk'),r.mean,'mm') +
  band('WC',r.WC_min,r.WC_max) + band('RSS',r.RSS_min,r.RSS_max) + band('k·RSS',r.Mod_min,r.Mod_max) +
  metric('σ',r.sigma,'mm') + metric('Cp',r.Cp) + metric('Cpk',r.Cpk) +
  metric(t('Yield','Uygunluk'),100*r.P_in,'%') + metric('DPMO',r.DPMO) +
  '<p>'+t('Largest contributor','En büyük pay')+' · <strong>'+escapeLabel(r.bottleneck??'—')+'</strong></p>' +
  r.pareto.map(l => metric('#'+l.index+' '+escapeLabel(l.label)+' · WC',l.wc_pct,'%')).join('');
}
fields.cp_assumed.value = defaults.cp_assumed;
fields.k_mod.value = defaults.k_mod;
loadPreset();
let report;
function update(event) {
  if (event?.target===fields.preset) loadPreset();
  else if (event && !['cp_assumed','k_mod'].includes(event.target.name)) fields.preset.value = 'custom';
  add.disabled = tbody.rows.length>=12;
  const rows = Array.from(tbody.rows,(line,i) => {
    const remove = line.querySelector('button');
    remove.disabled = tbody.rows.length===1;
    remove.setAttribute('aria-label',t('Remove ','Sil ')+(i+1));
    return Object.fromEntries(names.map((key,j) => {
      const el = line.cells[j].firstChild;
      el.setAttribute('aria-label',labels[j]+' '+(i+1));
      return [key,j===0?el.value:j===1?Number(el.value):el.valueAsNumber];
    }));
  });
  const input = {rows,LSL:fields.LSL.valueAsNumber,USL:fields.USL.valueAsNumber,
    cp_assumed:Number(fields.cp_assumed.value),k_mod:fields.k_mod.valueAsNumber};
  report = null;
  try {
    const result = calculate(input);
    panel.innerHTML = render(input,result);
    report = {input,result};
  } catch (err) {
    if (!(err instanceof RangeError)) throw err;
    panel.textContent = t('Fill all links. Nominal ≥ 0, lower ≤ upper, LSL < USL and k from 1 to 1.7.',
      'Tüm ölçüleri girin. Anma ölçüsü ≥ 0, alt sapma ≤ üst sapma, LSL < USL ve k 1–1,7 arasında olmalı.');
  }
  buttons.forEach(b => b.disabled = !report);
}
form.addEventListener('input', update);
form.addEventListener('submit', e => e.preventDefault());
buttons.forEach((button,i) => button.addEventListener('click', () => {
  if (!report) return;
  const file = new Blob([i ? csv(report) : JSON.stringify(report,null,2)],
    {type:i ? 'text/csv;charset=utf-8' : 'application/json'});
  const a = document.createElement('a');
  a.href = URL.createObjectURL(file);
  a.download = 'tolerans_zinciri.' + (i ? 'csv' : 'json');
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}));
update();
})();


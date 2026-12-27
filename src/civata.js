(() => {
'use strict';
// ISO 261 coarse pitch, normal clearance, hex width, socket head diameter (mm)
const sizes = {
 M3:[.5,3.4,5.5,5.5], M4:[.7,4.5,7,7], M5:[.8,5.5,8,8.5], M6:[1,6.6,10,10],
 M8:[1.25,9,13,13], M10:[1.5,11,16,16], M12:[1.75,13.5,18,18],
 M14:[2,15.5,21,21], M16:[2,17.5,24,24], M18:[2.5,20,27,27],
 M20:[2.5,22,30,30], M22:[2.5,24,34,33], M24:[3,26,36,36],
 M27:[3,30,41,40], M30:[3.5,33,46,45]
};
const grades = {'4.8':[400,320],'5.8':[500,400],'8.8':[800,640],
  '10.9':[1000,900],'12.9':[1200,1080],'A2-70':[700,450],'A4-80':[800,600]};
const presets = {oil:.12,dry:.15,zinc:.14,stainless:.22,custom:null};
const defaults = {size:'M10',grade:'8.8',head:'4014',n:4,nu:.75,preset:'zinc',
  muG:.14,muK:.14,muT:.15,FA:20,FQ:5,phi:.2};

function calculate(values={}) {
  const x = {...defaults,...values};
  const {size,grade,head,n,nu,preset,muT,FA,FQ,phi} = x;
  if (!Object.hasOwn(sizes,size) || !Object.hasOwn(grades,grade)
      || !Object.hasOwn(presets,preset) || !['4014','4762'].includes(head)) throw RangeError();
  const muG = values.muG ?? presets[preset] ?? x.muG;
  const muK = values.muK ?? presets[preset] ?? x.muK;
  if (!Number.isSafeInteger(n) || n<1 || ![FA,FQ].every(v => Number.isFinite(v) && v>=0)
      || ![nu,muG,muK,muT,phi].every(v => Number.isFinite(v) && v>=0 && v<=1)
      || !nu) throw RangeError();
  const [P,hole,hex,socket] = sizes[size], [Rm,Rp] = grades[grade];
  const d = Number(size.slice(1)), Dkm = (hole+(head==='4014'?hex:socket))/2;
  const d2 = d-.64952*P, d3 = d-1.22687*P, ds = (d2+d3)/2;
  const As = Math.PI*ds**2/4, Wp = Math.PI*ds**3/16;
  // Only the thread moment twists the shank. Forces in kN, stresses in MPa.
  const arm = .159*P+.577*d2*muG;
  const FM = nu*Rp/Math.hypot(1/As,Math.sqrt(3)*arm/Wp)/1000;
  const MA = FM*(arm+Dkm*muK/2);
  const sigmaZ = FM*1000/As, tauT = FM*1000*arm/Wp;
  const sigmaRed = Math.hypot(sigmaZ,Math.sqrt(3)*tauT);
  const FSmax = FM+phi*FA/n, FKmin = FM-(1-phi)*FA/n;
  const sigmaMax = Math.hypot(FSmax*1000/As,Math.sqrt(3)*tauT);
  const SF = Rp/sigmaMax;
  const SG = FQ ? n*Math.max(0,FKmin)*muT/FQ : null;
  const shearMPa = FQ*1000/n/(Math.PI*d*d/4);
  const shearFactor = FQ ? Rp/(Math.sqrt(3)*shearMPa) : null;
  const margin = v => v===null?'NA':v<1?'FAIL':v<1.2?'WARN':'PASS';
  return {d,P,d2,d3,As,Dkm,Rm,Rp,FM,MA,sigmaZ,tauT,sigmaRed,FSmax,FKmin,
    sigmaMax,SF,SG,shearMPa,shearFactor,separation:FKmin>0?'PASS':'FAIL',
    slip:margin(SG),yieldCheck:margin(SF),shear:margin(shearFactor),
    galling:preset==='stainless' || (grade.startsWith('A') && Math.max(muG,muK)>=.2)?'WARN':'PASS',
    utilisation:nu<.7 || nu>.9?'WARN':'PASS'};
}

function summary(input) {
  const result = calculate(input);
  const values = Object.values(result);
  if (values.some(x => typeof x === 'number' && !Number.isFinite(x))) throw RangeError();
  result.status = ['FAIL', 'WARN'].find(s => values.includes(s)) || 'PASS';
  return result;
}

function csv(report) {
  const rows = ['group,key,value'];
  for (const [group, fields] of Object.entries(report))
    for (const [key, value] of Object.entries(fields))
      rows.push([group, key, value ?? ''].join(','));
  return rows.join('\r\n');
}

if (typeof module !== 'undefined' && module.exports)
  module.exports = {calculate: summary, defaults, csv, sizes, grades, presets};
if (typeof document === 'undefined') return;
const root = document.getElementById('civata');
if (!root) return;
const t = (en, tr) => root.lang === 'tr' ? tr : en;
const fmt = new Intl.NumberFormat(root.lang, {maximumSignificantDigits: 5});
const f = v => v == null ? '—' : fmt.format(v);
const form = root.querySelector('form'), fields = form.elements;
const panel = root.querySelector('[aria-live]'), buttons = root.querySelectorAll('button');
const flag = s => `<b class="flag ${s}">${s}</b>`;
const metric = (label, value, unit='') =>
  `<div class="metric"><span>${label}</span><strong>${f(value)} ${unit}</strong></div>`;
const check = (status, label) => `<p>${flag(status)}${label}</p>`;
function options(name, items) {
  for (const [value, label] of Object.entries(items)) fields[name].add(new Option(label, value));
}
function keys(name, table) {
  options(name, Object.fromEntries(Object.keys(table).map(k => [k,k])));
}
keys('size',sizes);
keys('grade',grades);
options('head',{'4014':t('ISO 4014 · Hex','ISO 4014 · Altıgen'),'4762':t('ISO 4762 · Socket','ISO 4762 · İmbus')});
options('preset',{oil:t('Oiled steel','Yağlı çelik'),dry:t('Dry / lightly oiled','Kuru / hafif yağlı'),
  zinc:t('Zinc plated','Çinko kaplı'),stainless:t('Dry stainless','Kuru paslanmaz'),custom:t('Custom','Özel')});
function sync(key) {
  if (key==='muG' || key==='muK') fields.preset.value='custom';
  const mu = presets[fields.preset.value];
  if (key==='preset' && mu!==null) fields.muG.value = fields.muK.value = mu;
}

function render(x,r) {
  const gap = r.FKmin<=0 ? 7 : 0;
  const arrow = (x,y,u,v) => `<path d="M${x} ${y}l${u} ${v}" marker-end="url(#tip)" stroke="var(--hot)" stroke-width="2"/>`;
  const length = 42*Math.max(0,r.FKmin)/r.FM;
  return flag(r.status) + x.size + ' · ' + x.grade + `
  <svg viewBox="0 0 430 210" role="img" aria-label="${t('Forces per bolt','Cıvata başına kuvvetler')}">
    <defs><marker id="tip" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto"><path d="M0 0L6 3L0 6Z" fill="var(--hot)"/></marker></defs>
    <g stroke="currentColor" fill="var(--raised)">
    <rect x="92" y="${60-gap}" width="246" height="45"/>
    <rect x="92" y="${105+gap}" width="246" height="45"/>
    <path d="M196 44h38v140h-38Z" fill="var(--surface)"/>
    <rect x="177" y="${39-gap}" width="76" height="21"/>
    <rect x="177" y="${150+gap}" width="76" height="25"/></g>
    ${arrow(215,94,0,-68)}${arrow(215,115,0,68)}
    ${length ? arrow(128,99-length,0,length)+arrow(128,111+length,0,-length):''}
    ${x.FQ ? arrow(294,78,83,0)+arrow(136,132,-83,0):''}
    <g fill="currentColor"><text x="233" y="24">Fs ${f(r.FSmax)} kN</text>
    <text x="8" y="48">Fk ${f(r.FKmin)}</text><text x="8" y="65">kN</text>
    <text x="278" y="202">Fq ${f(x.FQ/x.n)} kN</text></g>
  </svg>` +
  metric(t('Torque MA','Tork MA'),r.MA,'N·m') + metric(t('Preload FM','Ön germe FM'),r.FM,'kN') +
  check(r.separation,t('Residual clamp','Kalan sıkma')+' '+f(r.FKmin)+' kN') +
  (gap?'<p>'+t('Joint open. Linear force and yield estimates no longer apply.','Flanş ayrıldı. Doğrusal kuvvet ve akma tahminleri geçersiz.')+'</p>':
    check(r.yieldCheck,t('Yield SF','Akma SF')+' '+f(r.SF))) +
  (x.FQ?check(r.slip,t('Slip SG','Kayma SG')+' '+f(r.SG))+check(r.shear,t('Shank shear','Gövde kesme')+' '+f(r.shearFactor)):
    '<p>'+t('No shear load.','Kesme yükü yok.')+'</p>') +
  (r.galling==='WARN'?check('WARN',t('Galling risk. Verify lubrication.','Soğuk kaynama riski. Yağlamayı doğrulayın.')):'') +
  (r.utilisation==='WARN'?check('WARN',t('Outside 70–90% target.','%70–90 hedefinin dışında.')):'') +
  metric('FS,max',r.FSmax,'kN') + metric('σred',r.sigmaRed,'MPa') + metric('σmax',r.sigmaMax,'MPa') +
  metric('τ',r.shearMPa,'MPa') + metric('Rm',r.Rm,'MPa') + metric('Rp',r.Rp,'MPa') +
  metric('P',r.P,'mm') + metric('d₂',r.d2,'mm') + metric('d₃',r.d3,'mm') +
  metric('As',r.As,'mm²') + metric('Dkm',r.Dkm,'mm');
}
for (const [key, value] of Object.entries(defaults)) fields[key].value = value;
let report;
function update(event) {
  sync(event?.target.name);
  const input = Object.fromEntries(Object.keys(defaults).map(k => [k,
    fields[k].type === 'number' ? fields[k].valueAsNumber : fields[k].value]));
  report = null;
  try {
    const result = summary(input);
    panel.innerHTML = render(input, result);
    report = {input, result};
  } catch (err) {
    if (!(err instanceof RangeError)) throw err;
    panel.textContent = t('Use a positive integer count, nonnegative loads, 0 < ν ≤ 1 and coefficients from 0 to 1.', 'Adet pozitif tam sayı, yükler negatif olmayan sayı, 0 < ν ≤ 1 ve katsayılar 0–1 olmalı.');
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
  a.download = 'civata.' + (i ? 'csv' : 'json');
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}));
update();
})();

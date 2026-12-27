(() => {
'use strict';
// Density (g/cm³), specific force (N/mm²), speed (m/min), feed per tooth (mm).
const materials = {
  'Al 6061-T6':[2.70,700,300,.05], 'Al 7075-T6':[2.81,850,250,.045],
  S235JR:[7.85,1800,160,.045], C45:[7.85,2100,130,.04],
  '4140 QT':[7.85,2500,95,.035], 'AISI 304':[7.93,2400,85,.035],
  'POM (Delrin)':[1.41,250,300,.10], ABS:[1.05,180,200,.08]
};
const defaults = {material:'Al 6061-T6', L:120,W:80,H:40,fill:55,
  D:10,z:3,vc:300,fz:.05,ap:5,ae:4,limit:12000,
  pocket:25,radius:6,wall:2,hole:6,depth:22};

function calculate(values={}) {
  const x = {...defaults, ...values};
  if (!Object.hasOwn(materials,x.material)) throw RangeError();
  const [rho,kc,speed,chip] = materials[x.material];
  if (values.vc === undefined) x.vc = speed;
  if (values.fz === undefined) x.fz = chip;
  const {L,W,H,fill,D,z,vc,fz,ap,ae,limit,pocket,radius,wall,hole,depth} = x;
  if (![L,W,H,D,z,vc,fz,ap,ae,hole].every(v => Number.isFinite(v) && v>0)
      || ![fill,limit,pocket,radius,wall,depth].every(v => Number.isFinite(v) && v>=0)
      || fill>100 || ae>D || !Number.isSafeInteger(z)) throw RangeError();
  const targetRPM = 1000*vc/(Math.PI*D);
  const rpm = limit ? Math.min(limit,targetRPM) : targetRPM;
  const feed_mm_min = rpm*z*fz, mrr_cm3_min = ap*ae*feed_mm_min/1000;
  const net_kW = mrr_cm3_min*kc/60000;
  const volume = L*W*H/1000, removed = volume*(1-fill/100);
  const rough_min = removed/mrr_cm3_min;
  const plastic = rho<2;
  const ratio = (r,a,b) => r>b ? 'FAIL' : r>a ? 'WARN' : 'PASS';
  const reach = pocket/D, drill = depth/hole;
  return {rho,kc,targetRPM,rpm,actual_m_min:Math.PI*D*rpm/1000,feed_mm_min,mrr_cm3_min,
    net_kW,machine_kW:net_kW/.8,stock_kg:volume*rho/1000,part_kg:volume*fill*rho/100000,
    chips_kg:removed*rho/1000,rough_min,finish_min:rough_min*.2,total_min:rough_min*1.2,
    reach,drill,speedCheck:rpm<targetRPM?'WARN':'PASS', pocketCheck:ratio(reach,3,5),
    cornerCheck:radius===0?'FAIL':radius<D/2 || pocket>6*radius?'WARN':'PASS',
    wallCheck:wall<(plastic?1.5:.8)?'FAIL':wall<=(plastic?2.5:1.5)?'WARN':'PASS',
    holeCheck:ratio(drill,4,8)};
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
  module.exports = {calculate: summary, defaults, csv, materials};
if (typeof document === 'undefined') return;
const root = document.getElementById('cnc_dfm');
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
keys('material', materials);
function sync(key) {
  if (key === 'material') {
    const [, ,vc,fz] = materials[fields.material.value];
    fields.vc.value = vc;
    fields.fz.value = fz;
  }
}

function render(x,r) {
  const scale = Math.min(100/x.D,108/(x.pocket || 1),92/(x.radius || 1));
  const h = x.pocket*scale, d = x.D*scale, rad = x.radius*scale;
  const minute = t('min','dk');
  const corner = x.radius === 0 ? t('Sharp corner. Use wire EDM for through cuts or add relief.','Keskin köşe. Geçişli kesitte tel erozyon veya köşe boşaltması kullanın.') :
    [x.radius<x.D/2 ? t('Use a smaller cutter.','Daha küçük takım seçin.') : '',
     x.pocket>6*x.radius ? t('Deep narrow corner.','Derin dar köşe.') : ''].join(' ');
  return flag(r.status) + ' CNC · DFM' + `
  <svg viewBox="0 0 420 208" role="img" aria-label="${t('Pocket section and plan','Cep kesiti ve üst görünüş')}">
    <g stroke="currentColor" fill="none" stroke-width="1.6">
    <path d="M12 52h40v${h}H180V52h26V178H12Z" fill="var(--raised)"/>
    <path d="M30 52v${h}m-6 0h12M24 52h12"/>
    <path d="M245 45V${155-rad}a${rad} ${rad} 0 0 0 ${rad} ${rad}H402" />
    <g stroke="var(--hot)" fill="var(--glow)">
    <rect x="${116-d/2}" y="18" width="${d}" height="${34+h}"/>
    <circle cx="${245+d/2}" cy="${155-d/2}" r="${d/2}"/></g>
    <path d="M${116-d/2} 38h${d}M${245+rad*.293} ${155-rad*.293}L365 48" stroke-dasharray="4 3"/>
    </g><g fill="currentColor"><text x="12" y="198">H = ${f(x.pocket)} mm</text>
    <text x="245" y="198">Ø ${f(x.D)} mm</text><text x="275" y="30">R ${f(x.radius)} mm</text></g>
  </svg>` +
  metric(t('Cutting only','Yalnız kesme'),r.total_min,minute) +
  metric(t('Roughing','Kaba'),r.rough_min,minute) + metric(t('Finishing','Finiş'),r.finish_min,minute) +
  metric('n',r.rpm,'rpm') + metric('Vc',r.actual_m_min,'m/'+minute) +
  metric('Vf',r.feed_mm_min,'mm/'+minute) + metric('MRR',r.mrr_cm3_min,'cm³/'+minute) +
  metric('Pc',r.net_kW,'kW') + metric(t('Machine','Tezgâh'),r.machine_kW,'kW') +
  metric(t('Stock','Kütük'),r.stock_kg,'kg') + metric(t('Part','Parça'),r.part_kg,'kg') +
  metric(t('Chips','Talaş'),r.chips_kg,'kg') + metric('ρ',r.rho,'g/cm³') + metric('kc',r.kc,'N/mm²') +
  (r.speedCheck==='WARN'?check('WARN',t('RPM capped. Requested','Devir sınırlandı. Hedef')+' '+f(r.targetRPM)+' rpm'):'') +
  check(r.pocketCheck,'H/D = '+f(r.reach)+' · '+(r.reach>5?t('Chatter risk, special tool','Titreşim riski, özel takım'):r.reach>3?t('Long tool, reduce feed','Uzun takım, ilerlemeyi azaltın'):t('Standard reach','Standart erişim'))) +
  check(r.cornerCheck,t('Inside radius','İç radyüs')+' · R '+f(x.radius)+' mm '+corner) +
  check(r.wallCheck,t('Wall','Et')+' '+f(x.wall)+' mm '+(r.wallCheck==='PASS'?'':t('· deflection risk','· esneme riski'))) +
  check(r.holeCheck,'L/d = '+f(r.drill)+' · '+(r.drill>8?t('Deep hole tooling','Özel derin delik matkabı'):r.drill>4?t('Peck drilling','Gagalama'):t('Standard drill','Standart matkap')));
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
    panel.textContent = t('Check dimensions and tooth count. Fill 0–100%, ae ≤ D.', 'Ölçüleri ve ağız sayısını kontrol edin. Doluluk %0–100, ae ≤ D.');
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
  a.download = 'cnc_dfm.' + (i ? 'csv' : 'json');
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}));
update();
})();

(() => {
'use strict';
// Nominal fu (MPa), correlation factor βw.
const grades = {S235:[360,.8], S275:[430,.85], S355:[490,.9], S420:[520,1], S460:[540,1]};
const dimensions = {double_fillet:['L','h'], perimeter_rect:['b','h'], circular:['D']};
const defaults = {grade:'S355',gamma_M2:1.25,joint:'double_fillet',a:5,t_min:10,
  L:120,b:100,h:80,D:90,N:60,V:40,M:3,T:1};

function calculate(values={}) {
  if (!values || typeof values!=='object' || Array.isArray(values)) throw RangeError();
  const {grade,gamma_M2,joint,a,t_min,L,b,h,D,N,V,M,T} = {...defaults,...values};
  if (typeof grade!=='string' || !Object.hasOwn(grades,grade)
      || typeof joint!=='string' || !Object.hasOwn(dimensions,joint)
      || ![a,t_min,L,b,h,D,gamma_M2].every(v => Number.isFinite(v) && v>0)
      || gamma_M2<1 || gamma_M2>2
      || ![N,V,M,T].every(v => Number.isFinite(v) && v>=0)) throw RangeError();
  const [fu,beta_w] = grades[grade];
  // Integrate a*y² ds and a*x² ds along centroidal lines. Each horizontal
  // pair contributes 2aL(h/2)² and 2aL³/12. Vertical sides swap the axes.
  let length,Ix,Iy,c,r;
  if (joint==='circular') {
    length = Math.PI*D;
    c = r = D/2;
    Ix = Iy = a*length*r*r/2; // mean sin² = mean cos² = 1/2
  } else {
    const rect = joint==='perimeter_rect', w = rect ? b : L;
    length = 2*(w+(rect?h:0));
    c = h/2;
    r = Math.hypot(w,h)/2;
    Ix = a*(w*h*h/2+(rect?h**3/6:0));
    Iy = a*(w**3/6+(rect?h*w*w/2:0));
  }
  const Aw = a*length, Ww = Ix/c, Iw = Ix+Iy, Wt = Iw/r;
  const sigma_n = N*1e3/Aw+M*1e6/Ww;
  const sigma_perp = sigma_n/Math.SQRT2, tau_perp = sigma_perp;
  const tau_par = V*1e3/Aw+T*1e6/Wt;
  const sigma_v = Math.sqrt(sigma_perp**2+3*(tau_perp**2+tau_par**2));
  const limit1 = fu/(beta_w*gamma_M2), limit2 = .9*fu/gamma_M2;
  const U1 = sigma_v/limit1, U2 = sigma_perp/limit2, U = Math.max(U1,U2);
  // All section properties scale linearly with throat at fixed line geometry.
  const a_req = a*U, z = a*Math.SQRT2, A_bead = .5*z*z*1.15;
  const volume_cm3 = A_bead*length/1000, mass_g = volume_cm3*7.85;
  const minimum = a<3?'FAIL':'PASS', practical = a*10>7*t_min?'WARN':'PASS';
  const status = U>1 || a<3?'FAIL':practical;
  const result = {fu,beta_w,length,Aw,Ix,Iy,Ww,Iw,Wt,sigma_n,sigma_perp,tau_perp,tau_par,
    sigma_v,limit1,limit2,U1,U2,U,a_req,a_min:Math.max(3,a_req),z,A_bead,volume_cm3,mass_g,
    minimum,practical,status};
  if (Object.values(result).some(v => typeof v==='number' && !Number.isFinite(v))) throw RangeError();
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
  module.exports = {calculate, defaults, csv, grades};
if (typeof document === 'undefined') return;
const root = document.getElementById('kaynak');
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
function keys(name, table) {
  options(name, Object.fromEntries(Object.keys(table).map(k => [k,k])));
}

keys('grade',grades);
options('joint',{double_fillet:t('Double fillet','Çift köşe kaynağı'),
  perimeter_rect:t('Rectangle','Dikdörtgen çevre'),circular:t('Circle','Dairesel çevre')});
function sync() {
  for (const k of ['L','b','h','D']) {
    const hide = !dimensions[fields.joint.value].includes(k);
    fields[k].parentElement.hidden = fields[k].disabled = hide;
  }
}

function render(x,r) {
  const scale = Math.min(95/r.z,60/x.t_min);
  const w = x.t_min*scale, z = r.z*scale;
  const usage = u => (u>1?'FAIL':'PASS');
  return flag(r.status) + x.grade + ' · EN 1993-1-8' + `
  <svg viewBox="0 0 420 210" role="img" aria-label="${t('Fillet section and utilisation','Kaynak kesiti ve kullanım oranı')}">
    <g stroke="currentColor" fill="var(--raised)">
    <path d="M${108-w} 12H108V114H${108-w}Z M16 114H224v${w}H16Z"/>
    <path d="M108 114v-${z}l${z} ${z}Z" stroke="var(--hot)" fill="var(--glow)"/>
    <path d="M108 114l${z/2} -${z/2}L236 38 M${108+z} 114L236 87 M${108-w} 24H108" fill="none" stroke-dasharray="4 3"/>
    </g><g fill="currentColor"><text x="242" y="42">a = ${f(x.a)} mm</text>
    <text x="242" y="91">z = ${f(r.z)} mm</text>
    <text x="242" y="138">tmin = ${f(x.t_min)} mm</text>
    <text x="16" y="199">U ${f(100*r.U)}%</text></g>
    <path d="M140 194H404" stroke="var(--edge)" stroke-width="10"/>
    <path d="M140 194h${264*Math.min(1,r.U)}" class="${usage(r.U)}" stroke="currentColor" stroke-width="10"/>
  </svg>` +
  metric(t('Required throat incl. minimum','Alt sınır dâhil gerekli boğaz'),r.a_min,'mm') +
  metric(t('Strength only','Yalnız dayanım'),r.a_req,'mm') +
  check(usage(r.U1),'σv = '+f(r.sigma_v)+' / '+f(r.limit1)+' MPa · U₁ '+f(100*r.U1)+'%') +
  check(usage(r.U2),'σ⊥ = '+f(r.sigma_perp)+' / '+f(r.limit2)+' MPa · U₂ '+f(100*r.U2)+'%') +
  check(r.minimum,'§4.5.2 · a ≥ 3 mm') + check(r.practical,'a ≤ 0.7 tmin = '+f(.7*x.t_min)+' mm') +
  metric('τ⊥',r.tau_perp,'MPa') + metric('τ∥',r.tau_par,'MPa') +
  metric('fu',r.fu,'MPa') + metric('βw',r.beta_w) +
  metric(t('Total length','Toplam boy'),r.length,'mm') + metric('Aw',r.Aw,'mm²') +
  metric('Ww',r.Ww,'mm³') + metric('Iw',r.Iw,'mm⁴') + metric('Wt',r.Wt,'mm³') +
  metric(t('Bead area','Dikiş kesiti'),r.A_bead,'mm²') +
  metric(t('Volume','Hacim'),r.volume_cm3,'cm³') + metric(t('Weld metal','Kaynak metali'),r.mass_g,'g');
}
for (const [key, value] of Object.entries(defaults)) fields[key].value = value;
let report;
function update(event) {
  sync(event?.target.name);
  const input = Object.fromEntries(Object.keys(defaults).map(k => [k,
    fields[k].disabled ? defaults[k] : fields[k].type === 'number' ? fields[k].valueAsNumber : fields[k].value]));
  report = null;
  try {
    const result = calculate(input);
    panel.innerHTML = render(input, result);
    report = {input, result};
  } catch (err) {
    if (!(err instanceof RangeError)) throw err;
    panel.textContent = t('Enter positive dimensions, nonnegative loads and γM2 from 1 to 2.',
      'Ölçüler pozitif, yükler sıfır veya pozitif, γM2 1–2 arasında olmalı.');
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
  a.download = 'kaynak.' + (i ? 'csv' : 'json');
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}));
update();
})();


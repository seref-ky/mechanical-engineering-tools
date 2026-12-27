(() => {
'use strict';
const materials = {C45:370,'42CrMo4':650,S355J2:355,'AISI 304':215,'Al 7075-T6':503};
const hubs = {steel:90,iron:60,aluminium:40,custom:null};
const factors = {90:1,95:.64,98:.37,99:.25};
// DIN 6885-1, upper inclusive shaft diameter, b, h, t1, t2 (mm).
const keyways = [
  [8,2,2,1.2,1],[10,3,3,1.8,1.4],[12,4,4,2.5,1.8],[17,5,5,3,2.3],
  [22,6,6,3.5,2.8],[30,8,7,4,3.3],[38,10,8,5,3.3],[44,12,8,5,3.3],
  [50,14,9,5.5,3.8],[58,16,10,6,4.3],[65,18,11,7,4.4],[75,20,12,7.5,4.9],
  [85,22,14,9,5.4],[95,25,14,9,5.4],[110,28,16,10,6.4]
];
// SKF single row open bearings: bore, outside diameter, width (mm), C, C0 (kN).
const bearings = {
  6000:[10,26,8,4.75,1.96],6002:[15,32,9,5.85,2.85],6004:[20,42,12,9.95,5],
  6005:[25,47,12,11.9,6.55],6006:[30,55,13,13.8,8.3],6008:[40,68,15,17.8,11],
  6010:[50,80,16,22.9,16],6200:[10,30,9,5.4,2.36],6202:[15,35,11,8.06,3.75],
  6204:[20,47,14,13.5,6.55],6205:[25,52,15,14.8,7.8],6206:[30,62,16,20.3,11.2],
  6207:[35,72,17,27,15.3],6208:[40,80,18,32.5,19],6210:[50,90,20,37.1,23.2],
  6212:[60,110,22,55.3,36],6304:[20,52,15,16.8,7.8],6305:[25,62,17,23.4,11.6],
  6306:[30,72,19,29.6,16],6308:[40,90,23,42.3,24],6310:[50,110,27,65,38]
};
// SKF normal operating clearance: f0 Fa/C0, e, Y.
const loads = [[.172,.19,2.3],[.345,.22,1.99],[.689,.26,1.71],[1.03,.28,1.55],
  [1.38,.30,1.45],[2.07,.34,1.31],[3.45,.38,1.15],[5.17,.42,1.04],[6.89,.44,1]];
const defaults = {P:7.5,n:1500,Mb:80,d:25,material:'C45',Kt:1.6,L_key:32,
  hub:'steel',p_zul:90,tau_zul:120,bearing:'6205',C:14.8,C0:7.8,Fr:2,Fa:.3,f0:13,reliability:90};

function calculate(values={}) {
  if (!values || typeof values!=='object' || Array.isArray(values)
      || Object.keys(values).some(k=>!Object.hasOwn(defaults,k))) throw RangeError();
  const {P,n,Mb,d,material,Kt,L_key,hub,tau_zul,bearing,Fr,Fa,f0,reliability} = {...defaults,...values};
  if (typeof material!=='string' || !Object.hasOwn(materials,material)
      || typeof hub!=='string' || !Object.hasOwn(hubs,hub)
      || typeof bearing!=='string' || !Object.hasOwn(bearings,bearing)
      || !Number.isInteger(reliability) || !Object.hasOwn(factors,reliability)) throw RangeError();
  const [bore,D,B,Cr,C0r] = bearings[bearing];
  const {C=Cr,C0=C0r,p_zul=hubs[hub]} = values;
  if (Object.values(values).includes(undefined)) throw RangeError();
  if (![n,d,Kt,L_key,p_zul,tau_zul,C,C0,f0].every(v=>Number.isFinite(v) && v>0)
      || ![P,Mb,Fr,Fa].every(v=>Number.isFinite(v) && v>=0)
      || d<6 || d>110 || Kt<1 || !(Fr || Fa)) throw RangeError();
  const sy = materials[material], T = 30000*P/(Math.PI*n);
  const sigma_b = 32000*Mb/(Math.PI*d**3), tau_t = 16000*T/(Math.PI*d**3);
  const sigma_vm = Math.hypot(sigma_b,Math.sqrt(3)*tau_t), sigma_vm_k = Kt*sigma_vm;
  const SF_shaft = sigma_vm_k ? sy/sigma_vm_k : null, d_min = d*Math.cbrt(2*sigma_vm_k/sy);
  const [,b,h,t1,t2] = keyways.find(row=>d<=row[0]);
  const Ft = 2000*T/d, tau_key = Ft/(b*L_key), p_key = Ft/((h-t1)*L_key);
  const q = f0*Fa/C0, i = loads.findIndex(row=>q<=row[0]);
  const hi = i<0 ? loads.length-1 : Math.max(1,i), lo = loads[hi-1], up = loads[hi];
  const u = Math.max(0,Math.min(1,(q-lo[0])/(up[0]-lo[0])));
  const e = lo[1]+u*(up[1]-lo[1]), combined = Fa>e*Fr;
  const X = combined ? .56 : 1, Y = combined?lo[2]+u*(up[2]-lo[2]):0;
  const P_eq = Math.max(Fr,X*Fr+Y*Fa), P0 = Math.max(Fr,.6*Fr+.5*Fa), s0 = C0/P0;
  const a1 = factors[reliability], L10 = (C/P_eq)**3, L10h = 1e6*L10/(60*n), Lna_h = a1*L10h;
  const check = (stress,limit) => stress>limit?'FAIL':stress*1.2>limit?'WARN':'PASS';
  return {sy,T,sigma_b,tau_t,sigma_vm,sigma_vm_k,SF_shaft,d_min,b,h,t1,t2,Ft,tau_key,p_key,p_zul,
    bore,D,B,C,C0,q,e,X,Y,P_eq,P0,s0,a1,L10,L10h,Lna_h,
    shaft:sigma_vm_k>sy?'FAIL':2*sigma_vm_k>sy?'WARN':'PASS',
    keyShear:check(tau_key,tau_zul),pressure:check(p_key,p_zul),staticCheck:check(P0,C0),
    rangeCheck:q>6.89 || d===6?'WARN':'PASS'};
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
  module.exports = {calculate: summary, defaults, csv, materials, bearings, keyways, factors};
if (typeof document === 'undefined') return;
const root = document.getElementById('mil_rulman');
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
keys('material',materials);
keys('bearing',bearings);
options('hub',{steel:t('Steel','Çelik'),iron:t('Cast iron','Dökme demir'),
  aluminium:t('Aluminium','Alüminyum'),custom:t('Custom','Özel')});
options('reliability',Object.fromEntries(Object.keys(factors).map(k=>[k,k+'%'])));
function sync(key) {
  if (key==='bearing') {
    const row = bearings[fields.bearing.value];
    fields.C.value = row[3];
    fields.C0.value = row[4];
  }
  if (key==='p_zul') fields.hub.value='custom';
  if (key==='hub' && fields.hub.value!=='custom') fields.p_zul.value=hubs[fields.hub.value];
}

function render(x,r) {
  const scale = 148/x.d, w = r.b*scale, h = r.h*scale, base = 64+r.t1*scale;
  const left = 110-w/2, right = 110+w/2, top = 64-r.t2*scale;
  const lip = 138-Math.sqrt(74**2-(w/2)**2);
  const rated = bearings[x.bearing], custom = x.C!==rated[3] || x.C0!==rated[4];
  return flag(r.status)+'DIN 6885-A · '+x.bearing+(custom?t(' · Custom ratings',' · Özel yük değerleri'):'')+`
  <svg viewBox="0 0 428 278" role="img" aria-label="${t('Keyed shaft and relative bearing life','Kamalı mil ve göreli rulman ömrü')}">
    <g stroke="currentColor" fill="var(--raised)" stroke-width="1.5">
      <path d="M${left} ${lip}A74 74 0 1 0 ${right} ${lip}V${base}H${left}Z"/>
      <path d="M36 138H12A98 98 0 0 1 208 138H184A74 74 0 0 0 ${right} ${lip}V${top}H${left}V${lip}A74 74 0 0 0 36 138Z"
        fill="var(--surface)"/>
      <rect x="${left}" y="${base-h}" width="${w}" height="${h}" stroke="var(--hot)" fill="var(--glow)"/>
      <path d="M${left} 23H${right}M${left} 18v10M${right} 18v10M${right+10} ${base-h}v${h}m-4 0h8M${right+6} ${base-h}h8"/>
      <path d="M20 64H205M${left} ${base}H20M${right} ${top}H205" stroke-dasharray="3 4"/>
    </g>
    <g fill="currentColor">
      <text x="110" y="16" text-anchor="middle">b ${f(r.b)}</text>
      <text x="8" y="${base+16}">t₁ ${f(r.t1)}</text><text x="175" y="${top-6}">t₂ ${f(r.t2)}</text>
      <text x="${right+18}" y="${base+8}">h ${f(r.h)}</text>
      <text x="110" y="152" text-anchor="middle">Ø ${f(x.d)} mm</text>
      <text x="242" y="55">L₁₀ · 90%</text><text x="242" y="105">${f(r.L10h)} h</text>
      <text x="242" y="150">Lₙ · ${x.reliability}%</text><text x="242" y="200">${f(r.Lna_h)} h</text>
      <rect x="242" y="66" width="165" height="13"/>
      <rect x="242" y="161" width="165" height="13" fill="var(--raised)"/>
      <rect x="242" y="161" width="${165*r.a1}" height="13" fill="var(--hot)"/>
      <text x="12" y="250">${t('Key','Kama')} ${r.b} × ${r.h} mm</text>
      <text x="242" y="250">${r.bore} × ${r.D} × ${r.B} mm</text>
    </g>
  </svg>` +
  metric(t('Torque','Tork'),r.T,'N·m')+check(r.shaft,t('Shaft safety','Mil emniyeti')+' '+f(r.SF_shaft))+
  metric(t('Minimum Ø at SF 2','SF 2 için en küçük çap'),r.d_min,'mm')+
  metric('σb',r.sigma_b,'MPa')+metric('τt',r.tau_t,'MPa')+metric('σVM',r.sigma_vm,'MPa')+
  metric('Kt · σVM',r.sigma_vm_k,'MPa')+metric('σy',r.sy,'MPa')+metric('Ft',r.Ft,'N')+
  check(r.keyShear,t('Key shear','Kama kesmesi')+' '+f(r.tau_key)+' MPa')+
  check(r.pressure,t('Hub pressure','Göbek ezilmesi')+' '+f(r.p_key)+' MPa')+
  check(r.staticCheck,t('Bearing safety','Rulman emniyeti')+' s₀ '+f(r.s0))+
  (x.d!==r.bore?'<p>'+t('Check bearing seat','Yatak çapını doğrulayın')+' · Ø '+r.bore+' mm</p>':'')+
  (r.rangeCheck==='WARN'?check('WARN',t('Outside tabulated range','Tablo aralığı dışında')):'')+
  metric('e',r.e)+metric('X',r.X)+metric('Y',r.Y)+metric('P₀',r.P0,'kN')+metric('P',r.P_eq,'kN')+
  metric('L₁₀',r.L10,t('million rev','milyon devir'))+metric('L₁₀h',r.L10h,'h')+
  metric('a₁',r.a1)+metric(t('Adjusted life','Düzeltilmiş ömür'),r.Lna_h,'h');
}
for (const [key, value] of Object.entries(defaults)) fields[key].value = value;
let report;
function update(event) {
  sync(event?.target.name);
  const input = Object.fromEntries(Object.keys(defaults).map(k => [k,
    fields[k].type === 'number' ? fields[k].valueAsNumber :
    typeof defaults[k] === 'number' ? Number(fields[k].value) : fields[k].value]));
  report = null;
  try {
    const result = summary(input);
    panel.innerHTML = render(input, result);
    report = {input, result};
  } catch (err) {
    if (!(err instanceof RangeError)) throw err;
    panel.textContent = t('Use Ø6–110 mm, Kt ≥ 1, positive speed, length, ratings and limits. Loads must be nonnegative with Fr or Fa positive.', 'Çap 6–110 mm, Kt ≥ 1, devir, boy, katsayı ve sınırlar pozitif olmalı. Yükler negatif olamaz. Fr veya Fa pozitif olmalı.');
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
  a.download = 'mil_rulman.' + (i ? 'csv' : 'json');
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}));
update();
})();

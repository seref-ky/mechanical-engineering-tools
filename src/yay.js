(() => {
'use strict';
// G and E (MPa), density (kg/m³), lower Rm at 1…7 mm (MPa).
// EN 10270-1 SH/DH, EN 10270-3 NS and EN 10270-2 FDSiCr reference bands.
const carbon = [81500,206000,7850,[2230,1980,1840,1740,1660,1590,1540]];
const materials = {
  'EN 10270-1 SH':carbon, 'EN 10270-1 DH':carbon,
  'EN 10270-3 1.4310':[73000,185000,7900,[1900,1700,1600,1500,1450,1400,1350]],
  'EN 10270-2 54SiCr6':[79500,206000,7850,[2100,2000,1930,1870,1830,1780,1740]]
};
const defaults = {material:'EN 10270-1 SH',d:2,D:16,na:8,end:'closed_ground',L0:40,F:50,nu_b:.5};

function calculate(values={}) {
  if (!values || typeof values!=='object' || Array.isArray(values)
      || Object.keys(values).some(k=>!Object.hasOwn(defaults,k))) throw RangeError();
  const {material,d,D,na,end,L0,F,nu_b} = {...defaults,...values};
  if (typeof material!=='string' || !Object.hasOwn(materials,material)
      || !['closed_ground','closed_unground','open'].includes(end)
      || ![.5,.7,1,2].includes(nu_b) || ![d,D,na,L0,F].every(Number.isFinite)
      || d<.6 || d>7 || D<=d || na<=0 || F<0) throw RangeError();
  const [G,E,rho,curve] = materials[material], Rm = curve[Math.ceil(d)-1];
  const nt = na+(end==='open'?0:2), Ls = (nt+(end==='closed_ground'?0:1))*d;
  if (L0<=Ls) throw RangeError();
  const C = D/d, Kw = (4*C-1)/(4*C-4)+.615/C;
  const k = G*d**4/(8*D**3*na), s = F/k, L1 = L0-s;
  const s_max = L0-Ls, Fc = k*s_max, Sa = L1-Ls, margin = Sa/s_max;
  const shear = 8*D/(Math.PI*d**3), tau_0 = shear*F, tau_k = Kw*tau_0, tau_c = Kw*shear*Fc;
  const tau_adm = .45*Rm, tau_adm_solid = .56*Rm, SF_static = F ? tau_adm/tau_k : null;
  // EN 13906-1 (29), rationalized to avoid loss of precision for long springs.
  const lambda = L0/D, g = G/E, z = (1-g)/(.5+g)*(Math.PI/(nu_b*lambda))**2;
  const s_buckling = z>1 ? null : L0*.5/(1-g)*z/(1+Math.sqrt(1-z));
  const Lw = Math.PI*D*nt, m = Lw*Math.PI*d*d/4*rho/1e6;
  const fn = 1000*d/(2*Math.PI*na*D**2)*Math.sqrt(G*1e6/(2*rho));
  return {G,E,rho,Rm,nt,C,Kw,k,s,L1,Ls,s_max,Fc,Sa,margin,tau_0,tau_k,tau_c,tau_adm,
    tau_adm_solid,SF_static,lambda,s_buckling,Lw,m,fn,
    indexCheck:C<4 || C>20?'WARN':'PASS',
    clash:F>=Fc || L1<=Ls?'FAIL':F>.9*Fc?'WARN':'PASS',
    working:tau_k>tau_adm?'FAIL':'PASS',solid:tau_c>tau_adm_solid?'FAIL':'PASS',
    buckling:s_buckling!==null && s>=s_buckling?'FAIL':'PASS'};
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
const root = document.getElementById('yay');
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
options('end',{closed_ground:t('Closed & ground','Kapalı, taşlanmış'),
  closed_unground:t('Closed, unground','Kapalı, taşlanmamış'),open:t('Open','Açık')});
options('nu_b',{0.5:t('Fixed–fixed','Ankastre–ankastre')+' · 0.5',
  0.7:t('Guided–hinged','Kılavuzlu–mafsallı')+' · 0.7',
  1:t('Hinged–hinged','Mafsallı–mafsallı')+' · 1',2:t('Free end','Serbest uç')+' · 2'});

function render(x,r) {
  const scale = Math.min(146/x.L0,100/(x.D+x.d));
  const wire = Math.max(1,x.d*scale), radius = x.D*scale/2;
  function spring(cx,height,label,color) {
    const top = 166-height*scale+wire/2, span = Math.max(0,height*scale-wire);
    const turns = Math.min(60,r.nt), count = Math.ceil(turns*24);
    let front = '', back = '', previous;
    for (let i=0;i<=count;i++) {
      const u = i/count, px = cx-radius*Math.cos(2*Math.PI*turns*u);
      const point = px.toFixed(2)+' '+(top+span*u).toFixed(2);
      if (i) {
        const segment = 'M'+previous+'L'+point;
        if (Math.sin(2*Math.PI*turns*(i-.5)/count)>0) front += segment;
        else back += segment;
      }
      previous = point;
    }
    return `<g stroke="${color}" stroke-width="${wire}" stroke-linecap="round" fill="none">
      <path d="${back}" opacity=".32"/><path d="${front}"/></g>
      <text x="${cx}" y="189" text-anchor="middle">${label} ${f(height)}</text>`;
  }
  const u = Math.min(1,x.F/r.Fc), bottom = r.clash==='FAIL';
  return flag(r.status)+x.material+`
    <svg viewBox="0 0 426 280" role="img" aria-label="${t('Spring heights in mm and load versus travel','Yay boyları (mm) ve kuvvet–strok grafiği')}">
      <g fill="currentColor">
      <path d="M10 167H416M32 210V258H398" stroke="currentColor" fill="none"/>
      ${spring(71,x.L0,'L₀','currentColor')}
      ${spring(213,Math.max(r.Ls,r.L1),bottom?'Ls':'L₁',bottom?'var(--bad)':'var(--hot)')}
      ${spring(355,r.Ls,'Ls','currentColor')}
      <path d="M32 258L398 211" stroke="var(--hot)" stroke-width="2"/>
      <circle cx="${32+366*u}" cy="${258-47*u}" r="5" fill="${bottom?'var(--bad)':'var(--hot)'}"/>
      <text x="10" y="220">F</text><text x="44" y="224">Fc ${f(r.Fc)} N</text>
      <text x="398" y="275" text-anchor="end">s max ${f(r.s_max)} mm</text></g>
    </svg>` +
    metric(t('Spring rate k','Yay katsayısı k'),r.k,'N/mm') +
    check(r.clash,bottom?t('Solid contact. Linear travel and stress beyond contact are invalid.',
      'Sarımlar temas ediyor. Temas sonrası doğrusal strok ve gerilme geçersiz.'):
      t('Travel reserve','Kalan strok')+' '+f(100*r.margin)+'% · '+f(r.Sa)+' mm') +
    metric(t('Deflection s','Sehim s'),r.s,'mm') + metric('L₁',r.L1,'mm') +
    check(r.indexCheck,t('Index C','Yay indeksi C')+' '+f(r.C)+' · '+t('ideal 4–12','ideal 4–12')) +
    check(r.working,t('Static safety','Statik emniyet')+' '+f(r.SF_static)) +
    check(r.solid,t('At solid','Blokta')+' τc '+f(r.tau_c)+' / '+f(r.tau_adm_solid)+' MPa') +
    check(r.buckling,t('Buckling','Burkulma')+' · '+(r.s_buckling===null?
      t('No critical point','Kritik nokta yok'):'sₖ '+f(r.s_buckling)+' mm')) +
    metric(t('Solid height','Blok boyu'),r.Ls,'mm')+metric(t('Solid force','Blok kuvveti'),r.Fc,'N')+
    metric(t('Maximum travel','Azami strok'),r.s_max,'mm')+
    metric('λ',r.lambda)+metric('Kw',r.Kw)+metric('τ₀',r.tau_0,'MPa')+
    metric('τk',r.tau_k,'MPa')+metric(t('Shear limit','Kayma sınırı'),r.tau_adm,'MPa')+
    metric('Rm',r.Rm,'MPa')+metric('G',r.G,'MPa')+metric('ρ',r.rho,'kg/m³')+
    metric(t('Total coils','Toplam sarım'),r.nt)+metric(t('Wire length','Tel boyu'),r.Lw,'mm')+
    metric(t('Mass','Kütle'),r.m,'g')+metric(t('Surge frequency','Doğal frekans'),r.fn,'Hz');
}
for (const [key, value] of Object.entries(defaults)) fields[key].value = value;
let report;
function update() {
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
    panel.textContent = t('Use 0.6–7 mm wire, D > d, positive coils, free length above solid and F ≥ 0.', 'Tel 0,6–7 mm, D > d, sarım sayısı pozitif, serbest boy blok boyundan büyük ve F ≥ 0 olmalı.');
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
  a.download = 'yay.' + (i ? 'csv' : 'json');
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}));
update();
})();

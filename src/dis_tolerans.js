(() => {
'use strict';
// ISO 286-2, µm. Upper endpoints included. r and s use intermediate steps.
// https://medias.schaeffler.fr/fr/knowledge-center/plain-bearings/ISO-tolerances
// ISO 286-1:2010, shaft fundamental deviations (including s).
const bands = [3,6,10,18,30,50,80,120,180,250,315,400,500];
const widths = {
  H6:[6,8,9,11,13,16,19,22,25,29,32,36,40],
  H7:[10,12,15,18,21,25,30,35,40,46,52,57,63],
  H8:[14,18,22,27,33,39,46,54,63,72,81,89,97],
  H9:[25,30,36,43,52,62,74,87,100,115,130,140,155],
  H11:[60,75,90,110,130,160,190,220,250,290,320,360,400]
};
const upper = {
  e7:[-14,-20,-25,-32,-40,-50,-60,-72,-85,-100,-110,-125,-135],
  f7:[-6,-10,-13,-16,-20,-25,-30,-36,-43,-50,-56,-62,-68],
  g6:[-2,-4,-5,-6,-7,-9,-10,-12,-14,-15,-17,-18,-20]
};
const lower = {
  k6:[0,1,1,1,2,2,2,3,3,4,4,4,5],
  m6:[2,4,6,7,8,9,11,13,15,17,20,21,23],
  n6:[4,8,10,12,15,17,20,23,27,31,34,37,40],
  p6:[6,12,15,18,22,26,32,37,43,50,56,62,68]
};
const steps = [3,6,10,18,30,50,65,80,100,120,140,160,180,200,225,250,280,315,355,400,450,500];
const extra = {
  r6:[10,15,19,23,28,34,41,43,51,54,63,65,68,77,80,84,94,98,108,114,126,132],
  s6:[14,19,23,28,35,43,53,59,71,79,92,100,108,122,130,140,158,170,190,208,232,252]
};
const shafts = [...Object.keys(upper),'h6','h7','js6',...Object.keys(lower),...Object.keys(extra)];
function fit(d, hole='H7', shaft='g6') {
  if (!Number.isFinite(d) || d<1 || d>500 || !Object.hasOwn(widths,hole) || !shafts.includes(shaft))
    throw new RangeError('ISO 286');
  const i=bands.findIndex(v=>d<=v), j=steps.findIndex(v=>d<=v);
  const ES=widths[hole][i], w=widths['H'+shaft.slice(-1)][i];
  const ei=lower[shaft]?.[i] ?? extra[shaft]?.[j] ?? (shaft==='js6' ? -w/2 : (upper[shaft]?.[i] ?? 0)-w);
  const es=ei+w, min=es===0?0:-es, max=ES-ei;
  return {d,hole,shaft,ES,EI:0,es,ei,Dmax:d+ES/1000,Dmin:d,dmax:d+es/1000,dmin:d+ei/1000,
    min,max,type:min>=0?'Clearance':max<=0?'Interference':'Transition'};
}

// d, P, cutting drill, ISO 273 fine/medium/coarse, DIN 974-1 series 1
// https://boltnote.net/en/tables/bolt-hole
// Forming estimate: Haas Shop Notes, threading formulas, 0.442 P.
const coarse=[
 [2,.4,1.6,2.2,2.4,2.6,4.4],[2.5,.45,2.05,2.7,2.9,3.1,5.5],
 [3,.5,2.5,3.2,3.4,3.6,6.5],[3.5,.6,2.9,3.7,3.9,4.2,6.5],
 [4,.7,3.3,4.3,4.5,4.8,8],[5,.8,4.2,5.3,5.5,5.8,10],
 [6,1,5,6.4,6.6,7,11],[8,1.25,6.8,8.4,9,10,15],
 [10,1.5,8.5,10.5,11,12,18],[12,1.75,10.2,13,13.5,14.5,20],
 [14,2,12,15,15.5,16.5,24],[16,2,14,17,17.5,18.5,26],
 [18,2.5,15.5,19,20,21,30],[20,2.5,17.5,21,22,24,33],
 [22,2.5,19.5,23,24,26,36],[24,3,21,25,26,28,40],
 [27,3,24,28,30,32,46],[30,3.5,26.5,31,33,35,50],
 [33,3.5,29.5,34,36,38,54],[36,4,32,37,39,42,58]
];
const fine=[[8,1,7],[10,1.25,8.8],[10,1,9],[12,1.5,10.5],[12,1.25,10.8],
 [14,1.5,12.5],[16,1.5,14.5],[20,1.5,18.5],[24,2,22]];
function metric(d,p) {
  const row=coarse.find(a=>a[0]===d);
  if (!row) throw new RangeError('M');
  const [,pitch,cut,f,m,c,bore]=row;
  p=p??pitch;
  const drill=p===pitch?cut:fine.find(a=>a[0]===d && a[1]===p)?.[2];
  if (!drill) throw new RangeError('P');
  return {size:'M'+d+'×'+p,d,p,drill,D1:d-1.082532*p,form:d-.442*p,
    clearance:[f,m,c],bore,depth:d+(d<=6?.4:.6)};
}
// NPS, TPI, pipe OD (in), straight drill designation + inches, L1 (in)
// https://www.zdpmt.com/en/pipe-thread-tap-drill-chart/
// https://wise.ku.edu/sites/ise/files/documents/Gas%20Cylinder%20Safety.pdf#page=7
const npt=[
 ['1/8',27,.405,'Q',.332,.1615],['1/4',18,.54,'7/16"',7/16,.2278],
 ['3/8',18,.675,'9/16"',9/16,.24],['1/2',14,.84,'45/64"',45/64,.32],
 ['3/4',14,1.05,'29/32"',29/32,.339],['1',11.5,1.315,'1 9/64"',1+9/64,.4],
 ['1 1/4',11.5,1.66,'1 31/64"',1+31/64,.42],['1 1/2',11.5,1.9,'1 23/32"',1+23/32,.42],
 ['2',11.5,2.375,'2 3/16"',2+3/16,.436]
];
const bsp=[
 ['1/8',28,9.728,8.8],['1/4',19,13.157,11.8],['3/8',19,16.662,15.25],
 ['1/2',14,20.955,19],['5/8',14,22.911,21],['3/4',14,26.441,24.5],
 ['7/8',14,30.201,28.25],['1',11,33.249,30.75],['1 1/4',11,41.91,39.25],
 ['1 1/2',11,47.803,45.25],['2',11,59.614,57]
];
function pipe(series,id) {
  const row=(series==='G'?bsp:series==='NPT'?npt:[]).find(a=>a[0]===id);
  if (!row) throw new RangeError('NPS');
  const [,tpi,od,tool,bit,l]=row, p=25.4/tpi;
  return series==='G'?{size:'G'+id+'"',tpi,p,d:od,drill:tool,taper:'0'}:
    {size:id+'"-'+tpi+' NPT',tpi,p,d:od*25.4,tool,drill:bit*25.4,L1:l*25.4,taper:'1:16'};
}
const series={M:coarse.map(([d])=>metric(d)),MF:fine.map(([d,p])=>metric(d,p)),
 NPT:npt.map(([id])=>pipe('NPT',id)),G:bsp.map(([id])=>pipe('G',id))};
function summary(f,t,format) {
  const data={fit_mm_deviations_um:f,thread_mm:t};
  if(format==='json') return JSON.stringify(data,null,2);
  const quote=v=>'"'+String(v).replaceAll('"','""')+'"';
  return ['section,field,value',...Object.entries(data).flatMap(([key,obj])=>
    Object.entries(obj).map(([k,v])=>[key,k,Array.isArray(v)?v.join(' / '):v].map(quote).join(',')))].join('\r\n');
}
if (typeof module !== 'undefined' && module.exports) module.exports={fit,metric,pipe,series,summary};
if (typeof document==='undefined') return;
const root=document.querySelector('#dt');
if(!root) return;
const el=id=>root.querySelector('#dt-'+id), tr=root.lang==='tr', T=(a,b)=>tr?b:a;
const num=(x,n=2)=>x.toLocaleString(root.lang,{minimumFractionDigits:n,maximumFractionDigits:n,useGrouping:false});
const sign=x=>(x>0?'+':'')+num(x,Number.isInteger(x)?0:1);
const rows=a=>a.map(([k,v])=>`<div><dt>${k}</dt><dd>${v}</dd></div>`).join('');
function zones(f) {
  const lo=Math.min(0,f.ei), hi=Math.max(f.ES,f.es), y=v=>180-140*(v-lo)/(hi-lo);
  function zone(x,a,b,label,color) {
    return `<rect x="${x-44}" y="${y(b)}" width="88" height="${y(a)-y(b)}" stroke="${color}" fill="${color}" fill-opacity=".23"/>
      <text x="${x}" y="${y(b)-9}">${sign(b)}</text><text x="${x}" y="${y(a)+18}">${sign(a)}</text>
      <text x="${x}" y="224">${label}</text>`;
  }
  return `<path d="M24 ${y(0)}h342" stroke="currentColor" stroke-dasharray="4 4"/><text x="18" y="20">µm</text>`+
    zone(105,0,f.ES,f.hole,'var(--accent)')+zone(280,f.ei,f.es,f.shaft,'currentColor');
}
function section(t) {
  const k=(t.bore?50:115)/t.d, a=k*t.drill/2, b=k*t.d/2;
  const x=t.bore?99:190;
  let s=`<text x="${x}" y="28">Ø${num(t.d,3)}</text><text x="${x}" y="217">Ø${num(t.drill,t.tool?4:2)}</text>`;
  for(const dir of [-1,1]) {
    s+=`<g transform="translate(${x} 0) scale(${dir} 1)">
      <path d="M${a} 48 H82 V190 H${a}Z" fill="currentColor" opacity=".15"/>
      <path d="M${a} 48V190" stroke="var(--accent)" stroke-width="2"/>
      <path d="M${b} 48V190" stroke="currentColor" stroke-dasharray="5 3"/>`;
    for(let y=48;y<181;y+=10) s+=`<path d="M${a} ${y}l${b-a} 5 ${a-b} 5" fill="none" stroke="currentColor"/>`;
    s+='</g>';
    if(t.bore) s+=`<g transform="translate(286 0) scale(${dir} 1)"><path d="M${k*t.bore/2} 48 H82 V190 H${k*t.clearance[1]/2} V${48+k*t.depth} H${k*t.bore/2}Z" stroke="currentColor" fill="currentColor" fill-opacity=".15"/></g>`;
  }
  return s+(t.bore?`<text x="286" y="28">⌴ Ø${num(t.bore,1)}</text><text x="286" y="217">Ø${num(t.clearance[1],1)}</text>`:'');
}
function options(id,values,index) {
  el(id).replaceChildren(...values.map((v,i)=>new Option(v,v,false,i===index)));
}
options('hole',Object.keys(widths),1);
options('shaft',shafts,2);
let family, f, t;
function render() {
  if(family!==el('family').value) {
    family=el('family').value;
    options('size',series[family].map(x=>x.size),family==='M'?7:family==='NPT'?1:0);
  }
  t=series[family][el('size').selectedIndex];
  el('section').innerHTML=section(t);
  el('drill').textContent=(t.tool?t.tool+' · ':'')+'Ø'+num(t.drill,t.tool?4:2)+' mm';
  el('thread').innerHTML=rows([
    [T('Pitch','Adım'),num(t.p,4)+' mm'+(t.tpi?' · '+t.tpi+' TPI':'')],
    [T('Outside Ø','Dış Ø'),num(t.d,3)+' mm'],
    ...(t.bore?[
      ['D₁',num(t.D1,4)+' mm'],[T('Form tap ≈','Ovalama ≈'),num(t.form)+' mm'],
      [T('Fine / medium / coarse','Dar / normal / geniş'),t.clearance.map(v=>num(v,1)).join(' / ')+' mm'],
      [T('Counterbore','Silindirik havşa'),'Ø'+num(t.bore,1)+' × '+num(t.depth,1)+' mm']
    ]:[[T('Taper','Koniklik'),t.taper],...(t.tool?[['L₁',num(t.L1)+' mm'],[T('Drill ≈','Matkap ≈'),num(t.drill,1)+' mm']]:[])])
  ]);
  el('sti').hidden=!t.bore;
  el('step').hidden=!t.tool;
  f=null;
  try { f=fit(+el('d').value,el('hole').value,el('shaft').value); } catch {}
  for(const btn of root.querySelectorAll('button')) btn.disabled=!f;
  el('fit').innerHTML=el('zones').innerHTML='';
  if(!f) {el('type').textContent=T('Enter 1–500 mm','1–500 mm girin');return;}
  el('zones').innerHTML=zones(f);
  el('type').textContent=T(f.type,{Clearance:'Boşluklu',Transition:'Ara',Interference:'Sıkı'}[f.type])+' '+T('fit','geçme');
  const pair=(a,b)=>num(a,4)+' / '+num(b,4)+' mm';
  el('fit').innerHTML=rows([['ES / EI',sign(f.ES)+' / 0 µm'],['es / ei',sign(f.es)+' / '+sign(f.ei)+' µm'],
    ['Dmax / Dmin',pair(f.Dmax,f.Dmin)],['dmax / dmin',pair(f.dmax,f.dmin)],
    [T('Gap min / max','Boşluk min / maks'),sign(f.min)+' / '+sign(f.max)+' µm']]);
}
root.addEventListener('input',render);
for(const btn of root.querySelectorAll('button')) btn.onclick=()=>{
  if(!f) return;
  const ext=btn.dataset.ext, link=document.createElement('a');
  link.href=URL.createObjectURL(new Blob([summary(f,t,ext)],{type:ext==='csv'?'text/csv;charset=utf-8':'application/json'}));
  link.download='ISO-286-'+f.d+'-'+f.hole+f.shaft+'.'+ext;
  link.click(); setTimeout(()=>URL.revokeObjectURL(link.href),1500);
};
render();
})();

(() => {
'use strict';
// Rm (MPa), K, screening radius/thickness, elastic modulus (MPa)
const materials={
 'S235JR':[410,.44,.8,210000], 'DC01':[340,.42,.8,210000],
 'S355MC':[550,.45,1.2,210000], 'AISI 304':[620,.46,.8,193000],
 'Al 5052-H32':[230,.38,1,70000], 'Al 6061-T6':[310,.40,1.5,69000]
};
const profiles={L:[1],U:[1,1],Z:[1,-1],Hat:[-1,1,1,-1]};
const presses=[25,30,40,50,63,80,100,125,160,200,250,320,400,500,630,800,1000,1250,1600,2000];
function calculate({material='S235JR',profile='L',t,L,angle=90,factor=8,V,R,edges}) {
  if(!Object.hasOwn(materials,material)||!Object.hasOwn(profiles,profile)) throw new RangeError('selection');
  const turns=profiles[profile], n=turns.length;
  if(V==null && ![6,8,10,12].includes(factor)) throw new RangeError('V');
  V=V??factor*t;
  R=R??.16*V;
  if(!Array.isArray(edges)||edges.length!==n+1||angle>=180||
     ![t,L,angle,V,R,...edges].every(x=>Number.isFinite(x)&&x>0&&x<=1e6))
    throw new RangeError('dimensions');
  const [Rm,K,limit,E]=materials[material], rad=angle*Math.PI/180;
  const kN=1.33*L*t*t*Rm/V/1000, tons=kN/9.80665, tonsPerM=tons*1000/L;
  const required=1.25*tons, press=presses.find(x=>x>=required)??null;
  const Rn=R+K*t, BA=rad*Rn, OSSB=(R+t)*Math.tan(rad/2), BD=2*OSSB-BA;
  const straight=edges.map((e,i)=>e-OSSB*(i===0||i===n?1:2));
  let flat=0;
  const bends=turns.map((dir,i)=>{
    flat+=straight[i]+BA;
    return {x:flat-BA/2,dir,Rn,BA,OSSB,BD};
  });
  flat+=straight[n];
  const bMin=.7*V, support=V/(2*Math.sin(rad/2))+1.5*t;
  const below=b=>edges.flatMap((v,i)=>v<b?[i+1]:[]);
  const short=below(bMin), caution=below(support), crack=R/t<limit;
  const valid=straight.every(x=>x>=0)&&flat>0;
  // Elastic unloading sensitivity at two assumed flow stresses.
  const spring=[.5,1].map(scale=>{
    const x=(R/t+.5)*scale*Rm/E;
    return x<.5?angle*(3*x-4*x**3):null;
  });
  return {material,profile,edges,t,L,angle,V,R,Rm,K,E,limit,kN,tons,tonsPerM,required,press,
    Rn,BA,OSSB,BD,straight,bends,flat,bMin,support,short,caution,crack,valid,spring};
}

function dxf(result) {
  const {valid,flat,L,bends}=result;
  if(!valid || !bends.every(b=>b.x>0 && b.x<flat)) throw new RangeError('geometry');
  const out=[];
  function add(...pairs) {out.push(...pairs);}
  add(0,'SECTION',2,'HEADER',9,'$ACADVER',1,'AC1009',9,'$MEASUREMENT',70,1,0,'ENDSEC',
      0,'SECTION',2,'TABLES',0,'TABLE',2,'LTYPE',70,2,
      0,'LTYPE',2,'CONTINUOUS',70,0,3,'Solid',72,65,73,0,40,0,
      0,'LTYPE',2,'DASHED',70,0,3,'Dashed',72,65,73,2,40,6,49,4,49,-2,0,'ENDTAB',
      0,'TABLE',2,'LAYER',70,3);
  for(const layer of ['0','OUTER','BEND'])
    add(0,'LAYER',2,layer,70,0,62,layer==='BEND'?1:7,6,layer==='BEND'?'DASHED':'CONTINUOUS');
  add(0,'ENDTAB',0,'ENDSEC',0,'SECTION',2,'ENTITIES');
  function line(layer,x,y,u,v) {
    add(0,'LINE',8,layer,10,x,20,y,30,0,11,u,21,v,31,0);
  }
  line('OUTER',0,0,flat,0);
  line('OUTER',flat,0,flat,L);
  line('OUTER',flat,L,0,L);
  line('OUTER',0,L,0,0);
  for(const b of bends) line('BEND',b.x,0,b.x,L);
  add(0,'ENDSEC',0,'EOF','');
  return out.join('\r\n');
}
if (typeof module !== 'undefined' && module.exports) module.exports={calculate,dxf,materials,profiles};
if(typeof document==='undefined') return;
const root=document.querySelector('#pb');
if(!root) return;
const el=id=>root.querySelector('#pb-'+id), val=id=>+el(id).value;
const T=(a,b)=>root.lang==='tr'?b:a;
const num=(v,n=2)=>v.toLocaleString(root.lang,{maximumFractionDigits:n,useGrouping:false});
const mm=x=>num(x)+' mm';
const row=(k,v)=>`<div><dt>${k}</dt><dd>${v}</dd></div>`;
function flatView(r) {
  const scale=Math.min(300/r.flat,150/r.L), w=r.flat*scale, h=r.L*scale;
  const x=190-w/2, y=120-h/2;
  return `<text x="190" y="26">${mm(r.flat)}</text>
    <rect x="${x}" y="${y}" width="${w}" height="${h}" fill="currentColor" fill-opacity=".07" stroke="currentColor"/>
    ${r.bends.map(b=>`<path d="M${x+b.x*scale} ${y}v${h}" stroke="var(--accent)" stroke-width="2" stroke-dasharray="5 3"/>`).join('')}
    <text x="190" y="223">L = ${mm(r.L)}</text>`;
}
// Tangent straight segments joined by sampled centreline arcs.
function formed(r) {
  let x=0,y=0,a=r.profile==='U'?-Math.PI/2:0;
  const pts=[[x,y]], labels=[];
  r.straight.forEach((len,i)=>{
    const dx=len*Math.cos(a), dy=len*Math.sin(a);
    labels.push([x+dx/2,y+dy/2,Math.sin(a),-Math.cos(a)]);
    x+=dx; y+=dy; pts.push([x,y]);
    if(!r.bends[i]) return;
    const da=r.bends[i].dir*r.angle*Math.PI/180/32;
    const step=2*(r.R+r.t/2)*Math.sin(Math.abs(da)/2);
    for(let j=0;j<32;j++) {
      x+=step*Math.cos(a+da/2); y+=step*Math.sin(a+da/2);
      pts.push([x,y]); a+=da;
    }
  });
  const xs=pts.map(p=>p[0]), ys=pts.map(p=>p[1]);
  const x0=Math.min(...xs), x1=Math.max(...xs), y0=Math.min(...ys), y1=Math.max(...ys);
  const k=Math.min(272/(x1-x0+r.t),158/(y1-y0+r.t));
  const X=x=>190+k*(x-(x0+x1)/2), Y=y=>120+k*(y-(y0+y1)/2);
  return `<polyline points="${pts.map(([x,y])=>X(x)+','+Y(y)).join(' ')}" stroke="var(--accent)" stroke-width="${Math.max(1.5,k*r.t)}" fill="none"/>`+
    labels.map(([x,y,u,v],i)=>`<text x="${X(x)+u*(20+k*r.t/2)}" y="${Y(y)+v*(20+k*r.t/2)+5}">${num(r.edges[i])}</text>`).join('');
}
for(const m of Object.keys(materials)) el('material').add(new Option(m,m));
let result;
function render() {
  const profile=el('profile').value, count=profiles[profile].length+1;
  const custom=el('factor').value==='custom', manual=el('mode').value==='manual';
  el('V').parentElement.hidden=!custom;
  el('R').parentElement.hidden=!manual;
  const edges=[];
  for(let i=0;i<5;i++) {
    el('e'+i).parentElement.hidden=i>=count;
    if(i<count) edges.push(val('e'+i));
  }
  result=null;
  el('save').disabled=true;
  for(const id of ['result','force','bends','formed','flat','warnings']) el(id).replaceChildren();
  try {
    result=calculate({profile,edges,material:el('material').value,t:val('t'),L:val('L'),angle:val('angle'),
      factor:val('factor'),V:custom?val('V'):null,R:manual?val('R'):null});
  } catch {
    el('warnings').textContent=T('Use positive dimensions and a bend angle between 0° and 180°.',
      'Pozitif ölçüler ve 0° ile 180° arasında bir büküm açısı girin.');
    return;
  }
  const r=result, warnings=[];
  if(r.short.length) warnings.push(T('WARNING · Short flange','UYARI · Kısa flanş')+' '+r.short.join(', ')+' < '+mm(r.bMin));
  const near=r.caution.filter(i=>!r.short.includes(i));
  if(near.length) warnings.push(T('Check die support at edges','Kalıp desteğini kontrol edin, kenarlar')+' '+near.join(', ')+' < '+mm(r.support));
  if(r.crack) warnings.push(T('Cracking risk','Çatlama riski')+' · R/t = '+num(r.R/r.t)+' < '+num(r.limit));
  if(!r.valid) warnings.push(T('Bend radii overlap. Increase edge lengths or reduce radius.',
    'Büküm radyüsleri çakışıyor. Kenarları uzatın veya radyüsü küçültün.'));
  el('warnings').textContent=warnings.join(' • ');
  el('force').innerHTML=row('Rm / K',r.Rm+' MPa / '+num(r.K))+row('V / R',mm(r.V)+' / '+mm(r.R))+
    row(T('Force per bend','Büküm başına kuvvet'),num(r.kN)+' kN · '+num(r.tons)+' tf')+
    row(T('Line load','Birim yük'),num(r.tonsPerM)+' tf/m')+
    row(T('Press class ×1.25','Pres sınıfı ×1,25'),(r.press??('≥ '+Math.ceil(r.required)))+' tf')+
    row(T('Flange / support','Flanş / destek'),mm(r.bMin)+' / '+mm(r.support))+
    row(T('Springback ≈','Geri yaylanma ≈'),r.spring.includes(null)?'—':r.spring.map(x=>num(x)+'°').join(' – '));
  if(!r.valid) return;
  el('result').textContent=T('Flat length','Açınım boyu')+' · '+mm(r.flat);
  el('bends').innerHTML=row(T('Each bend','Her büküm'),'Rn '+mm(r.Rn))+row('BA / OSSB / BD',[r.BA,r.OSSB,r.BD].map(mm).join(' / '))+
    r.bends.map((b,i)=>row('X'+(i+1)+' · '+(b.dir>0?'↻':'↺')+' '+num(r.angle)+'°',mm(b.x))).join('');
  el('formed').innerHTML=formed(r);
  el('flat').innerHTML=flatView(r);
  el('save').disabled=false;
}
el('save').onclick=()=>{
  if(!result?.valid) return;
  const link=document.createElement('a');
  link.href=URL.createObjectURL(new Blob([dxf(result)],{type:'application/dxf'}));
  link.download=result.profile+'-'+result.t+'mm.dxf';
  link.click(); setTimeout(()=>URL.revokeObjectURL(link.href),1500);
};
root.addEventListener('input',render);
render();
})();

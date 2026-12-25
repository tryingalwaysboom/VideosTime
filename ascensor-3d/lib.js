import * as THREE from 'three';
export const V=(x,y,z)=>new THREE.Vector3(x,y,z);
export const lerp=(a,b,t)=>a+(b-a)*t, clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
export const ss=(a,b,x)=>{x=clamp((x-a)/(b-a));return x*x*(3-2*x)};
export const eo=x=>1-Math.pow(1-clamp(x),3);
export function rng(s){return()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
export const noise1=(t,s=0)=>Math.sin(t*1.7+s)*.5+Math.sin(t*2.9+s*2.3)*.3+Math.sin(t*5.3+s*4.1)*.2;
const C=h=>{const c=new THREE.Color(h);return[c.r,c.g,c.b]};
// ---- SDF primitives
export const cap=(a,b,ra,rb,col,k=.01,sub=false)=>({t:0,a,b,ra,rb:rb??ra,c:C(col),k,sub});
export const ell=(p,r,col,k=.01,sub=false)=>({t:1,p,r,c:C(col),k,sub});
function dist(q,x,y,z){
 if(q.t===0){const ax=q.a[0],ay=q.a[1],az=q.a[2],bx=q.b[0]-ax,by=q.b[1]-ay,bz=q.b[2]-az,px=x-ax,py=y-ay,pz=z-az;
  const L=bx*bx+by*by+bz*bz||1e-9;let h=(px*bx+py*by+pz*bz)/L;h=h<0?0:h>1?1:h;const dx=px-bx*h,dy=py-by*h,dz=pz-bz*h;return Math.sqrt(dx*dx+dy*dy+dz*dz)-(q.ra+(q.rb-q.ra)*h)}
 const X=x-q.p[0],Y=y-q.p[1],Z=z-q.p[2],r=q.r;const k0=Math.sqrt((X/r[0])**2+(Y/r[1])**2+(Z/r[2])**2),k1=Math.sqrt((X/r[0]**2)**2+(Y/r[1]**2)**2+(Z/r[2]**2)**2);
 return k1<1e-9?-Math.min(...r):k0*(k0-1)/k1}
export function mesh(prims,cell,mat,disp){
 let mn=[1e9,1e9,1e9],mx=[-1e9,-1e9,-1e9];
 for(const q of prims){if(q.sub)continue;for(let i=0;i<3;i++){const lo=q.t?q.p[i]-q.r[i]:Math.min(q.a[i]-q.ra,q.b[i]-q.rb),hi=q.t?q.p[i]+q.r[i]:Math.max(q.a[i]+q.ra,q.b[i]+q.rb);mn[i]=Math.min(mn[i],lo);mx[i]=Math.max(mx[i],hi)}}
 for(let i=0;i<3;i++){mn[i]-=cell*3;mx[i]+=cell*3}
 const n=[0,1,2].map(i=>Math.ceil((mx[i]-mn[i])/cell)+1),[nx,ny,nz]=n;
 const f=(x,y,z,col)=>{let d=1e3,r=0,g=0,b=0;for(const q of prims){let e=dist(q,x,y,z);
   if(q.sub){const h=clamp(.5-.5*(d+e)/q.k);d=lerp(d,-e,h)+q.k*h*(1-h);if(col){r=lerp(r,q.c[0],h*.8);g=lerp(g,q.c[1],h*.8);b=lerp(b,q.c[2],h*.8)}continue}
   if(d-e>q.k*1){d=e;if(col){r=q.c[0];g=q.c[1];b=q.c[2]}continue}
   if(e-d>q.k)continue;
   const h=clamp(.5+.5*(d-e)/q.k);d=lerp(d,e,h)-q.k*h*(1-h);if(col){r=lerp(r,q.c[0],h);g=lerp(g,q.c[1],h);b=lerp(b,q.c[2],h)}}
   if(disp)d+=disp(x,y,z);if(col){col[0]=r;col[1]=g;col[2]=b}return d};
 const F=new Float32Array(nx*ny*nz),id=(i,j,k)=>i+nx*(j+ny*k);
 for(let k=0;k<nz;k++)for(let j=0;j<ny;j++)for(let i=0;i<nx;i++)F[id(i,j,k)]=f(mn[0]+i*cell,mn[1]+j*cell,mn[2]+k*cell);
 const vid=new Int32Array(nx*ny*nz).fill(-1),pos=[],nor=[],col=[],idx=[];const e=cell*.6,cc=[0,0,0];
 const cor=[[0,0,0],[1,0,0],[0,1,0],[1,1,0],[0,0,1],[1,0,1],[0,1,1],[1,1,1]],ed=[[0,1],[2,3],[4,5],[6,7],[0,2],[1,3],[4,6],[5,7],[0,4],[1,5],[2,6],[3,7]];
 for(let k=0;k<nz-1;k++)for(let j=0;j<ny-1;j++)for(let i=0;i<nx-1;i++){
  const v=cor.map(c=>F[id(i+c[0],j+c[1],k+c[2])]);let m=0;for(let q=0;q<8;q++)if(v[q]<0)m++;if(!m||m===8)continue;
  let s=[0,0,0],c=0;for(const[a,b]of ed){if((v[a]<0)===(v[b]<0))continue;const t=v[a]/(v[a]-v[b]);for(let q=0;q<3;q++)s[q]+=cor[a][q]+t*(cor[b][q]-cor[a][q]);c++}
  const x=mn[0]+(i+s[0]/c)*cell,y=mn[1]+(j+s[1]/c)*cell,z=mn[2]+(k+s[2]/c)*cell;vid[id(i,j,k)]=pos.length/3;pos.push(x,y,z);
  let gx=f(x+e,y,z)-f(x-e,y,z),gy=f(x,y+e,z)-f(x,y-e,z),gz=f(x,y,z+e)-f(x,y,z-e);const L=Math.hypot(gx,gy,gz)||1;nor.push(gx/L,gy/L,gz/L);f(x,y,z,cc);col.push(...cc)}
 const quad=(a,b,c,d,fl)=>{if(a<0||b<0||c<0||d<0)return;fl?idx.push(a,b,c,a,c,d):idx.push(a,c,b,a,d,c)};
 for(let k=1;k<nz-1;k++)for(let j=1;j<ny-1;j++)for(let i=1;i<nx-1;i++){const a=F[id(i,j,k)]<0;
  if(a!==(F[id(i+1,j,k)]<0))quad(vid[id(i,j-1,k-1)],vid[id(i,j,k-1)],vid[id(i,j,k)],vid[id(i,j-1,k)],a);
  if(a!==(F[id(i,j+1,k)]<0))quad(vid[id(i-1,j,k-1)],vid[id(i-1,j,k)],vid[id(i,j,k)],vid[id(i,j,k-1)],a);
  if(a!==(F[id(i,j,k+1)]<0))quad(vid[id(i-1,j-1,k)],vid[id(i,j-1,k)],vid[id(i,j,k)],vid[id(i-1,j,k)],a)}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(nor,3));g.setAttribute('color',new THREE.Float32BufferAttribute(col,3));g.setIndex(idx);
 const M=new THREE.Mesh(g,mat);M.castShadow=M.receiveShadow=true;return M}
export const skinMat=(o={})=>new THREE.MeshStandardMaterial({vertexColors:true,roughness:.72,metalness:0,...o});
// ---- hand: wrist at 0, fingers +y, palm +z, right hand (thumb +x)
const rotx=(v,a)=>[v[0],v[1]*Math.cos(a)-v[2]*Math.sin(a),v[1]*Math.sin(a)+v[2]*Math.cos(a)];
export function hand({curl=[[.1,.15,.1],[.1,.15,.1],[.1,.15,.1],[.15,.2,.1]],spread=1,thumb=[.7,.25,.1],skin='#c98e6c',nail='#e2b9a2',cell=.0021,s=1,sleeve='#2f3b52',arm=.24}={}){
 const p=[],K=.012;const mcp=[[.027,.088,0],[.0085,.095,-.003],[-.0105,.091,-.002],[-.0275,.081,.002]],len=[[.043,.026,.021],[.047,.030,.022],[.043,.028,.021],[.034,.020,.019]],rad=[.0092,.0095,.0089,.0078],sp=[.13,.02,-.09,-.22];
 p.push(ell([.002,.05,.002],[.036,.047,.0135],skin,K));
 mcp.forEach((m,i)=>p.push(cap([m[0]*.62,.012,0],m,.0125,.0112,skin,K)));
 p.push(ell([.022,.036,.012],[.017,.032,.013],skin,.014),ell([-.021,.036,.011],[.013,.03,.011],skin,.012));
 const nails=[];
 mcp.forEach((m,i)=>{let a=0,pt=m;p.push(ell([m[0],m[1],m[2]-.0045],[.0085,.009,.0075],skin,.008));for(let j=0;j<3;j++){a+=curl[i][j];let d=rotx([0,1,0],a);const sx=Math.sin(sp[i]*spread);const nx=[pt[0]+sx*len[i][j],pt[1]+d[1]*len[i][j]*Math.cos(sp[i]*spread),pt[2]+d[2]*len[i][j]];
   p.push(cap(pt,nx,rad[i]*(1-.07*j),rad[i]*(.95-.08*j),skin,j?.0035:.009));if(j<2)p.push(ell(nx,[rad[i]*.98,rad[i]*.98,rad[i]*.98],skin,.003));
   if(j===2){const n=rotx([0,0,-1],a);nails.push([nx,n,d,rad[i]])}pt=nx}});
 {let a=thumb[0];const b=[.027,.022,.008];let d=[Math.sin(a),Math.cos(a),thumb[1]];const l=[.036,.032,.024];let pt=b;p.push(cap([.012,.012,.004],b,.013,.014,skin,.012));
  for(let j=0;j<3;j++){const L=Math.hypot(...d);const nx=pt.map((v,q)=>v+d[q]/L*l[j]);p.push(cap(pt,nx,[.0135,.0112,.0102][j],[.0112,.0104,.0088][j],skin,j?.004:.012));if(j===2){const n=[.35*Math.cos(a),-.2,-.9];nails.push([nx,n,d.map(v=>v/L),.0105])}pt=nx;d=[Math.sin(a-=thumb[2]*(j+1)),Math.cos(a),d[2]*.8]}}
 for(const[c,n,d,r]of nails){const q=[0,1,2].map(i=>c[i]+n[i]*r*.55-d[i]*r*.35);p.push(cap(q,q.map((v,i)=>v+d[i]*r*.75),r*.52,r*.5,nail,.0012))}
 p.push(cap([0,.012,0],[0,-.03,0],.0235,.0245,skin,.018),cap([0,-.03,0],[0,-arm,0],.0245,.038,skin,.02));
 const g=new THREE.Group();const ln=(x,y,a,b,c,d,bow)=>{const vx=c-a,vy=d-b,L2=vx*vx+vy*vy,h=clamp(((x-a)*vx+(y-b)*vy)/L2),L=Math.sqrt(L2),o=bow*Math.sin(h*Math.PI);const X=a+vx*h-vy/L*o,Y=b+vy*h+vx/L*o;return Math.exp(-((x-X)**2+(y-Y)**2)/(.0017*.0017))*Math.min(1,4*h+.3,4*(1-h)+.3)};
 const h=mesh(p,cell,skinMat({roughness:.62}),(x,y,z)=>{if(z<.004||y<.004)return 0;let v=0;if(y<.1)v=.0016*ln(x,y,.036,.072,.008,.012,.012)+.0014*ln(x,y,.036,.068,-.026,.046,.004)+.0014*ln(x,y,-.036,.066,.014,.084,-.008);return v});g.add(h);
 if(sleeve){const q=[cap([0,-.062,0],[0,-arm-.1,.0],.037,.055,sleeve,.01),cap([0,-.058,0],[0,-.078,0],.0385,.0385,sleeve,.004)];
  const m=mesh(q,.0045,skinMat({roughness:.95}),(x,y,z)=>.0022*Math.sin(y*95+Math.sin(x*40+z*30)*1.6)*(y<-.085?1:0));g.add(m)}
 g.scale.setScalar(s);g.userData.nails=nails;return g}
// ---- head: center 0, face +z
export function head({skin='#c48f72',hair='#8d8a88',brow='#5d5552',lip='#a55f55',iris='#5a4030',old=true,style='bun'}={}){
 const dk=new THREE.Color(skin).multiplyScalar(.62).getStyle(),bl='#c27c68';const p=[
  ell([0,.03,-.008],[.076,.092,.093],skin),ell([0,-.04,.024],[.058,.07,.06],skin,.04),ell([0,-.094,.054],[.022,.017,.02],skin,.025),
  ell([.043,-.02,.052],[.025,.022,.024],bl,.03),ell([-.043,-.02,.052],[.025,.022,.024],bl,.03),
  ell([.0315,.013,.098],[.0205,.0125,.019],dk,.016,true),ell([-.0315,.013,.098],[.0205,.0125,.019],dk,.016,true),
  cap([-.042,.036,.0755],[.042,.036,.0755],.0085,.0085,skin,.02),
  cap([0,.022,.084],[0,-.018,.104],.0066,.0098,skin,.012),ell([.0098,-.0215,.093],[.0074,.0062,.009],skin,.006),ell([-.0098,-.0215,.093],[.0074,.0062,.009],skin,.006),
  ell([0,-.054,.074],[.03,.022,.016],skin,.02),
  cap([-.022,-.0535,.0815],[0,-.0495,.0905],.0022,.0042,lip,.004),cap([.022,-.0535,.0815],[0,-.0495,.0905],.0022,.0042,lip,.004),cap([-.016,-.0605,.0835],[.016,-.0605,.0835],.0045,.0045,lip,.007),
  cap([-.021,-.0552,.0865],[0,-.0548,.0935],.0012,.0014,'#35161a',.0015),cap([.021,-.0552,.0865],[0,-.0548,.0935],.0012,.0014,'#35161a',.0015),
  ell([.0065,-.0275,.0985],[.003,.0022,.004],'#3f221b',.001),ell([-.0065,-.0275,.0985],[.003,.0022,.004],'#3f221b',.001),
  ell([.079,.0,-.005],[.01,.026,.016],skin,.006),ell([-.079,.0,-.005],[.01,.026,.016],skin,.006),
  cap([0,-.06,-.015],[0,-.17,-.025],.043,.05,skin,.025)];
 const g=new THREE.Group();const wr=old?(x,y,z)=>{if(z<.03)return 0;const ax=Math.abs(x);const ln=(a,b,c,d,w,k)=>{const h=clamp(((ax-a)*(c-a)+(y-b)*(d-b))/((c-a)**2+(d-b)**2)),q=Math.hypot(ax-a-h*(c-a),y-b-h*(d-b));return k*Math.exp(-(q*q)/(w*w))};return ln(.019,-.024,.034,-.056,.0042,.0014)+ln(.016,-.006,.04,-.009,.0024,.0016)+ln(0,.066,.036,.063,.002,.0012)+ln(0,.077,.034,.073,.002,.001)+ln(.05,.012,.062,.02,.002,.0012)+ln(.05,.008,.063,.004,.002,.0012)}:null;g.add(mesh(p,.0019,skinMat({roughness:.62}),wr));
 const eyes=[];for(const s of[-1,1]){const e=new THREE.Group();e.position.set(s*.0315,.0125,.0712);const w=new THREE.Mesh(new THREE.SphereGeometry(.0152,24,18),new THREE.MeshStandardMaterial({color:'#c4bbb0',roughness:.3}));
  const ball=new THREE.Group();ball.add(w);const disc=(r,z,c)=>{const m=new THREE.Mesh(new THREE.SphereGeometry(.0153+z,20,10,0,7,0,r),new THREE.MeshStandardMaterial({color:c,roughness:.2}));m.rotation.x=Math.PI/2;ball.add(m)};disc(.50,.0001,'#1c120d');disc(.44,.0002,iris);disc(.22,.0003,'#050404');
  const hl=new THREE.Mesh(new THREE.SphereGeometry(.0011,8,8),new THREE.MeshBasicMaterial({color:'#ffffff'}));hl.position.set(-.004,.005,.0138);e.add(ball,hl);
  const lidM=new THREE.MeshStandardMaterial({color:new THREE.Color(skin).multiplyScalar(.86),roughness:.7,side:2});const up=new THREE.Mesh(new THREE.SphereGeometry(.0168,24,12,0,Math.PI*2,0,Math.PI/2),lidM),dn=up.clone();dn.rotation.x=Math.PI+.62;e.add(up,dn);up.rotation.x=-.5;
  g.add(e);eyes.push({ball,up,dn})}
 const hm=skinMat({roughness:.8});for(const s of[-1,1])g.add(mesh([cap([s*.014,.0435,.0885],[s*.03,.0465,.0855],.0026,.003,brow,.004),cap([s*.03,.0465,.0855],[s*.048,.037,.074],.003,.0014,brow,.004)],.0016,hm));
 const strand=(x,y,z)=>.0016*Math.sin(Math.atan2(x,z+.02)*46+y*30)+.001*Math.sin(Math.atan2(x,z)*90);
 if(style==='bun'){g.add(mesh([ell([0,.045,-.02],[.0865,.092,.094],hair),ell([0,-.035,-.055],[.062,.045,.05],hair,.03),ell([0,.006,.08],[.072,.083,.072],hair,.01,true),ell([.09,-.02,.03],[.03,.05,.04],hair,.01,true),ell([-.09,-.02,.03],[.03,.05,.04],hair,.01,true)],.003,hm,strand));
  g.add(mesh([ell([0,.105,-.085],[.042,.038,.042],hair)],.003,hm,(x,y,z)=>.002*Math.sin(Math.atan2(x,y-.105)*9+z*90)))}
 else{g.add(mesh([ell([0,.05,-.015],[.087,.094,.096],hair),ell([0,-.01,.09],[.066,.078,.058],hair,.012,true),ell([0,-.085,-.02],[.12,.07,.12],hair,.02,true)],.003,hm,(x,y,z)=>.004*Math.sin(x*110+y*60)*Math.sin(z*90+y*70)))}
 g.userData={eyes,look(x,y,open=1){for(const e of eyes){e.ball.rotation.set(-y,x,0);e.up.rotation.x=-.36*open-y*.3+.15*(1-open);e.dn.rotation.x=Math.PI+.5-y*.25;if(open<=0)e.up.rotation.x=.75}}};g.userData.look(0,0);return g}
// ---- person (feet 0, faces +z)
export function person(o={}){const g=new THREE.Group(),m=skinMat({roughness:.93});const{robe='#7d4a5e',robe2='#5e3547',skin='#c48f72',woman=true}=o;
 let body;if(woman){body=[cap([0,1.28,-.01],[0,.98,.0],.118,.125,robe,.05),cap([-.12,1.33,-.015],[.12,1.33,-.015],.06,.06,robe,.05),ell([0,1.18,.055],[.13,.075,.075],robe,.05),cap([0,.95,0],[0,.32,0],.15,.2,robe,.06),cap([0,.97,.0],[0,1.0,.0],.146,.143,robe2,.008),cap([.03,.98,.135],[.06,.72,.175],.012,.017,robe2,.004),cap([-.055,1.385,.035],[-.05,1.25,.135],.016,.016,robe2,.006),cap([-.05,1.25,.135],[.0,1.03,.138],.016,.014,robe2,.006),cap([.055,1.385,.035],[.05,1.25,.135],.016,.016,robe2,.006),cap([.05,1.25,.135],[.0,1.03,.138],.016,.014,robe2,.006),ell([0,.12,0],[.4,.14,.4],robe2,.02,true)]}
 else{body=[cap([0,1.3,0],[0,.98,.0],.135,.125,robe,.05),cap([-.14,1.36,-.01],[.14,1.36,-.01],.065,.065,robe,.06),cap([0,.97,0],[0,.9,0],.135,.135,robe2,.02),cap([-.06,1.44,-.03],[.06,1.44,-.03],.05,.05,robe,.03),cap([-.08,.88,0],[-.09,.1,0],.083,.055,o.leg||'#27303f',.02),cap([.08,.88,0],[.09,.1,0],.083,.055,o.leg||'#27303f',.02)]}
 const fold=(x,y,z)=>(y<.95&&woman?.0045*Math.sin(Math.atan2(x,z)*12)*(1-y):0)+.0014*Math.sin(y*46+x*42)*Math.sin(y*13+z*30);
 g.add(mesh(body,.009,m,fold));
 const arm=(s,el,wr)=>{const a=[cap([s*.155,1.335,-.012],el,.056,.047,robe,.03),cap(el,wr,.05,.045,robe,.03),cap([wr[0],wr[1]+.02,wr[2]],wr,.05,.052,robe2,.005)];g.add(mesh(a,.007,m,(x,y,z)=>.0016*Math.sin(y*62+x*55+z*30)*Math.sin(y*19+z*40)));};
 arm(-1,o.elL||[-.235,1.08,.0],o.wrL||[-.215,.86,.09]);arm(1,o.elR||[.235,1.08,0],o.wrR||[.215,.86,.09]);
 for(const s of[-1,1]){const h=hand({skin,sleeve:null,cell:.0034,arm:.05,curl:[[.35,.5,.3],[.4,.5,.3],[.45,.55,.3],[.5,.6,.3]]});const w=(s<0?o.wrL:o.wrR)||[s*.215,.86,.09];h.position.set(...w);h.position.y-=.03;h.rotation.set(Math.PI,s<0?-1.3:1.3,0,'YXZ');if(s<0)h.scale.x*=-1;h.children.forEach(c=>c.material.side=2);g.add(h)}
 if(woman)g.add(mesh([cap([-.075,.36,0],[-.075,.06,0],.05,.036,skin),cap([.075,.36,0],[.075,.06,0],.05,.036,skin)],.007,m),mesh([cap([-.08,.04,-.05],[-.085,.035,.1],.045,.05,'#b9a3a0',.02),cap([.08,.04,-.05],[.085,.035,.1],.045,.05,'#b9a3a0',.02)],.006,m,(x,y,z)=>.003*Math.sin(x*300)*Math.sin(z*280)*Math.sin(y*300)));
 else g.add(mesh([cap([-.09,.045,-.05],[-.1,.04,.13],.05,.045,'#c9c6c0',.02),cap([.09,.045,-.05],[.1,.04,.13],.05,.045,'#c9c6c0',.02)],.006,m));
 const H=head({skin,...(o.head||{})});const pv=new THREE.Group();pv.position.set(0,1.4,-.005);H.position.y=.155;pv.add(H);pv.scale.setScalar(1.1);g.add(pv);g.userData={neck:pv,head:H,look:H.userData.look};return g}
// ---- long finger chain: hangs along -y
const knob=new THREE.SphereGeometry(1,20,14);
export function longFinger(L,r,mat,nailM){const root=new THREE.Group(),joints=[];let par=root;const n=L.length;for(let i=0;i<n;i++){const j=new THREE.Group();if(i)j.position.y=-L[i-1];par.add(j);
  const pts=[],R=r*(1-i*.12),R2=r*(1-(i+1)*.12),N=22,last=i===n-1;for(let k=0;k<=N;k++){const t=k/N;let q=lerp(R,R2,t)*(.80+.24*Math.exp(-30*t*t)+(last?.10*Math.exp(-14*(t-.72)*(t-.72)):.24*Math.exp(-30*(1-t)*(1-t))));if(last&&t>.86)q*=Math.sqrt(Math.max(0,1-((t-.86)/.145)**2));pts.push(new THREE.Vector2(Math.max(q,.0001),-t*L[i]))}pts.reverse();
  const m=new THREE.Mesh(new THREE.LatheGeometry(pts,20),mat);m.castShadow=true;j.add(m);const kb=new THREE.Mesh(knob,mat.userData.knob||mat);kb.scale.set(R*1.03,R*1.0,R*1.06);kb.castShadow=true;j.add(kb);
  if(last){const nl=new THREE.Mesh(new THREE.ConeGeometry(R*.6,L[i]*.75,16,1),nailM);nl.scale.z=.35;nl.rotation.x=Math.PI;nl.position.set(0,-L[i]*1.08,R*.45);j.add(nl)}
  joints.push(j);par=j}root.userData.j=joints;return root}
export function creepHand(mat,nailM,s=1,arm=1.2){const g=new THREE.Group();const palm=mesh([ell([0,-.05,0],[.045,.075,.016],'#8f877b',.01),...[-.036,-.013,.011,.034].map(x=>cap([x*.45,.03,0],[x,-.11,0],.011,.0125,'#8f877b',.014)),cap([0,.03,0],[0,arm,-.02],.021,.03,'#8f877b',.02),ell([0,.045,-.004],[.023,.02,.021],'#8f877b',.012),...[-.036,-.013,.011,.034].map(x=>cap([x*.5,.01,.012],[x,-.1,.013],.0036,.005,'#7a6f64',.008))],.0035,skinMat({roughness:.6}));g.add(palm);
 const f=[];[[-.036,.9,-.1],[-.013,1.05,-.03],[.011,1,.03],[.034,.82,.11]].forEach(([x,l,a],i)=>{const q=longFinger([.115*l,.1*l,.085*l,.06*l],.0115,mat,nailM);q.position.set(x,-.11,0);q.rotation.z=a;g.add(q);f.push(q)});
 const t=longFinger([.09,.085,.06],.012,mat,nailM);t.position.set(.035,-.03,.004);t.rotation.z=.75;g.add(t);f.push(t);g.scale.setScalar(s);
 g.userData={f,palm,curl(c,t=0){f.forEach((q,i)=>q.userData.j.forEach((j,k)=>{j.rotation.x=-(c*(k?.42:.2)+.05*noise1(t*2.2,i*1.7+k))}))}};return g}
export function hairMesh(n,len,spreadX,spreadZ,seed=1,r0=.0035,gap=0){const R=rng(seed),g=new THREE.Group(),mat=new THREE.MeshStandardMaterial({color:'#0a0a0c',roughness:.5,metalness:0});for(let i=0;i<n;i++){let x=(R()-.5)*spreadX;if(Math.abs(x)<gap)x=Math.sign(x||1)*(gap+R()*(spreadX/2-gap));const z=(R()-.5)*spreadZ,l=len*(.6+R()*.5),pts=[];for(let k=0;k<=6;k++){const t=k/6;pts.push(V(x*(1-.22*t)+(.016*Math.sin(t*5+i)+.01*Math.sin(t*11+i*2.3))*t,-l*t,z*(1-.3*t)+.014*Math.cos(t*5+i*2)*t))}const cu=new THREE.CatmullRomCurve3(pts),ge=new THREE.TubeGeometry(cu,14,r0*(.6+R()*.9),5),po=ge.attributes.position;for(let a=0;a<=14;a++){const c=cu.getPointAt(a/14),f=1-Math.pow(a/14,2.2)*.93;for(let b=0;b<=5;b++){const q=a*6+b;po.setXYZ(q,c.x+(po.getX(q)-c.x)*f,c.y+(po.getY(q)-c.y)*f,c.z+(po.getZ(q)-c.z)*f)}}const m=new THREE.Mesh(ge,mat);m.castShadow=true;const h=new THREE.Group();h.add(m);h.userData.s=R()*9;g.add(h)}g.userData.sway=(t,a=.03)=>g.children.forEach(h=>{h.rotation.z=a*noise1(t*.9,h.userData.s*.3);h.rotation.x=a*.7*noise1(t*.8,h.userData.s*.4+3)});return g}
// ---- canvas textures
export function tex(w,h,fn,rx,ry){const c=document.createElement('canvas');c.width=w;c.height=h;const x=c.getContext('2d');fn(x,w,h);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;if(rx){t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(rx,ry)}t.userData={c,x};return t}
export function grime(x,w,h,n,seed,col='0,0,0',a=.05){const R=rng(seed);for(let i=0;i<n;i++){const r=10+R()*w*.12,X=R()*w,Y=R()*h,g=x.createRadialGradient(X,Y,0,X,Y,r);g.addColorStop(0,`rgba(${col},${a*R()})`);g.addColorStop(1,`rgba(${col},0)`);x.fillStyle=g;x.fillRect(X-r,Y-r,2*r,2*r)}}
export function ao(x,w,h,s=.35,a=.55){for(const[x0,y0,x1,y1]of[[0,0,w*s,0],[w,0,w*(1-s),0],[0,0,0,h*s*.6],[0,h,0,h*(1-s*.5)]]){const g=x.createLinearGradient(x0,y0,x1,y1);g.addColorStop(0,`rgba(0,0,0,${a})`);g.addColorStop(.4,`rgba(0,0,0,${a*.3})`);g.addColorStop(1,'rgba(0,0,0,0)');x.fillStyle=g;x.fillRect(0,0,w,h)}}

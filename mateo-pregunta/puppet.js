// Mateo 2D original (capas nav_* de Maestro Mateo) con ojos, cejas, boca y brazos animables. Coordenadas = px de la capa original.
import {lerp,clamp} from './lib.js';
const img=s=>new Promise(r=>{const i=new Image();i.onload=()=>r(i);i.src=s});
const CAB=await img('m_cabeza.png'),CUE0=await img('m_cuerpo.png');
export const OL='#1d1630',SK='#f3c29b',SKS='#d6966c',RO='#cc2c34',ROS='#a0232a',CR='#fffaee',VE='#247a54';
// ---- ropa: el cuerpo original recoloreado + dibujo del pecho
const hex=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));
const arroba=(x,y,c='#1d1630')=>{x.textAlign='center';x.textBaseline='alphabetic';x.fillStyle=c;x.font='118px Anton';const w=x.measureText('@MateoPregunta').width;x.save();x.translate(800,y);x.scale(Math.min(1,565/w),1);x.fillText('@MateoPregunta',0,0);x.restore()};
let arr='b';export const ARR={a:{c:'#fff3c4',n:60,x:800,y:1745,q:2060},b:{c:'#e3a512',n:60,x:800,y:1745,q:2060},c:{c:'#fff3c4',n:54,x:800,y:2150,q:2040},d:{c:'#fff3c4',n:46,x:985,y:1770,q:2080}};export function arroba2(k){arr=k;delete CU.pregunta;ropa('pregunta')}
export const ROPA={
 pregunta:{c:'#ffc928',d:'#e0a010',cu:'#ffffff',pecho:x=>{const A=ARR[arr];x.textAlign='center';x.textBaseline='alphabetic';x.fillStyle=A.c;x.font=A.n+'px Anton';x.fillText('@MateoPregunta',A.x,A.y);x.fillStyle='#1d1630';x.font='300px Anton';x.fillText('?',800,A.q)}},
 rayas:{c:'#2f7fe0',d:'#1f5fb4',cu:'#ffffff',rayas:'#ffffff',pecho:x=>{arroba(x,1770,'#ffffff')}},
 explorador:{c:'#3fae5a',d:'#2b8743',cu:'#ffffff',pecho:x=>{arroba(x,1765,'#ffffff');x.translate(0,95);x.beginPath();x.arc(780,1880,88,0,7);x.fillStyle='#dff6ff';x.fill();x.strokeStyle='#1d1630';x.lineWidth=26;x.stroke();x.beginPath();x.moveTo(845,1945);x.lineTo(925,2025);x.lineWidth=40;x.lineCap='round';x.stroke();x.beginPath();x.arc(780,1880,56,3.5,4.5);x.strokeStyle='#fff';x.lineWidth=16;x.stroke()}},
 cientifico:{c:'#f7f8fb',d:'#cdd3e0',cu:'#f7f8fb',pecho:x=>{arroba(x,1765,'#1f5fb4');x.strokeStyle='#1d1630';x.lineWidth=11;x.beginPath();x.moveTo(800,1810);x.lineTo(800,2700);x.stroke();for(const y of[1900,2110,2320,2530]){x.beginPath();x.arc(840,y,17,0,7);x.fillStyle='#8d97ad';x.fill();x.lineWidth=8;x.stroke()}x.beginPath();x.roundRect(945,1930,190,190,18);x.fillStyle='#fff';x.fill();x.lineWidth=11;x.stroke();x.lineCap='round';for(const[a,c]of[[985,'#e2483b'],[1030,'#2f7fe0']]){x.beginPath();x.moveTo(a,1930);x.lineTo(a,1875);x.strokeStyle='#1d1630';x.lineWidth=30;x.stroke();x.strokeStyle=c;x.lineWidth=14;x.stroke()}}}};
const CU={};let RP=ROPA.pregunta,CUE;
function viste(k,liso){const K=k+(liso?'_':'');if(CU[K])return CU[K];const R=ROPA[k],c=document.createElement('canvas');c.width=1200;c.height=1320;const q=c.getContext('2d');q.drawImage(CUE0,0,0);const I=q.getImageData(0,0,1200,1320),p=I.data,A=hex(R.c),B=hex(R.d);
 for(let y=0;y<1320;y++)for(let X=0;X<1200;X++){const i=(y*1200+X)*4;if(!p[i+3])continue;const a=p[i],g=p[i+1],b=p[i+2];const rojo=a>90&&a>g*1.8&&a>b*1.6,banda=y>355&&y<725&&!(a+g+b<135);if(!rojo&&!banda)continue;const Y=y+1380;const sx=Y<1500?1050:Y<1760?1050+(Y-1500)*.56:1192;const osc=X+200>Math.min(1192,sx)&&(banda?a<232:a<190);let l=1;const C=osc?B:A;if(rojo&&a<115)l=.75;if(R.rayas&&Y>1830&&Math.floor((Y-1830)/95)%2==0){const W=hex(R.rayas);p[i]=W[0]*(osc?.82:1);p[i+1]=W[1]*(osc?.82:1);p[i+2]=W[2]*(osc?.86:1);continue}p[i]=C[0]*l;p[i+1]=C[1]*l;p[i+2]=C[2]*l}
 q.putImageData(I,0,0);if(R.pecho&&!liso){q.save();q.translate(-200,-1380);R.pecho(q);q.restore()}return CU[K]=c}
let CUL;export function ropa(k){RP=ROPA[k];CUE=viste(k);CUL=viste(k,true)}
document.fonts.add(await new FontFace('Anton','url(Anton-Regular.ttf)').load());ropa('pregunta');
const ell=(x,a,b,r,s,rot=0)=>{x.beginPath();x.ellipse(a,b,Math.max(.1,r),Math.max(.1,s),rot,0,7)};
function brazo(x,sx,H){const S=[800+sx*395,1625],l1=330,l2=300;let dx=H[0]-S[0],dy=H[1]-S[1],d=Math.hypot(dx,dy)||1,dc=clamp(d,60,l1+l2-6),a=(l1*l1-l2*l2+dc*dc)/(2*dc),h=Math.sqrt(Math.max(0,l1*l1-a*a)),ux=dx/d,uy=dy/d;
 const c1=[S[0]+ux*a-uy*h,S[1]+uy*a+ux*h],c2=[S[0]+ux*a+uy*h,S[1]+uy*a-ux*h];const sc=q=>sx*(q[0]-800)*1.0+q[1]*.55;const E=sc(c1)>sc(c2)?c1:c2;const Q=[S[0]+ux*dc,S[1]+uy*dc];
 x.lineCap='round';x.lineJoin='round';const path=()=>{x.beginPath();x.moveTo(...S);x.quadraticCurveTo(E[0],E[1],Q[0],Q[1])};
 const P=t=>[(1-t)**2*S[0]+2*(1-t)*t*E[0]+t*t*Q[0],(1-t)**2*S[1]+2*(1-t)*t*E[1]+t*t*Q[1]],D=t=>{const p=P(t-.01),q=P(t+.01);return Math.atan2(q[1]-p[1],q[0]-p[0])};
 path();x.strokeStyle=OL;x.lineWidth=190;x.stroke();path();x.strokeStyle=RP.c;x.lineWidth=164;x.stroke();
 x.save();x.lineCap='butt';const seg=(a,b,c,w=164)=>{x.beginPath();for(let i=0;i<=10;i++){const p=P(lerp(a,b,i/10));i?x.lineTo(...p):x.moveTo(...p)}x.strokeStyle=c;x.lineWidth=w;x.stroke()};
 if(RP.rayas)for(const a of[.22,.42,.62,.80])seg(a,a+.10,RP.rayas);{x.save();x.restore()}x.restore();
 const a1=D(.97);x.save();x.translate(...P(.96));x.rotate(a1);x.fillStyle=RP.cu;x.strokeStyle=OL;x.lineWidth=14;x.beginPath();x.rect(-46,-92,118,184);x.fill();x.stroke();x.restore();
 const m=[Q[0]+Math.cos(a1)*78,Q[1]+Math.sin(a1)*78];ell(x,m[0],m[1],82,82);x.fillStyle=SKS;x.fill();x.save();x.clip();ell(x,m[0]+10,m[1]-10,80,80);x.fillStyle=SK;x.fill();x.restore();ell(x,m[0],m[1],82,82);x.strokeStyle=OL;x.lineWidth=14;x.stroke();return m}
export const ARMS={down:[325,2180],up:[120,1130],throat:[610,1700],cheeks:[360,1290],open:[30,1650],fists:[430,1760],point:[-60,1560],hold:[330,1500]};
const arm=(k,sx,t=0,w=0)=>{const a=Array.isArray(k)?k:ARMS[k];return[sx<0?a[0]:1600-a[0],a[1]+w]};
export function mateo2d(x,o={}){const{open=0,smile=1,wide=1,lx=0,ly=0,lid=1,brow=0,ang=0,L='down',R='down',rot=0,legs=false,wob=0,back=false}=o;const r={};
 if(legs){for(const s of[-1,1]){x.lineCap='butt';x.beginPath();x.moveTo(800+s*215,2600);x.lineTo(800+s*(225+wob*18),2960);x.strokeStyle=OL;x.lineWidth=250;x.stroke();x.beginPath();x.moveTo(800+s*215,2600);x.lineTo(800+s*(225+wob*18),2960);x.strokeStyle='#3f7fd0';x.lineWidth=222;x.stroke();const X=800+s*(262+wob*18);x.beginPath();x.roundRect(X-150,2930,300,150,70);x.fillStyle='#fffdf4';x.fill();x.strokeStyle=OL;x.lineWidth=14;x.stroke();x.beginPath();x.moveTo(X-144,3035);x.lineTo(X+144,3035);x.strokeStyle='#e2483b';x.lineWidth=20;x.stroke()}}
 x.drawImage(o.liso?CUL:CUE,200,1380);if(legs){x.beginPath();x.moveTo(312,2697);x.lineTo(1290,2697);x.strokeStyle=OL;x.lineWidth=14;x.lineCap='round';x.stroke()}
 const sw=.0;x.save();x.translate(800,1330);x.rotate(rot);x.translate(-800,-1330);x.drawImage(CAB,300,200);
 // ojos y cejas nuevos sobre la piel
 x.fillStyle=SK;for(const[a,b,w,h]of[[518,690,250,300],[838,690,244,300],[735,690,130,85]]){x.beginPath();x.roundRect(a,b,w,h,70);x.fill()}
 x.fillRect(700,692,200,80);for(const s of[-1,1]){const X=800+s*151,Y=905;ell(x,X,Y,86,86);x.fillStyle='#fff';x.fill();x.save();x.clip();const ix=X+lx*36,iy=Y+ly*34;ell(x,ix,iy,48,48);x.fillStyle='#4a3420';x.fill();ell(x,ix,iy,24,24);x.fillStyle='#1b1228';x.fill();ell(x,ix+21,iy-24,17,17);x.fillStyle='#fff';x.fill();
  if(lid<.97){const y=Y-96+(1-lid)*192;x.fillStyle=SK;x.fillRect(X-100,Y-100,200,y-Y+100);x.beginPath();x.moveTo(X-90,y);x.lineTo(X+90,y);x.strokeStyle=OL;x.lineWidth=15;x.stroke()}x.restore();
  if(lid>.1){ell(x,X,Y,86,86);x.strokeStyle=OL;x.lineWidth=11;x.stroke()}else{x.fillStyle=SK;ell(x,X,Y,93,93);x.fill();x.beginPath();x.moveTo(X-70,Y+8);x.quadraticCurveTo(X,Y+34,X+70,Y+8);x.strokeStyle=OL;x.lineWidth=15;x.lineCap='round';x.stroke()}
  const by=-brow*24,i=[800+s*52,734+by+ang*46],e=[800+s*258,790+by-ang*30];x.beginPath();x.moveTo(...i);x.quadraticCurveTo(800+s*165,Math.min(i[1],e[1])-6,e[0],e[1]);x.strokeStyle='#2e1c12';x.lineWidth=32;x.lineCap='round';x.stroke()}
 // boca
 const my=1190;if(open>.06){const w=(42+22*open)*wide,h=14+66*open;ell(x,800,my+h*.25,w,h);x.fillStyle='#6e1928';x.fill();x.save();x.clip();ell(x,800,my+h*1.1,w*.78,h*.55);x.fillStyle='#e1646e';x.fill();x.restore();ell(x,800,my+h*.25,w,h);x.strokeStyle=OL;x.lineWidth=12;x.stroke()}
 else{x.beginPath();x.moveTo(735,my-14*smile);x.quadraticCurveTo(800,my+34*smile,865,my-14*smile);x.strokeStyle=OL;x.lineWidth=15;x.lineCap='round';x.stroke()}
 x.restore();
 r.L=brazo(x,-1,arm(L,-1,0,wob*18));r.R=brazo(x,1,arm(R,1,0,-wob*18));return r}
export function chicle2d(x,X,Y,s,rot=0,c='#ff4f9a',d='#d92f78'){x.save();x.translate(X,Y);x.rotate(rot);x.scale(s,s);const P=()=>{x.beginPath();x.moveTo(-95,10);x.bezierCurveTo(-110,-60,-60,-85,-20,-68);x.bezierCurveTo(20,-95,95,-75,98,-18);x.bezierCurveTo(125,40,70,82,20,68);x.bezierCurveTo(-30,92,-92,70,-95,10);x.closePath()};P();x.fillStyle=d;x.fill();x.save();x.clip();x.translate(-10,-14);P();x.fillStyle=c;x.fill();x.fillStyle=d;for(let i=0;i<4;i++){x.beginPath();x.ellipse(-46+i*30,-44+Math.abs(i-1.5)*6,11,15,0,0,7);x.fill()}x.fillStyle='rgba(255,255,255,.75)';x.beginPath();x.ellipse(-52,-4,20,12,-.6,0,7);x.fill();x.restore();P();x.strokeStyle=OL;x.lineWidth=12;x.stroke();x.restore()}
export function semilla2d(x,X,Y,s,rot=0){x.save();x.translate(X,Y);x.rotate(rot);x.scale(s,s);x.beginPath();x.moveTo(0,-80);x.bezierCurveTo(52,-30,54,64,0,68);x.bezierCurveTo(-54,64,-52,-30,0,-80);x.fillStyle='#2b2333';x.fill();x.strokeStyle='#120c1c';x.lineWidth=12;x.stroke();x.fillStyle='rgba(255,255,255,.7)';x.beginPath();x.ellipse(-16,8,8,22,.15,0,7);x.fill();x.restore()}
// dulcería: fondo propio de este video, en el estilo plano de la serie
export function dulceria(){const c=document.createElement('canvas');c.width=1400;c.height=2300;const x=c.getContext('2d');const ln=(w=9)=>{x.strokeStyle=OL;x.lineWidth=w;x.stroke()};
 x.fillStyle='#8fd3c8';x.fillRect(0,0,1400,2300);x.fillStyle='#a3ddd2';for(let i=0;i<1400;i+=160)x.fillRect(i,0,80,1500);
 for(let i=0;i<8;i++){x.beginPath();x.moveTo(i*180-20,0);x.lineTo(i*180+160,0);x.lineTo(i*180+160,150);x.arc(i*180+70,150,90,0,Math.PI);x.closePath();x.fillStyle=i%2?'#fff6e6':'#ee5a5a';x.fill();ln()}
 for(const y of[640,1040]){x.beginPath();x.rect(-20,y,1440,40);x.fillStyle='#a8683a';x.fill();ln()}
 const col=['#ff5f9e','#ffcf3a','#6cc04a','#ff8a3c','#7d6be0','#4fb6e8'];let n=0;for(const y of[640,1040])for(let i=0;i<7;i++){const X=40+i*200;x.beginPath();x.roundRect(X,y-220,150,220,26);x.fillStyle='rgba(255,255,255,.55)';x.fill();x.save();x.clip();for(let a=0;a<16;a++){x.beginPath();x.arc(X+22+(a%4)*36,y-20-Math.floor(a/4)*36,19,0,7);x.fillStyle=col[(a*5+i+n)%6];x.fill()}x.restore();x.beginPath();x.roundRect(X,y-220,150,220,26);ln();x.beginPath();x.roundRect(X-8,y-250,166,42,14);x.fillStyle=col[(i+n)%6];x.fill();ln();n++}
 x.fillStyle='#f7dcae';x.fillRect(0,1500,1400,800);x.beginPath();x.rect(-20,1480,1440,70);x.fillStyle='#d98a4a';x.fill();ln();
 const gx=1130;x.beginPath();x.roundRect(gx-130,1210,260,280,24);x.fillStyle='#e2483b';x.fill();ln(12);x.beginPath();x.arc(gx,1060,185,0,7);x.fillStyle='#eafaff';x.fill();x.save();x.clip();for(let a=0;a<60;a++){x.beginPath();x.arc(gx-170+(a%9)*42+(Math.floor(a/9)%2)*20,1225-Math.floor(a/9)*38,23,0,7);x.fillStyle=col[(a*7)%6];x.fill()}x.restore();x.beginPath();x.arc(gx,1060,185,0,7);ln(12);x.beginPath();x.roundRect(gx-90,850,180,50,20);x.fillStyle='#e2483b';x.fill();ln(12);x.beginPath();x.arc(gx,1330,44,0,7);x.fillStyle='#ffd454';x.fill();ln();return c}

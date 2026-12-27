import * as THREE from 'three';import {scene,cam,B,Z,load,tex,loadAll,initEnv,qplane} from './scene.js';import {draw,cv as gcv,post,R} from './gl.js';import {lerp,clamp,ss,eo,noise1} from './lib.js';
const D=await(await fetch('tl.json')).json(),S=D.SEG,W=1080,H=1920;export const DUR=D.TOT;export const cv=document.createElement('canvas');cv.width=W;cv.height=H;const x=cv.getContext('2d');
for(const n of['s1','s2','s3','s4','s5','s6','s7','s8','s9','s10','s11','s12','s13'])await load(n);initEnv(R);
const U=post.uniforms,A=n=>S[n][0],E=n=>S[n][1],wd=s=>D.words.find(w=>w[0].toLowerCase().startsWith(s))[1];
const bm=(t,o={})=>new THREE.MeshBasicMaterial({map:t,transparent:true,...o}),lm=(t,o={})=>new THREE.MeshStandardMaterial({map:t,transparent:true,roughness:.8,polygonOffset:true,polygonOffsetFactor:-2,...o});
// ---- sobre: sello y tachon
function stq(q,s=1){const ex=q[1].clone().sub(q[0]),ey=q[0].clone().sub(q[3]),L=ex.length();const c=q[0].clone().addScaledVector(ex,.5).addScaledVector(ey,-.275);const u=ex.clone().normalize(),v=ey.clone().normalize(),a=.087;const d1=u.clone().multiplyScalar(Math.cos(a)).addScaledVector(v,Math.sin(a)).multiplyScalar(L*.235*s),d2=u.clone().multiplyScalar(-Math.sin(a)).addScaledVector(v,Math.cos(a)).multiplyScalar(L*.235*.3*s);return[c.clone().sub(d1).add(d2),c.clone().add(d1).add(d2),c.clone().add(d1).sub(d2),c.clone().sub(d1).sub(d2)]}
const eq=Z.s1.Q.env,sq=stq(eq),stampP=qplane(sq,lm(tex('stamp')));Z.s1.g.add(stampP);const scrM=lm(tex('scr01')),scrP=qplane(sq,scrM,[.045,.2,.555,.86],.007);Z.s1.g.add(scrP);scrM.depthWrite=false;stampP.material.depthWrite=false;stampP.renderOrder=1;scrP.renderOrder=2;for(let i=1;i<13;i++)tex('scr'+String(i).padStart(2,'0'));
const envC=eq[0].clone().add(eq[2]).multiplyScalar(.5),stC=sq[0].clone().add(sq[2]).multiplyScalar(.5),envN=stampP.userData.n.clone();
const stp=Z.s1.A.stamper,st0=stp.position.clone();
// ---- calendario
const cq=Z.s6.Q.cal,calM=()=>new THREE.MeshStandardMaterial({roughness:.75,side:THREE.DoubleSide,map:tex('cal_DAY1')});for(const s of D.SEQ)tex('cal_'+s[1].join(''));
const half=(top,m,o)=>{const p=qplane(cq,m,top?[0,0,1,.5]:[0,.5,1,1],o);const u=p.geometry.attributes.uv;u.array.set(top?[0,1,1,1,1,.5,0,.5]:[0,.5,1,.5,1,0,0,0]);return p};
const cT=half(1,calM(),.006),cB=half(0,calM(),.006),fl=new THREE.Group(),fT=half(1,calM(),0),fB=half(0,calM(),0);const mid=cq[0].clone().add(cq[1]).add(cq[2]).add(cq[3]).multiplyScalar(.25),calN=cT.userData.n.clone(),calX=cq[1].clone().sub(cq[0]).normalize();for(const m of[fT,fB])m.geometry.translate(-mid.x,-mid.y,-mid.z);fl.position.copy(mid).addScaledVector(calN,.012);fl.add(fT,fB);Z.s6.g.add(cT,cB,fl);
function cal(t){let j=0;D.SEQ.forEach((s,i)=>{if(s[0]<=t)j=i});const k=i=>tex('cal_'+D.SEQ[Math.max(0,i)][1].join(''));const last=j===D.SEQ.length-1,d=last?.32:(j<13?.105:.145),p=j?clamp((t-D.SEQ[j][0])/d):1;cT.material.map=k(j);cB.material.map=p<1?k(j-1):k(j);fl.visible=p<1;fT.visible=p<.5;fB.visible=!fT.visible;fT.material.map=k(j-1);fB.material.map=k(j);fl.quaternion.setFromAxisAngle(calX,p<.5?Math.PI*p:-Math.PI*(1-p))}
// ---- moviles
const c0=i=>'chat'+String(i).padStart(2,'0');for(let i=0;i<=D.L;i++)tex(c0(i));tex('chatcur');
const p6=qplane(Z.s6.Q.scr,bm(tex('chat00'),{color:new THREE.Color(.8,.8,.82)}));Z.s6.g.add(p6);const p10=qplane(Z.s10.Q.scr,bm(tex('chat00'),{color:new THREE.Color(.82,.82,.84)}));Z.s10.g.add(p10);
const typ=t=>{const tb=A('b2')-.02,te=A('b3')-.04;let n=0;if(t>tb)n=Math.min(D.L,Math.floor((t-tb)/1.35*D.L));if(t>te)n=Math.max(0,Math.floor(D.L*(1-(t-te)/.85)));p10.material.map=n?tex(c0(n)):tex((t*1.9%1)<.55?'chatcur':'chat00')};
const pr=new THREE.Group();for(const s of[-1,1]){const o=new THREE.Object3D();const m=new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(.95,0,s*-.42,'ZYX'));const O=[s*1.32+s*.08-s*.17,.22,.76];const q=[[-1,1],[1,1],[1,-1],[-1,-1]].map(([a,b])=>{const v=new THREE.Vector3(a*.37,b*.78,.0375).multiplyScalar(.23).applyMatrix4(m);return B(v.x+O[0],v.y+O[1],v.z+O[2])});Z.s11.g.add(qplane(q,bm(tex('chat00'),{color:new THREE.Color(.95,.95,.98)}),[0,0,1,1],.002))}
const spr=(t,w,h)=>{const s=new THREE.Sprite(new THREE.SpriteMaterial({map:t,transparent:true,depthTest:false,color:new THREE.Color(.9,.9,.9)}));s.scale.set(w,h,1);s.center.set(.5,0);Z.s11.g.add(s);return s};
const thL=spr(tex('thL'),.92,.434),thR=spr(tex('thR'),.92,.434);thL.position.copy(B(-1.24,.6,1.72));thR.position.copy(B(1.24,.6,1.72));
const ty=[-1,1].map(s=>{const c=document.createElement('canvas');c.width=300;c.height=220;const T=new THREE.CanvasTexture(c);T.colorSpace=THREE.SRGBColorSpace;const o=spr(T,.62,.455);o.position.copy(B(s*1.24,.6,1.66));o.userData={c,T,s};return o});
function typing(o,t,k){o.visible=k>.01;if(!o.visible)return;const{c,T}=o.userData,q=c.getContext('2d');q.clearRect(0,0,300,220);q.fillStyle='#fff';q.beginPath();q.roundRect(10,10,280,140,64);q.fill();q.beginPath();q.moveTo(125,140);q.lineTo(175,140);q.lineTo(150,205);q.fill();for(let i=0;i<3;i++){const a=.5+.5*Math.sin(t*8-i*.9),g=170-90*a;q.fillStyle=`rgb(${g},${g},${g+12})`;q.beginPath();q.arc(85+i*65,80-6*a,15+4*a,0,7);q.fill()}T.needsUpdate=true;o.scale.set(.62*k,.455*k,1)}
// ---- carta: revelado por filas
const hu={pr:{value:new THREE.Vector3()}},hM=lm(tex('hand'));hM.onBeforeCompile=s=>{s.uniforms.pr=hu.pr;s.fragmentShader='uniform vec3 pr;\n'+s.fragmentShader.replace('#include <map_fragment>',`#include <map_fragment>
 float Y=(1.-vMapUv.y)*1600.,X=vMapUv.x*1200.;float e=Y<680.?pr.x:(Y<980.?pr.y:pr.z);diffuseColor.a*=clamp((e-X)/12.,0.,1.);`)};
const hq=Z.s12.Q.sheet;Z.s12.g.add(qplane(hq,hM,[0,0,1,1],.006));const pen=Z.s12.A.pen,pen0=pen.position.clone(),penQ=pen.quaternion.clone();
const sheetP=(X,Y)=>{const u=X/1200,v=Y/1600;return hq[0].clone().lerp(hq[1],u).lerp(hq[3].clone().lerp(hq[2],u),v)};
function write(t){const a=A('r1')-.05,b=A('r2')-.05,k=[(t-a)/.75,(t-b)/.62,(t-b-.62)/.42].map(v=>clamp(v));const e=k.map((p,i)=>p<=0?-50:D.EXT[i][0]-20+(D.EXT[i][1]-D.EXT[i][0]+60)*p);hu.pr.value.set(...e);
 let r=t<a?-1:k[0]<1?0:t<b?.5:k[1]<1?1:k[2]<1?2:3;const i=r===.5?0:Math.min(2,Math.max(0,Math.floor(r)));const act=k[i]>0&&k[i]<1;const Y=[545,845,1145][i]+(act?34*Math.sin(t*38)+16*Math.sin(t*61):0);const p=sheetP(Math.max(e[i],D.EXT[i][0]-20)+8,Y);if(r===-1){const m=ss(a-.6,a,t);p.lerpVectors(pen0,p,m)}
 const dir=new THREE.Vector3(.62,.62,.48).normalize();pen.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),dir);p.addScaledVector(dir,.605);p.y+=act?0:.05;pen.position.copy(p);if(r===-1){const m=ss(a-.6,a,t);pen.quaternion.slerpQuaternions(penQ,pen.quaternion.clone(),m)}}
// ---- papeles
const papers=Object.keys(Z.s9.A).filter(k=>/^p\d/.test(k)).sort().map(k=>{const o=Z.s9.A[k];o.userData.p=o.position.clone();return o});
function pile(t){const a=A('p1')-.1,T=5.0;papers.forEach((o,i)=>{const t1=a+T*Math.pow((i+.5)/62,.8),u=clamp((t-t1+.28)/.28);o.visible=u>0;o.position.copy(o.userData.p);o.position.y+=(1-u*u)*1.1;o.rotation.z=(1-u)*.25*Math.sin(i*7);o.rotation.y=(1-u)*.5*Math.sin(i*3)});return Math.pow(clamp((t-a)/T),1.25)}
// ---- polvo y hojas
const dg=new THREE.BufferGeometry(),dn=160,dp=new Float32Array(dn*3);for(let i=0;i<dn;i++){dp[i*3]=(Math.sin(i*91.7)*.5)*5;dp[i*3+1]=(i*.6180%1)*4;dp[i*3+2]=Math.cos(i*47.3)*2.6-.3}dg.setAttribute('position',new THREE.BufferAttribute(dp,3));
const dc=document.createElement('canvas');dc.width=dc.height=32;{const q=dc.getContext('2d'),g=q.createRadialGradient(16,16,0,16,16,16);g.addColorStop(0,'rgba(255,220,160,1)');g.addColorStop(1,'rgba(255,200,120,0)');q.fillStyle=g;q.fillRect(0,0,32,32)}
const dust=new THREE.Points(dg,new THREE.PointsMaterial({size:.022,map:new THREE.CanvasTexture(dc),transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,opacity:.55}));scene.add(dust);
const lvs=[];for(let i=0;i<16;i++){const m=new THREE.Mesh(new THREE.PlaneGeometry(.11,.07),new THREE.MeshStandardMaterial({color:['#c85a10','#d98a1c','#a8380c'][i%3],side:THREE.DoubleSide}));Z.s2.g.add(m);lvs.push(m)}
const smoke=[];for(let i=0;i<14;i++){const s=new THREE.Sprite(new THREE.SpriteMaterial({map:new THREE.CanvasTexture(dc),transparent:true,depthWrite:false,color:'#a9b4c4',opacity:.3}));Z.s10.g.add(s);smoke.push(s)}
await loadAll();
// ---- utilidades de plano
const fil=new THREE.PointLight('#ffd2a0',0,0,2);fil.position.copy(B(.6,3.6,2.2));scene.add(fil);const NI={s4:[.72,.45],s10:[1,.42],s11:[.7,.42],s7:[1,.8]};
let zs=null;const use=n=>{zs=Z[n];zs.g.visible=true;fil.intensity=0;const q=NI[n]||[1,.85];for(const l of zs.L)l.intensity=l.userData.i*(l.isSpotLight?q[0]:1);zs.h.intensity=zs.h.userData.i*q[1];dust.visible=n!=='s2'&&n!=='s3'};
function look(p,q,t,fov=45,sh=1,roll=0){cam.position.copy(B(...p));cam.position.x+=.010*sh*noise1(t*1.1,1);cam.position.y+=.011*sh*noise1(t*1.3,4);const T=B(...q);T.x+=.012*sh*noise1(t*.9,7);T.y+=.012*sh*noise1(t,9);cam.lookAt(T);cam.rotateZ(roll+.005*sh*noise1(t*.7,2));cam.fov=fov}
const mixp=(a,b,k)=>a.map((v,i)=>lerp(v,b[i],k)),hit=(t,t0,d=.35)=>t<t0?0:Math.exp(-(t-t0)/d*3),shake=(k,t)=>{cam.position.x+=k*.03*Math.sin(t*71);cam.position.y+=k*.035*Math.sin(t*83+1);cam.rotateZ(k*.02*Math.sin(t*64))};
const doll=(a,i,t,{turn=0,nod=0,hop=0,sway=1}={})=>{const o=a['doll'+i],h=a['head'+i];if(!o.userData.p){o.userData.p=o.position.clone();o.userData.q=o.quaternion.clone()}o.position.copy(o.userData.p);o.quaternion.copy(o.userData.q);o.position.y+=hop;o.rotateZ(.022*sway*Math.sin(t*2.1+i*2));h.rotation.set(nod,turn+.05*sway*Math.sin(t*1.3+i),0)};
const dim=(k)=>{for(const l of zs.L)l.intensity=l.userData.i*k;zs.h.intensity=zs.h.userData.i*k};
const G=.10;
const P=[
[0,(t,p)=>{use('s1');sello(t);look(mixp([.30,-3.75,1.75],[.05,-2.85,1.2],eo(p*.9)),[0,.42,.40],t,46);}],
[wd('and')-G,(t,p)=>{use('s1');sello(t);look(mixp([-1.15,-2.35,.72],[-.65,-2.45,.66],p),[-.02,.42,.45],t,48,1,.05)}],
[A('h2')-G,(t,p)=>{use('s1');sello(t);look(mixp([.35,-3.0,1.35],[0,-2.6,1.0],p),[0,.42,.46],t,46);const k=hit(t,D.ST+.10,.35);shake(k*1.2,t);U.ab.value=.012*k;U.red.value=.18*k}],
[A('f1')-G,(t,p)=>{use('s2');banco(t);look(mixp([-1.1,-4.9,1.0],[-.35,-4.3,1.05],p),[0,0,1.05],t,42)}],
[A('f2')-G,(t,p)=>{use('s2');banco(t);look(mixp([1.35,-2.1,1.5],[.75,-2.0,1.45],p),[-.02,0,1.18],t,44,1,-.03)}],
[A('m1')-.15,(t,p)=>{use('s3');doll(Z.s3.A,1,t,{turn:.1,nod:.08});doll(Z.s3.A,2,t,{turn:-.15,nod:.08});look(mixp([-.35,-5.4,1.0],[.25,-4.6,1.05],eo(p)),[.27,.2,.95],t,48)}],
[A('m2')-.18,(t,p)=>{use('s4');Z.s4.A.mobile.rotation.y=t*1.1;doll(Z.s4.A,1,t,{turn:.12,nod:.16});look(mixp([-.6,-4.6,2.3],[-.05,-4.0,1.9],eo(p)),[.08,.4,1.02],t,50)}],
[A('m3')-.2,(t,p)=>{use('s5');doll(Z.s5.A,1,t,{sway:.3});doll(Z.s5.A,2,t,{turn:-.15,nod:.10});look(mixp([1.3,-4.2,1.8],[.45,-3.8,1.5],eo(p)),[.12,.2,.95],t,50)}],
[A('y1')-.2,(t,p)=>{use('s6');cal(t);look(mixp([-.55,-1.7,1.75],[-.2,-1.35,1.55],p),[.0,-.08,1.0],t,40,1,.04)}],
[wd('became')-G,(t,p)=>{use('s6');cal(t);look(mixp([.45,-2.6,1.6],[.15,-2.3,1.55],p),[0,.5,1.46],t,52)}],
[A('y2')-.12,(t,p)=>{use('s6');cal(t);look(mixp([-.5,-2.6,1.35],[0,-2.2,1.5],eo(p)),[0,.55,1.52],t,52,1,-.02);const k=hit(t,D.SEQ.at(-1)[0]+.15,.4);shake(k*.7,t)}],
[A('n1')-.25,(t,p)=>{use('s7');doll(Z.s7.A,1,t,{turn:.5*Math.sin(t*1.5)});look(mixp([.0,-3.4,.75],[.0,-1.7,1.5],p),[0,3,1.5],t,66)}],
[wd('because')-G,(t,p)=>{use('s7');doll(Z.s7.A,1,t,{turn:-.35+.5*p,nod:.12});for(const l of Z.s7.L)if(l.isSpotLight)l.intensity=l.position.z<-10?0:l.userData.i*.6;fil.intensity=2.2;look(mixp([1.12,3.35,1.25],[1.0,3.05,1.3],p),[-.16,1.4,1.28],t,43)}],
[A('n2')-.15,(t,p)=>{use('s8');caj(t);look(mixp([.45,-3.2,2.5],[.2,-3.0,3.0],ss(0,.8,p)),[0,-.3,2.2],t,46);shake(.4*hit(t,A('n2')+.75,.2),t)}],
[wd('ashamed')-G,(t,p)=>{use('s8');caj(t);look(mixp([.15,-3.0,3.35],[-.1,-2.6,3.3],p),[0,-.35,2.4],t,46,1,.04)}],
[A('p1')-.2,(t,p)=>{use('s9');const k=pile(t);doll(Z.s9.A,1,t,{nod:-.35*k,turn:.1});look([lerp(-1.1,-.6,p),lerp(-3.4,-3.9,p),lerp(.75,1.3,p)],[-.02,.3,lerp(.45,1.1,k)],t,54)}],
[A('p2')-.12,(t,p)=>{use('s9');const k=pile(t);doll(Z.s9.A,1,t,{nod:-.5,turn:.1});look(mixp([-.95,-2.3,.34],[-.8,-2.45,.30],p),[.02,.3,lerp(1.15,1.28,p)],t,64,1,.05)}],
[A('b1')-.25,(t,p)=>{use('s10');vela(t);typ(t);look(mixp([.45,-3.5,2.2],[.05,-3.1,2.0],p),[.06,.1,1.72],t,47)}],
[A('b2')-.15,(t,p)=>{use('s10');vela(t);typ(t);look(mixp([-.72,-1.75,1.30],[-.55,-1.55,1.28],p),[-.32,.1,1.31],t,45,1,.05)}],
[A('b3')-.12,(t,p)=>{use('s10');vela(t);typ(t);look(mixp([-.12,-1.6,1.38],[-.25,-1.45,1.34],p),[-.32,.1,1.31],t,46)}],
[A('b3')+.62,(t,p)=>{use('s10');vela(t);typ(t);look(mixp([.85,-1.55,1.85],[.7,-1.45,1.9],p),[.40,.05,1.78],t,46,1,-.04)}],
[A('t1')-.2,(t,p,d)=>{use('s11');casa(t,-1,d);look(mixp([-.75,-2.9,1.35],[-1.05,-2.5,1.4],p),[-1.24,.5,1.42],t,48)}],
[A('t2')-.15,(t,p,d)=>{use('s11');casa(t,1,d);look(mixp([.75,-2.9,1.35],[1.05,-2.5,1.4],p),[1.24,.5,1.42],t,48)}],
[A('w1')-.2,(t,p,d)=>{use('s11');casa(t,0,d);look(mixp([-1.5,-10.6,2.3],[.9,-10.4,2.0],ss(0,1,p)),[0,.5,1.7],t,46)}],
[A('w2')-.15,(t,p,d)=>{use('s11');casa(t,0,d+3);look(mixp([.3,-9.2,1.7],[0,-8.0,1.55],p),[0,.5,1.55],t,50)}],
[A('e1')-.25,(t,p)=>{use('s12');write(t);look(mixp([.75,-2.3,1.4],[.3,-1.9,1.9],p),[.05,-.15,.0],t,48,1,-.05)}],
[A('e2')-.12,(t,p)=>{use('s12');write(t);look(mixp([-.2,-1.55,1.95],[-.05,-1.25,1.9],p),[.0,-.05,.0],t,46)}],
[A('r1')-.15,(t,p)=>{use('s12');write(t);look(mixp([-.25,-1.35,1.55],[-.05,-1.25,1.62],p),[.02,.06,0],t,50,1,.04)}],
[A('r2')-.15,(t,p)=>{use('s12');write(t);look(mixp([.15,-1.45,1.65],[.0,-1.45,1.85],p),[.02,-.06,0],t,50)}],
[A('d1')-.25,(t,p)=>{use('s13');look(mixp([-1.1,-2.6,1.5],[-.5,-2.5,1.2],p),[0,.42,.42],t,46)}],
[A('d2')-.12,(t,p)=>{use('s13');look(mixp([.75,-2.5,.95],[.3,-2.4,.85],p),[0,.42,.45],t,48,1,-.04)}],
[A('u1')-.12,(t,p)=>{use('s13');look(mixp([0,-2.9,1.1],[0,-2.4,.85],eo(p)),[0,.42,.46],t,46);dim(1+.25*eo(p*2))}],
[A('s1')-.25,(t,p)=>{use('s1');sello(t);const k=clamp((t-A('s1')-.02)/.62);scrP.visible=k>0;if(k>0)scrM.map=tex('scr'+String(Math.max(1,Math.ceil(k*12))).padStart(2,'0'));look(mixp([.4,-2.7,1.15],[.05,-2.35,.95],eo(p)),[0,.42,.50],t,48,1,.03)}],
[A('s2')-.12,(t,p)=>{use('s1');sello(t);scrP.visible=true;scrM.map=tex('scr12');look(mixp([.05,-2.5,1.0],[.30,-3.75,1.75],ss(0,1,p)),[0,.42,.42],t,46)}],
];
function sello(t){const T=D.ST+.10;stampP.visible=t>T;scrP.visible=false;stp.position.copy(st0);stp.quaternion.identity();const a=T-.62;if(t>a&&t<T+.55){const tgt=stC.clone().addScaledVector(envN,.0),pre=stC.clone().addScaledVector(envN,.75).add(new THREE.Vector3(0,.15,0));let q=1;if(t<T-.14){const k=ss(a,T-.14,t);stp.position.lerpVectors(st0,pre,k);stp.position.y+=.5*Math.sin(k*Math.PI);q=k}else if(t<T){const k=(t-T+.14)/.14;stp.position.lerpVectors(pre,tgt,k*k)}else{const k=eo((t-T-.06)/.5);stp.position.lerpVectors(tgt,new THREE.Vector3(st0.x-1.2,st0.y+.6,st0.z+1.4),k)}stp.quaternion.slerpQuaternions(new THREE.Quaternion(),new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0,1,0),envN),q)}else if(t>=T+.55)stp.position.set(0,-9,0)}
function banco(t){doll(Z.s2.A,1,t,{turn:.30+.1*Math.sin(t*2),hop:.02*Math.abs(Math.sin(t*4))});doll(Z.s2.A,2,t,{turn:-.30+.1*Math.sin(t*2.3),hop:.02*Math.abs(Math.sin(t*4+1))});lvs.forEach((m,i)=>{const u=((t*.28+i*.37)%1);m.position.set(Math.sin(i*5.1)*2+.4*Math.sin(t*1.7+i),3.0-3.0*u,-1.25+Math.cos(i*3.3)*.7);m.rotation.set(t*2+i,t*1.4+i*2,i)})}
function caj(t){const k=ss(A('n2')-.12,A('n2')+.75,t);const o=Z.s8.A.drawer;o.userData.z??=o.position.z;o.position.z=o.userData.z+k*1.15;for(const l of Z.s8.L)if(l.isPointLight){l.intensity=2.2*k;l.position.set(0,2.75,k*.75)}}
function vela(t){const T=A('b3')+.95,on=t<T;Z.s10.A.flame.visible=on;const f=1+.12*Math.sin(t*17)*Math.sin(t*7.3);Z.s10.A.flame.scale.set(1,on?f:1,1);for(const l of Z.s10.L)l.intensity=l.isPointLight?(on?l.userData.i*f:0):l.userData.i*(on?1:.75);smoke.forEach((s,i)=>{const a=t-T-i*.045;s.visible=a>0&&a<1.5;s.position.copy(B(.52+.05*Math.sin(a*4+i)*a,.02,1.95+a*.42));s.scale.setScalar(.05+.13*a);s.material.opacity=.30*Math.max(0,1-a/1.4)})}
function casa(t,m,d){doll(Z.s11.A,1,t,{nod:.16+.05*Math.sin(t*1.7),turn:.1});doll(Z.s11.A,2,t,{nod:.16+.05*Math.sin(t*1.5+1),turn:-.1});thL.visible=m<0;thR.visible=m>0;const k=eo((d-.12)/.3);for(const s of[thL,thR])s.scale.set(.92*k,.434*k,1);ty.forEach((o,i)=>{const ph=(d+(i?1.35:0))%2.7;typing(o,t,m?0:Math.min(eo((ph-.25)/.25),1-eo((ph-1.75)/.2)))})}
export const cuts=P.map(q=>Math.round(q[0]*30)/30);
function shot(t){let i=P.length-1;while(cuts[i]>t+1e-6)i--;const a=cuts[i],b=i+1<P.length?cuts[i+1]:DUR;for(const z of Object.values(Z))z.g.visible=false;U.red.value=0;U.dark.value=0;U.ab.value=.0;U.exp.value=EXP[0];U.bl.value=.6;P[i][1](t,(t-a)/(b-a),t-a);for(let j=0;j<dn;j++){dg.attributes.position.array[j*3+1]=((j*.6180%1)*4+t*.05)%4}dg.attributes.position.needsUpdate=true;cam.updateProjectionMatrix();return i}
export const EXP=[1.0];
// ---- subtitulos (estilo ascensor)
const KEY=/^(friend|years|never|sent|fight|wrong|move|baby|sick|unanswered|month|silent|forgot|ashamed|bigger|perfect|birthday|delete|angry|empty|first|one|reason|you|deliver|address|do|them|why)[.,]*$/i;
const lines=[];{let cur=[];const wdt=w=>{x.font='800 66px Figtree';return x.measureText(w).width};D.words.forEach((w,i)=>{cur.push({w:w[0],a:w[1],b:w[2],s:w[3]});const nx=D.words[i+1];const wide=cur.reduce((s,q)=>s+wdt(q.w)+18,0);if(!nx||nx[3]!==w[3]||wide+wdt(nx[0])>800){lines.push(cur);cur=[]}});for(const l of lines)l.forEach((q,i)=>q.k=KEY.test(q.w)&&(i===l.length-1||/unanswered|ashamed|bigger|perfect|never/i.test(q.w))&&!(l.length>1&&/^you$/i.test(q.w)))}
function captions(t){const L=lines.findLast(l=>l[0].a-.04<=t);if(!L)return;const nx=lines[lines.indexOf(L)+1],end=Math.min(L.at(-1).b+.45,nx?nx[0].a-.04:DUR);if(t>end)return;x.save();x.textBaseline='alphabetic';const y=332,sp=18;x.font='800 66px Figtree';const ps=L.map((w,i)=>({...w,on:t>=w.a-.04,p:t<=.05?1:clamp((t-w.a+.04)/.12),act:t>=w.a-.04&&(i===L.length-1||t<L[i+1].a-.04),W:x.measureText(w.w).width}));let X=540-(ps.reduce((s,q)=>s+q.W+sp,-sp))/2;
 for(const q of ps){if(q.on){x.globalAlpha=q.p;const dy=(1-eo(q.p))*14;if(q.k){x.fillStyle='#c3170f';x.shadowColor='rgba(0,0,0,.6)';x.shadowBlur=18;x.beginPath();x.roundRect(X-14,y-60+dy,q.W+28,82,11);x.fill();x.shadowBlur=0}else{x.shadowColor='rgba(0,0,0,.85)';x.shadowBlur=14;x.strokeStyle='rgba(6,7,10,.8)';x.lineWidth=11;x.lineJoin='round';x.strokeText(q.w,X,y+dy)}x.shadowBlur=q.k?0:10;x.fillStyle=q.act||q.k?'#fff':'rgba(226,230,234,.85)';x.fillText(q.w,X,y+dy);x.shadowBlur=0}X+=q.W+sp}x.restore()}
function title(t){if(t>2.35)return;const k=1-ss(2.2,2.35,t);x.save();x.globalAlpha=k;x.textAlign='center';[['THE MESSAGE','rgba(6,6,8,.90)'],['YOU NEVER SENT','#c3170f']].forEach(([s,c],i)=>{x.font='800 82px Figtree';const w=x.measureText(s).width,y=1330+i*122;x.fillStyle=c;x.beginPath();x.roundRect(540-w/2-28,y-80,w+56,110,14);x.fill();x.fillStyle='#fff';x.fillText(s,540,y)});x.restore()}
let lastI=-1;const DYN=new Set(['s1','s2','s4','s8','s9','s12','s6']);export function frame(t){const i=shot(t);const nm=Object.keys(Z).find(k=>Z[k]===zs);R.shadowMap.autoUpdate=DYN.has(nm);if(i!==lastI)R.shadowMap.needsUpdate=true;lastI=i;draw(t);x.drawImage(gcv,0,0);captions(t);title(t);return cv.toDataURL('image/jpeg',.93)}
export function cover(){shot(6.6);stp.position.set(0,-9,0);stampP.visible=true;look([.0,-4.15,1.75],[0,.42,.50],0,46,0);cam.updateProjectionMatrix();U.ab.value=U.red.value=0;draw(0);x.drawImage(gcv,0,0);const g=x.createLinearGradient(0,250,0,820);g.addColorStop(0,'rgba(8,5,3,.72)');g.addColorStop(.75,'rgba(8,5,3,.55)');g.addColorStop(1,'rgba(8,5,3,0)');x.fillStyle=g;x.fillRect(0,0,W,820);x.textAlign='center';x.fillStyle='#ffce54';x.font='800 150px Figtree';x.fillText('CASE 001',540,560);x.fillStyle='#fff';x.font='800 74px Figtree';x.fillText('The message',540,1330);const w=x.measureText('you never sent').width;x.fillStyle='#c3170f';x.beginPath();x.roundRect(540-w/2-28,1362,w+56,104,14);x.fill();x.fillStyle='#fff';x.fillText('you never sent',540,1438);x.textAlign='left';return cv.toDataURL('image/jpeg',.95)}

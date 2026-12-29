import * as THREE from 'three';import {scene,cam} from './scene.js';import {draw,cv as gcv,post,R as REN} from './gl.js';
import {RoomEnvironment} from './node_modules/three/examples/jsm/environments/RoomEnvironment.js';
import {V,lerp,clamp,ss,eo,rng,noise1,mesh,cap,ell,hand} from './lib.js';import {arroba2,ropa,mateo2d,OL as TIN,SK} from './puppet.js';import {persona,gota,patio,consultorio,crac,reloj,hoja} from './gente.js';import * as Q from './mundo.js';
const W=1080,H=1920;export const cv=document.createElement('canvas');cv.width=W;cv.height=H;const x=cv.getContext('2d');
await new FontFace('Anton','url(Anton-Regular.ttf)').load().then(f=>document.fonts.add(f));
const J=await(await fetch('words.json')).json(),words=J.w,DUR=J.T;export const A=i=>words[i].a;const U=post.uniforms;
scene.environment=new THREE.PMREMGenerator(REN).fromScene(new RoomEnvironment(),.04).texture;
// luces
const key=new THREE.DirectionalLight('#fff',1),rim=new THREE.DirectionalLight('#fff',1),hemi=new THREE.HemisphereLight('#fff','#a55',.3);scene.add(key,key.target,rim,rim.target,hemi);
key.castShadow=true;key.shadow.mapSize.set(1024,1024);Object.assign(key.shadow.camera,{left:-4,right:4,top:4,bottom:-4,near:.5,far:30});key.shadow.bias=-.002;key.shadow.normalBias=.04;key.shadow.radius=4;
function L(m,at=V(0,0,0)){const c={out:['#fff0d8',2.1,'#ffb469',1.6,'#ffe9cf','#8a4c35',.62,.30],in:['#fff0e2',2.0,'#ff5a4a',2.4,'#ff9f90','#7a1f22',.55,.26],aci:['#fff3dc',2.0,'#ccd630',2.2,'#ffb0a0','#6d7410',.6,.28],xr:['#dcebff',1.8,'#4aa0ff',2,'#8fb8ff','#201838',.35,.25]}[m];
 key.color.set(c[0]);key.intensity=c[1];rim.color.set(c[2]);rim.intensity=c[3];hemi.color.set(c[4]);hemi.groundColor.set(c[5]);hemi.intensity=c[6];scene.environmentIntensity=c[7];key.position.copy(at).add(V(-4,6,8));key.target.position.copy(at);rim.position.copy(at).add(V(5,3,-6));rim.target.position.copy(at)}
// objetos
const mini=new THREE.Group();scene.add(mini);const PW=2000,PH=3300,bc=document.createElement('canvas'),bx=bc.getContext('2d');const btex=new THREE.CanvasTexture(bc);btex.colorSpace=THREE.SRGBColorSpace;btex.generateMipmaps=false;btex.minFilter=THREE.LinearFilter;btex.premultiplyAlpha=true;
const board=new THREE.Mesh(new THREE.PlaneGeometry(PW/400,PH/400),new THREE.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{t:{value:btex},c:{value:new THREE.Vector3(1,1,1)}},blending:THREE.CustomBlending,blendSrc:THREE.OneFactor,blendDst:THREE.OneMinusSrcAlphaFactor,blendSrcAlpha:THREE.ZeroFactor,blendDstAlpha:THREE.OneMinusSrcAlphaFactor,vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'varying vec2 u;uniform sampler2D t;uniform vec3 c;void main(){vec4 q=texture2D(t,u);gl_FragColor=vec4(q.rgb*c,q.a);}'}));board.geometry.translate(0,-(PH/2-1005)/400,0);board.renderOrder=2;scene.add(board);
let res=.6,pose={},gira=0;function pinta(){const w=Math.round(PW*res),h=Math.round(PH*res);if(bc.width!==w){bc.width=w;bc.height=h;btex.dispose()}bx.setTransform(1,0,0,1,0,0);bx.clearRect(0,0,w,h);bx.setTransform(res,0,0,res,200*res,100*res);mateo2d(bx,pose);btex.needsUpdate=true}
const bub=new THREE.Mesh(new THREE.SphereGeometry(2.95,64,48),Q.glassM(1));bub.position.y=-1.85;mini.add(bub);


const FP=patio(),FC=consultorio();
// ---- articulacion por dentro
const osM=new THREE.MeshPhysicalMaterial({vertexColors:true,roughness:.42,clearcoat:.35,clearcoatRoughness:.35,envMapIntensity:.8});
const por=(a,b)=>(x,y,z)=>.018*Math.sin(x*9+y*5)*Math.sin(z*8-y*6)*clamp((Math.abs(y)-1)*.8);
const HB='#ead9b4',HC='#d9edf6';
const arriba=mesh([cap([0,5.6,0],[0,1.9,0],.98,1.12,HB,.3),ell([0,1.15,0],[1.62,.95,1.15],HC,.5),ell([-.75,1.05,.1],[.80,.72,.95],HC,.4),ell([.75,1.05,.1],[.80,.72,.95],HC,.4),ell([0,-.28,.1],[2.3,.80,1.9],HC,.18,true)],.075,osM,por());
const abajo=mesh([cap([0,-5.6,0],[0,-1.9,0],.95,1.08,HB,.3),ell([-.62,-.92,0],[1.0,.90,1.15],HC,.42),ell([.62,-.92,0],[1.0,.90,1.15],HC,.42)],.075,osM,por());
const pared=new THREE.Mesh(new THREE.PlaneGeometry(18,26,300,430),Q.flesh(3,{a:[.50,.09,.12],b:[.95,.47,.44]}));pared.frustumCulled=false;pared.position.z=-3.0;
const liga=new THREE.Group();{const lm=new THREE.MeshPhysicalMaterial({color:'#ffd0bf',roughness:.35,clearcoat:.5,emissive:'#c05a4a',emissiveIntensity:.18});const R=rng(5);for(const s of[-1,1])for(let i=0;i<9;i++){const z=.7-i*.24,b=1.72+.16*R();liga.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([V(s*(b-.25),2.1,z),V(s*b,1.1,z+.05),V(s*(b+.12+.1*R()),0,z),V(s*b,-1.1,z+.04),V(s*(b-.25),-2.1,z)]),30,.07+.05*R(),8),lm))}}
// burbuja grande (cristal + brillo)
const bur=new THREE.Group();{const a=new THREE.Mesh(new THREE.SphereGeometry(1,72,52),new THREE.MeshPhysicalMaterial({color:'#bfeaff',roughness:.02,transparent:true,opacity:.20,clearcoat:1,envMapIntensity:2.2,emissive:'#4ab8ff',emissiveIntensity:.18,depthWrite:false})),b=new THREE.Mesh(new THREE.SphereGeometry(1.004,72,52),Q.glassM(1.9,[.75,1.05,1.35]));a.renderOrder=4;b.renderOrder=5;bur.add(a,b)}
const liq=new THREE.InstancedMesh(new THREE.SphereGeometry(1,18,14),Q.glassM(1.5,[.8,1.1,1.3]),60);liq.frustumCulled=false;liq.renderOrder=1;const O3=new THREE.Object3D(),rk=rng(21),rd=[...Array(60)].map(()=>[rk(),rk(),rk(),rk(),rk()]);
function gotas(n,fn){liq.visible=true;for(let i=0;i<60;i++){const p=i<n?fn(i):null;if(p){O3.position.set(p[0],p[1],p[2]);O3.scale.setScalar(Math.max(.0001,p[3]))}else O3.scale.setScalar(.0001);O3.updateMatrix();liq.setMatrixAt(i,O3.matrix)}liq.instanceMatrix.needsUpdate=true}
// ---- mano en rayos X: carne fantasma + huesos con las mismas articulaciones
const hueM=new THREE.MeshStandardMaterial({color:'#dff2ff',roughness:.45,emissive:'#79bfff',emissiveIntensity:.35});
function huesosDe(curl,spread,thumb){const p=[],J=[],c='#fff',H=(a,b,r)=>{const d=a.map((v,i)=>b[i]-v),A=a.map((v,i)=>v+d[i]*.10),B=a.map((v,i)=>v+d[i]*.90);p.push(cap(A,B,r*.62,r*.55,c,.0015),ell(A,[r,r*.85,r*.8],c,.004),ell(B,[r*.92,r*.8,r*.75],c,.004))};
 const mcp=[[.027,.088,0],[.0085,.095,-.003],[-.0105,.091,-.002],[-.0275,.081,.002]],len=[[.043,.026,.021],[.047,.030,.022],[.043,.028,.021],[.034,.020,.019]],sp=[.13,.02,-.09,-.22];
 mcp.forEach((m,i)=>{H([m[0]*.52,.020,0],m,.0066);let a=0,pt=m;const q=[m];for(let j=0;j<3;j++){a+=curl[i][j];const sx=Math.sin(sp[i]*spread),nx=[pt[0]+sx*len[i][j],pt[1]+Math.cos(a)*len[i][j]*Math.cos(sp[i]*spread),pt[2]+Math.sin(a)*len[i][j]];H(pt,nx,[.0062,.0053,.0045][j]);q.push(nx);pt=nx}J.push(q)});
 let a=thumb[0],b=[.027,.022,.008],d=[Math.sin(a),Math.cos(a),thumb[1]],pt=b;const l=[.036,.032,.024];for(let j=0;j<3;j++){const L=Math.hypot(...d),nx=pt.map((v,q)=>v+d[q]/L*l[j]);H(pt,nx,[.0068,.006,.005][j]);pt=nx;d=[Math.sin(a-=thumb[2]*(j+1)),Math.cos(a),d[2]*.8]}
 for(const[X,Y]of[[-.016,.008],[-.005,.011],[.007,.010],[.018,.008],[-.012,-.004],[0,-.003],[.012,-.004]])p.push(ell([X,Y,0],[.0062,.0060,.0055],c,.001));p.push(cap([-.013,-.014,0],[-.015,-.16,0],.0085,.008,c,.002),cap([.011,-.014,0],[.013,-.16,0],.0100,.009,c,.002));return{p,J}}
const CUR=[[.04,.07,.05],[.04,.07,.05],[.05,.08,.05],[.06,.09,.06]],PUL=[.72,.18,.10];
const fant=()=>{const m=Q.ghostM();return m};
const HX=new THREE.Group(),hd=hand({curl:CUR,spread:1.1,thumb:PUL,sleeve:null,cell:.0026,arm:.16}),hb=huesosDe(CUR,1.1,PUL);hd.traverse(o=>{if(o.isMesh)o.material=fant()});const hbm=mesh(hb.p,.0014,hueM);hbm.geometry.deleteAttribute('color');HX.add(hbm,hd);HX.scale.setScalar(15);const HX2=HX.clone();HX2.scale.set(-15,15,15);HX2.traverse(o=>{if(o.isMesh&&o.material===hueM){o.material=hueM.clone();o.material.side=THREE.DoubleSide}});
// dedos chuecos
const CH=new THREE.Group();{const g=[],h=[],c='#fff';g.push(ell([0,-.1,0],[.85,1.0,.30],c,.1),cap([0,-.9,0],[0,-3.2,0],.55,.62,c,.3));for(const[X,l,s,a0]of[[.70,.50,1,.30],[.24,.56,1,.08],[-.24,.53,1,-.10],[-.68,.44,1,-.34]]){let p=[X,.72,0];h.push(cap([X*.45,-.65,0],[X*.95,.58,0],.10,.10,c,.02),ell([X*.95,.62,0],[.15,.13,.12],c,.05));for(let j=0;j<4;j++){const a=a0*.4+s*(j%2?-1:1)*.85,q=[p[0]+Math.sin(a)*l*(1-.10*j),p[1]+Math.cos(a)*l*(1-.10*j),0];g.push(cap(p,q,.21-.02*j,.20-.02*j,c,.05));const u=[0,1].map(i=>q[i]-p[i]);h.push(cap([p[0]+u[0]*.14,p[1]+u[1]*.14,0],[q[0]-u[0]*.14,q[1]-u[1]*.14,0],.075,.07,c,.02),ell([p[0]+u[0]*.12,p[1]+u[1]*.12,0],[.12,.11,.1],c,.05),ell([q[0]-u[0]*.12,q[1]-u[1]*.12,0],[.115,.105,.1],c,.05));p=q}}
 {let p=[.70,-.45,0];for(let j=0;j<3;j++){const a=.95+(j%2?-.95:.35),q=[p[0]+Math.sin(a)*.46,p[1]+Math.cos(a)*.46,0];g.push(cap(p,q,.23,.21,c,.06));h.push(cap(p,q,.08,.08,c,.02),ell(q,[.12,.11,.1],c,.04));p=q}}
 h.push(cap([-.2,-1.0,0],[-.22,-3.2,0],.13,.13,c,.02),cap([.2,-1.0,0],[.22,-3.2,0],.14,.14,c,.02));for(let i=0;i<6;i++)h.push(ell([-.32+.32*(i%3),-.72-.2*(i>2),0],[.14,.12,.1],c,.02));const A=mesh(h,.03,hueM),B=mesh(g,.045,fant());A.geometry.deleteAttribute('color');CH.add(A,B)}
const foco=new THREE.Mesh(new THREE.SphereGeometry(.12,24,18),new THREE.MeshBasicMaterial({color:new THREE.Color(4.2,2.6,.25)}));
const all=[arriba,abajo,pared,liga,bur,liq,HX,HX2,CH,foco];all.forEach(o=>scene.add(o));bub.castShadow=false;bub.renderOrder=3;
let D2=null,OV=null;function reset(){for(const o of all)o.visible=false;mini.visible=true;bub.visible=true;bub.scale.setScalar(1.2);bub.position.set(0,-1.85,0);mini.position.set(0,0,0);mini.rotation.set(0,0,0);mini.scale.setScalar(1);D2=OV=null;gira=0;res=.6;pose={};board.visible=true;board.material.uniforms.c.value.set(1,.96,.95);
 for(const o of[HX,HX2,CH]){o.position.set(0,0,0);o.rotation.set(0,0,0)}
 board.renderOrder=2;U.red.value=U.dark.value=U.ab.value=0;U.exp.value=1;U.bl.value=.55;cam.fov=40;cam.up.set(0,1,0);scene.background=null;REN.setClearColor('#5a1c1e',1);pared.material.uniforms.fd.value=.05}
const look=(p,q,t,sh=1,roll=0)=>{cam.position.set(p[0]+.012*sh*noise1(t*1.3,1),p[1]+.012*sh*noise1(t*1.5,4),p[2]);cam.lookAt(q[0],q[1],q[2]);cam.rotateZ(roll+.006*sh*noise1(t*.9,2))};
const hit=(t,t0,d=.3)=>t<t0?0:Math.exp(-(t-t0)/d*3);const shake=(k,t)=>{cam.position.x+=k*.05*Math.sin(t*71);cam.position.y+=k*.05*Math.sin(t*83+1);cam.rotateZ(k*.02*Math.sin(t*64))};
const env=t=>{const i=Math.min(J.env.length-1,Math.max(0,Math.round(t*30)));return(J.env[i]*2+(J.env[i-1]||0)+(J.env[i+1]||0))/4};
const who=t=>{let w=null;for(const q of words)if(q.a-.04<=t)w=q;return w&&t<w.b+.08?w.s:null};
const mouth=t=>who(t)==='M'?clamp(env(t)*1.25):0;
const blink=t=>{const u=(t*.42+.3)%1;return u>.955?0:1};
const P=o=>{const t=Q.T.value;pose={lid:blink(t),smile:(o.ang??0)<-.25?-1:1,legs:true,wob:Math.sin(t*9),...o,open:o.open??mouth(t)}};

const mano=(cx,cy,s,f,rot=0)=>{x.save();x.translate(cx,cy);x.rotate(rot);x.scale(s,s);x.translate(-800,-905);const r=f(x);x.restore();return r};
const PE=(k,cx,cy,s,o={},rot=0)=>mano(cx,cy,s,q=>persona(q,k,{lid:blink(Q.T.value+k.length*.37),...o}),rot);
const MA=(cx,cy,s,o={},rot=0)=>{P({legs:false,wob:0,...o});return mano(cx,cy,s,q=>mateo2d(q,pose),rot)};
const sudor=(cx,cy,s,t,n=4)=>{for(let i=0;i<n;i++){const u=(t*1.1+i*.27)%1,l=i%2?1:-1;x.globalAlpha=clamp(4*(1-u))*clamp(u*8);gota(x,cx+l*(255+70*u+(i>1?38:0))*s,cy-(300-i*44)*s+430*u*u*s,.62*s+.12,l*-.25);x.globalAlpha=1}};
const vibra=(t,k=1)=>[k*6*Math.sin(t*61),k*4*Math.sin(t*73+1)];

function esc(B,z,X,Y,f){D2=()=>{x.save();x.translate(540,960);x.scale(z,z);x.translate(-X,-Y);x.filter='blur(3px)';x.drawImage(B,540-700*.92,960-1130*.92,1400*.92,2300*.92);x.filter='none';f();x.restore()}}
// articulacion: g = separacion entre huesos, b = tamano de la burbuja
function art(t,g,b=0,by=0){L('in',V(0,0,0));REN.setClearColor('#6a2026',1);pared.visible=arriba.visible=abajo.visible=liga.visible=true;arriba.position.y=g/2-.30;abajo.position.y=-g/2+.05;liga.scale.y=(g+3.2)/4;pared.material.uniforms.lp.value.set(-2.2,2.6,2.6);pared.material.uniforms.lk.value=15;if(b>.001){bur.visible=true;bur.position.set(0,by,.55);const w=.05*Math.sin(t*9);bur.scale.set(b*(1+w),b*(1-w)*.92,b*.8)}
 gotas(26,i=>{const q=rd[i],u=(t*(.10+.12*q[1])+q[0])%1,s=i%2?1:-1;return[s*(1.0+.75*q[2]),lerp(-g*.5-.6,g*.5+.6,u),1.0+.7*q[4],(.03+.07*q[3])*Math.sin(u*Math.PI)]})}
const xr=()=>{mini.visible=false;L('xr',V(0,0,0));REN.setClearColor('#02060f',1);U.bl.value=.9};
const jw=(o,p)=>V(p[0]*o.scale.x+o.position.x,p[1]*o.scale.y+o.position.y,p[2]*o.scale.z+o.position.z);
const flecha=(X,Y,s,dir,k)=>{x.save();x.translate(X,Y);x.scale(s,s*dir);x.globalAlpha=k;x.beginPath();x.moveTo(-34,70);x.lineTo(-34,-10);x.lineTo(-84,-10);x.lineTo(0,-104);x.lineTo(84,-10);x.lineTo(34,-10);x.lineTo(34,70);x.closePath();x.fillStyle='#ffd52e';x.fill();x.strokeStyle=TIN;x.lineWidth=14;x.lineJoin='round';x.stroke();x.restore()};
const burb=(X,Y,r,al=1)=>{x.save();x.globalAlpha*=al;x.beginPath();x.arc(X,Y,r,0,7);x.fillStyle='rgba(170,232,255,.55)';x.fill();x.strokeStyle=TIN;x.lineWidth=7;x.stroke();x.beginPath();x.arc(X-r*.35,Y-r*.35,r*.2,0,7);x.fillStyle='#fff';x.fill();x.restore()};
const pulso=(t,t0,d)=>{const u=(t-t0)/d;return u<0||u>1?0:back(clamp(u/.35))*(1-ss(.75,1,u))};
const G=.07;const zona=(o,j)=>jw(o,j);
// un golpe por cada truene del doctor
const TR=[0,.36,.72,1.08].map(q=>A(48)+q);
const S=[
// L0 ya dentro del nudillo: se abre de golpe
[0,(t,p,d)=>{const e=eo((d+.03)/.16),g=lerp(.75,2.75,e)+.05*Math.sin(t*30)*hit(d,.05,.5);art(t,g,0);mini.position.set(0,.30+.10*Math.sin(t*12),.9);mini.scale.setScalar(.31);gira=.10*Math.sin(t*23);P({L:'up',R:'up',open:1,wide:1.2,brow:1.6,ang:-1,lid:1});look([0,0,lerp(9.2,8.4,p)],[0,0,0],t);cam.fov=42;shake(1.6*hit(d,.0,.5),t);U.ab.value=.03*hit(d,0,.4);OV=()=>{crac(x,540,lerp(440,425,p),lerp(1.12,.98,eo(d/.12))*(1+.03*Math.sin(t*40)),-.08)}}],
[A(1)-G,(t,p,d)=>{art(t,2.75+.06*Math.sin(t*6),0);res=.95;mini.position.set(0,.42,1.4);mini.scale.setScalar(.54);P({L:'cheeks',R:'cheeks',brow:1.5,ang:-1.05,ly:-.55,lx:.5*Math.sin(t*4),wide:1.15});look([.2,.10,lerp(8.0,6.9,p)],[0,.05,.8],t);cam.fov=40}],
// L1 «No. Lo que truena es una burbuja»
[A(6)-G,(t,p,d)=>{xr();HX.visible=foco.visible=true;const J=hb.J[1][1];HX.position.set(0,-1.35,0);HX.rotation.y=0;const q=zona(HX,J);foco.position.copy(q);foco.scale.setScalar(.9+.35*Math.sin(t*12));const k=ss(.25,1,p);look([lerp(.4,q.x,k),lerp(.2,q.y,k),lerp(8.6,2.6,k*k)],[lerp(0,q.x,k),lerp(-.1,q.y,k),0],t,.6);cam.fov=42}],
[A(10)-G,(t,p,d)=>{const e=back(d/.32);art(t,3.0,1.16*e,.12);bur.position.x=-.22;board.renderOrder=6;mini.position.set(.66,-.30,2.1);mini.scale.setScalar(.25);bub.visible=false;P({L:'point',R:'down',brow:1.3,ang:-.4,lx:-.8,ly:-.4,open:.35});look([lerp(-.5,.1,p),.1,lerp(7.6,6.5,p)],[0,0,.4],t);cam.fov=40}],
// L2 «¿Tengo burbujas en los dedos?»
[A(13)-G,(t,p,d)=>{esc(FP,lerp(1.0,1.07,p),540,900,()=>{const r=MA(430,880,.74,{open:mouth(t),brow:1.2,ang:-.5,lx:.85,ly:-.15,smile:1,L:'down',R:[215,1090+24*Math.sin(t*9)]});const hx=430+(r.R[0]-800)*.74,hy=880+(r.R[1]-905)*.74;for(let i=0;i<9;i++){const u=(t*.9+i/9)%1;burb(hx+(30+60*Math.sin(i*2.4))*u*1.4-10,hy-60-430*u,(14+20*((i*37)%10)/10)*Math.sin(Math.min(1,u*3)*1.57),clamp(3*(1-u)))}})}],
// L3 «Jalas, los huesos se separan… y ¡pop!, aparece»
[A(18)-G,(t,p,d)=>{const g=lerp(.55,.80,ss(.2,1,p))+.03*Math.sin(t*38)*p;art(t,g,0);mini.visible=false;look([lerp(-.9,-.4,p),.15,lerp(8.6,7.8,p)],[0,0,0],t);cam.fov=42;OV=()=>{const k=.5+.5*Math.sin(t*12);flecha(540,560-30*k,1.15,1,1);flecha(540,1640+22*k,1.15,-1,1)}}],
[A(20)-G,(t,p,d)=>{const g=lerp(.80,2.3,ss(0,1,p));art(t,g,0);mini.position.set(0,.36,.95);mini.scale.setScalar(lerp(.12,.235,ss(0,1,p)));P({L:'up',R:'up',brow:1.4,ang:-.7,ly:-.6,open:.4});look([lerp(.7,.1,p),.05,lerp(6.4,5.6,p)],[0,0,.2],t);cam.fov=42;shake(.35*p,t)}],
[A(24)-.05,(t,p,d)=>{const e=back(clamp((d-.03)/.20)),g=lerp(2.3,3.1,eo(d/.2));art(t,g,1.32*e,.04);const m=eo((d-.03)/.45);bur.position.x=-.15*m;board.renderOrder=6;mini.position.set(lerp(0,.68,m),lerp(.36,-.75,m),lerp(.95,2.3,m));mini.rotation.z=0;mini.scale.setScalar(.25);gira=-.35*m+.05*Math.sin(t*20);bub.visible=false;P({L:'up',R:'up',open:1,wide:1.2,brow:1.7,ang:-1,lid:1});look([0,.05,lerp(6.6,7.2,p)],[0,0,.3],t);cam.fov=42;shake(1.1*hit(d,.03,.4),t);U.exp.value=1+.9*hit(d,.02,.16);OV=()=>{const u=pulso(t,A(24)-.02,.75);if(u>.01)crac(x,300,560,.74*u,-.14,'¡POP!','#8fe3ff','#2f7fe0')}}],
// L4 «¡Otra vez, otra vez!»
[A(26)-G,(t,p,d)=>{const j=Math.abs(Math.sin(t*9.5));esc(FP,lerp(1.0,1.06,p),540,930,()=>{const a=70*Math.sin(t*19);MA(540,860-46*j,.76,{open:Math.max(.25,mouth(t)),wide:1.25,brow:1.6,ang:-.1,smile:1,lid:1,L:[700-Math.max(0,a),1800],R:[700-Math.max(0,a),1800]})})}],
[A(28)-G,(t,p,d)=>{esc(FP,lerp(1.38,1.5,p),540,985,()=>{MA(540,900-22*Math.abs(Math.sin(t*9.5)),.80,{open:Math.max(.2,mouth(t)),wide:1.3,brow:1.7,ang:-.05,smile:1,lid:1,rot:.05*Math.sin(t*10),L:[690,1700],R:[690,1700]})})}],
// L5 «No puedes. Ese dedo necesita unos veinte minutos»
[A(30)-G,(t,p,d)=>{const g=3.05+.05*Math.sin(t*34);art(t,g,1.12,.10);bur.position.x=.30;board.renderOrder=6;mini.position.set(-.60,.22,2.2);mini.scale.setScalar(.27);bub.visible=false;gira=.10*Math.sin(t*34);P({L:'up',R:'up',brow:-.4,ang:.7,ly:-.7,smile:-1,soplo:.7,rojo:.6});look([-.2,.1,lerp(7.3,6.8,p)],[-.05,0,.4],t);cam.fov=40}],
[A(32)-G,(t,p,d)=>{const k=ss(.05,.95,p);esc(FP,lerp(1.02,1.10,p),540,930,()=>{reloj(x,350,790,235,k);MA(790,1080,.60,{brow:-.3,ang:-.2,smile:-1,lid:.55,lx:-.85,ly:-.4,L:'cheeks',R:'down',rot:.06})})}],
[A(35)-G,(t,p,d)=>{const k=ss(0,.95,p);art(t,lerp(3.05,.95,k),1.18*(1-k)+.0001,.05);mini.visible=false;gotas(56,i=>{const q=rd[i],a=q[2]*6.28+t,r=lerp(1.15*q[4],1.9*q[0]+.2,k);return[Math.cos(a)*r,Math.sin(a)*r*lerp(.9,.25,k),1.3+.5*q[1],k*(.03+.10*q[3])*(1-.55*ss(.7,1,p))]});look([.3,.1,lerp(7.2,8.0,p)],[0,0,.2],t);cam.fov=40;OV=()=>{const m=Math.round(lerp(0,20,k));pill(`${m} MIN`,540,1290,104,'#fffdf4','#1c0a0c',1+.05*hit((d*14)%1,0,.3))}}],
// L6 «¿Y se me van a hacer chuecos?»
[A(38)-G,(t,p,d)=>{esc(FP,lerp(1.18,1.32,p),540,880,()=>{MA(540,880,.80,{open:mouth(t),brow:1.5,ang:-1.05,ly:.75,lx:.25*Math.sin(t*7),lid:1,L:[560,1560],R:[560,1560],rot:.03*Math.sin(t*22)})})}],
[A(43)-G,(t,p,d)=>{xr();CH.visible=true;const e=back(d/.3);CH.scale.setScalar(.92*e);CH.position.set(.05,-.15,0);CH.rotation.z=.05*Math.sin(t*14);look([.5*Math.sin(t*1.5),.1,lerp(8.6,7.8,p)],[0,.05,0],t);cam.fov=42}],
// L7 «Un doctor se trono una sola mano durante sesenta años»
[A(45)-G,(t,p,d)=>{const e=back(d/.35);esc(FC,lerp(1.0,1.06,p),540,930,()=>{PE('doctor',540,lerp(1100,850,e),.80,{lx:.1,smile:1,brow:.5,L:[310,1200],R:[310,1200]})})}],
[A(47)-G,(t,p,d)=>{let q=0,n=0;TR.forEach((s,i)=>{const h=hit(t,s,.35);if(t>=s)n=i;q=Math.max(q,h)});esc(FC,lerp(1.02,1.10,p),540,900,()=>{PE('doctor',650,860,.80,{lx:-.85,ly:-.2,smile:1,brow:.8+.8*q,L:[290-16*q*Math.sin(t*80),1230-20*q],R:'down'});if(t>=TR[0]){const u=t-TR[n];const o=[[235,860,-.2],[260,720,.12],[215,800,.1],[255,690,-.1]][n];crac(x,o[0],o[1],(.42+.05*n)*back(u/.12)*(1-ss(.26,.36,u)),o[2])}})}],
[A(52)-G,(t,p,d)=>{const n=Math.round(lerp(1,60,ss(.0,.72,p))),k=ss(.0,.75,p);esc(FC,lerp(1.0,1.10,p),540,930,()=>{PE('doctor',700,900,.70,{canas:k,lx:-.8,ly:.1,smile:1,brow:.6,L:[190+20*Math.sin(t*26)*(p<.75),1270],R:'down'});for(let i=0;i<7;i++){const u=(d*2.3+i/7)%1;if(p<.80)hoja(x,lerp(250,-260+i*60,u),lerp(860,340+i*70,u),.62,String(Math.max(1,n-1-i%3)),-1.3*u*(i%2?1:-1),clamp(3*(1-u)))}hoja(x,255,900,.92*(1+.12*hit(t,A(52)+.72*(A(55)-A(52)),.5)),String(n),.04*Math.sin(t*30)*(p<.72))})}],
// L8 «¿Y como le quedo?»
[A(55)-G,(t,p,d)=>{esc(FC,lerp(1.05,1.16,p),540,960,()=>{PE('doctor',905,640,.56,{canas:1,smile:1,lx:-.7,ly:.6,L:'down',R:'down'});MA(470,960,.80,{open:mouth(t),brow:1.4,ang:-.5,lx:.75,ly:-.55,smile:1,lid:1,L:'cheeks',R:'cheeks'})})}],
// L9 «Igualita que la otra»
[A(59)-G,(t,p,d)=>{xr();HX.visible=HX2.visible=true;const e=eo(d/.35);HX.position.set(lerp(-3,-1.02,e),-1.0,0);HX2.position.set(lerp(3,1.02,e),-1.0,0);HX.scale.setScalar(10.6);HX2.scale.set(-10.6,10.6,10.6);look([.35*Math.sin(t*1.4),0,lerp(8.5,7.9,p)],[0,-.05,0],t);cam.fov=42;OV=()=>{const u=back((t-A(61)+.05)/.2);if(t>A(61)-.05)for(const X of[285,795]){x.save();x.translate(X,1235);x.scale(u,u);x.beginPath();x.arc(0,0,74,0,7);x.fillStyle='#35c46a';x.fill();x.strokeStyle='#fff';x.lineWidth=12;x.stroke();x.beginPath();x.moveTo(-34,2);x.lineTo(-8,30);x.lineTo(38,-28);x.lineWidth=20;x.lineCap='round';x.lineJoin='round';x.stroke();x.restore()}}}],
// L10 «Entonces… ¡ahi les va!»
[A(63)-G,(t,p,d)=>{esc(FP,lerp(1.25,1.38,p),540,880,()=>{MA(540,880,.80,{open:mouth(t),brow:.2,ang:.55,lx:.8*Math.sin(p*5),smile:1,lid:.8,L:[690,1650],R:[690,1650]})})}],
[A(64)-G,(t,p,d)=>{const k=ss(.72,1,p),v=vibra(t,1.4);esc(FP,lerp(1.12,3.6,k*k),lerp(540,540,k),lerp(900,1425,k),()=>{MA(540+v[0],880+v[1],.80,{open:Math.max(.2,mouth(t)),wide:1.3,brow:.4,ang:.7,smile:1,lid:1,rojo:.35*p,L:[720-10*Math.sin(t*50),1610],R:[720+10*Math.sin(t*50),1610]})})}],
];
function back(u){u=clamp(u);const c=1.9;return 1+(c+1)*(u-1)**3+c*(u-1)**2}
export const cuts=S.map(s=>Math.round(s[0]*30)/30);
// ---------- rotulos
const F=n=>`${n}px Anton`;
function txt(s,X,Y,n,fill,lw=.17){x.font=F(n);x.textAlign='center';x.textBaseline='alphabetic';x.lineJoin='round';x.lineWidth=n*lw;x.strokeStyle='#160508';x.strokeText(s,X,Y);x.fillStyle=fill;x.fillText(s,X,Y)}
function pill(s,X,Y,n,bg,fg,k=1,rot=0){x.save();x.translate(X,Y);x.rotate(rot);x.scale(k,k);x.font=F(n);const w=x.measureText(s).width+n*.95,h=n*1.5;x.shadowColor='rgba(0,0,0,.45)';x.shadowBlur=26;x.shadowOffsetY=10;x.fillStyle=bg;x.beginPath();x.roundRect(-w/2,-h/2,w,h,h*.26);x.fill();x.shadowColor='transparent';x.fillStyle=fg;x.textAlign='center';x.textBaseline='alphabetic';x.fillText(s,0,n*.40);x.restore();return w}


function counter(t){const X=540,Y=300;const pop=t0=>back((t-t0)/.25);
 if(t>=A(1)-G&&t<A(10)-G){pill('¿QUÉ FUE ESE TRONIDO?',X,Y,78,'#ffd52e','#1c0a0c',pop(A(1)-G));return}
 if(t>=A(28)-G&&t<A(33)-G){pill('INTÉNTALO: YA NO TRUENA',X,Y,74,'#ffd52e','#1c0a0c',pop(A(28)-G));return}
 if(t>=A(33)-G&&t<A(45)-G){const e=A(33)-G;pill('MÁNDASELO AL QUE',X,238,72,'#ffd52e','#1c0a0c',pop(e));pill('SIEMPRE SE LOS TRUENA',X,346,72,'#ffffff','#1c0a0c',pop(e+.08));return}
 if(t>=A(53)-G&&t<A(59)-G){pill('¡60 AÑOS!',X,Y,110,'#e2332b','#ffffff',pop(A(53)-G));return}
 if(t>=A(59)-G&&t<A(63)-G){pill('LA QUE SÍ',285,Y+20,62,'#ffd52e','#1c0a0c',pop(A(59)+.15));pill('LA QUE NO',795,Y+20,62,'#ffffff','#1c0a0c',pop(A(59)+.25))}}
const grp=[];{let g=[];words.forEach((w,i)=>{const n=words[i+1];g.push(i);const L=g.map(q=>words[q].w).join(' ').length;if(!n||n.l!==w.l||/[.!?…:,]$/.test(w.w)||g.length>=3||L+n.w.length>17){grp.push(g);g=[]}})}
function subs(t){let gi=-1;grp.forEach((g,i)=>{if(words[g[0]].a-.09<=t)gi=i});if(gi<0)return;const g=grp[gi],end=words[g[g.length-1]].b+.35;if(t>end&&gi<grp.length-1&&words[grp[gi+1][0]].a-t>.05&&t>end)return;const n=94,a=g.map(i=>words[i].w.toUpperCase());x.font=F(n);const sp=24;let w=a.map(q=>x.measureText(q).width),tot=w.reduce((p,q)=>p+q,0)+sp*(a.length-1);const k=Math.min(1,840/tot);const pop=lerp(.88,1,eo((t-words[g[0]].a+.05)/.12));x.save();x.translate(520,1480);x.scale(k*pop,k*pop);let X=-tot/2;const m=words[g[0]].s==='M';a.forEach((q,j)=>{const on=t>=words[g[j]].a-.04&&(j===g.length-1||t<words[g[j+1]].a-.04);txt(q,X+w[j]/2,0,n,on?(m?'#ff7ac0':'#ffd93b'):'#fff');X+=w[j]+sp});x.restore()}
export function frame(t,ov=1){let i=0;while(i<cuts.length-1&&t>=cuts[i+1]-1e-4)i++;const a=cuts[i],b=cuts[i+1]??DUR;reset();Q.T.value=t;S[i][1](t,clamp((t-a)/(b-a)),t-a);x.globalAlpha=1;if(D2)D2();else{cam.updateProjectionMatrix();cam.updateMatrixWorld();board.visible=mini.visible;if(mini.visible){pose.rot=(pose.rot||0)+gira;pinta();board.position.copy(mini.position);board.scale.copy(mini.scale);board.quaternion.copy(cam.quaternion)}draw(t);x.drawImage(gcv,0,0)}
 if(ov&&OV)OV();if(ov){counter(t);subs(t)}return cv.toDataURL('image/jpeg',.94)}
// portada: mismo formato; todo el bloque 60 px mas arriba
export function portada(){reset();Q.T.value=1.3;res=.95;art(1.3,2.75,0);liq.visible=true;bub.visible=false;P({L:'cheeks',R:'cheeks',wide:1.25,brow:1.7,ang:-1.05,lid:1,open:.9});mini.position.set(0,.05,1.6);mini.scale.setScalar(.40);cam.position.set(0,-.25,9.6);cam.lookAt(0,-.25,0);cam.fov=42;cam.updateProjectionMatrix();cam.updateMatrixWorld();pinta();board.position.copy(mini.position);board.scale.copy(mini.scale);board.quaternion.copy(cam.quaternion);draw(1);x.globalAlpha=1;x.drawImage(gcv,0,0);
 x.save();x.translate(540,892);x.scale(.88,.88);x.translate(-540,-960);crac(x,160,830,.40,-.16);crac(x,920,830,.40,.16);txt('¿TE TRUENAS',540,430,116,'#fff',.18);txt('LOS DEDOS?',540,572,142,'#ffd52e',.17);x.save();x.translate(540,1575);x.rotate(-.035);pill('¿QUÉ ES LO QUE SUENA?',0,0,80,'#ffffff','#1c0a0c');x.restore();x.restore();return cv.toDataURL('image/png')}

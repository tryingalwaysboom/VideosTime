import * as THREE from 'three';import {scene,cam} from './scene.js';import {draw,cv as gcv,post,R as REN} from './gl.js';
import {RoomEnvironment} from './node_modules/three/examples/jsm/environments/RoomEnvironment.js';
import {V,lerp,clamp,ss,eo,rng,noise1,mesh,cap,ell,hand,tex as Q0} from './lib.js';import {arroba2,ropa,mateo2d,OL as TIN,SK} from './puppet.js';import {persona,gota,crac,cine,butaca,fila,palomita,cubo,pinza,aire,manometro} from './gente.js';import * as Q from './mundo.js';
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




const FC=cine();
// ---- nariz por dentro
const nar=Q.tunnel(0,34,1.9,{a:[.62,.16,.16],b:[1.0,.52,.46]});
const pelM=new THREE.MeshStandardMaterial({color:'#2a1712',roughness:.5}),pelos=new THREE.Group();{const R=rng(5);for(let i=0;i<54;i++){const s=2.2+i*.26,a=R()*6.283,c=Q.ctr(s),L=.55+R()*.5,g=new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(V(0,0,0),V(0,L*.6,.05),V(0,L,.42)),8,.034,6),h=new THREE.Mesh(g,pelM);h.position.set(c.x+Math.cos(a)*1.86,c.y+Math.sin(a)*1.86,c.z);h.rotation.order='ZYX';h.rotation.z=a+Math.PI/2;h.userData={r:R()*6};pelos.add(h)}}
const HU=Q0(1024,512,(y,w,h)=>{y.fillStyle='#f09a86';y.fillRect(0,0,w,h);y.strokeStyle='rgba(165,70,60,.5)';y.lineWidth=5;for(let i=1;i<12;i++){for(const cx of[0,w/2,w]){y.beginPath();y.ellipse(cx,h*.52,i*13,i*17,0,0,7);y.stroke()}}});
// ---- salidas tapadas: pared con dos agujeros y dos dedos
const sal=new THREE.Group();const pared=Q.wall();pared.material=Q.flesh(3,{a:[.62,.17,.17],b:[1.0,.54,.48]});sal.add(pared);const dedos=[];for(const s of[-1,1]){const r=new THREE.Mesh(new THREE.TorusGeometry(1.0,.30,28,60),new THREE.MeshPhysicalMaterial({color:'#e07a70',roughness:.35,clearcoat:.5}));r.position.set(s*1.42,.5,.95);r.scale.set(.92,1.25,1);sal.add(r);const l=new THREE.Mesh(new THREE.CircleGeometry(1.0,48),new THREE.MeshBasicMaterial({color:'#bfeaff'}));l.position.set(s*1.42,.5,.90);l.scale.set(.92,1.25,1);sal.add(l);const d=new THREE.Mesh(new THREE.SphereGeometry(.92,48,36),new THREE.MeshStandardMaterial({map:HU,roughness:.7,envMapIntensity:.35}));d.rotation.y=-Math.PI/2;d.position.set(s*1.42,.42,1.0);d.scale.set(.62,1.24,.96);sal.add(d);dedos.push(d)}sal.scale.setScalar(.72);
// ---- garganta con grieta
const gar=Q.wall();gar.material=Q.flesh(3,{a:[.36,.03,.04],b:[.74,.15,.13]});
const GP=[[-.10,2.6],[.16,1.9],[-.20,1.25],[.22,.55],[-.16,-.15],[.20,-.85],[-.14,-1.5],[.06,-2.3]];
const grietaG=(w)=>{const s=new THREE.Shape();GP.forEach(([a,b],i)=>{const k=Math.sin((i+.35)/(GP.length-.3)*3.14)*w;i?s.lineTo(a-k,b):s.moveTo(a-k*.1,b)});[...GP].reverse().forEach(([a,b],i)=>{const j=GP.length-1-i,k=Math.sin((j+.35)/(GP.length-.3)*3.14)*w;s.lineTo(a+k,b)});return new THREE.ShapeGeometry(s)};
const grieta=new THREE.Group();[[.74,'#7a0f14'],[.60,'#ff8a5c'],[.46,'#160205']].forEach(([w,c],i)=>{const h=new THREE.Mesh(grietaG(w),new THREE.MeshBasicMaterial({color:c,depthTest:false,transparent:true}));h.position.z=1.2+i*.002;h.renderOrder=1;grieta.add(h)});
const all=[nar,pelos,sal,gar,grieta];all.forEach(o=>scene.add(o));bub.castShadow=false;
let D2=null,OV=null;function reset(){for(const o of all)o.visible=false;mini.visible=true;bub.visible=false;mini.position.set(0,0,0);mini.rotation.set(0,0,0);mini.scale.setScalar(1);D2=OV=null;gira=0;res=.6;pose={};board.visible=true;board.material.uniforms.c.value.set(1,.97,.92);board.renderOrder=2;
 U.red.value=U.dark.value=U.ab.value=0;U.exp.value=1;U.bl.value=.45;cam.fov=50;cam.up.set(0,1,0);scene.background=null;REN.setClearColor('#4a1216',1)}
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

const F=n=>`${n}px Anton`;
function txt(s,X,Y,n,fill,lw=.17){x.font=F(n);x.textAlign='center';x.textBaseline='alphabetic';x.lineJoin='round';x.lineWidth=n*lw;x.strokeStyle='#160508';x.strokeText(s,X,Y);x.fillStyle=fill;x.fillText(s,X,Y)}
function pill(s,X,Y,n,bg,fg,k=1,rot=0){x.save();x.translate(X,Y);x.rotate(rot);x.scale(k,k);x.font=F(n);const w=x.measureText(s).width+n*.95,h=n*1.5;x.shadowColor='rgba(0,0,0,.45)';x.shadowBlur=26;x.shadowOffsetY=10;x.fillStyle=bg;x.beginPath();x.roundRect(-w/2,-h/2,w,h,h*.26);x.fill();x.shadowColor='transparent';x.fillStyle=fg;x.textAlign='center';x.textBaseline='alphabetic';x.fillText(s,0,n*.40);x.restore();return w}



const sello=(s,X,Y,k,rot,c='#e2332b')=>{x.save();x.translate(X,Y);x.rotate(rot);x.scale(k,k);x.font=F(210);x.textAlign='center';x.textBaseline='alphabetic';const w=x.measureText(s).width+110;x.beginPath();x.roundRect(-w/2,-160,w,300,34);x.fillStyle='rgba(255,253,244,.94)';x.fill();x.strokeStyle=c;x.lineWidth=26;x.stroke();x.fillStyle=c;x.fillText(s,0,76);x.restore()};

const G=.07;
function esc(z,X,Y,f,sx=0,sy=0,r=0){D2=()=>{x.save();x.translate(540+sx,960+sy);x.rotate(r);x.scale(z,z);x.translate(-X,-Y);x.filter='blur(2px)';x.drawImage(FC,540-700*.92,960-1150*.92,1400*.92,2300*.92);x.filter='none';f();x.restore()}}
const SEN=(k,cx,cy,s,o={},rot=0)=>{butaca(x,cx,cy-60*s,s*1.05);return PE(k,cx,cy,s,o,rot)};
// publico alrededor de Mateo
const pub=(o={})=>{SEN('chavo',o.cx??790,o.cy??640,.36,{lx:-.6,ly:.5,...o.chavo});SEN('abuela',o.ax??160,o.ay??880,.50,{lx:.8,...o.abuela});SEN('senor',o.sx??925,o.sy??900,.50,{lx:-.8,...o.senor})};
const BUT=()=>butaca(x,540,860,.86);
const NARIZ=[735,1125];
const tapa=(cx,cy,s,o={},rot=0)=>{MA(cx,cy,s,{L:NARIZ,R:'fists',...o},rot);mano(cx,cy,s,q=>{q.save();q.translate(800,1330);q.rotate(o.rot||0);q.translate(-800,-1330);pinza(q);q.restore()},rot)};
// rafagas de aire: desde / hacia un punto
const raf=(t,X,Y,n,al,dir=1,v=1.6,w=9)=>{x.save();x.lineCap='round';for(let i=0;i<n;i++){const u=((t*v*(.7+.6*((i*37)%10)/10)+i*.137)%1),q=dir>0?u:1-u,a=i*2.399,r0=90+q*q*1150,l=60+q*q*260;x.globalAlpha=al*Math.min(1,q*4)*Math.min(1,(1-q)*5);x.beginPath();x.moveTo(X+Math.cos(a)*r0,Y+Math.sin(a)*r0*1.35);x.lineTo(X+Math.cos(a+.04)*(r0+l),Y+Math.sin(a+.04)*(r0+l)*1.35);x.strokeStyle='#e9f8ff';x.lineWidth=w*(.4+q*1.6);x.stroke()}x.restore()};
const oscuro=(k,X=540,Y=850,r=300)=>{const g=x.createRadialGradient(X,Y,r,X,Y,r+620);g.addColorStop(0,'rgba(8,4,26,0)');g.addColorStop(1,`rgba(8,4,26,${k})`);x.fillStyle=g;x.fillRect(0,0,W,H)};
function dentro(t,s0,adv,k=1){nar.visible=pelos.visible=true;const s=s0+adv,c=Q.ctr(s),q=Q.ctr(s+4);L('in',c);nar.material.uniforms.lp.value.set(c.x-.5,c.y+.8,c.z-.8);nar.material.uniforms.lk.value=9;for(const h of pelos.children){h.rotation.x=(.55+.28*Math.sin(t*31+h.userData.r))*k}look([c.x,c.y,c.z],[q.x,q.y,q.z],t,2,.04*Math.sin(t*5));cam.fov=66;return s}
const S=[
// L0 «¿Y si me…»  ya tapandose la nariz
[0,(t,p)=>{const v=vibra(t,1.7);esc(lerp(1.0,1.10,p),540,900,()=>{pub({abuela:{brow:.7},senor:{brow:-.3,ang:.4,smile:-1}});BUT();tapa(540+v[0],880+v[1],.80,{rojo:.45+.35*p,soplo:.75+.25*Math.sin(t*15),open:mouth(t)*.5,brow:.9,ang:.5,lid:.85,lx:.5*Math.sin(t*7),rot:.03*Math.sin(t*33)});fila(x,1600);sudor(540,880,.8,t,4)})}],
// «…aguanto el»
[A(3)-G,(t,p)=>{const v=vibra(t,3);esc(lerp(1.50,1.72,p),540,900,()=>{pub();BUT();tapa(540+v[0],880+v[1],.80,{rojo:.9,soplo:1,open:mouth(t)*.5,brow:1.3,ang:-.4,lid:1,wide:1.1,lx:.9*Math.sin(t*11),ly:.4,rot:.04*Math.sin(t*41)});sudor(540,880,.8,t+.3,5)})}],
// «…estornudo?»  dentro de la nariz
[A(5)-G,(t,p,d)=>{const s=dentro(t,1.0,1.2*p),c=Q.ctr(s+2.7);mini.position.set(c.x+.05*Math.sin(t*14),c.y-.05+.05*Math.sin(t*11),c.z);mini.scale.setScalar(.27);gira=.22*Math.sin(t*9);P({L:'up',R:'up',brow:1.7,ang:-1,wide:1.2,lid:1,open:.9});shake(.5,t);OV=()=>raf(t,540,900,34,.75)}],
// L1 «Uy, ese aire…»
[A(6)-G,(t,p,d)=>{dentro(t,3.0,.7*p,1.2);mini.visible=false;shake(.6+.5*p,t);const e=ss(0,.85,p);OV=()=>{raf(t,540,860,40,.85,1,2.1);aire(x,540+34*Math.sin(t*8),860+22*Math.sin(t*11),lerp(.35,1.65,e*e),t,1,.08*Math.sin(t*7))}}],
// «…busca otra salida»
[A(9)-G,(t,p,d)=>{L('out',V(0,0,0));sal.visible=true;mini.visible=false;pared.material.uniforms.lp.value.set(-1.5,3.2,5);pared.material.uniforms.lk.value=26;const n=Math.floor(d*3.4),u=(d*3.4)%1,s=n%2?1:-1,h=Math.exp(-u*5);dedos.forEach((q,i)=>{q.position.z=1.0-.22*((i?1:-1)===s?h:0)});look([.12*Math.sin(t),.1,lerp(10.4,9.6,p)],[0,.0,0],t);cam.fov=46;shake(h*.8,t);OV=()=>{const X=540+s*lerp(235,20,ss(.05,.9,u));aire(x,X,lerp(850,1130,ss(.05,.6,u)),.62,t,2,-s*.2*h);if(u<.35){x.save();x.globalAlpha=1-u/.35;x.lineCap='round';for(let i=0;i<8;i++){const a=i*.785;x.beginPath();x.moveTo(540+s*245+Math.cos(a)*210,790+Math.sin(a)*210);x.lineTo(540+s*245+Math.cos(a)*(250+u*200),790+Math.sin(a)*(250+u*200));x.strokeStyle='#ffe04a';x.lineWidth=16;x.stroke()}x.restore()}}}],
// L2 «¿Por los ojos?»  imaginado
[A(12)-G,(t,p,d)=>{const e=back(d/.32);esc(lerp(1.0,1.06,p),540,900,()=>{pub({abuela:{brow:1.6,ang:-1,open:.8},senor:{brow:1.6,ang:-1,open:.8},chavo:{brow:1.4,open:.7}});BUT();MA(540,900,.78,{open:mouth(t),brow:2.2,ang:-.9,lid:0,L:'cheeks',R:'cheeks',rojo:.3});for(const s of[-1,1]){const X0=540+s*118,Y0=900,L=430*e+20*Math.sin(t*17+s),a=s*.50+.10*Math.sin(t*13),X=X0+Math.sin(a)*L,Y=Y0-Math.cos(a)*L*.55+40;x.save();x.beginPath();x.arc(X0,Y0,72,0,7);x.fillStyle='#4a1626';x.fill();x.strokeStyle=TIN;x.lineWidth=11;x.stroke();for(const[w,c]of[[30,TIN],[14,'#c9d3e2']]){x.beginPath();for(let i=0;i<=60;i++){const u=i/60,n=Math.sin(u*44)*34,px=X0+(X-X0)*u+Math.cos(a)*n,py=Y0+(Y-Y0)*u+Math.sin(a)*n;i?x.lineTo(px,py):x.moveTo(px,py)}x.strokeStyle=c;x.lineWidth=w;x.lineJoin='round';x.stroke()}x.beginPath();x.arc(X,Y,100,0,7);x.fillStyle='#fff';x.fill();x.strokeStyle=TIN;x.lineWidth=13;x.stroke();x.beginPath();x.arc(X+s*12,Y+8,54,0,7);x.fillStyle='#4a3420';x.fill();x.beginPath();x.arc(X+s*12,Y+8,27,0,7);x.fillStyle='#1b1228';x.fill();x.beginPath();x.arc(X+s*12+22,Y-18,19,0,7);x.fillStyle='#fff';x.fill();x.restore()}fila(x,1600)})}],
// L3 «No.»
[A(15)-G,(t,p,d)=>{const e=d<.10?lerp(2.4,1,d/.10):1+.02*Math.sin(t*20);esc(1.04+.05*hit(d,.1,.3),540,900,()=>{pub();BUT();MA(540,900,.78,{brow:.6,ang:-.6,lid:1,smile:-1,lx:.0,L:'cheeks',R:'cheeks'});fila(x,1600)});OV=()=>sello('¡NO!',540,1235,e,-.10)}],
// «Pero empuja hasta…»  manometro
[A(16)-.08,(t,p,d)=>{L('out',V(0,0,0));sal.visible=true;mini.visible=false;pared.material.uniforms.lp.value.set(-1.5,3.2,5);pared.material.uniforms.lk.value=20;look([0,.1,6.4],[0,0,0],t,2);cam.fov=46;const v=lerp(.04,.70,p*p);OV=()=>{x.fillStyle='rgba(40,6,14,.35)';x.fillRect(0,0,W,H);const k=back(d/.22),z=lerp(1,1.06,p);manometro(x,540,860,k*z,v,t);const a=2.55+v*4.33-.42;aire(x,540+Math.cos(a)*300*k*z,860+Math.sin(a)*300*k*z,.40*k,t,1,.12*Math.sin(t*12))}}],
// «…veinte veces mas fuerte»
[A(19)-G,(t,p,d)=>{L('out',V(0,0,0));sal.visible=true;mini.visible=false;pared.material.uniforms.lp.value.set(-1.5,3.2,5);pared.material.uniforms.lk.value=20;look([0,.1,6.2],[0,0,0],t,2);cam.fov=46;const v=Math.min(1,lerp(.70,1.0,eo(d/.30))),r=eo((d-.34)/.2)*(d>.34?1:0),q=d>.34?1:0;OV=()=>{x.fillStyle=`rgba(${q?120:40},6,14,${.35+.12*Math.sin(t*24)*q})`;x.fillRect(0,0,W,H);const sx=q*11*Math.sin(t*83),sy=q*9*Math.sin(t*71);manometro(x,540+sx,920+sy,lerp(1.04,1.13,p),v+q*.03*Math.sin(t*55),t,r);if(q)for(let i=0;i<9;i++){const u=clamp((d-.34)*1.3-(i%3)*.05),a=i*.7+.3;if(u<=0)continue;x.save();x.translate(540+Math.cos(a)*(380+720*u),880+Math.sin(a)*(380+720*u)+500*u*u);x.rotate(t*9+i);x.beginPath();if(i%2){x.moveTo(-26,20);x.lineTo(4,-34);x.lineTo(28,18);x.closePath();x.fillStyle='rgba(225,244,255,.9)'}else{x.arc(0,0,24,0,7);x.fillStyle='#8e9bb0'}x.fill();x.strokeStyle=TIN;x.lineWidth=9;x.stroke();x.restore()}if(q)raf(t,540,880,18,.6,1,2.2)}}],
// L4 «¡¿Y exploto?!»  globo
[A(23)-G,(t,p,d)=>{const e=eo(d/.7),v=vibra(t,1.5);esc(1.0,540,960,()=>{pub({ax:150,ay:1110,sx:930,sy:1120,cx:800,cy:930,abuela:{ly:-.9,lx:.6,brow:1.5,open:.7,ang:-.8},senor:{ly:-.9,lx:-.6,brow:1.5,open:.7,ang:-.8},chavo:{ly:-.9,brow:1.4,open:.6}});const s=lerp(.44,.62,e),Y=lerp(1000,790,e)+14*Math.sin(t*6);tapaG(540+v[0],Y+v[1],s,e,t);fila(x,1610)})}],
// L5 «A un señor…»
[A(25)-G,(t,p,d)=>{const v=vibra(t,1.6);esc(lerp(1.05,1.22,p),540,900,()=>{SEN('senor',540+v[0],880+v[1],.86,{brow:-.2,ang:1,lid:.0,smile:-1,L:[735,1125],R:[430,1760]});mano(540+v[0],880+v[1],.86,q=>pinza(q,'#eab48a',1040));fila(x,1650);sudor(540,880,.86,t,4)});const q=D2;D2=()=>{q();oscuro(.88)}}],
// «…le trono el cuello»
[A(29)-G,(t,p,d)=>{const on=d>.05,k=on?hit(d,.05,.5):0;esc(lerp(1.42,1.52,p),540,1130,()=>{SEN('senor',540+16*k*Math.sin(t*88),880,.86,{brow:1.9,ang:-1,lid:1,open:on?.9:0,lx:.0,ly:.7,L:'fists',R:'fists'},.02*Math.sin(t*60)*k);fila(x,1650);if(on){const e=back((d-.05)/.18);crac(x,325,1330,.46*e,-.25);crac(x,755,1330,.46*e,.25)}},14*k*Math.sin(t*79),10*k*Math.sin(t*67));const q=D2;D2=()=>{q();oscuro(.80,540,1000,380);if(d<.10){x.fillStyle=`rgba(255,255,255,${.7*(1-d/.10)})`;x.fillRect(0,0,W,H)}}}],
// L6 «¡¿El cuello?!»
[A(32)-G,(t,p,d)=>{const v=vibra(t,1.6);esc(lerp(1.12,1.34,eo(p*1.2)),540,930,()=>{pub({abuela:{brow:1.2},senor:{brow:1.2}});BUT();MA(540+v[0],850+v[1],.80,{open:mouth(t),wide:1.3,brow:1.9,ang:-1,lid:1,L:'throat',R:'throat',rojo:.2});fila(x,1640)},v[0],v[1])}],
// L7 «Se le rompio…»  la garganta por dentro
[A(34)-G,(t,p,d)=>{const t0=A(36)-(A(34)-G)+.05,k=d<t0?0:back((d-t0)/.22),h=hit(d,t0,.5);L('in',V(0,0,4));gar.visible=true;gar.material.uniforms.lp.value.set(-1.6,2.6,4.6);gar.material.uniforms.lk.value=17;mini.visible=false;grieta.visible=k>0;grieta.position.x=0;grieta.scale.set(Math.max(.001,k*.8),lerp(.6,1,k),1);look([.2*Math.sin(t*2),.1,lerp(7.6,6.8,p)],[0,.1,0],t,2);cam.fov=48;shake(.3+1.6*h,t);OV=()=>{if(d<t0){raf(t,540,1500,18,.45,1,1.6);aire(x,540,lerp(1500,980,eo(d/t0)),lerp(.4,.95,eo(d/t0)),t,1)}else{if(d-t0<.09){x.fillStyle='rgba(255,255,255,.65)';x.fillRect(0,0,W,H)}raf(t,540,930,30,.8,-1,1.9)}}}],
[A(38)-G,(t,p,d)=>{L('in',V(0,0,4));gar.visible=true;gar.material.uniforms.lp.value.set(-1.6,2.6,4.6);gar.material.uniforms.lk.value=17;grieta.visible=true;grieta.scale.set(.95+.10*Math.sin(t*14),1.0,1);grieta.position.x=-.52;const e=ss(.1,1,p);mini.position.set(lerp(.80,.56,e)+.05*Math.sin(t*19),-.15+.06*Math.sin(t*15),2.0);mini.scale.setScalar(.23);gira=.34+.16*Math.sin(t*12);P({L:'open',R:'up',brow:1.8,ang:-1,wide:1.25,lid:1,open:.9,lx:-.9});look([.1,.0,lerp(6.4,5.4,p)],[.1,.0,0],t,2);cam.fov=48;shake(.7,t);OV=()=>raf(t,400,930,40,.85,-1,2.4)}],
// L8 «¡Ya no aguanto!»  todos se agachan
[A(41)-G,(t,p,d)=>{const e=eo((d-.18)/.45),v=vibra(t,1.8+2*p);esc(lerp(1.0,1.12,p),540,900,()=>{const o={brow:1.8,ang:-1,ly:-.3,lid:1};pub({ax:150,ay:lerp(880,1455,e),sx:935,sy:lerp(900,1465,e),cx:800,cy:lerp(640,1010,e),abuela:{...o,lx:.7},senor:{...o,lx:-.7},chavo:{...o}});BUT();MA(540+v[0],860+v[1],.80,{open:mouth(t),brow:1.6,ang:-.9,lid:lerp(1,.55,p),rojo:.5+.4*p,L:'fists',R:'fists',rot:-.05*p});fila(x,1600);for(let i=0;i<14;i++){const u=clamp((d-.2-(i%4)*.05)/.9),s=i%2?1:-1;if(u<=0||u>=1)continue;palomita(x,540+s*(335+((i*47)%260)*u),1500-(620+(i*83)%420)*Math.sin(u*2.7)+u*200,.62,t*7+i)}})}],
// «¡Aah… aaah…» corte antes del chu
[A(44)-G,(t,p,d)=>{const v=vibra(t,2+7*p),z=lerp(1.45,2.15,p*p);esc(z,540,lerp(950,1020,p),()=>{BUT();MA(540+v[0],880+v[1],.80,{open:Math.max(mouth(t),.45+.55*p),wide:lerp(1,1.35,p),brow:2+.6*p,ang:-.6,lid:lerp(.55,0,ss(.2,.7,p)),rojo:.6+.4*p,L:'fists',R:'fists',rot:-.10*p})},0,0,.02*Math.sin(t*50)*p);OV=()=>raf(t,540,980,26,.35+.45*p,-1,1.4+1.2*p)}],
];
function tapaG(cx,cy,s,e,t){MA(cx,cy,s,{legs:true,wob:1.4*Math.sin(t*12),inf:e,soplo:1,rojo:.5+.4*e,brow:1.7,ang:-1,wide:1.1,lid:1,open:mouth(t),L:[60,1500],R:[60,1500],rot:.05*Math.sin(t*9)})}
function back(u){u=clamp(u);const c=1.9;return 1+(c+1)*(u-1)**3+c*(u-1)**2}


export const cuts=S.map(s=>Math.round(s[0]*30)/30);
function counter(t){const X=540,Y=300;const pop=t0=>back((t-t0)/.22);
 if(t<A(6)-G){pill('¿TÚ TE LOS AGUANTAS?',X,Y,86,'#ffd52e','#1c0a0c',lerp(1,1.04,Math.abs(Math.sin(t*4))));return}
 if(t>=A(19)+.27&&t<A(23)-G){pill('¡20 VECES MÁS FUERTE!',X,Y,84,'#e2332b','#fff',pop(A(19)+.27)*(1+.03*Math.sin(t*22)));return}
 if(t>=A(23)-G&&t<A(34)-G){const e=A(23)-G;pill('MÁNDASELO AL QUE',X,238,72,'#ffd52e','#1c0a0c',pop(e));pill('ESTORNUDA A GRITOS',X,346,72,'#ffffff','#1c0a0c',pop(e+.08));return}}
const grp=[];{let g=[];words.forEach((w,i)=>{const n=words[i+1];g.push(i);const L=g.map(q=>words[q].w).join(' ').length;if(!n||n.l!==w.l||/[.!?…:,]$/.test(w.w)||g.length>=3||L+n.w.length>17){grp.push(g);g=[]}})}
function subs(t){let gi=-1;grp.forEach((g,i)=>{if(words[g[0]].a-.09<=t)gi=i});if(gi<0)return;const g=grp[gi],end=words[g[g.length-1]].b+.35;if(t>end&&gi<grp.length-1&&words[grp[gi+1][0]].a-t>.05&&t>end)return;const n=94,a=g.map(i=>words[i].w.toUpperCase());x.font=F(n);const sp=24;let w=a.map(q=>x.measureText(q).width),tot=w.reduce((p,q)=>p+q,0)+sp*(a.length-1);const k=Math.min(1,840/tot);const pop=lerp(.88,1,eo((t-words[g[0]].a+.05)/.12));x.save();x.translate(520,1480);x.scale(k*pop,k*pop);let X=-tot/2;const m=words[g[0]].s==='M';a.forEach((q,j)=>{const on=t>=words[g[j]].a-.04&&(j===g.length-1||t<words[g[j+1]].a-.04);txt(q,X+w[j]/2,0,n,on?(m?'#ff7ac0':'#ffd93b'):'#fff');X+=w[j]+sp});x.restore()}
export function frame(t,ov=1){let i=0;while(i<cuts.length-1&&t>=cuts[i+1]-1e-4)i++;const a=cuts[i],b=cuts[i+1]??DUR;reset();Q.T.value=t;S[i][1](t,clamp((t-a)/(b-a)),t-a);x.globalAlpha=1;if(D2)D2();else{cam.updateProjectionMatrix();cam.updateMatrixWorld();board.visible=mini.visible;if(mini.visible){pose.rot=(pose.rot||0)+gira;pinta();board.position.copy(mini.position);board.scale.copy(mini.scale);board.quaternion.copy(cam.quaternion)}draw(t);x.drawImage(gcv,0,0)}
 if(ov&&OV)OV();if(ov){counter(t);subs(t)}return cv.toDataURL('image/jpeg',.94)}


export function portada(){reset();Q.T.value=1.3;const t=1.3;x.setTransform(1,0,0,1,0,0);x.globalAlpha=1;x.drawImage(cine(1),540-700*.92,-230,1400*.92,2300*.92);
 x.save();x.translate(540,892);x.scale(.88,.88);x.translate(-540,-960);
 pub({ax:120,ay:1060,sx:965,sy:1070,cx:860,cy:840,abuela:{brow:1.5,open:.7,ang:-.8},senor:{brow:1.5,open:.7,ang:-.8},chavo:{brow:1.4,open:.6}});butaca(x,540,1010,.84);tapa(540,1040,.76,{rojo:.8,soplo:1,brow:1.5,ang:-.8,wide:1.1,lid:1,lx:.0,ly:.2,open:0});sudor(540,1040,.76,t,5);x.save();x.translate(-90,0);fila(x,1720);x.restore();
 txt('¿TE AGUANTAS',540,372,122,'#fff',.18);txt('EL ESTORNUDO?',540,512,138,'#ffd52e',.17);x.save();x.translate(540,1600);x.rotate(-.035);pill('A UN SEÑOR LE PASÓ ESTO',0,0,80,'#ffffff','#1c0a0c');x.restore();x.restore();return cv.toDataURL('image/png')}

import * as THREE from 'three';import {scene,cam} from './scene.js';import {draw,cv as gcv,post,R as REN} from './gl.js';
import {RoomEnvironment} from './node_modules/three/examples/jsm/environments/RoomEnvironment.js';
import {V,lerp,clamp,ss,eo,rng,noise1,mesh,cap,ell,hand} from './lib.js';import {arroba2,ropa,mateo2d,OL as TIN,SK} from './puppet.js';import {persona,gota,alberca,agua,aro,mancha,gotaP,vejiga,botella,garrafon,crac} from './gente.js';import * as Q from './mundo.js';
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



const FA=alberca();
// ---- dentro de la vejiga: camara elastica amarilla con nivel de liquido
const cam3=Q.stomach();cam3.material=Q.flesh(2,{a:[.60,.20,.10],b:[1.0,.62,.36]});
const liq=Q.acid();liq.material.fragmentShader=liq.material.fragmentShader.replace('mix(vec3(.20,.24,.015),vec3(.62,.66,.08),h)','mix(vec3(.72,.36,.01),vec3(1.2,.74,.05),h)').replace('vec3(.95,.93,.55)','vec3(1.1,1.0,.55)').replace('vec3(.75,.25,.18)','vec3(.9,.5,.12)');liq.scale.set(1.2,1,1.2);
const bb=Q.bubbles(46,5);
const flota=new THREE.Group();{const mk=(c,a0)=>{const m=new THREE.Mesh(new THREE.TorusGeometry(1,.27,24,30,Math.PI/4+.004),new THREE.MeshPhysicalMaterial({color:c,roughness:.3,clearcoat:.6,envMapIntensity:.8}));m.rotation.set(Math.PI/2,0,a0);return m};for(let i=0;i<8;i++)flota.add(mk(i%2?'#ffffff':'#e2332b',i*Math.PI/4))}
// ---- ojo gigante
const OC=document.createElement('canvas');OC.width=OC.height=1024;const oy=OC.getContext('2d'),OT=new THREE.CanvasTexture(OC);OT.colorSpace=THREE.SRGBColorSpace;OT.anisotropy=4;const VR=rng(31),VN=[];for(let i=0;i<64;i++){let a=i/64*6.283+VR()*.06,r=505;const p=[[a,r]],n=7+Math.floor(VR()*7);for(let k=0;k<n;k++){r-=20+VR()*26;a+=(VR()-.5)*.17;if(r<200)break;p.push([a,r])}VN.push({p,w:4+VR()*9,o:VR()*.35});if(p.length>4){const b=p[2+Math.floor(VR()*2)];let a2=b[0],r2=b[1];const q=[[a2,r2]];for(let k=0;k<4;k++){r2-=14+VR()*18;a2+=(VR()<.5?-1:1)*(.03+VR()*.07);if(r2<200)break;q.push([a2,r2])}VN.push({p:q,w:2+VR()*3,o:.3+VR()*.3})}}
const IR=document.createElement('canvas');IR.width=IR.height=460;{const y=IR.getContext('2d'),R=rng(8);let g=y.createRadialGradient(230,230,60,230,230,222);g.addColorStop(0,'#d18a3a');g.addColorStop(.55,'#8a5222');g.addColorStop(1,'#3a200e');y.beginPath();y.arc(230,230,222,0,7);y.fillStyle=g;y.fill();for(let i=0;i<260;i++){const a=R()*6.283,r0=78+R()*30,r1=150+R()*66;y.beginPath();y.moveTo(230+Math.cos(a)*r0,230+Math.sin(a)*r0);y.lineTo(230+Math.cos(a+.05)*r1,230+Math.sin(a+.05)*r1);y.strokeStyle=['rgba(255,205,120,.35)','rgba(60,28,8,.35)'][i%2];y.lineWidth=1+R()*3;y.stroke()}y.beginPath();y.arc(230,230,220,0,7);y.strokeStyle='rgba(25,12,5,.85)';y.lineWidth=16;y.stroke();y.beginPath();y.arc(230,230,88,0,7);y.fillStyle='#070405';y.fill()}
function pintaOjo(k,dil=1){const y=oy;let g=y.createRadialGradient(512,512,180,512,512,520);const rj=k*.75;g.addColorStop(0,`rgb(255,${246-120*rj|0},${240-130*rj|0})`);g.addColorStop(1,`rgb(${242},${205-150*rj|0},${198-150*rj|0})`);y.fillStyle=g;y.fillRect(0,0,1024,1024);y.lineCap=y.lineJoin='round';for(const v of VN){const u=clamp((k-v.o)/(1-v.o));if(u<=0)continue;const n=(v.p.length-1)*u;y.beginPath();v.p.forEach(([a,r],i)=>{if(i>Math.ceil(n))return;let A=a,R=r;if(i>n){const q=v.p[i-1],f=n-(i-1);A=lerp(q[0],a,f);R=lerp(q[1],r,f)}const X=512+Math.cos(A)*R,Y=512+Math.sin(A)*R;i?y.lineTo(X,Y):y.moveTo(X,Y)});y.strokeStyle='rgba(205,18,28,.85)';y.lineWidth=v.w;y.stroke()}y.drawImage(IR,512-165,512-165,330,330);OT.needsUpdate=true}
const ojo=new THREE.Group(),bola=new THREE.Group();{const g=new THREE.SphereGeometry(2.2,96,72),p=g.attributes.position,u=g.attributes.uv;for(let i=0;i<p.count;i++)u.setXY(i,.5+p.getX(i)/4.4,.5+p.getY(i)/4.4);const s=new THREE.Mesh(g,new THREE.MeshPhysicalMaterial({map:OT,roughness:.16,clearcoat:1,clearcoatRoughness:.04,envMapIntensity:.45}));bola.add(s);ojo.add(bola)}
const pm=new THREE.MeshStandardMaterial({color:'#e9b089',roughness:.62,envMapIntensity:.5,side:THREE.DoubleSide});const parp=[1,-1].map(s=>{const g=new THREE.Group(),h=new THREE.Mesh(new THREE.SphereGeometry(2.42,72,36,0,Math.PI*2,0,Math.PI/2),pm);g.add(h);const b=new THREE.Mesh(new THREE.TorusGeometry(2.42,.11,14,90),new THREE.MeshStandardMaterial({color:'#d98f77',roughness:.45}));b.rotation.x=Math.PI/2;g.add(b);const lm=new THREE.MeshStandardMaterial({color:'#1c120e',roughness:.6});for(let i=0;i<25;i++){const a=.35+i/24*(Math.PI-.70),d=V(Math.cos(a),0,Math.sin(a)),L=s>0?.62:.36,c=new THREE.Mesh(new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(d.clone().multiplyScalar(2.45),d.clone().multiplyScalar(2.45+L*.6),d.clone().multiplyScalar(2.45+L).add(V(0,.38*(s>0?1:.7),0))),8,.032,6),lm);g.add(c)}if(s<0){g.rotation.order='XYZ'}ojo.add(g);return g});
const piel=new THREE.Mesh(new THREE.PlaneGeometry(30,40),new THREE.MeshStandardMaterial({color:'#e6ab84',roughness:.75}));piel.position.z=-1.2;ojo.add(piel);
const all=[cam3,liq,bb,flota,ojo];all.forEach(o=>scene.add(o));bub.castShadow=false;bub.renderOrder=3;
let D2=null,OV=null;function reset(){for(const o of all)o.visible=false;mini.visible=true;bub.visible=false;bub.scale.setScalar(1.2);bub.position.set(0,-1.85,0);mini.position.set(0,0,0);mini.rotation.set(0,0,0);mini.scale.setScalar(1);D2=OV=null;gira=0;res=.6;pose={};board.visible=true;board.material.uniforms.c.value.set(1,.97,.92);board.renderOrder=2;
 U.red.value=U.dark.value=U.ab.value=0;U.exp.value=1;U.bl.value=.55;cam.fov=40;cam.up.set(0,1,0);scene.background=null;REN.setClearColor('#5a2c14',1);cam3.material.uniforms.fd.value=.03}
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



const G=.07;
function esc(z,X,Y,f,sx=0,sy=0){D2=()=>{x.save();x.translate(540+sx,960+sy);x.scale(z,z);x.translate(-X,-Y);x.filter='blur(2.5px)';x.drawImage(FA,540-700*.92,960-1250*.92,1400*.92,2300*.92);x.filter='none';f();x.restore()}}
// nadador del fondo: solo se ve lo que sale del agua
const NAD={senor:{banio:'#e2483b'},abuela:{gorro:'#ff6fa8'},chavo:{}};
const nada=(k,cx,cy,s,o={},rot=0)=>{const t=Q.T.value,y=cy+7*Math.sin(t*2.6+cx),Y=y+(1640-905)*s;x.save();x.beginPath();x.rect(cx-900*s,y-1000*s,1800*s,Y-y+1000*s);x.clip();PE(k,cx,y,s,{...NAD[k],...o},rot);x.restore();aro(x,cx,Y,560*s,2)};
const pelota=(X,Y,r,t)=>{x.save();x.translate(X,Y+8*Math.sin(t*3));x.rotate(.3*Math.sin(t*1.7));for(let i=0;i<6;i++){x.beginPath();x.moveTo(0,0);x.arc(0,0,r,i*1.047,(i+1)*1.047);x.closePath();x.fillStyle=['#ff4f6e','#fff','#ffd23f','#fff','#35a7e8','#fff'][i];x.fill()}x.beginPath();x.arc(0,0,r,0,7);x.strokeStyle=TIN;x.lineWidth=9;x.stroke();x.restore()};
const gente=(o={},t=Q.T.value)=>{nada('chavo',o.cx??330,o.cy??690,.36,{lx:.3,...o.chavo});nada('senor',o.sx??150,o.sy??840,.46,{lx:.4,...o.senor});nada('abuela',o.ax??925,o.ay??800,.44,{lx:-.4,...o.abuela});pelota(745,1010,62,t)};
const AG=(Y,al)=>agua(x,Q.T.value,Y,al);
const sello=(s,X,Y,k,rot,c='#e2332b')=>{x.save();x.translate(X,Y);x.rotate(rot);x.scale(k,k);x.font=F(210);x.textAlign='center';x.textBaseline='alphabetic';const w=x.measureText(s).width+110;x.beginPath();x.roundRect(-w/2,-160,w,300,34);x.fillStyle='rgba(255,253,244,.94)';x.fill();x.strokeStyle=c;x.lineWidth=26;x.stroke();x.fillStyle=c;x.fillText(s,0,76);x.restore()};
// vejiga 3D. n = nivel del liquido
function vej(t,n,ap=1){L('aci',V(0,0,0));cam3.visible=liq.visible=true;cam3.scale.set(.62*ap,.62*(2-ap),.62);cam3.material.uniforms.lp.value.set(-1.6,3.0,3.2);cam3.material.uniforms.lk.value=17;liq.material.uniforms.lp.value.set(-1,5,1);liq.position.y=n+.05*Math.sin(t*3);bb.visible=true;bb.upd(t,7,6,liq.position.y);REN.setClearColor('#7a3a14',1)}
const flotar=(X,y,z,s,t)=>{const b=.07*Math.sin(t*3.4);mini.position.set(X,y+1.62*s+b,z);mini.scale.setScalar(s);gira=.05*Math.sin(t*2.7);flota.visible=true;flota.position.set(X,y+.07+b,z);flota.scale.setScalar(1.32*s);flota.rotation.set(.08*Math.sin(t*3),t*.5,.08*Math.sin(t*2.3))};
function elojo(t,k,ab=1,lx=0,ly=0){L('out',V(0,0,0));key.intensity=1.7;mini.visible=false;ojo.visible=true;pintaOjo(k);bola.rotation.set(-ly,lx,0);parp[0].rotation.x=lerp(.98,-.30,ab);parp[1].rotation.x=Math.PI+lerp(-.02,.42,ab);REN.setClearColor('#d99a74',1)}
const fondoAgua=(t)=>{let g=x.createLinearGradient(0,0,0,H);g.addColorStop(0,'#5fdcf2');g.addColorStop(1,'#0c6ea6');x.fillStyle=g;x.fillRect(0,0,W,H);x.save();x.globalAlpha=.16;x.fillStyle='#fff';for(let i=0;i<7;i++){const X=-200+i*220+60*Math.sin(t*.8+i);x.beginPath();x.moveTo(X,-20);x.lineTo(X+90,-20);x.lineTo(X+330,H);x.lineTo(X+80,H);x.closePath();x.fill()}x.restore();for(let i=0;i<20;i++){const u=(t*(.12+.02*(i%5))+i*.137)%1,X=(i*263)%1080+20*Math.sin(t*2+i),r=10+(i*7)%22;x.beginPath();x.arc(X,H*(1.05-1.1*u),r,0,7);x.strokeStyle='rgba(255,255,255,.65)';x.lineWidth=6;x.stroke()}};
const S=[
// L0 «Me anda del baño…»
[0,(t,p)=>{const v=vibra(t,1.3);esc(lerp(1.0,1.07,p),540,960,()=>{gente();MA(540+v[0],880+v[1],.80,{rojo:.25+.2*p,open:mouth(t),brow:1.0,ang:-.75,lid:1,smile:-1,lx:.5*Math.sin(t*5),L:[560,1900],R:[560,1900],rot:.03*Math.sin(t*29)});AG(1395);sudor(540,880,.80,t,4)})}],
// «¿y si me hago aqui…»
[A(4)-G,(t,p)=>{const v=vibra(t,1.6);esc(lerp(1.30,1.42,p),540,930,()=>{gente({chavo:{lid:0},senor:{lid:0}});MA(540+v[0],880+v[1],.80,{rojo:.35,open:mouth(t)*.7,brow:.8,ang:.2,lx:.95*Math.sin(t*4.4),lid:.92,L:'cheeks',R:'down'});AG(1395);sudor(540,880,.80,t+.3,4)})}],
// «…en la alberca?»  corte del agua: la panza a reventar
[A(8)-G,(t,p,d)=>{D2=()=>{const z=lerp(1.0,1.9,ss(.45,1,p)*ss(.45,1,p));x.save();x.translate(540,960);x.scale(z,z);x.translate(-540,-lerp(960,1190,ss(.4,1,p)));fondoAgua(t);x.save();x.beginPath();x.rect(-400,-400,1900,1100);x.clip();x.drawImage(FA,540-700*.95,700-1130*.95,1400*.95,2300*.95);x.restore();MA(540,500,.58,{legs:true,wob:1.6*Math.sin(t*22),open:mouth(t),brow:1.3,ang:-.8,lid:1,rojo:.4,L:[610,1990],R:[610,1990]});const g=.9+.1*Math.sin(t*20);x.save();x.beginPath();x.rect(-400,680,1900,1600);x.clip();x.restore();agua(x,t,700,.34);vejiga(x,540,1195,.92*back(d/.25),t,1);x.restore()}}],
// L1 «Uy, tu vejiga…»
[A(12)-G,(t,p,d)=>{vej(t,-1.0);flotar(.1,-1.0,.4,.40,t);P({L:'up',R:'up',open:.7,brow:1.4,ang:-.8,wide:1.15});look([lerp(-.9,.2,p),.9,lerp(4.3,4.0,p)],[0,-.45,0],t,1.5);cam.fov=58}],
// «…ya no aguanta»
[A(15)-G,(t,p,d)=>{const n=lerp(-.7,.55,p),q=1+.05*Math.sin(t*24)*p;vej(t,n,q);flotar(-.05,n,.7,.42,t);P({L:'cheeks',R:'cheeks',open:.9,brow:1.7,ang:-1,wide:1.2,lx:.4*Math.sin(t*9),ly:-.4});look([.2,n+1.35,4.3],[0,n+.45,0],t,1);cam.fov=56;shake(.8*p,t);U.exp.value=1+.25*p}],
// L2 «¿Y el agua se pinta…»
[A(18)-G,(t,p,d)=>{const e=ss(.1,1,p);esc(lerp(1.0,1.05,p),540,960,()=>{gente({chavo:{brow:.8,ly:.3},senor:{brow:.6,ly:.4},abuela:{brow:.6,ly:.4}});MA(540,850,.78,{open:mouth(t),brow:1.3,ang:-.8,ly:.8,lid:1,L:'cheeks',R:'cheeks'});AG(1350);mancha(x,540,1500,lerp(60,520,e),'rgba(28,60,214,.62)',t);aro(x,540,1385,360,2)})}],
// «…de azul?» todos senalan
[A(22)-G,(t,p,d)=>{const o={open:.9,brow:1.5,ang:-1,lid:1,smile:-1};esc(lerp(1.0,1.12,p),540,960,()=>{gente({cx:430,cy:600,sx:170,sy:830,ax:905,ay:790,chavo:{...o,lx:.3,ly:.8,R:[-20,1560]},senor:{...o,lx:.8,ly:.3,R:[-40,1560]},abuela:{...o,lx:-.8,ly:.3,L:[-40,1560]}});MA(540,960,.62,{open:mouth(t),brow:1.6,ang:-1,wide:1.2,lid:1,rojo:.6,L:'cheeks',R:'cheeks'});AG(1360,.72);mancha(x,540,1750,820,'rgba(24,52,208,.62)',t);aro(x,540,1395,330,2)})}],
// L3 «Puro cuento»
[A(25)-G,(t,p,d)=>{const k=1-ss(.0,.35,d/.6),e=d<.10?lerp(2.4,1,d/.10):1+.02*Math.sin(t*20);esc(1.02+.03*hit(d,.1,.3),540,960,()=>{gente();MA(540,850,.78,{brow:.9,ang:-.2,smile:1,lx:.2,L:'cheeks',R:'cheeks'});AG(1350);if(k>0)mancha(x,540,1500,520*k,'rgba(28,60,214,.62)',t,k)});OV=()=>sello('FALSO',540,1140,e,-.10)}],
// «Pero hay algo…»
[A(27)-G,(t,p,d)=>{esc(lerp(1.05,1.30,p),540,930,()=>{gente();MA(540,880,.80,{brow:.1,ang:-.1,smile:1,lid:.7,lx:.9*Math.sin(p*5+.4),L:'down',R:'down'});AG(1395)});const q=D2;D2=()=>{q();const g=x.createRadialGradient(540,800,260,540,800,900);g.addColorStop(0,'rgba(10,8,40,0)');g.addColorStop(1,`rgba(10,8,40,${.80*ss(0,.4,p)})`);x.fillStyle=g;x.fillRect(0,0,W,H)}}],
// «…que si te delata»  alarma
[A(30)-G,(t,p,d)=>{const f=Math.sin(d*15)>0;esc(lerp(1.35,1.5,p),540,920,()=>{gente({chavo:{lx:.2,ly:.5},senor:{lx:.8},abuela:{lx:-.8}});MA(540,880,.80,{brow:1.6,ang:-1,wide:1.1,lid:1,lx:.8*Math.sin(t*11),L:'cheeks',R:'cheeks',rojo:.3});AG(1395);sudor(540,880,.8,t,5)});const q=D2;D2=()=>{q();x.fillStyle=f?'rgba(255,30,40,.30)':'rgba(20,10,50,.32)';x.fillRect(0,0,W,H)}}],
// L4 «¿Que cosa?» solo asoman los ojos
[A(34)-G,(t,p,d)=>{esc(1.0,540,960,()=>{gente();MA(540,lerp(1010,1130,ss(.0,.5,p)),.86,{open:mouth(t),brow:1.4,ang:-.7,lx:.9*Math.sin(t*4),lid:1,L:'down',R:'down'});AG(1255,.70);for(let i=0;i<7;i++){const u=(t*1.6+i/7)%1;x.beginPath();x.arc(540+90*Math.sin(i*2.3),1390-120*u,(9+i%3*6)*Math.sin(u*3.1),0,7);x.strokeStyle='#fff';x.lineWidth=6;x.stroke()}})}],
// L5 «¿Has salido…»  el ojo
[A(36)-G,(t,p,d)=>{elojo(t,.04,ss(0,.35,d/.6),.25*Math.sin(t*2.2),.06);look([lerp(1.2,.3,p),.3,lerp(10.6,9.6,p)],[0,0,0],t);cam.fov=42}],
[A(39)-G,(t,p,d)=>{const b=Math.abs(d-.42)<.09?1-Math.abs(d-.42)/.09:0;elojo(t,ss(.0,.92,p),1-b,.06*Math.sin(t*7),.02);look([0,.1,lerp(9.4,7.6,p)],[0,0,0],t);cam.fov=42;shake(.25*p,t)}],
// L6 «¡Eso es por el cloro!»
[A(42)-G,(t,p,d)=>{esc(lerp(1.0,1.06,p),540,960,()=>{gente();const r=MA(350,890,.78,{open:mouth(t),brow:.5,ang:.55,lx:.6,smile:1,lid:1,ojos:.8,L:'down',R:[235,1420]});botella(x,350+(r.R[0]-800)*.78+20,890+(r.R[1]-905)*.78-90,.62,.08*Math.sin(t*10));AG(1375)})}],
[A(45)-G,(t,p,d)=>{esc(lerp(1.42,1.55,p),540,910,()=>{gente();MA(540,880,.80,{open:mouth(t),brow:.4,ang:.7,smile:1,lid:1,ojos:.9,L:'cheeks',R:'down',rot:.04*Math.sin(t*8)});AG(1395)})}],
// L7 «Es el cloro mezclado…»
[A(47)-G,(t,p,d)=>{D2=()=>{fondoAgua(t);const e=back(d/.3);gotaP(x,540,740+18*Math.sin(t*4),1.85*e,'#5aa8ff','#2f78dc','CLORO',t,0,.05*Math.sin(t*5))}}],
[A(50)-G,(t,p,d)=>{D2=()=>{fondoAgua(t);const e=eo(d/.35),k=hit(d,.30,.3);gotaP(x,lerp(540,300,e)-20*k,830+14*Math.sin(t*4),lerp(1.85,1.38,e),'#5aa8ff','#2f78dc','CLORO',t,k>.3?3:0,.05*Math.sin(t*5));gotaP(x,lerp(1400,785,e)+20*k,850+14*Math.sin(t*4+1),1.38,'#d6f4ff','#9fdcf0','SUDOR',t,0,-.05*Math.sin(t*5))}}],
// «…y pipi»
[A(53)-G,(t,p,d)=>{const e=back(d/.28),k=hit(d,.02,.35);D2=()=>{x.save();x.translate(14*k*Math.sin(t*80),12*k*Math.sin(t*69));fondoAgua(t);gotaP(x,lerp(300,200,eo(d/.2)),570,.92,'#5aa8ff','#2f78dc','',t,3,-.18);gotaP(x,lerp(785,880,eo(d/.2)),570,.92,'#d6f4ff','#9fdcf0','',t,3,.18);const g=x.createRadialGradient(540,980,100,540,980,620);g.addColorStop(0,'rgba(255,226,70,.85)');g.addColorStop(1,'rgba(255,226,70,0)');x.fillStyle=g;x.fillRect(-100,200,1300,1500);gotaP(x,540,890,1.62*e,'#ffd83a','#f0ab18','PIPÍ',t,1,.07*Math.sin(t*9));x.restore()}}],
// L8 «¡¿Pipi de quien?!»
[A(55)-G,(t,p,d)=>{const v=vibra(t,1.4);esc(lerp(1.20,1.45,eo(p*1.3)),540,930,()=>{gente({chavo:{lx:0},senor:{lx:0},abuela:{lx:0}});MA(540+v[0],870+v[1],.80,{open:mouth(t),wide:1.3,brow:1.8,ang:-1,lid:1,ojos:.9,L:'up',R:'up'});AG(1395)},v[0],v[1])}],
// L9 «De todos» silban disimulando
[A(58)-G,(t,p,d)=>{const y=q=>10*Math.sin(t*5+q);const o={open:.14,brow:1.3,ang:-.3,ly:-.8,lid:1,ojos:.8};esc(lerp(1.0,1.06,p),540,960,()=>{nada('chavo',540,640+y(0),.58,{...o,lx:-.8},.06*Math.sin(t*4));nada('senor',235,960+y(1),.62,{...o,smile:0,lx:-.8},-.05*Math.sin(t*4));nada('abuela',850,960+y(2),.62,{...o,lx:.8},.05*Math.sin(t*4+1));AG(1430,.70);for(const[X,Y]of[[640,560],[370,820],[960,820]])for(let i=0;i<2;i++){const u=(t*1.1+i*.5+X*.01)%1;x.globalAlpha=1-u;x.font=F(90);x.textAlign='center';txt('♪',X+70*u,Y-170*u,90,'#ffe04a',.14);x.globalAlpha=1}})}],
// «En una alberca calcularon…» caen garrafones
[A(60)-G,(t,p,d)=>{const T0=A(60)-G;esc(1.0,540,960,()=>{AG(1330,.9);garr(t,T0)})}],
[A(64)-G,(t,p,d)=>{const T0=A(60)-G,k=hit(d,.0,.3);esc(lerp(1.03,1.12,p)+.03*k,540,1000,()=>{AG(1330,.9);garr(t,T0);MA(880,1240,.40,{open:.8,brow:1.7,ang:-1,wide:1.2,lid:1,ojos:.9,lx:-.7,ly:-.5,L:'cheeks',R:'cheeks'});AG(1530,.75)})}],
// L10 «¡Yo no fui!»
[A(68)-G,(t,p,d)=>{const v=vibra(t,1),o={lid:1,ojos:1,brow:-.3,ang:.8,smile:-1,ly:.35},e=ss(.25,1,p);esc(lerp(1.0,1.10,p),540,960,()=>{nada('chavo',540,520,.44,{...o,lx:0,ly:.9});nada('senor',180,760,.56,{...o,lx:.85});nada('abuela',900,740,.54,{...o,lx:-.85});MA(540+v[0],1010+v[1],.66,{open:mouth(t),wide:1.2,brow:1.7,ang:-1,lid:1,ojos:1,lx:.7*Math.sin(t*8),L:'open',R:'open'});AG(1430,.74);mancha(x,540,1600,lerp(20,620,e),'rgba(255,214,40,.70)',t,ss(.2,.4,p));aro(x,540,1465,350,2)})}],
];
function garr(t,T0){const F5=[5,4,3,2,1];let i=0;const dt=Math.max(.05,(A(66)-T0)/15);for(let f=0;f<5;f++)for(let c=0;c<F5[f];c++){const a=T0+.05+i*dt,u=clamp((t-a)/.22);i++;if(u<=0)continue;const X=540+(c-(F5[f]-1)/2)*186,Y=1300-f*196,y=lerp(-300,Y,u*u);garrafon(x,X,y-(u>=1?14*Math.abs(Math.sin((t-a-.22)*14))*Math.exp(-(t-a-.22)*8):0),.80,(1-u)*.6*(i%2?1:-1))}}
function back(u){u=clamp(u);const c=1.9;return 1+(c+1)*(u-1)**3+c*(u-1)**2}

export const cuts=S.map(s=>Math.round(s[0]*30)/30);
function litros(t){const T0=A(60)-G,dt=Math.max(.05,(A(66)-T0)/15);return clamp(Math.floor((t-T0-.05-.18)/dt)+1,0,15)*5}
function counter(t){const X=540,Y=300;const pop=t0=>back((t-t0)/.25);
 if(t<A(8)-G){pill('¿TÚ LO HAS HECHO?',X,Y,90,'#ffd52e','#1c0a0c',lerp(1,1.04,Math.abs(Math.sin(t*4))));return}
 if(t>=A(12)-G&&t<A(18)-G){const n=Math.round(lerp(82,99,ss(A(12),A(17),t)));pill(`VEJIGA AL ${n} %`,X,Y,92,n>95?'#e2332b':'#ffd52e',n>95?'#fff':'#1c0a0c',pop(A(12)-G)*(n>95?1+.03*Math.sin(t*26):1));return}
 if(t>=A(29)-G&&t<A(36)-G){pill('¿QUÉ TE DELATA?',X,Y,92,'#ffd52e','#1c0a0c',pop(A(29)-G));return}
 if(t>=A(36)-G&&t<A(47)-G){const e=A(36)-G;pill('MÁNDASELO AL QUE',X,238,72,'#ffd52e','#1c0a0c',pop(e));pill('DICE QUE ÉL NUNCA',X,346,72,'#ffffff','#1c0a0c',pop(e+.08));return}
 if(t>=A(60)-G&&t<A(68)-G){const n=litros(t),f=n>=75;pill(f?'¡75 LITROS!':`${n} LITROS`,X,Y,f?116:92,f?'#e2332b':'#ffd52e',f?'#fff':'#1c0a0c',f?1+.04*Math.sin(t*16):1);return}}
const grp=[];{let g=[];words.forEach((w,i)=>{const n=words[i+1];g.push(i);const L=g.map(q=>words[q].w).join(' ').length;if(!n||n.l!==w.l||/[.!?…:,]$/.test(w.w)||g.length>=3||L+n.w.length>17){grp.push(g);g=[]}})}
function subs(t){let gi=-1;grp.forEach((g,i)=>{if(words[g[0]].a-.09<=t)gi=i});if(gi<0)return;const g=grp[gi],end=words[g[g.length-1]].b+.35;if(t>end&&gi<grp.length-1&&words[grp[gi+1][0]].a-t>.05&&t>end)return;const n=94,a=g.map(i=>words[i].w.toUpperCase());x.font=F(n);const sp=24;let w=a.map(q=>x.measureText(q).width),tot=w.reduce((p,q)=>p+q,0)+sp*(a.length-1);const k=Math.min(1,840/tot);const pop=lerp(.88,1,eo((t-words[g[0]].a+.05)/.12));x.save();x.translate(520,1480);x.scale(k*pop,k*pop);let X=-tot/2;const m=words[g[0]].s==='M';a.forEach((q,j)=>{const on=t>=words[g[j]].a-.04&&(j===g.length-1||t<words[g[j+1]].a-.04);txt(q,X+w[j]/2,0,n,on?(m?'#ff7ac0':'#ffd93b'):'#fff');X+=w[j]+sp});x.restore()}
export function frame(t,ov=1){let i=0;while(i<cuts.length-1&&t>=cuts[i+1]-1e-4)i++;const a=cuts[i],b=cuts[i+1]??DUR;reset();Q.T.value=t;S[i][1](t,clamp((t-a)/(b-a)),t-a);x.globalAlpha=1;if(D2)D2();else{cam.updateProjectionMatrix();cam.updateMatrixWorld();board.visible=mini.visible;if(mini.visible){pose.rot=(pose.rot||0)+gira;pinta();board.position.copy(mini.position);board.scale.copy(mini.scale);board.quaternion.copy(cam.quaternion)}draw(t);x.drawImage(gcv,0,0)}
 if(ov&&OV)OV();if(ov){counter(t);subs(t)}return cv.toDataURL('image/jpeg',.94)}

export function portada(){reset();Q.T.value=1.3;const t=1.3;x.setTransform(1,0,0,1,0,0);x.globalAlpha=1;x.drawImage(FA,540-700*.92,-170,1400*.92,2300*.92);
 x.save();x.translate(540,892);x.scale(.88,.88);x.translate(-540,-960);
 const o={lid:1,ojos:1,brow:-.2,ang:.7,smile:-1,ly:.2};nada('senor',165,900,.50,{...o,lx:.9});nada('abuela',915,900,.48,{...o,lx:-.9});
 MA(540,1045,.76,{open:.9,wide:1.25,brow:1.8,ang:-1,lid:1,rojo:.35,L:'cheeks',R:'cheeks'});AG(1430,.72);mancha(x,540,1800,600,'rgba(255,214,40,.80)',t);sudor(540,1045,.76,t,4);
 txt('¿TE HACES PIPÍ',540,372,116,'#fff',.18);txt('EN LA ALBERCA?',540,512,134,'#ffd52e',.17);x.save();x.translate(540,1600);x.rotate(-.035);pill('ESTO TE DELATA',0,0,96,'#ffffff','#1c0a0c');x.restore();x.restore();return cv.toDataURL('image/png')}

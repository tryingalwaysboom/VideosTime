import * as THREE from 'three';import {scene,cam} from './scene.js';import {draw,cv as gcv,post,R as REN} from './gl.js';
import {RoomEnvironment} from './node_modules/three/examples/jsm/environments/RoomEnvironment.js';
import {V,lerp,clamp,ss,eo,rng,noise1,mesh,cap,ell,hand,tex as Q0} from './lib.js';import {arroba2,ropa,mateo2d,OL as TIN,SK} from './puppet.js';import {persona,gota,crac,fiesta,pasillo,letrero,popo,puertaS,bascula,silla,sala,cera} from './gente.js';import * as Q from './mundo.js';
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






const FC=fiesta(),FP=pasillo(),FS=sala();
const tri=Q.tunnel(0,40,2.0,{a:[.58,.13,.15],b:[1.0,.46,.44]});
const all=[tri];all.forEach(o=>scene.add(o));bub.castShadow=false;
let D2=null,OV=null;function reset(){for(const o of all)o.visible=false;mini.visible=false;bub.visible=false;mini.position.set(0,0,0);mini.rotation.set(0,0,0);mini.scale.setScalar(1);D2=OV=null;gira=0;res=.6;pose={};board.visible=true;board.material.uniforms.c.value.set(1,.97,.92);board.renderOrder=2;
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

const raf=(t,X,Y,n,al,dir=1,v=1.6,w=9)=>{x.save();x.lineCap='round';for(let i=0;i<n;i++){const u=((t*v*(.7+.6*((i*37)%10)/10)+i*.137)%1),q=dir>0?u:1-u,a=i*2.399,r0=90+q*q*1150,l=60+q*q*260;x.globalAlpha=al*Math.min(1,q*4)*Math.min(1,(1-q)*5);x.beginPath();x.moveTo(X+Math.cos(a)*r0,Y+Math.sin(a)*r0*1.35);x.lineTo(X+Math.cos(a+.04)*(r0+l),Y+Math.sin(a+.04)*(r0+l)*1.35);x.strokeStyle='#e9f8ff';x.lineWidth=w*(.4+q*1.6);x.stroke()}x.restore()};
const oscuro=(k,X=540,Y=850,r=300)=>{const g=x.createRadialGradient(X,Y,r,X,Y,r+620);g.addColorStop(0,'rgba(8,4,26,0)');g.addColorStop(1,`rgba(8,4,26,${k})`);x.fillStyle=g;x.fillRect(0,0,W,H)};


const G=.07;
function esc(z,X,Y,f,sx=0,sy=0,B=FC){D2=()=>{x.save();x.translate(540+sx,960+sy);x.scale(z,z);x.translate(-X,-Y);x.filter='blur(2px)';x.drawImage(B,540-700*.92,960-1150*.92,1400*.92,2300*.92);x.filter='none';f();x.restore()}}
function tripa(t,s,dir=1,sh=1,lk=10){tri.visible=true;const c=Q.ctr(s),q=Q.ctr(s+dir*3.2);L('in',c);tri.material.uniforms.lp.value.set(c.x-.5,c.y+.9,c.z+dir*-.6);tri.material.uniforms.lk.value=lk;look([c.x,c.y,c.z],[q.x,q.y,q.z],t,2*sh,.03*Math.sin(t*5));cam.fov=68}
const sombra=(X,Y,w)=>{x.beginPath();x.ellipse(X,Y,w,w*.20,0,0,7);x.fillStyle='rgba(60,6,14,.38)';x.fill()};
const inv=(o={})=>{const t=Q.T.value;PE('abuela',165,900,.46,{legs:true,lx:.8,brow:.8,ang:.2,...o.abuela});PE('chavo',800,690,.36,{legs:true,lx:-.7,ly:.4,smile:1,...o.chavo});PE('senor',905,930,.46,{legs:true,lx:-.8,brow:.4,ang:.4,...o.senor})};
// Mateo aguantandose: baila de un pie a otro
const APR=(cx,cy,s,t,k,o={})=>{const v=vibra(t,1.2+k*1.6),b=Math.sin(t*13);MA(cx+v[0]+b*14*k,cy+v[1]+Math.abs(b)*-10*k,s,{rojo:.45+.4*k,soplo:o.open>.3||mouth(t)>.25?0:.55+.25*Math.sin(t*15),brow:.7,ang:.75,lid:.82,lx:.6*Math.sin(t*7),smile:-1,L:'hold',R:'hold',rot:.05*b*k,...o})};
const S=[
// L0 «¡¿Y si me…»  ya no puede mas
[0,(t,p)=>{esc(lerp(1.02,1.12,p),540,900,()=>{inv();APR(540,870,.80,t,.8);sudor(540,870,.8,t,5)})}],
[A(3)+.02,(t,p)=>{esc(lerp(1.50,1.78,p),540,890,()=>{inv();APR(540,870,.80,t,1.2,{lid:1,wide:1.15,brow:1.5,ang:-.6,ly:.3});sudor(540,870,.8,t+.3,5)})}],
// «…la popo?!»  adentro, frente a la salida cerrada
[A(5)-.04,(t,p,d)=>{tripa(t,2.0+.5*p);OV=()=>{puertaS(x,540,720,.80*back(d/.2+.25));sombra(540,1330,230);popo(x,520,1090-70*Math.abs(Math.sin(t*11)),.78*back(d/.22+.1),t,{ex:0,lx:.2,ly:-.6,L:[-230,-60+30*Math.sin(t*22)]})}}],
// L1 «Se cansa de esperar…»
[A(7)-G,(t,p,d)=>{tripa(t,2.5+.3*p);const e=eo(d/.25);OV=()=>{const z=lerp(1.0,1.12,p);x.save();x.translate(540,960);x.scale(z,z);x.translate(-540,-960);puertaS(x,540,560,1.0,d>.55?0:0);sombra(540,1400,310);popo(x,520,1010,1.18,t,{ex:1,lx:-.7,ly:.7,reloj:1,L:[lerp(-270,-262,e),lerp(170,-30,e)],rot:.03*Math.sin(t*6)});x.restore()}}],
// «…y se regresa»
[A(10)-G,(t,p,d)=>{tripa(t,lerp(4,6.2,p),1);OV=()=>{const e=ss(0,1,p),s=lerp(1.05,.36,e),b=Math.sin(t*15);const X=540+40*Math.sin(p*3),Y=lerp(1010,800,e)-22*s*Math.abs(b);sombra(X,lerp(1370,935,e),270*s);popo(x,X,Y,s,t,{atras:p<.62?1:0,ex:1,lx:-.3,paso:b,rot:.07*b,L:p>.62?[-250,-150+40*Math.sin(t*20)]:[-250,170]})}}],
// L2 «¡¿Para arriba?!»
[A(13)-G,(t,p,d)=>{const v=vibra(t,1),e=ss(.05,.95,p);esc(lerp(1.0,1.06,p),540,960,()=>{inv({abuela:{brow:1.3},senor:{brow:1.3}});MA(540+v[0],700+v[1],.62,{legs:true,open:mouth(t),brow:1.8,ang:-1,lid:1,ly:1,wide:1.2,L:[60,1500],R:[60,1500]});const Y=lerp(1370,1140,e),X=540+40*Math.sin(e*6);x.save();x.beginPath();x.rect(200,1062,700,700);x.clip();x.beginPath();x.ellipse(X,Y,118,96,0,0,7);x.fillStyle='#ffdd55';x.fill();x.beginPath();x.ellipse(X,Y,118,96,0,.3,2.6);x.strokeStyle='#c98a10';x.lineWidth=18;x.lineCap='round';x.stroke();x.beginPath();x.ellipse(X,Y,118,96,0,3.4,5.9);x.strokeStyle='#e0a41c';x.lineWidth=9;x.stroke();x.restore();for(const s of[-1,1]){const u=(t*2.2)%1,X=540+s*250;x.globalAlpha=1-u*.7;x.save();x.translate(X-(s>0?40:-40),1270-120*u);x.beginPath();x.moveTo(0,-70);x.lineTo(62,0);x.lineTo(26,0);x.lineTo(26,80);x.lineTo(-26,80);x.lineTo(-26,0);x.lineTo(-62,0);x.closePath();x.fillStyle='#e2332b';x.fill();x.strokeStyle=TIN;x.lineWidth=14;x.stroke();x.restore();x.globalAlpha=1}})}],
// L3 «Y ahi se seca»
[A(15)-G,(t,p,d)=>{tripa(t,7+.3*p,1,1,13);const e=ss(.05,.95,p);OV=()=>{sombra(540,1330,280);for(let i=0;i<14;i++){const u=(t*1.25+i*.137)%1,a=i*2.399,r=160+520*u;x.globalAlpha=Math.min(1,(1-u)*2.4)*Math.min(1,u*8);gota(x,540+Math.cos(a)*r,930+Math.sin(a)*r*1.05,.95,a+Math.PI/2);x.globalAlpha=1}popo(x,540+6*Math.sin(t*50)*e,970,lerp(1.18,1.04,e),t,{ex:2,seco:e,lx:.6*Math.sin(t*9),mal:0,L:[-230,-40],R:[230,-40]})}}],
// «dura como piedra»
[A(19)-G,(t,p,d)=>{tripa(t,7.6+.2*p,1,1,13);const t0=A(21)-A(19)+G,k=d<t0?0:1,h=hit(d,t0,.45),f=k?0:1-ss(.2,1,d/t0);shake(2.0*h,t);OV=()=>{const Y=k?1010:lerp(930,860,Math.sin(Math.min(1,d/t0)*3.14/1.2));sombra(540,1390,k?330:240);if(k&&h>.02)for(let i=0;i<16;i++){const a=i*.393,u=1-h,r=250+340*u;x.globalAlpha=h;x.beginPath();x.ellipse(540+Math.cos(a)*r,1370+Math.sin(a)*r*.25,46*(1+u),34*(1+u),0,0,7);x.fillStyle='#f0d2c4';x.fill();x.globalAlpha=1}popo(x,540+(k?0:12*Math.sin(t*70)),Y+14*h*Math.sin(t*60),1.22,t,{ex:k?3:2,seco:1,roca:k?1:ss(.3,1,d/t0)*.55,mal:0,L:[-262,150],R:[262,150]})}}],
// L4 «¿Y si nunca voy?»
[A(22)-G,(t,p,d)=>{const e=eo(d/.6);esc(lerp(1.0,1.05,p),540,960,()=>{inv({abuela:{brow:1.6,ang:-.9,open:.6},senor:{brow:1.6,ang:-.9,open:.6},chavo:{brow:1.5,open:.5,smile:-1}});MA(540,800,.66,{inf:e*(.72+.05*Math.sin(t*9)),open:mouth(t),brow:1.7,ang:-.9,lid:1,ly:.8,L:[60,1700],R:[60,1700],rot:.03*Math.sin(t*5)})})}],
// L5 «A un enfermo le sacaron»  bascula
[A(26)-G,(t,p,d)=>{esc(lerp(1.0,1.06,p),540,960,()=>{const v=lerp(0,8.5,p*p);bascula(x,540,1100,.80,v,t);const n=5;for(let i=0;i<n;i++){const u=clamp((d-.10-i*.24)/.18);if(u<=0)continue;const px=[420,540,660,480,600][i],py=[668,676,668,588,588][i];const k=u>=1?Math.exp(-(d-.28-i*.24)*9)*Math.abs(Math.sin((d-.28-i*.24)*22)):0;popo(x,px,lerp(-160,py,u*u)-22*k,.30,t,{roca:1,ex:3,mal:0,ch:0,gorra:0,L:[-240,170],R:[240,170]})}},0,0,FS)}],
// «trece kilos»
[A(31)-G,(t,p,d)=>{const t0=A(32)-A(31)+G,q=d>t0,h=hit(d,t0,.5),v=q?13+.2*Math.sin(t*50):lerp(8.5,13,eo(d/t0));esc(lerp(1.14,1.24,p)+.06*h,540,1010,()=>{bascula(x,540,1100,.80,v,t,q?eo((d-t0)/.18):0);[[420,668],[540,676],[660,668],[480,588],[600,588]].forEach(([a,b],i)=>popo(x,a+(q?8*Math.sin(t*50+i):0),b-60*h*Math.abs(Math.sin(i+1)),.30,t,{roca:1,ex:q?2:3,mal:0,gorra:0,L:[-240,170],R:[240,170]}));if(q)for(let i=0;i<9;i++){const u=clamp((d-t0)*1.2),a=i*.7+.3;x.save();x.translate(540+Math.cos(a)*(260+620*u),1100+Math.sin(a)*(260+620*u)+420*u*u);x.rotate(t*9+i);x.beginPath();x.moveTo(-26,20);x.lineTo(4,-34);x.lineTo(28,18);x.closePath();x.fillStyle='rgba(225,244,255,.95)';x.fill();x.strokeStyle=TIN;x.lineWidth=9;x.stroke();x.restore()}},14*h*Math.sin(t*81),12*h*Math.sin(t*69),FS)}],
// L6 «¡¿De popo?!»
[A(33)-G,(t,p,d)=>{const v=vibra(t,1.8);esc(lerp(1.20,1.72,eo(p*1.15)),540,930,()=>{inv({abuela:{lx:.2,open:.6},senor:{lx:-.2,open:.6}});MA(540+v[0],870+v[1],.80,{open:mouth(t),wide:1.35,brow:2,ang:-1,lid:1,L:'cheeks',R:'cheeks'})},v[0],v[1])}],
// L7 «Parecia embarazado»
[A(35)-G,(t,p,d)=>{const e=eo(d/.4),w=Math.sin(t*4);esc(lerp(1.0,1.05,p),540,960,()=>{silla(x,225,1400,.80);PE('abuela',235,lerp(760,800,e),.42,{legs:true,lx:.9,smile:1,brow:.9,R:[-60,1650],L:'down'});PZ(600+5*w,790,.56,t,{open:.0,lid:1,brow:1.2,ang:-.7,lx:-.4,ly:.4})},0,0,FS)}],
// «de nueve meses»  ultrasonido
[A(38)-G,(t,p,d)=>{const e=back(d/.28);esc(lerp(1.38,1.55,p),585,1190,()=>{PZ(585,790,.56,t,{open:0,lid:1,brow:1.4,ang:-.8,ly:1});const X=585,Y=1300,r=185*e;x.save();x.beginPath();x.arc(X,Y,r,0,7);x.fillStyle='#0c1c3c';x.fill();x.clip();for(let i=0;i<90;i++){const a=(i*137.5+Math.floor(t*15)*31)%360,q=((i*53+Math.floor(t*15)*17)%100)/100*r;x.fillStyle=`rgba(150,190,255,${.10+.2*((i*7)%10)/10})`;x.fillRect(X+Math.cos(a)*q,Y+Math.sin(a)*q,9,5)}popo(x,X,Y+6+5*Math.sin(t*6),.50*e,t,{ex:0,mal:0,ch:1,gorra:0,rot:.12*Math.sin(t*4),lx:.2});x.restore();x.beginPath();x.arc(X,Y,r,0,7);x.strokeStyle=TIN;x.lineWidth=20;x.stroke();x.beginPath();x.arc(X,Y,r,0,7);x.strokeStyle='#7fe0ff';x.lineWidth=9;x.stroke()},0,0,FS)}],
// L8 «¡No!»
[A(40)-G,(t,p,d)=>{const h=hit(d,.04,.4),v=vibra(t,1.4);esc(lerp(1.0,1.05,p),540,960,()=>{MA(540+v[0],1050+v[1],.70,{open:mouth(t),wide:1.25,brow:2,ang:-1,lid:1,ly:-1,rojo:.4,L:'up',R:'up'});letrero(x,540,520,.92*back(d/.18+.2),.10*Math.sin(d*22)*Math.exp(-d*3))},8*h*Math.sin(t*80),0,FP)}],
// «¡Esta ocupado!»  y otra vez a aguantar
[A(41)-G,(t,p,d)=>{esc(lerp(1.0,1.10,p),540,900,()=>{letrero(x,540,285,.58,.03*Math.sin(t*6));APR(540,900,.80,t,lerp(.5,1.1,p),{open:mouth(t)});sudor(540,900,.8,t,5)},0,0,FP)}],
];
// el senor con panzota
function PZ(cx,cy,s,t,o){PE('senor',cx,cy,s,{legs:true,...o});mano(cx,cy,s,q=>{const b=1+.012*Math.sin(t*5);q.save();q.translate(800,1960);q.scale(b,b);const PP=()=>{q.beginPath();q.moveTo(-440,-330);q.bezierCurveTo(-700,-120,-690,470,-330,600);q.quadraticCurveTo(0,700,330,600);q.bezierCurveTo(690,470,700,-120,440,-330);q.quadraticCurveTo(0,-500,-440,-330);q.closePath();};PP();q.fillStyle='#8fd3ec';q.fill();q.save();q.clip();q.beginPath();q.rect(-800,-600,1600,1500);q.ellipse(-110,40,590,560,0,0,7);q.fillStyle='#63b4d4';q.fill('evenodd');for(let i=0;i<26;i++){q.beginPath();q.arc(-560+(i%7)*190+(Math.floor(i/7)%2)*95,-300+Math.floor(i/7)*240,15,0,7);q.fillStyle='rgba(255,255,255,.6)';q.fill()}q.restore();PP();q.strokeStyle=TIN;q.lineWidth=18;q.stroke();q.beginPath();q.arc(0,250,22,0,7);q.fillStyle='#4a9cbd';q.fill();q.restore();for(const e of[-1,1]){q.beginPath();q.moveTo(800+e*430,1640);q.quadraticCurveTo(800+e*690,1800,800+e*400,1990);q.lineCap='round';q.strokeStyle=TIN;q.lineWidth=176;q.stroke();q.strokeStyle='#8fd3ec';q.lineWidth=148;q.stroke();q.beginPath();q.arc(800+e*360,2010,84,0,7);q.fillStyle='#eab48a';q.fill();q.strokeStyle=TIN;q.lineWidth=15;q.stroke()}})}
function back(u){u=clamp(u);const c=1.9;return 1+(c+1)*(u-1)**3+c*(u-1)**2}




export const cuts=S.map(s=>Math.round(s[0]*30)/30);
function counter(t){const X=540,Y=300;const pop=t0=>back((t-t0)/.22);
 if(t<A(5)-.04){pill('¿TÚ TE LA AGUANTAS?',X,Y,90,'#ffd52e','#1c0a0c',lerp(1,1.04,Math.abs(Math.sin(t*4))));return}
 if(t>=A(22)-G&&t<A(31)-G){const e=A(22)-G;pill('MÁNDASELO AL QUE',X,238,72,'#ffd52e','#1c0a0c',pop(e));pill('SOLO VA EN SU CASA',X,346,72,'#ffffff','#1c0a0c',pop(e+.08));return}
 if(t>=A(32)-.03&&t<A(35)-G){pill('¡13 KILOS!',X,Y,118,'#e2332b','#fff',pop(A(32)-.03)*(1+.03*Math.sin(t*22)));return}}
const grp=[];{let g=[];words.forEach((w,i)=>{const n=words[i+1];g.push(i);const L=g.map(q=>words[q].w).join(' ').length;if(!n||n.l!==w.l||/[.!?…:,]$/.test(w.w)||g.length>=3||L+n.w.length>17){grp.push(g);g=[]}})}
function subs(t){let gi=-1;grp.forEach((g,i)=>{if(words[g[0]].a-.09<=t)gi=i});if(gi<0)return;const g=grp[gi],end=words[g[g.length-1]].b+.35;if(t>end&&gi<grp.length-1&&words[grp[gi+1][0]].a-t>.05&&t>end)return;const n=94,a=g.map(i=>words[i].w.toUpperCase());x.font=F(n);const sp=24;let w=a.map(q=>x.measureText(q).width),tot=w.reduce((p,q)=>p+q,0)+sp*(a.length-1);const k=Math.min(1,840/tot);const pop=lerp(.88,1,eo((t-words[g[0]].a+.05)/.12));x.save();x.translate(520,1480);x.scale(k*pop,k*pop);let X=-tot/2;const m=words[g[0]].s==='M';a.forEach((q,j)=>{const on=t>=words[g[j]].a-.04&&(j===g.length-1||t<words[g[j+1]].a-.04);txt(q,X+w[j]/2,0,n,on?(m?'#ff7ac0':'#ffd93b'):'#fff');X+=w[j]+sp});x.restore()}
export function frame(t,ov=1){let i=0;while(i<cuts.length-1&&t>=cuts[i+1]-1e-4)i++;const a=cuts[i],b=cuts[i+1]??DUR;reset();Q.T.value=t;S[i][1](t,clamp((t-a)/(b-a)),t-a);x.globalAlpha=1;if(D2)D2();else{cam.updateProjectionMatrix();cam.updateMatrixWorld();board.visible=mini.visible;if(mini.visible){pose.rot=(pose.rot||0)+gira;pinta();board.position.copy(mini.position);board.scale.copy(mini.scale);board.quaternion.copy(cam.quaternion)}draw(t);x.drawImage(gcv,0,0)}
 if(ov&&OV)OV();if(ov){counter(t);subs(t)}return cv.toDataURL('image/jpeg',.94)}




export function portada(){reset();Q.T.value=1.3;const t=1.3;x.setTransform(1,0,0,1,0,0);x.globalAlpha=1;x.drawImage(FC,540-700*.92,-150,1400*.92,2300*.92);
 x.save();x.translate(540,892);x.scale(.88,.88);x.translate(-540,-960);
 inv({abuela:{brow:1.5,open:.6,ang:-.8},senor:{brow:1.5,open:.6,ang:-.8},chavo:{lid:1}});MA(540,1055,.74,{rojo:.75,soplo:.8,brow:.8,ang:.7,lid:1,ly:.2,smile:-1,L:'hold',R:'hold'});sudor(540,1055,.74,t,5);
 txt('¿TE AGUANTAS',540,384,108,'#fff',.18);txt('LA POPÓ?',540,556,160,'#ffd52e',.16);x.save();x.translate(540,1600);x.rotate(-.035);pill('MIRA A DÓNDE SE VA',0,0,88,'#ffffff','#1c0a0c');x.restore();x.restore();return cv.toDataURL('image/png')}

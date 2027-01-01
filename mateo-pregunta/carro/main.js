import * as THREE from 'three';import {scene,cam} from './scene.js';import {draw,cv as gcv,post,R as REN} from './gl.js';
import {RoomEnvironment} from './node_modules/three/examples/jsm/environments/RoomEnvironment.js';
import {V,lerp,clamp,ss,eo,rng,noise1,mesh,cap,ell,hand,tex as Q0} from './lib.js';import {arroba2,ropa,mateo2d,OL as TIN,SK} from './puppet.js';import {persona,gota,crac,equis,elip,traza,mezclaHex,burbuja,gente2,lago,agual,dentro,puertaC,autoR,carro,caballo,celular,ambulancia,martillo,cinto,hebilla,dedo,botones,palanca,cronometro,splash,bano2} from './gente.js';import * as Q from './mundo.js';import {mergeGeometries} from './node_modules/three/examples/jsm/utils/BufferGeometryUtils.js';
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









const BL=lago(),BD=dentro(BL);
// ---- 3D: pulmones y costillas
const tor=new THREE.Group(),PU=[],AR=[];{const pm=new THREE.MeshPhysicalMaterial({vertexColors:true,roughness:.42,clearcoat:.55,clearcoatRoughness:.3,envMapIntensity:.6});for(const s of[-1,1]){const g=new THREE.Group();g.add(mesh([ell([0,-.28,0],[.66,.92,.52],'#ff8f9f',.3),ell([-s*.08,.52,0],[.40,.62,.38],'#ff9fae',.35),ell([s*.16,-.78,.02],[.56,.46,.46],'#f27f92',.3)],.05,pm));g.position.set(s*.86,-.05,0);tor.add(g);PU.push(g)}
 const tq=[cap([0,2.5,0],[0,1.05,0],.17,.17,'#ffd9c9',.05),cap([0,1.1,0],[-.72,.42,.02],.13,.10,'#ffd0c0',.12),cap([0,1.1,0],[.72,.42,.02],.13,.10,'#ffd0c0',.12)];for(let i=0;i<7;i++)tq.push(ell([0,2.4-i*.19,0],[.205,.045,.205],'#fff0e6',.02));tor.add(mesh(tq,.04,pm));
 const hm=new THREE.MeshPhysicalMaterial({color:'#fff3dc',roughness:.45,clearcoat:.3,envMapIntensity:.5,transparent:true,opacity:.34});for(let i=0;i<5;i++)for(const s of[-1,1]){const y=1.25-i*.52,w=1.35+.42*Math.sin((i+1)*.5),pts=[];for(let j=0;j<=14;j++){const a=-1.5+j/14*2.9;pts.push(V(s*w*Math.cos(a)*1.05,y-.34*Math.sin(a+.4),.95*Math.sin(a)))}tor.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts),40,.07,10),hm))}
}

const dia=mesh([ell([0,-1.95,0],[1.75,.34,.95],'#c8323e',.2),ell([-.7,-1.85,.1],[.8,.34,.8],'#d8434c',.3),ell([.7,-1.85,.1],[.8,.34,.8],'#d8434c',.3)],.06,new THREE.MeshPhysicalMaterial({vertexColors:true,roughness:.4,clearcoat:.5,envMapIntensity:.5}));tor.add(dia);
// ---- 3D: vidrio templado (se deshace) y parabrisas (telarana)
const vid=new THREE.Group();const fondoT=new THREE.CanvasTexture(BL);fondoT.colorSpace=THREE.SRGBColorSpace;const fondoM=new THREE.Mesh(new THREE.PlaneGeometry(14,23),new THREE.MeshBasicMaterial({map:fondoT}));fondoM.position.set(0,-1.2,-5);vid.add(fondoM);
const placa=new THREE.Mesh(new THREE.BoxGeometry(7,10,.07),new THREE.MeshPhysicalMaterial({color:'#bfe3ff',transparent:true,opacity:.26,roughness:.05,clearcoat:1,envMapIntensity:1.8,depthWrite:false}));vid.add(placa);
const HX=.62,HY=-1.15,CU=[];const cub=new THREE.InstancedMesh(new THREE.BoxGeometry(.172,.172,.075),new THREE.MeshPhysicalMaterial({color:'#d4f0ff',transparent:true,opacity:.36,roughness:.08,clearcoat:1,envMapIntensity:1.9}),30*46);{const R=rng(8);for(let i=0;i<30;i++)for(let j=0;j<46;j++){const X=(i-14.5)*.18,Y=(j-22.5)*.18;CU.push({X:X+(R()-.5)*.03,Y:Y+(R()-.5)*.03,r:Math.hypot(X-HX,Y-HY),a:R()*6,b:R()*6,v:R(),w:R()})}}cub.frustumCulled=false;vid.add(cub);
const WB=document.createElement('canvas');WB.width=WB.height=1400;{const y=WB.getContext('2d'),R=rng(4);y.translate(700,700);y.lineCap=y.lineJoin='round';const N=17,A_=[...Array(N)].map((_,i)=>i/N*6.283+R()*.25),L_=A_.map(()=>430+R()*250),P_=A_.map((a,i)=>{const p=[[0,0]];for(let k=1;k<=9;k++){const r=L_[i]*k/9;p.push([Math.cos(a+(R()-.5)*.10)*r,Math.sin(a+(R()-.5)*.10)*r])}return p});for(const[w,c]of[[13,'rgba(20,30,60,.5)'],[6,'#fff']]){y.strokeStyle=c;y.lineWidth=w;P_.forEach(p=>{y.beginPath();p.forEach(([a,b],i)=>i?y.lineTo(a,b):y.moveTo(a,b));y.stroke()});for(let k=1;k<8;k++){y.beginPath();for(let i=0;i<=N;i++){const[a,b]=P_[i%N][k];i?y.lineTo(a,b):y.moveTo(a,b)}y.stroke()}}y.fillStyle='rgba(255,255,255,.8)';y.beginPath();y.arc(0,0,46,0,7);y.fill()}
const webT=new THREE.CanvasTexture(WB),web_=new THREE.Mesh(new THREE.PlaneGeometry(4.6,4.6),new THREE.MeshBasicMaterial({map:webT,transparent:true,depthWrite:false}));web_.position.set(0,.1,.06);web_.renderOrder=3;vid.add(web_);
const mar3=new THREE.Group();mar3.add(mesh([cap([0,0,1.1],[0,0,.34],.30,.30,'#ff7a1f',.05),cap([0,0,.30],[0,0,-.36],.21,.03,'#e6eef8',.03),cap([0,0,.9],[.9,-2.6,1.7],.19,.22,'#ff7a1f',.1),cap([0,0,1.1],[0,0,1.5],.30,.26,'#d95d10',.05)],.035,new THREE.MeshPhysicalMaterial({vertexColors:true,roughness:.35,clearcoat:.6,envMapIntensity:.7})));mar3.rotation.y=.85;mar3.scale.setScalar(.72);mar3.children[0].position.z=.40;vid.add(mar3);mar3.traverse(o=>{o.renderOrder=5});
const dm=new THREE.Object3D();
function cubos(h){ // h: segundos desde el golpe
 CU.forEach((c,i)=>{const t0=c.r/9,u=h-t0;dm.position.set(c.X,c.Y,0);dm.rotation.set(0,0,0);if(u>0){const q=Math.max(0,u-.16-.20*c.v),e=Math.min(1,u*14);dm.position.set(c.X+(c.X-HX)*.35*q+(c.w-.5)*q,c.Y-4.9*q*q*1.5+.4*q,(.7+2.2*c.v)*q*1.6);dm.rotation.set(.22*e*Math.sin(c.a)+c.a*q*2.4,.22*e*Math.cos(c.b)+c.b*q*2.2,.10*e*Math.sin(c.b)+q*3*(c.v-.5))}dm.updateMatrix();cub.setMatrixAt(i,dm.matrix)});cub.instanceMatrix.needsUpdate=true}
const all=[tor,vid];all.forEach(o=>scene.add(o));bub.castShadow=false;
let D2=null,OV=null;function reset(){for(const o of all)o.visible=false;cub.visible=web_.visible=placa.visible=mar3.visible=false;mini.visible=false;bub.visible=false;mini.position.set(0,0,0);mini.rotation.set(0,0,0);mini.scale.setScalar(1);D2=OV=null;gira=0;res=.6;pose={};board.visible=true;board.material.uniforms.c.value.set(1,.97,.92);board.renderOrder=2;
 U.red.value=U.dark.value=U.ab.value=0;U.exp.value=1;U.bl.value=.45;cam.fov=50;cam.up.set(0,1,0);scene.background=null;REN.setClearColor('#1b1b4c',1)}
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




const G=.07,C_=(i)=>A(i)-G,fin=i=>words[i].b;
// reloj: baja de verdad de 60 a 3 y se para en «tres segundos»
const T3=A(141)+.05;const num=t=>Math.max(3,Math.ceil(60-57*t/T3-.001));
const niv=t=>lerp(1830,1290,clamp(t/56));// agua dentro del carro (pantalla)
function esc(z,X,Y,f,o={}){const{sx=0,sy=0,B=BL,fz=1,bx=0,hy=728,rot=0}=o;D2=()=>{x.save();x.translate(540+sx,960+sy);x.rotate(rot);x.scale(z,z);x.translate(-X,-Y);x.save();x.translate(540+bx,hy);x.scale(fz,fz);x.translate(-540,-hy);x.fillStyle=B===BL?'#3b2a78':'#4a2f3f';x.fillRect(-3000,-3000,7000,hy+3000);x.fillStyle=B===BL?'#16254f':'#39465e';x.fillRect(-3000,hy,7000,5000);x.filter='blur(1.5px)';if(B===BL)for(const q of[-1,1]){x.save();x.translate(540+q*1284,0);x.scale(-1,1);x.drawImage(B,-644,-98,1288,2116);x.restore()}x.drawImage(B,-104,-98,1288,2116);x.filter='none';x.restore();f();x.restore()}}
const fl=(k,c='255,255,255')=>{if(k>.02){x.fillStyle=`rgba(${c},${Math.min(1,k)})`;x.fillRect(0,0,W,H)}};
const mas=(f)=>{if(D2){const q=D2;D2=()=>{q();f()}}else{const o=OV;OV=()=>{o&&o();f()}}};
const GE=(k,cx,cy,s,o={},rot=0)=>mano(cx,cy,s,q=>gente2(q,k,{lid:blink(Q.T.value+k.length*.37),...o}),rot);
const MC=(cx,cy,s,o={},rot=0)=>{MA(cx,cy,s,o,rot);mano(cx,cy,s,q=>cinto(q),rot)};
const flecha=(X,Y,L,rot,c='#fff',w=54,k=1)=>{x.save();x.translate(X,Y);x.rotate(rot);x.beginPath();const l=L*k;x.moveTo(0,-w*.42);x.lineTo(l,-w*.42);x.lineTo(l,-w);x.lineTo(l+w*1.5,0);x.lineTo(l,w);x.lineTo(l,w*.42);x.lineTo(0,w*.42);x.closePath();x.fillStyle=c;x.fill();traza(x,13);x.restore()};
const den=(t,z,X,Y,f,o={})=>esc(z,X,Y,()=>{f();if(o.ag!==0)agual(x,t,o.ag||niv(t),.58,1600,'120,150,225','30,60,130')},{B:BD,hy:900,rot:.02*Math.sin(t*2.3)+(o.rot||0),...o});
const volante=(X,Y,s,r)=>{x.save();x.translate(X,Y);x.scale(s,s*.86);x.rotate(r);for(const[w,c]of[[92,TIN],[62,'#2b3148']]){x.beginPath();x.arc(0,0,250,0,7);traza(x,w,c);for(const a of[.4,2.74,1.571]){x.beginPath();x.moveTo(0,0);x.lineTo(Math.cos(a)*240,Math.sin(a)*240);traza(x,w*.9,c)}}elip(x,0,0,84,84);x.fillStyle='#39405a';x.fill();traza(x,15);x.restore()};
// carro flotando en el lago. h hundimiento px, r inclinacion (nariz a la izquierda abajo)
const flota=(t,X,Y,s,h,r,f,o={})=>{x.save();x.translate(X,Y+h+8*Math.sin(t*2.6));x.rotate(r+.02*Math.sin(t*2));carro(x,0,0,s,{t,...autoR,vid:o.vid??1,f});x.restore();agual(x,t,o.ag??(Y-40*s),o.al??.72)};
const ocu=(o={})=>()=>{x.save();x.translate(150,-235);x.scale(.20,.20);x.translate(-800,-905);P({legs:false,L:'up',R:'up',open:.8,brow:2,ang:-1,lid:1,...o});mateo2d(x,pose);x.restore();x.save();x.translate(-95,-225);x.scale(.20,.20);x.translate(-800,-905);gente2(x,'tio',{lid:1,brow:1.5,ang:-.6,open:.3});x.restore()};
const chorro=(t,X0,Y0,X1,Y1,w)=>{for(const[q,c]of[[w+26,TIN],[w,'#8fb4f0'],[w*.45,'#e2efff']]){x.beginPath();x.moveTo(X0,Y0);x.quadraticCurveTo(lerp(X0,X1,.55),Y0-20,X1+14*Math.sin(t*23),Y1);traza(x,q,c)}for(let i=0;i<9;i++){const u=(t*2.6+i/9)%1;elip(x,X1+Math.sin(i*2.4)*190*u,Y1-120*Math.sin(u*3.1)+40*u,26*(1-u)+8,26*(1-u)+8);x.fillStyle='#eaf3ff';x.fill();traza(x,7)}};
// Mateo visto por la ventana de la puerta
const PV=(t,X,Y,s,o,pO,rot=0)=>puertaC(x,X,Y,s,{t,...pO,f:()=>{MA(0,-330,.56,o,rot);pO&&pO.dx&&pO.dx()}});
const burb=(t,n,Y0,Y1,al=1)=>{for(let i=0;i<n;i++){const u=(t*.8+i/n)%1;x.globalAlpha=al*Math.sin(u*3.1);burbuja(x,80+((i*277)%920)+20*Math.sin(t*3+i),lerp(Y0,Y1,u),12+(i%4)*9);x.globalAlpha=1}};
const S=[
// L01
[0,(t,p)=>{const v=vibra(t,1.1);esc(lerp(1.0,1.06,p),540,900,()=>{PV(t,560+v[0],1290+v[1],1.12,{open:mouth(t),brow:2,ang:-1,lid:1,ly:.1,L:[250,1210],R:[250,1210]},{});agual(x,t,lerp(1420,1385,p),.74);splash(x,200,1400,.9,(t*1.5)%1)},{rot:-.035+.01*Math.sin(t*5)})}],
[C_(2),(t,p,d)=>{esc(lerp(1.0,1.07,p),540,960,()=>{flota(t,540,1130,.92,0,-.10,ocu())});mas(()=>{})}],
// L02
[C_(4),(t,p,d)=>{const w=Math.abs(Math.sin(t*13));den(t,lerp(1.05,1.14,p),560,960,()=>{MC(600+10*w,980,.70,{open:.3,brow:1.9,ang:-.8,lid:1,lx:-.9,ly:.4,L:[-60+60*w,1560],R:[250,1500]},-.05*w);x.save();x.translate(95,1430);x.beginPath();x.roundRect(-120,-52,240,104,46);x.fillStyle='#8b97b4';x.fill();traza(x,16);x.beginPath();x.roundRect(-70,-20+14*w,170,40,20);x.fillStyle='#dfe6f2';x.fill();traza(x,12);x.restore()})}],
[C_(8),(t,p,d)=>{esc(lerp(1.0,1.05,p),540,960,()=>{flota(t,540,1500,.56,0,-.08,ocu())},{fz:1.1});mas(()=>cronometro(x,540,880,1.02*back(d/.25),num(t),t))}],
// L03
[C_(12),(t,p,d)=>{den(t,lerp(1.28,1.44,eo(d/.3)),540,900,()=>{MC(540,960,.76,{open:mouth(t),wide:1.2,brow:2.2,ang:-.6,lid:1,L:'cheeks',R:'cheeks'})})}],
// L04
[C_(14),(t,p,d)=>{esc(lerp(1.0,1.05,p),560,960,()=>{PV(t,520,1180,.80,{open:0,brow:1.8,ang:-1,lid:1,lx:.5,L:'cheeks',R:'cheeks',smile:-1},{});agual(x,t,1290,.66);for(let i=0;i<5;i++){const u=(t*1.5+i*.2)%1;x.globalAlpha=Math.sin(u*3.14);flecha(930-170*u,1545+i*84,110,Math.PI,'#bcd4ff',46);x.globalAlpha=1}})}],
[C_(19),(t,p,d)=>{const e=eo(d/.28);esc(lerp(1.0,1.06,p),540,1000,()=>{agual(x,t,760,.95);burb(t,8,1800,800,.6);x.save();x.beginPath();x.roundRect(60,560,150,1010,40);x.fillStyle='#ef5a3c';x.fill();traza(x,20);x.beginPath();x.roundRect(88,600,94,360,26);x.fillStyle='#bcd8ff';x.fill();traza(x,13);x.beginPath();x.roundRect(170,1080,70,120,24);x.fillStyle='#ffd9cc';x.fill();traza(x,13);x.restore();caballo(x,lerp(1300,735,e)+8*Math.sin(t*17),1130,1.06,t)});mas(()=>{const k=back((d-.2)/.25);if(k>0)pill('200 KILOS',600,600,120,'#ffffff','#16335f',k,-.05)})}],
[C_(23),(t,p,d)=>{const q=Math.abs(Math.sin(t*12));esc(1.02,540,1000,()=>{x.fillStyle='#52627e';x.fillRect(-300,0,760,2000);agual(x,t,760,.95);x.save();x.beginPath();x.rect(-400,-200,860,2400);x.clip();x.fillStyle='#4a5874';x.fillRect(-400,-200,900,2400);MA(200+22*q,980,.56,{open:.6,brow:.2,ang:1,lid:.5,lx:.9,legs:true,wob:0,L:[420,1500],R:[120,1420]},.16);agual(x,t,1480,.55);x.restore();x.beginPath();x.roundRect(440+5*q,480,120,1160,40);x.fillStyle='#ef5a3c';x.fill();traza(x,20);caballo(x,905-5*q,1130,.86,t)});mas(()=>sudor(215,980,.56,t,4))}],
// L05 patadas
[C_(24),(t,p,d)=>{den(t,lerp(1.0,1.1,p),540,960,()=>{MC(620,930,.68,{open:mouth(t),brow:.2,ang:1,lid:1,lx:-.6,L:[560,1640],R:[560,1640]},.16)})}],
[fin(26)+.02,(t,p,d)=>{const per=.30,u=(d%per)/per,k=u<.35?u/.35:1-(u-.35)/.65,h=Math.exp(-Math.abs(u-.36)*14);esc(1.06+.03*h,540,1000,()=>{x.fillStyle='#4a5874';x.fillRect(-400,-200,2000,2600);x.beginPath();x.roundRect(-140+10*h,300,360,1400,60);x.fillStyle='#ef5a3c';x.fill();traza(x,22);x.beginPath();x.roundRect(-60+10*h,420,210,420,40);x.fillStyle='#7f74c8';x.fill();traza(x,16);x.beginPath();x.roundRect(120+10*h,980,70,170,26);x.fillStyle='#8b97b4';x.fill();traza(x,14);const fx_=lerp(620,330,k);x.beginPath();x.moveTo(1300,1420);x.quadraticCurveTo(960,1180,fx_+130,1250);traza(x,250);x.beginPath();x.moveTo(1300,1420);x.quadraticCurveTo(960,1180,fx_+130,1250);traza(x,212,'#3f7fd0');x.save();x.translate(fx_,1250);x.rotate(-1.5);x.beginPath();x.roundRect(-150,-120,330,200,80);x.fillStyle='#fff';x.fill();traza(x,18);x.beginPath();x.roundRect(-160,-150,350,60,26);x.fillStyle='#e2332b';x.fill();traza(x,15);x.restore();agual(x,t,1560,.6)},{sx:14*h*Math.sin(t*80)});mas(()=>{if(h>.2){x.save();x.translate(300,1000);x.scale(1+.3*h,1+.3*h);x.beginPath();for(let i=0;i<16;i++){const a=i*.3927,r=i%2?90:190;x.lineTo(Math.cos(a)*r,Math.sin(a)*r)}x.closePath();x.globalAlpha=h;x.fillStyle='#ffe04a';x.fill();traza(x,14);x.restore();x.globalAlpha=1}})}],
// L06
[C_(27),(t,p,d)=>{const w=Math.sin(t*16);esc(lerp(1.0,1.06,p),540,960,()=>{x.save();x.translate(-430,40);PV(t,520,1180,.82,{open:.2,brow:1.8,ang:-.5,lid:1,lx:.9,L:'cheeks',R:'cheeks'},{man:0});x.restore();GE('luchador',740+14*w,930,.62,{open:.5,brow:0,ang:1,lid:.7,lx:-.6,L:[40+20*w,1500],R:[420,1560]},.10+.03*w);agual(x,t,1330,.72)});mas(()=>sudor(740,930,.62,t,4))}],
[C_(30),(t,p,d)=>{const e=eo(d/.3);esc(lerp(1.1,1.2,p),540,930,()=>{GE('luchador',540,970,.72,{open:d>.3?.2:.8,brow:2,ang:d>.3?-.8:1,lid:1,ly:.7,lx:-.2,L:[330,1560],R:[330,1560]});x.save();x.translate(540,lerp(1420,1385,e));x.rotate(-.1+.06*Math.sin(t*6));x.beginPath();x.roundRect(-150,-50,300,100,44);x.fillStyle='#ffd9cc';x.fill();traza(x,18);for(const q of[-1,1]){x.beginPath();x.roundRect(q*110-18,40,36,50,8);x.fillStyle='#8f9ab3';x.fill();traza(x,11)}x.restore();agual(x,t,1500,.7)})}],
[C_(32),(t,p,d)=>{den(t,lerp(1.0,1.08,p),540,960,()=>{MC(540,1190,.50,{open:.2,brow:2,ang:-1,lid:1,ly:-1,L:'cheeks',R:'cheeks'})});mas(()=>{const n=Math.round(lerp(60,num(t),eo((d-.1)/.7)));cronometro(x,540,660,.74*back(d/.22)*(1+.05*Math.exp(-((d*6)%1)*5)),n,t,'#ff6a5a')})}],
// L07
[C_(37),(t,p,d)=>{den(t,lerp(1.05,1.12,p),540,960,()=>{GE('tio',540,950,.74,{open:.25+.25*Math.abs(Math.sin(t*9)),brow:1.8,ang:-1,lid:1,lx:.7,L:[250,1500],R:[420,1010]});volante(330,1520,.95,.2*Math.sin(t*3));celular(x,830,1010,.30,t,{rot:.12})})}],
[C_(40),(t,p,d)=>{den(t,lerp(1.1,1.2,p),540,920,()=>{MC(470,970,.74,{open:mouth(t),brow:1.9,ang:-.8,lid:1,lx:.9,L:'down',R:[-60,1180+40*Math.sin(t*13)]},.03)})}],
// L08
[C_(43),(t,p,d)=>{const h=hit(d,.12,.3);den(t,lerp(1.0,1.05,p),540,960,()=>{celular(x,540,990,1.12,t,{rot:-.05+.03*Math.sin(t*30)})},{ag:1560,sx:10*h*Math.sin(t*80)});mas(()=>equis(x,540,990,1.5,(d-.05)/.2))}],
[C_(45),(t,p,d)=>{esc(lerp(1.5,1.0,eo(p)),lerp(800,540,eo(p)),lerp(760,960,eo(p)),()=>{x.beginPath();x.moveTo(1300,700);x.quadraticCurveTo(800,700,700,724);x.lineTo(1300,740);x.fillStyle='#4b4659';x.fill();ambulancia(x,lerp(900,820,p),706,.15,t);flota(t,420,1400,.62,0,-.10,ocu({ly:-.5}))});mas(()=>{const k=back((d-.45)/.25);if(k>0){x.save();x.setLineDash([30,22]);x.beginPath();x.moveTo(760,790);x.quadraticCurveTo(700,1000,520,1140);traza(x,16,'#fff');x.setLineDash([]);x.restore();pill('15 MINUTOS'.replace('15 MINUTOS','MUY LEJOS'),690,930,86,'#ffffff','#c22a22',k,-.06)}})}],
// L09
[C_(49),(t,p,d)=>{esc(lerp(1.0,1.1,p),540,1050,()=>{x.fillStyle='#39465e';x.fillRect(-400,-200,2000,2600);x.beginPath();x.roundRect(-160,-300,1400,760,90);x.fillStyle='#52627e';x.fill();traza(x,20);for(const e of[-1,1]){x.beginPath();x.moveTo(540+e*170,-300);x.lineTo(540+e*230,1420);traza(x,250);x.beginPath();x.moveTo(540+e*170,-300);x.lineTo(540+e*230,1420);traza(x,212,'#3f7fd0');x.beginPath();x.roundRect(540+e*260-170,1400,340,170,80);x.fillStyle='#fff';x.fill();traza(x,18);x.beginPath();x.roundRect(540+e*260-178,1540,356,56,24);x.fillStyle='#e2332b';x.fill();traza(x,14)}const y=lerp(1620,1080,eo(p));agual(x,t,y,.66);splash(x,300,y,1,(d*1.5)%1);splash(x,790,y,.9,(d*1.5+.5)%1);for(let i=0;i<7;i++){x.save();x.translate(110+i*145,y+60+30*Math.sin(t*3+i*2));x.rotate(t*.3+i);x.beginPath();x.roundRect(-44,-40,88,80,16);x.fillStyle='rgba(225,245,255,.85)';x.fill();traza(x,11);x.restore()}},{B:BD})}],
[C_(51),(t,p,d)=>{const j=Math.max(0,Math.sin(t*15)),v=vibra(t,2);den(t,lerp(1.15,1.28,p),540,920,()=>{MC(540+v[0],960-16*j+v[1],.76,{open:Math.max(mouth(t),.35+.5*j),brow:2.1,ang:-1,lid:1,ly:-.3,L:'chest' in {}?'chest':[420,1640],R:[420,1640]});for(let i=0;i<4;i++){const u=(t*1.8+i/4)%1;x.globalAlpha=(1-u)*.8;elip(x,540+60*Math.sin(i*2)+120*u,1130-60*u,30+70*u,24+50*u);x.fillStyle='#eaf3ff';x.fill();x.globalAlpha=1}});mas(()=>{x.fillStyle='rgba(120,180,255,.16)';x.fillRect(0,0,W,H)})}],
// L10 pulmones con frio
[C_(54),(t,p,d)=>{L('xr',V(0,0,0));REN.setClearColor('#0a2448',1);tor.visible=true;const u=(d*2.6)%1,k=u<.22?u/.22:1-(u-.22)/.78;PU.forEach(g=>g.scale.set(.80+.34*k,.94+.12*k,.80+.34*k));dia.position.y=-.30*k;tor.rotation.y=lerp(-.3,.1,p);look([0,.1,lerp(8.0,7.2,p)],[0,-.15,0],t,2);shake(1.2*Math.exp(-u*6),t);cam.fov=46;U.bl.value=.7;OV=()=>{hielo(t,.5+.5*p)}}],
[C_(57),(t,p,d)=>{L('xr',V(0,0,0));REN.setClearColor('#0a2448',1);tor.visible=true;const u=(d*2.9)%1,k=u<.2?u/.2:1-(u-.2)/.8;PU.forEach(g=>g.scale.set(.82+.36*k,.94+.12*k,.82+.36*k));dia.position.y=-.34*k;tor.rotation.y=lerp(.35,-.2,p);look([lerp(-.5,.4,p),lerp(.9,.4,p),lerp(5.8,5.2,p)],[0,.25,0],t,2);shake(1.4*Math.exp(-u*6),t);cam.fov=46;U.bl.value=.7;OV=()=>{hielo(t,.9);for(let i=0;i<18;i++){const q=(d*2.9*.5+i/18)%1;x.globalAlpha=Math.sin(q*3.1);const s=i%2?1:-1,a=q<.45?0:(q-.45)/.55;burbuja(x,540+s*230*a+14*Math.sin(i*3),lerp(60,640,Math.min(1,q/.45))+420*a*a*.6,18);x.globalAlpha=1}}}],
[C_(62),(t,p,d)=>{const k=ss(0,.9,p);den(t,lerp(1.14,1.06,p),540,930,()=>{MC(540,960,.74,{open:.18,wide:.5,brow:1,ang:-.2,lid:lerp(1,.0,ss(.1,.3,p)),L:[420,1640],R:[420,1640]});for(let i=0;i<8;i++){const u=(t*1.0+i/8)%1;x.globalAlpha=(1-u)*.85;elip(x,540+ (i%2?1:-1)*40*u+20*Math.sin(i*3),1150+190*u,26+90*u,20+60*u);x.fillStyle='#eaf3ff';x.fill();x.globalAlpha=1}})}],
[fin(63)+.03,(t,p,d)=>{L('out',V(0,0,0));REN.setClearColor('#1d5a7a',1);tor.visible=true;const k=.5+.5*Math.cos(p*3.1);PU.forEach(g=>g.scale.set(.86+.20*k,.96+.08*k,.86+.20*k));dia.position.y=-.2*k;tor.rotation.y=lerp(-.1,.3,p);look([0,.1,lerp(7.0,7.6,p)],[0,-.1,0],t,1);cam.fov=46;U.bl.value=.6;OV=()=>{hielo(t,.6*(1-p))}}],
// L11
[C_(64),(t,p,d)=>{const e=back((d-.45)/.3);den(t,lerp(1.02,1.08,p),540,960,()=>{MC(540,1110,.60,{open:mouth(t),brow:1.5,ang:.3,lid:1,lx:.5,ly:-.9,L:'down',R:[430,1290]});if(e>0){for(const[a,b,r]of[[760,800,24],[800,730,34]]){elip(x,a,b,r,r);x.fillStyle='#fff';x.fill();traza(x,12)}x.save();x.translate(560,590);x.scale(e,e);for(const q of[0,1])for(const[a,b,r]of[[-250,10,120],[-120,-70,140],[60,-80,150],[220,-20,130],[150,70,110],[-60,80,130],[-190,70,100]]){elip(x,a,b,r+(q?0:13),r*.82+(q?0:13));x.fillStyle=q?'#fff':TIN;x.fill()}x.save();x.beginPath();x.rect(-190,-70,380,150);x.clip();x.restore();carro(x,0,50,.36,{t,...autoR,vid:1});x.beginPath();x.moveTo(-250,20);for(let a=-250;a<=250;a+=20)x.lineTo(a,-60+8*Math.sin(a*.04+t*5));x.lineTo(250,110);x.lineTo(-250,110);x.closePath();x.fillStyle='rgba(70,120,220,.55)';x.fill();x.restore()}})}],
// L12
[C_(71),(t,p,d)=>{esc(lerp(1.0,1.06,p),540,960,()=>{const g=x.createRadialGradient(540,900,60,540,900,900);g.addColorStop(0,'#ffe9a0');g.addColorStop(1,'#d9622e');x.fillStyle=g;x.fillRect(-400,-200,2000,2600);for(let i=0;i<14;i++){x.save();x.translate(540,930);x.rotate(i*.449+t*.35);x.beginPath();x.moveTo(0,0);x.lineTo(-90,-1700);x.lineTo(90,-1700);x.closePath();x.fillStyle='rgba(255,255,255,.22)';x.fill();x.restore()}MA(540,960,.74,{open:0,smile:1.5,brow:.3,ang:.8,lid:1,L:[300,1180],R:[300,1180]},.03*Math.sin(t*6));mano(540,960,.74,q=>{q.beginPath();q.moveTo(560,850);q.lineTo(1040,850);traza(q,40,TIN);for(const s of[-1,1]){q.beginPath();q.roundRect(800+s*140-125,810,250,165,60);q.fillStyle='#14101f';q.fill();traza(q,16);q.beginPath();q.moveTo(800+s*140-60,850);q.lineTo(800+s*140-10,850);traza(q,15,'rgba(255,255,255,.7)')}});},{});mas(()=>{for(const s of[0,1]){x.fillStyle='#14101f';x.fillRect(s?W-96:0,0,96,H);for(let i=-1;i<15;i++){x.beginPath();x.roundRect((s?W-96:0)+22,i*140+((t*260)%140),52,84,14);x.fillStyle='#fff';x.fill()}}})}],
[C_(75),(t,p,d)=>{esc(1,540,960,()=>{const y=700;agual(x,t,y,.97);const g=x.createLinearGradient(0,y,0,1900);g.addColorStop(0,'rgba(20,50,110,0)');g.addColorStop(1,'rgba(6,14,44,.9)');x.save();x.translate(540,lerp(960,1120,p));x.rotate(lerp(-.18,-.36,p));carro(x,0,0,.90,{t,...autoR,vid:1,f:()=>{ocu({open:.2,cheeks:1})();x.fillStyle='rgba(70,120,220,.55)';x.fillRect(-400,lerp(-260,-380,p),800,500)}});x.restore();x.fillStyle=g;x.fillRect(-300,y+10,1700,1500);x.fillStyle='rgba(40,80,170,.30)';x.fillRect(-300,y+14,1700,1500);burb(t,13,1500,740,.9)},{fz:.9})}],
[C_(79)+.02,(t,p,d)=>{const k=ss(.35,1,p);den(t,lerp(1.15,1.3,p),540,940,()=>{MC(540,960-10*Math.sin(t*3),.74,{open:0,infla:1,brow:2,ang:-1,lid:1,ly:-.6,L:'cheeks',R:'cheeks',verde:0},.03*Math.sin(t*3))},{ag:0});mas(()=>{x.fillStyle='rgba(30,70,160,.52)';x.fillRect(0,0,W,H);for(let i=0;i<5;i++){x.save();x.globalAlpha=.10;x.beginPath();x.moveTo(120+i*220,-50);x.lineTo(260+i*220,-50);x.lineTo(60+i*220,2000);x.lineTo(-120+i*220,2000);x.fillStyle='#cfe4ff';x.fill();x.restore()}const u=clamp((d-.35)/1.2);if(u>0){burbuja(x,560+26*Math.sin(t*5),lerp(1120,420,u),46+20*u)}oscuro(.75*k,540,940,300)})}],
// L13
[C_(81),(t,p,d)=>{den(t,lerp(1.0,1.06,p),540,1040,()=>{MC(540,900,.52,{open:mouth(t),brow:2,ang:-1,lid:1,ly:1,legs:true,wob:3*Math.sin(t*12),L:'up',R:'up'})},{ag:1680-0*p});const q=D2;D2=()=>{q();x.save();x.setLineDash([36,24]);x.beginPath();x.moveTo(90,1690);x.lineTo(990,1690);traza(x,13,'#ffe04a');x.setLineDash([]);x.restore();flecha(930,1900,110,-1.57,'#ffe04a',46,back(d/.3))}}],
[C_(84),(t,p,d)=>{den(t,lerp(1.2,1.3,p),540,920,()=>{MC(540,965,.76,{open:mouth(t),brow:2.1,ang:-1,lid:1,ly:1,L:[20,1060],R:[20,1060]})})}],
// L14
[C_(87),(t,p,d)=>{const t1=A(89)-C_(87)+.12,u=eo((d-t1)/.35)*(d>t1?1:0);den(t,lerp(1.0,1.06,p),540,960,()=>{MA(540,40,1.25,{open:0,L:'down',R:'down',lid:1});hebilla(x,600,1090,1.05,u);dedo(x,lerp(830,735,clamp(d/t1)),lerp(1230,1120,clamp(d/t1))+(d>t1?30:0),.62,0)},{ag:1560,sy:8*hit(d,t1,.2)*Math.sin(t*80)})}],
[C_(90),(t,p,d)=>{const u=clamp((d-.25)/.12);den(t,lerp(1.02,1.1,p),540,1000,()=>{botones(x,540,1000,1.0,u,t);dedo(x,330+40*(1-u),1000+70*(1-u),.9,0)},{ag:1600})}],
[C_(93),(t,p,d)=>{const k=ss(.1,.95,p);esc(lerp(1.0,1.08,p),540,930,()=>{PV(t,560,1290,1.08,{open:.2,smile:1,brow:1.7,ang:-.3,lid:1,ly:.5,L:'down',R:'down'},{vid:lerp(1,.66,k)});agual(x,t,1420,.74);flecha(200,760,150,1.57,'#5df08a',62,back(d/.25))},{rot:-.035})}],
// L15
[C_(95),(t,p,d)=>{den(t,lerp(1.12,1.22,p),540,930,()=>{MA(600,970,.74,{open:mouth(t),brow:2,ang:-1,lid:1,lx:-.9,ly:-.1,L:[-40,1130],R:'cheeks'},.05)})}],
[C_(98),(t,p,d)=>{den(t,lerp(1.02,1.1,p),540,960,()=>{MA(690,1010,.62,{open:1,brow:2.2,ang:-1,lid:0,L:[120,980],R:'up'},.12);chorro(t,-120,700,420,1290,120);chorro(t+.4,-120,840,330,1380,80)})}],
// L16
[C_(101),(t,p,d)=>{esc(lerp(1.0,1.06,p),540,930,()=>{PV(t,560,1290,1.02,{open:.1,brow:1.6,ang:.1,lid:1,lx:-.3,ly:-.4,L:'down',R:'down'},{vid:.60});agual(x,t,1450,.74);flecha(540,1000,lerp(140,260,eo(p)),-1.0,'#5df08a',78,back(d/.25))},{rot:-.03})}],
[C_(105),(t,p,d)=>{den(t,lerp(1.24,1.36,p),540,900,()=>{MA(540,960,.76,{open:0,smile:.6,brow:.1,ang:1,lid:1,lx:-.5,L:[300,1230],R:[300,1230]})})}],
// L17
[C_(107),(t,p,d)=>{const v=vibra(t,1.6);esc(lerp(1.0,1.05,p),540,930,()=>{PV(t,560+v[0],1290,1.10,{open:mouth(t),brow:2.1,ang:-1,lid:1,ly:-.5,L:[250,1230],R:[250,1230]},{vid:.60+.008*Math.sin(t*70)});agual(x,t,1400,.76)},{rot:-.045});mas(()=>fl(.16+.14*Math.sin(t*14),'226,30,30'))}],
[fin(108)+.03,(t,p,d)=>{const q=Math.abs(Math.sin(t*16));den(t,lerp(1.1,1.2,p),540,1000,()=>{botones(x,540,1000,1.0,q,t,'#ff4a3a');dedo(x,330,1000+60*(1-q),.9,0);for(let i=0;i<4;i++){const a=Math.floor(t*16)*1.3+i*1.7;x.beginPath();x.moveTo(330+Math.cos(a)*120,980+Math.sin(a)*120);x.lineTo(330+Math.cos(a+.2)*200,980+Math.sin(a+.2)*200);traza(x,12,'#ffe04a')}},{ag:1590});mas(()=>fl(.16+.14*Math.sin(t*14),'226,30,30'))}],
// L18
[C_(109),(t,p,d)=>{const e=back(d/.28);den(t,lerp(1.0,1.06,p),540,960,()=>{MA(540,1010,.66,{open:.1,brow:1.4,ang:.4,lid:1,ly:-.6,L:[240,1180],R:[330,1500]});martillo(x,300,lerp(1300,870,e),.72,-.25+.04*Math.sin(t*9));raf(t,300,820,9,.55)})}],
[C_(110),(t,p,d)=>{esc(lerp(1.0,1.35,p),lerp(540,800,p),lerp(930,1050,p),()=>{PV(t,560,1290,1.08,{open:0,brow:1.5,ang:.3,lid:1,lx:.8,ly:.6,L:'down',R:'down'},{vid:.94});const a=960,b=1060;for(const[w,c]of[[30,TIN],[15,'#5df08a']]){x.beginPath();x.arc(a,b,80+10*Math.sin(t*12),0,7);traza(x,w,c);for(let i=0;i<4;i++){const q=i*1.571+t;x.beginPath();x.moveTo(a+Math.cos(q)*56,b+Math.sin(q)*56);x.lineTo(a+Math.cos(q)*120,b+Math.sin(q)*120);traza(x,w,c)}}agual(x,t,1470,.74)},{rot:-.03,bx:0})}],
[C_(113),(t,p,d)=>{const t1=.48,t2=A(116)-C_(113)+.06;const h=Math.max(hit(d,t1,.25),hit(d,t2,.25));L('out',V(0,0,0));vid.visible=placa.visible=mar3.visible=true;web_.visible=d>t1;web_.scale.setScalar(d>t2?1:.52);web_.position.set(0,.1,.06);web_.rotation.z=.1;const g=q=>q<-.3?1:q<0?-q/.3:Math.min(1,q/.28);const k=Math.min(g(d-t1),g(d-t2));mar3.position.set(.5*k,.1-.3*k,.05+1.7*k);look([lerp(-.4,.4,p),.1,lerp(6.4,5.9,p)],[0,0,0],t,1);shake(1.6*h,t);cam.fov=46;U.bl.value=.3}],
[C_(117),(t,p,d)=>{den(t,lerp(1.1,1.2,p),540,930,()=>{MA(540,960,.74,{open:.15,brow:2,ang:-.4,lid:1,lx:0,ly:-.1,L:[20,1060],R:[20,1060]})});mas(()=>{x.globalAlpha=.92;x.drawImage(WB,-160,200,1400,1400);x.globalAlpha=1;equis(x,540,900,1.5,(d-.35)/.22)})}],
// (golpe en la esquina)
[fin(121)+.03,(t,p,d)=>{const t1=.34;L('out',V(0,0,0));vid.visible=mar3.visible=true;placa.visible=d<t1;cub.visible=d>=t1;if(d>=t1)cubos(d-t1);const q=d-t1,k=q<-.24?1:q<0?-q/.24:Math.min(1.4,q/.25);mar3.position.set(HX+.5*k,HY-.2*k,.05+1.8*k);look([lerp(.5,-.1,p),lerp(-.5,.1,p),lerp(5.6,6.6,eo(p))],[lerp(.2,0,p),lerp(-.4,0,p),0],t,1);shake(2*hit(d,t1,.35),t);cam.fov=46;U.bl.value=.5;OV=()=>fl(.55*hit(d,t1,.12))}],
[fin(121)+1.02,(t,p,d)=>{den(t,lerp(1.0,1.08,p),540,960,()=>{MA(730,1000,.62,{open:.9,brow:2.1,ang:-1,lid:1,lx:-.9,L:[60,1060],R:'up'},.14);chorro(t,-140,640,470,1230,230);chorro(t+.3,-140,860,360,1330,150);splash(x,430,1290,1.5,(d*1.7)%1)},{sx:8*Math.sin(t*50)})}],
// L19
[C_(122),(t,p,d)=>{den(t,lerp(1.0,1.06,p),540,960,()=>{GE('tio',250,960,.58,{open:.2,brow:1.8,ang:-.5,lid:1,lx:.9,L:'down',R:'down'},-.06);MA(730,1000,.60,{open:mouth(t),brow:1.4,ang:.6,lid:1,lx:-.9,L:[60+30*Math.sin(t*18),1480],R:[300,1560]},-.08)})}],
// L20
[C_(126),(t,p,d)=>{den(t,lerp(1.24,1.34,p),540,900,()=>{GE('tio',540+14*Math.sin(t*24),960,.76,{open:.5,brow:.1,ang:.9,lid:1,lx:.3,L:'down',R:[250,1030]})})}],
[C_(127),(t,p,d)=>{const e=eo(p);esc(lerp(1.0,1.05,p),540,930,()=>{puertaC(x,560,1330,1.06,{t,vid:0,f:()=>{GE('tio',120,-190,.46,{open:.4,brow:.3,ang:.9,lid:1,ly:-.8,lx:-.5,L:[300,1040],R:[300,1040]},-.1);}});MA(lerp(600,440,e),lerp(1040,900,e),.50,{open:.5,brow:1.9,ang:-.7,lid:1,lx:-.7,L:[20,1060],R:[160,1100]},lerp(0,-.55,e));agual(x,t,1330,.74)},{rot:-.06})}],
[fin(129)+.04,(t,p,d)=>{const u=clamp(d/.6);esc(1,540,960,()=>{flota(t,780,1180,.66,60,-.22,()=>{x.save();x.translate(-60,-225);x.scale(.2,.2);x.translate(-800,-905);gente2(x,'tio',{lid:1,open:.6,brow:2,ang:-1,L:'up',R:'up'});x.restore()},{vid:0,ag:1130});MA(lerp(620,300,u),lerp(960,1010,u)-240*Math.sin(u*3.1),.44,{open:1,brow:2,ang:-1,lid:1,legs:true,L:'up',R:'up'},-.5*(1-u));agual(x,t,1290,.90);splash(x,300,1290,1.1,(d-.5)/.8)})}],
// L21
[C_(130),(t,p,d)=>{esc(lerp(1.02,1.1,p),540,930,()=>{flota(t,830,900,.38,70,-.3,null,{vid:0,ag:890,al:.8});MA(460,970,.72,{open:mouth(t),smile:1.4,brow:1.8,ang:-.2,lid:1,L:[60,1300],R:[60,1300]},.04*Math.sin(t*6));agual(x,t,1400,.80)})}],
[C_(132),(t,p,d)=>{esc(lerp(1.12,1.24,p),540,900,()=>{MA(540,960,.76,{open:mouth(t),wide:1.2,brow:2.2,ang:-1,lid:1,lx:.9,ly:-.1,L:'cheeks',R:'cheeks'});agual(x,t,1400,.80)},{fz:1.1})}],
[fin(132)+.06,(t,p,d)=>{esc(lerp(1.0,1.08,p),540,960,()=>{x.save();x.translate(560,lerp(1130,1420,p));x.rotate(-.62);carro(x,0,0,.72,{t,...autoR,vid:0});x.restore();agual(x,t,1000,.93);burb(t,9,1250,1010,.9);for(let i=0;i<3;i++){const u=(t*.6+i/3)%1;x.globalAlpha=1-u;elip(x,560,1020,130+340*u,24+60*u);traza(x,10,'#ffe6dc');x.globalAlpha=1}})}],
[fin(132)+.74,(t,p,d)=>{esc(lerp(1.0,1.04,p),540,960,()=>{MA(540,1330,.24,{legs:true,wob:5*Math.sin(t*7),open:.3,brow:2,ang:-1,lid:1,L:'down',R:'down'});agual(x,t,1450,.86);burb(t*.6,3,1700,1480,.8)},{fz:1.15});mas(()=>{oscuro(.5,540,900,420);cronometro(x,540,830,.98*(1+.05*Math.exp(-((t*57/T3)%1)*5)),num(t),t,'#ff6a5a')})}],
[fin(132)+1.36,(t,p,d)=>{const v=vibra(t,.8);esc(lerp(1.24,1.42,p),540,900,()=>{MA(540+v[0],980+v[1],.76,{open:.12,brow:2.2,ang:-1,lid:1,lx:.5*Math.sin(d*9),ly:.5,smile:-1,L:'down',R:'down'});mano(540,980,.76,q=>{for(const s of[-1,1]){elip(q,800+s*150,985,60,16);q.fillStyle='rgba(150,205,255,.9)';q.fill()}});agual(x,t,1420,.82)},{fz:1.2});mas(()=>oscuro(.5*p,540,940,360))}],
// L22
[C_(133),(t,p,d)=>{const u=clamp(d/.5),y=lerp(1700,880,eo(u))+(u>=1?60*ss(0,.4,d-.5):0);esc(lerp(1.0,1.05,p),540,960,()=>{GE('tio',720,y,.56,{legs:true,open:1,brow:2,ang:-.5,lid:1,L:'up',R:'up'},.08*Math.sin(t*9));MA(235,1040,.46,{legs:true,open:.8,smile:1.5,brow:2.1,ang:-.2,lid:1,lx:.9,L:'up',R:'down'});agual(x,t,1310,.90);splash(x,700,1310,1.4,(d-.1)/.9)})}],
[C_(136),(t,p,d)=>{esc(lerp(1.06,1.14,p),540,940,()=>{GE('tio',690,930,.64,{open:0,smile:1.5,brow:1.2,lid:0,L:[330,1560],R:[420,1560]},-.10);MA(390,1010,.58,{open:0,smile:1.5,brow:1.3,lid:0,L:[420,1560],R:[250,1480]},.12);agual(x,t,1370,.78)},{fz:1.1})}],
[C_(139),(t,p,d)=>{const on=t>=T3;esc(lerp(1.0,1.05,p),540,960,()=>{GE('tio',760,1290,.30,{legs:true,open:0,smile:1.5,lid:1,L:'up',R:'up'});MA(330,1330,.26,{legs:true,open:.6,smile:1.5,lid:1,L:'up',R:'up'});agual(x,t,1450,.8)});mas(()=>{cronometro(x,540,800,1.0*(1+.10*hit(t,T3,.4)),num(t),t,on?'#6cf08a':'#ff6a5a');if(on)raf(t,540,800,14,.7)})}],
// L23
[C_(144),(t,p,d)=>{den(t,lerp(1.0,1.08,p),540,960,()=>{GE('tio',290,960,.58,{open:0,smile:1.3,brow:.8,lid:1,lx:-.2,L:'down',R:'down'});x.beginPath();x.moveTo(60,1170);MA(760,1020,.58,{open:mouth(t),brow:.3,ang:.9,lid:.62,lx:-.95,L:'down',R:'down'},-.05);for(const[a,b,w]of[[290,1480,360],[760,1480,340]]){x.beginPath();x.roundRect(a-w/2-20,b-130,w+40,560,70);x.fillStyle=a<500?'#e9c46a':'#8fb4f0';x.fill();traza(x,15)}},{ag:0})}],
[C_(146),(t,p,d)=>{den(t,lerp(1.25,1.38,p),540,900,()=>{GE('tio',540,960,.76,{open:d>.15?.35:0,brow:2.3,ang:-.6,lid:1,lx:.9*Math.sin(d*7),smile:-1,L:'down',R:'down'});sudor(540,960,.76,t,4)},{ag:0})}],
[C_(148),(t,p,d)=>{den(t,lerp(1.05,1.2,p),540,1000,()=>{palanca(x,500,1010,.98,0,t);const k=back(d/.25);x.save();x.translate(600,760);x.scale(k,k);txt('!',0,90,260,'#ffd93b');x.restore()},{ag:0,rot:lerp(0,.05,p)})}],
[C_(150),(t,p,d)=>{const q=p*p,X=lerp(760,430,q),Y=lerp(1068,1242,q);esc(1.02,540,960,()=>{x.beginPath();x.moveTo(1400,760);x.lineTo(900,900);x.lineTo(260,1360);x.lineTo(-300,2200);x.lineTo(1500,2200);x.closePath();x.fillStyle='#4f8a5a';x.fill();traza(x,18);x.beginPath();x.moveTo(1400,790);x.lineTo(910,935);x.lineTo(300,1370);x.lineTo(460,1400);x.lineTo(1000,1010);x.lineTo(1400,900);x.closePath();x.fillStyle='#6b6478';x.fill();traza(x,12);x.save();x.translate(X,Y);x.rotate(-.50);carro(x,0,-20,.62,{t,c:'#3f8be8',c2:'#2a62ac',vid:1,gir:-t*14,f:ocu()});x.restore();agual(x,t,1480,.86);raf(t,X+200,Y-120,8,.5)})}],
];
const hielo=(t,k)=>{x.save();x.globalAlpha=k;for(let i=0;i<26;i++){const a=i*.2417,ex=540+Math.cos(a)*690,ey=960+Math.sin(a)*1090,l=150+((i*53)%170);x.save();x.translate(clamp(ex,0,W),clamp(ey,0,H));x.rotate(a+3.14+.3*Math.sin(i*3));for(let j=0;j<3;j++){x.save();x.rotate((j-1)*.5);x.beginPath();x.moveTo(0,0);x.lineTo(l,0);for(const q of[.35,.6,.82]){x.moveTo(l*q,0);x.lineTo(l*(q+.16),l*.15);x.moveTo(l*q,0);x.lineTo(l*(q+.16),-l*.15)}x.strokeStyle='rgba(225,244,255,.85)';x.lineWidth=7;x.lineCap='round';x.stroke();x.restore()}x.restore()}x.restore()};
function back(u){u=clamp(u);const c=1.9;return 1+(c+1)*(u-1)**3+c*(u-1)**2}







export const cuts=S.map(s=>Math.round(s[0]*30)/30);
const SIN=[[C_(8),C_(12)],[C_(32),C_(37)],[fin(132)+.74,fin(132)+1.36],[C_(139),99]];
function counter(t){const X=540;const pop=t0=>back((t-t0)/.22);const on=(a,b)=>t>=a&&t<b;
 if(!SIN.some(([a,b])=>on(a,b))){const n=num(t),roj=n<=20,f=(57*t/T3)%1,k=1+(roj?.10:.04)*Math.exp(-f*6);x.save();x.translate(X,250);x.scale(k,k);x.beginPath();x.roundRect(-190,-78,380,156,44);x.fillStyle=roj?'#d3261e':'#1b1626';x.fill();traza(x,12,'#fff');const s='0:'+String(n).padStart(2,'0');x.font=F(132);x.textAlign='left';x.textBaseline='alphabetic';x.fillStyle=roj?'#fff':'#ffd52e';x.fillText(n>59?'1:':'0:',n>59?-90:-118,48);x.fillText(String(n%60).padStart(2,'0'),-18,48);x.restore()}
 const Y=392;
 if(t<C_(4)){pill('TIENES 1 MINUTO',X,Y,78,'#ffd52e','#1c0a0c',lerp(1,1.03,Math.abs(Math.sin(t*4))));return}
 if(on(C_(37),C_(49))){pill('MÁNDASELO AL QUE MANEJA',X,Y,70,'#ffd52e','#1c0a0c',pop(C_(37)));return}
 if(on(C_(87),C_(90))){pill('1. CINTURÓN',X,Y,82,'#5df08a','#0c2a14',pop(C_(87)));return}
 if(on(C_(90),C_(101))){pill('2. VENTANA',X,Y,82,'#5df08a','#0c2a14',pop(C_(90)));return}
 if(on(C_(101),C_(107))){pill('POR LA VENTANA, NO LA PUERTA',X,Y,64,'#5df08a','#0c2a14',pop(C_(101)));return}
 if(on(C_(110),C_(113))){pill('EN LA ESQUINA',X,Y,80,'#5df08a','#0c2a14',pop(C_(110)));return}
 if(on(C_(113),fin(121)+.03)){pill('EN EL PARABRISAS NO',X,Y,76,'#e2332b','#fff',pop(C_(113)));return}
 if(on(C_(126),fin(129)+.04)){pill('3. AFUERA: NIÑOS PRIMERO',X,Y,66,'#5df08a','#0c2a14',pop(C_(126)));return}}
const grp=[];{let g=[];words.forEach((w,i)=>{const n=words[i+1];g.push(i);const L=g.map(q=>words[q].w).join(' ').length;if(!n||n.l!==w.l||/[.!?…:,]$/.test(w.w)||g.length>=3||L+n.w.length>17){grp.push(g);g=[]}})}
function subs(t){let gi=-1;grp.forEach((g,i)=>{if(words[g[0]].a-.09<=t)gi=i});if(gi<0)return;const g=grp[gi],end=words[g[g.length-1]].b+.35;if(t>end&&gi<grp.length-1&&words[grp[gi+1][0]].a-t>.05&&t>end)return;const n=94,a=g.map(i=>words[i].w.toUpperCase());x.font=F(n);const sp=24;let w=a.map(q=>x.measureText(q).width),tot=w.reduce((p,q)=>p+q,0)+sp*(a.length-1);const k=Math.min(1,840/tot);const pop=lerp(.88,1,eo((t-words[g[0]].a+.05)/.12));x.save();x.translate(520,1480);x.scale(k*pop,k*pop);let X=-tot/2;const m=words[g[0]].s==='M';a.forEach((q,j)=>{const on=t>=words[g[j]].a-.04&&(j===g.length-1||t<words[g[j+1]].a-.04);txt(q,X+w[j]/2,0,n,on?(m?'#ff7ac0':'#ffd93b'):'#fff');X+=w[j]+sp});x.restore()}
export function frame(t,ov=1){let i=0;while(i<cuts.length-1&&t>=cuts[i+1]-1e-4)i++;const a=cuts[i],b=cuts[i+1]??DUR;reset();Q.T.value=t;S[i][1](t,clamp((t-a)/(b-a)),t-a);x.globalAlpha=1;if(D2)D2();else{cam.updateProjectionMatrix();cam.updateMatrixWorld();board.visible=mini.visible;if(mini.visible){pose.rot=(pose.rot||0)+gira;pinta();board.position.copy(mini.position);board.scale.copy(mini.scale);board.quaternion.copy(cam.quaternion)}draw(t);x.drawImage(gcv,0,0)}
 if(ov&&OV)OV();if(ov){counter(t);subs(t)}return cv.toDataURL('image/jpeg',.94)}







export function portada(){reset();Q.T.value=1.3;const t=1.3;x.setTransform(1,0,0,1,0,0);x.globalAlpha=1;x.drawImage(BL,-160,-190,1400,2300);
 x.save();x.translate(540,892);x.scale(.88,.88);x.translate(-540,-960);PV(t,555,1390,1.10,{open:.95,wide:1.25,brow:2.1,ang:-1,lid:1,ly:-.1,L:[250,1200],R:[250,1200]},{});agual(x,t,1480,.8);
 txt('¿POR QUÉ NO SE',540,372,122,'#fff',.18);txt('ABRE LA PUERTA?',540,522,136,'#ffd52e',.16);x.save();x.translate(540,1620);x.rotate(-.035);pill('TIENES 1 MINUTO',0,0,92,'#ffffff','#1c0a0c');x.restore();x.restore();return cv.toDataURL('image/png')}

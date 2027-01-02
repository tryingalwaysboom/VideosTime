import * as THREE from 'three';import {scene,cam} from './scene.js';import {draw,cv as gcv,post,R as REN} from './gl.js';
import {RoomEnvironment} from './node_modules/three/examples/jsm/environments/RoomEnvironment.js';
import {V,lerp,clamp,ss,eo,rng,noise1,mesh,cap,ell,hand,tex as Q0} from './lib.js';import {arroba2,ropa,mateo2d,OL as TIN,SK} from './puppet.js';import {persona,gota,equis,elip,traza,mezclaHex,burbuja,bano2,gente2,almohada,cobija,zetas,recamara,pierna,puntaPie,megafono,nervio,platano,cascara,banda,estrellas,mosca,despertador,barba,chanclas} from './gente.js';import * as Q from './mundo.js';import {mergeGeometries} from './node_modules/three/examples/jsm/utils/BufferGeometryUtils.js';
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









const BR=recamara(0),BD=recamara(1);
// ---- 3D: el musculo es una cuerda de fibras que se hace nudo (k 0 estirada .. 1 nudo apretado)
const NS=190,NR=12,HB=8,mus=new THREE.Group(),HI=[];{const ft=Q0(64,256,(y,w,h)=>{y.fillStyle='#fff';y.fillRect(0,0,w,h);for(let i=0;i<16;i++){y.fillStyle='rgba(130,30,40,.20)';y.fillRect(0,i*16,w,7)}},1,26);
 for(let h=0;h<HB;h++){const g=new THREE.BufferGeometry(),n=(NS+1)*(NR+1);g.setAttribute('position',new THREE.BufferAttribute(new Float32Array(n*3),3));g.setAttribute('normal',new THREE.BufferAttribute(new Float32Array(n*3),3));const uv=new Float32Array(n*2),ix=[];for(let i=0;i<=NS;i++)for(let j=0;j<=NR;j++){uv[(i*(NR+1)+j)*2]=j/NR;uv[(i*(NR+1)+j)*2+1]=i/NS}for(let i=0;i<NS;i++)for(let j=0;j<NR;j++){const a=i*(NR+1)+j,b=a+NR+1;ix.push(a,b,a+1,b,b+1,a+1)}g.setAttribute('uv',new THREE.BufferAttribute(uv,2));g.setIndex(ix);const mt=new THREE.MeshPhysicalMaterial({map:ft,color:h%2?'#e8323e':'#f0505a',roughness:.55,clearcoat:.28,clearcoatRoughness:.35,envMapIntensity:.28,emissive:'#ff2418',emissiveIntensity:0,side:THREE.DoubleSide});const q=new THREE.Mesh(g,mt);q.castShadow=q.receiveShadow=true;q.frustumCulled=false;mus.add(q);HI.push(q)}}
const PTS=[...Array(61)].map(()=>new THREE.Vector3());const cvm=new THREE.CatmullRomCurve3(PTS);
// nudo simple (trebol abierto): cola de abajo, vuelta y cola de arriba
const KN=(()=>{const q=[],d=.50,f=t=>[Math.cos(t)-2*Math.cos(2*t),-(Math.sin(t)+2*Math.sin(2*t)),-Math.sin(3*t)];const P=[];const a=f(3*Math.PI-d),b=f(Math.PI+d);P.push([0,-13,0],[-.1,-10,0],[-.3,-7.4,-.2],[-1.0,-5,-.6],[-2.1,-2.6,-1.1],[-2.75,-.5,-1.2]);for(let i=0;i<=26;i++)P.push(f(lerp(3*Math.PI-d,Math.PI+d,i/26)));P.push([-2.75,.5,1.2],[-2.1,2.6,1.1],[-1.0,5,.6],[-.3,7.4,.2],[-.1,10,0],[0,13,0]);const c=new THREE.CatmullRomCurve3(P.map(p=>V(...p)));for(let i=0;i<=60;i++){const p=c.getPointAt(i/60);q.push([p.x,p.y,p.z])}return q})();
function cuerda(k,t,o={}){const{gr=.50,lat=0,luz=0,frio=0,largo=1,sep=0}=o;mus.visible=true;const K=clamp(k,0,1.3),ap=0;const e=ss(0,1,clamp(K)),S_=.50-.05*Math.max(0,K-1)*4;for(let i=0;i<=60;i++){const u=i/60*2-1;const KP=KN[i];PTS[i].set(lerp(.16*Math.sin(u*4+t*1.5),KP[0]*S_,e),lerp(u*6.2*largo,KP[1]*S_,e),lerp(.10*Math.sin(u*3+t),KP[2]*.62,e))}
 cvm.updateArcLengths();const fr=cvm.computeFrenetFrames(NS,false),P=[];for(let i=0;i<=NS;i++)P.push(cvm.getPointAt(i/NS));
 HI.forEach((q,h)=>{const pa=q.geometry.attributes.position.array,na=q.geometry.attributes.normal.array;for(let i=0;i<=NS;i++){const u=i/NS,N=fr.normals[i],B=fr.binormals[i],vi=Math.exp(-(((u-.5)/.30)*((u-.5)/.30)));const gg=gr*lerp(1,.70,clamp(K))*lerp(.52+.48*vi,1,.8*clamp(K))*(1+lat*.14*Math.sin(t*15-u*7))*(1+sep*vi);const a=h/HB*6.283+u*9+t*.15,cx=Math.cos(a)*gg*.66,cy=Math.sin(a)*gg*.66,r=gg*.36;for(let j=0;j<=NR;j++){const b=j/NR*6.283,d=Math.cos(b),e=Math.sin(b),ii=(i*(NR+1)+j)*3;const nx=N.x*d+B.x*e,ny=N.y*d+B.y*e,nz=N.z*d+B.z*e;na[ii]=nx;na[ii+1]=ny;na[ii+2]=nz;pa[ii]=P[i].x+N.x*cx+B.x*cy+nx*r;pa[ii+1]=P[i].y+N.y*cx+B.y*cy+ny*r;pa[ii+2]=P[i].z+N.z*cx+B.z*cy+nz*r}}q.geometry.attributes.position.needsUpdate=q.geometry.attributes.normal.needsUpdate=true;q.material.emissiveIntensity=.16+luz*(.16+.20*Math.sin(t*15));q.material.color.set(mezclaHex(h%2?'#e8323e':'#f0505a',h%2?'#ff8f9a':'#ffb0b6',frio))})}
// hueso y paredes de la pierna por dentro
const hue=new THREE.Group();{const hm=new THREE.MeshPhysicalMaterial({vertexColors:true,roughness:.5,clearcoat:.35,envMapIntensity:.5});hue.add(mesh([cap([-1.9,-8,-2.4],[-1.5,8,-2.4],.52,.60,'#fff0d6',.05),cap([2.3,-8,-2.9],[2.0,8,-2.9],.26,.28,'#fbe6c6',.05)],.09,hm));const nv=(pts,r,c)=>new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(p=>V(...p))),90,r,10),new THREE.MeshPhysicalMaterial({color:c,roughness:.4,clearcoat:.5,envMapIntensity:.5}));hue.add(nv([[2.9,7,-1.6],[2.5,3.5,-1.3],[2.9,0,-1.5],[2.4,-3.5,-1.3],[2.8,-7,-1.6]],.16,'#4a6fe0'),nv([[3.3,7,-1.8],[3.0,3,-1.5],[3.3,-1,-1.7],[2.9,-7,-1.6]],.15,'#ff3a4a'),nv([[-2.6,7,-1.4],[-2.9,3,-1.2],[-2.5,-1,-1.4],[-2.9,-7,-1.4]],.10,'#ffe08a'))}
const all=[mus,hue];all.forEach(o=>scene.add(o));bub.castShadow=false;
let D2=null,OV=null;function reset(){for(const o of all)o.visible=false;mini.visible=false;bub.visible=false;mini.position.set(0,0,0);mini.rotation.set(0,0,0);mini.scale.setScalar(1);D2=OV=null;gira=0;res=.6;pose={};board.visible=true;board.material.uniforms.c.value.set(1,.97,.92);board.renderOrder=2;
 U.red.value=U.dark.value=U.ab.value=0;U.exp.value=1;U.bl.value=.45;cam.fov=50;cam.up.set(0,1,0);scene.background=null;REN.setClearColor('#6a1024',1)}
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
function esc(z,X,Y,f,o={}){const{sx=0,sy=0,B=BR,fz=1,bx=0,hy=900,rot=0}=o;D2=()=>{x.save();x.translate(540+sx,960+sy);x.rotate(rot);x.scale(z,z);x.translate(-X,-Y);x.save();x.translate(540+bx,hy);x.scale(fz,fz);x.translate(-540,-hy);x.fillStyle=B===BR?'#a07bff':'#ffd27a';x.fillRect(-3000,-3000,7000,hy+3000);x.fillStyle='#ff90a8';x.fillRect(-3000,hy+400,7000,5000);x.filter='blur(1.5px)';for(const q of[-1,1]){x.save();x.translate(540+q*1284,0);x.scale(-1,1);x.drawImage(B,-644,-98,1288,2116);x.restore()}x.drawImage(B,-104,-98,1288,2116);x.filter='none';x.restore();f();x.restore()}}
const fl=(k,c='255,255,255')=>{if(k>.02){x.fillStyle=`rgba(${c},${Math.min(1,k)})`;x.fillRect(0,0,W,H)}};
const mas=(f)=>{if(D2){const q=D2;D2=()=>{q();f()}}else{const o=OV;OV=()=>{o&&o();f()}}};
const flecha=(X,Y,L,rot,c='#fff',w=54,k=1)=>{x.save();x.translate(X,Y);x.rotate(rot);x.beginPath();const l=L*k;x.moveTo(0,-w*.42);x.lineTo(l,-w*.42);x.lineTo(l,-w);x.lineTo(l+w*1.5,0);x.lineTo(l,w);x.lineTo(l,w*.42);x.lineTo(0,w*.42);x.closePath();x.fillStyle=c;x.fill();traza(x,13);x.restore()};
const ondas=(t,X,Y,r,a0,a1,c='#ffe04a',n=3)=>{for(let i=0;i<n;i++){const u=(t*2.6+i/n)%1;x.globalAlpha=1-u;x.beginPath();x.arc(X,Y,r+260*u,a0,a1);traza(x,34,TIN);x.beginPath();x.arc(X,Y,r+260*u,a0,a1);traza(x,18,c);x.globalAlpha=1}};
// colchon visto de lado
const colchon=(Y)=>{x.beginPath();x.roundRect(-300,Y,1700,1400,60);x.fillStyle='#e9ecff';x.fill();traza(x,18);x.beginPath();x.moveTo(-300,Y+150);x.lineTo(1400,Y+150);traza(x,11,'#b9bfe6');for(let i=0;i<9;i++){elip(x,i*170-60,Y+260,15,15);x.fillStyle='#b9bfe6';x.fill()}};
// Mateo sentado en la cama con la pierna estirada hacia la derecha
const SX=430,SY=1345,SP=.72;
const sent=(t,o={},pi={},ex={})=>{const{j=0,cx=310,cy=812,s=.56,rot=0,band=0}=ex;const r0=-.06+(pi.rot||0);const pie=puntaPie(SX,SY-j,SP,r0,pi.punta||0);MA(cx,cy-j,s,{...o,L:o.L||'down',R:[470,1760]},rot);colchon(1452);if(band){const m=[lerp(560,470,band-1>0?band-1:0),1120-j];banda(x,m[0],m[1]+20,pie[0]+18,pie[1]+64,.8)}pierna(x,SX,SY-j,SP,r0,t,pi);
 // brazo derecho por delante, hasta la mano H (pantalla)
 if(o.R){const H=Array.isArray(o.R)?o.R:[560,1290],S=[cx+(1195-800)*s,cy-j+(1625-905)*s],M=[(S[0]+H[0])/2+10,(S[1]+H[1])/2+80];for(const[w,c]of[[196*s,TIN],[166*s,'#ffc929']]){x.beginPath();x.moveTo(...S);x.quadraticCurveTo(...M,...H);x.lineCap='round';traza(x,w,c)}elip(x,H[0],H[1],84*s,84*s);x.fillStyle='#f3c29b';x.fill();traza(x,14*s+3);if(band)for(let i=0;i<3;i++){elip(x,H[0]-22+i*24,H[1]-30,13,17);x.fillStyle='#f3c29b';x.fill();traza(x,7)}}return pie};
// dentro de la pierna
const den=(t,k,o,p0,p1,p,f=46)=>{L(o.luzL||'in',V(0,0,0));REN.setClearColor(o.bg||'#8a1830',1);hue.visible=true;cuerda(k,t,o);look([lerp(p0[0],p1[0],p),lerp(p0[1],p1[1],p),lerp(p0[2],p1[2],p)],[p1[3]||0,p1[4]||0,0],t,1.4,(o.roll||0));cam.fov=f;U.bl.value=.5};
// en la cama, de frente
const cama=(t,z,o={},f,ex={})=>esc(z,540,ex.Y||940,()=>{almohada(x,540,ex.py||980,1.15);MA(540,ex.cy||960,ex.s||.66,o,ex.rot||0);f&&f();cobija(x,ex.cb||1330,t);ex.g&&ex.g()},ex.o||{});
const S=[
// L01
[0,(t,p)=>{const j=90*Math.abs(Math.sin(t*9+.6)),v=vibra(t,1.6);esc(lerp(1.0,1.08,p),540,960,()=>{sent(t,{open:1,wide:1.3,brow:2.2,ang:-1,lid:1,lx:.5,ly:.5,L:[300,1180],R:[600+v[0],1275-j]},{infl:1.25,rojo:1,lat:1,rot:-.10},{j,rot:-.10+.04*Math.sin(t*40)});estrellas(x,640,1560-j,250,t,4);},{sx:v[0],sy:v[1]})}],
[fin(0)+.02,(t,p,d)=>{den(t,lerp(.25,1.15,eo(p*1.2)),{gr:.56,lat:1,luz:.8},[.5,.3,7.4],[-.2,0,6.0],p);shake(1.3*hit(d,.22,.3),t);OV=()=>fl(.8*Math.exp(-d*12),'255,60,60')}],
[C_(1),(t,p,d)=>{const v=vibra(t,1.5);esc(lerp(1.14,1.28,p),540,900,()=>{MA(540+v[0],950+v[1],.76,{open:mouth(t),wide:1.25,brow:2.1,ang:-1,lid:1,ly:.9,L:'cheeks',R:'cheeks'})})}],
[C_(3),(t,p,d)=>{const k=ss(.15,.75,p);esc(lerp(1.05,1.12,p),540,1000,()=>{colchon(1500);pierna(x,150,1130,1.02,-.10,t,{infl:.9,roca:k,rojo:1-k});if(d>.2)for(let i=0;i<8;i++){const u=clamp((d-.2-i*.03)/.6);if(u<=0||u>=1)continue;x.save();x.translate(420+Math.cos(i*2.1)*330*u,1180-260*Math.sin(u*3.1)+300*u*u+((i*37)%80));x.rotate(u*6+i);x.beginPath();x.moveTo(-26,10);x.lineTo(0,-28);x.lineTo(28,6);x.lineTo(6,28);x.closePath();x.fillStyle='#8f95ab';x.fill();traza(x,9);x.restore()}},{sx:12*hit(d,.25,.3)*Math.sin(t*80)})}],
// L02
[C_(6),(t,p,d)=>{const k=ss(.1,.7,p);esc(lerp(1.06,1.12,p),560,1000,()=>{colchon(1500);pierna(x,-60,1160,1.06,-.06,t,{infl:.9,rojo:.8,punta:lerp(.1,1,k)});x.beginPath();x.arc(620,1100,430,-1.25,-.35);traza(x,42,TIN);x.beginPath();x.arc(620,1100,430,-1.25,-.35);traza(x,24,'#ff3b3b')})}],
[C_(9),(t,p,d)=>{const h=hit(d,.16,.3);esc(1.2+.04*h,720,1000,()=>{colchon(1500);pierna(x,-60,1160,1.06,-.06,t,{infl:1,rojo:.9,punta:1})},{sx:10*h*Math.sin(t*80)});mas(()=>equis(x,600,960,1.5,(d-.05)/.2))}],
// L03
[C_(12),(t,p,d)=>{esc(lerp(1.05,1.14,p),540,930,()=>{MA(540,960,.74,{open:mouth(t),brow:1.9,ang:-.8,lid:1,lx:-.5*Math.cos(d*6),ly:.3,L:[20,1060],R:[20,1060]})})}],
[fin(14)+.02,(t,p,d)=>{den(t,1+.18*ss(0,.5,p),{gr:.58,lat:1,luz:1},[-.3,.1,5.2],[.3,0,4.6],p);shake(1.2,t);OV=()=>{fl(.5*Math.exp(-d*8),'255,40,40')}}],
// L04
[C_(15),(t,p,d)=>{const v=vibra(t,1.3);esc(lerp(1.04,1.1,p),520,1010,()=>{sent(t,{open:.9,brow:2.1,ang:-1,lid:.0,L:[420,1640],R:[640+v[0],1290]},{infl:1.35,rojo:1,lat:1,punta:.9},{rot:.05*Math.sin(t*30)});estrellas(x,680,1560,240,t,5)},{sx:v[0]})}],
[C_(18),(t,p,d)=>{const v=vibra(t,2);esc(lerp(1.25,1.4,p),540,900,()=>{MA(540+v[0],950+v[1],.76,{open:1,wide:1.35,brow:1.8,ang:-1,lid:0,L:'cheeks',R:'cheeks',rojo:.45});for(const e of[-1,1])for(let i=0;i<2;i++){const u=(t*1.6+i/2)%1;x.globalAlpha=1-u;elip(x,540+e*(150+190*u),900-120*Math.sin(u*3)+200*u*u,24,30);x.fillStyle='#9fdcff';x.fill();traza(x,9);x.globalAlpha=1}})}],
[C_(20),(t,p,d)=>{const k=ss(.25,1,p);esc(lerp(1,2.9,k*k),lerp(540,470,k),lerp(1000,1250,k),()=>{colchon(1500);pierna(x,150,1130,1.02,-.08,t,{infl:1.1,rojo:1,lat:1});x.beginPath();x.arc(440,1260,170+12*Math.sin(t*14),0,7);traza(x,30,TIN);x.beginPath();x.arc(440,1260,170+12*Math.sin(t*14),0,7);traza(x,15,'#ffe04a')});mas(()=>fl(ss(.85,1,p),'200,30,50'))}],
[C_(21),(t,p,d)=>{den(t,lerp(0,.10,p),{gr:.66,lat:.3},[.8,-.8,9.2],[-.4,.5,8.0],p);OV=()=>fl(.8*Math.exp(-d*10),'200,30,50')}],
[C_(23),(t,p,d)=>{den(t,lerp(.10,1.12,ss(0,.8,p)),{gr:.60,lat:.6,luz:.5},[-.6,.4,7.8],[.3,0,6.2],p);shake(1.5*hit(d,.45,.25),t)}],
// L05
[C_(26),(t,p,d)=>{esc(lerp(1.02,1.08,p),520,1010,()=>{sent(t,{open:mouth(t),brow:.4,ang:.9,lid:1,lx:.8,ly:.8,L:[300,1230],R:[700+20*Math.sin(t*16),1150]},{infl:1.2,rojo:1,lat:1,punta:.1},{rot:.06})})}],
[C_(28),(t,p,d)=>{const q=Math.abs(Math.sin(t*14));esc(lerp(1.12,1.2,p),540,1120,()=>{colchon(1500);pierna(x,60,1180,1.06,-.08,t,{infl:1.1,rojo:1,lat:1});for(const[a,b,e]of[[250,1390,1],[470,1000,-1]]){x.beginPath();x.moveTo(a-260,b+e*420);x.lineTo(a+12*q,b-e*14*q);x.lineCap='round';traza(x,150,TIN);x.beginPath();x.moveTo(a-260,b+e*420);x.lineTo(a+12*q,b-e*14*q);traza(x,122,'#ffc929');elip(x,a+12*q,b-e*14*q,82,78);x.fillStyle='#f3c29b';x.fill();traza(x,16)}})}],
// L06
[C_(30),(t,p,d)=>{den(t,1.08,{gr:.58,lat:.7,luz:.3,roll:.16*Math.sin(d*17)},[.2,.1,6.2],[-.2,0,5.8],p)}],
[C_(32),(t,p,d)=>{const e=back(d/.3);den(t,1.05,{gr:.55,lat:.5},[1.2,-.4,7.6],[1.4,-.4,7.2,1.1,-.4],p);OV=()=>{nervio(x,lerp(1250,760,e),720,1.05,t,{grita:0,lx:-.7,ly:.4,flip:1,mrot:.45})}}],
[C_(35),(t,p,d)=>{den(t,1.05,{gr:.55,lat:.8,luz:.4},[1.5,-.5,6.8],[1.6,-.5,6.4,1.2,-.5],p);OV=()=>{ondas(t,330,1040,60,1.9,3.7);nervio(x,720,760,1.35,t,{grita:1,lx:-.6,ly:.3,rot:-.1+.05*Math.sin(t*30),flip:1,mrot:.45})}}],
[C_(37),(t,p,d)=>{const h=Math.exp(-((d*2.9)%1)*5);den(t,1.02+.14*h,{gr:.60,lat:.3,luz:1.2*h},[0,.1,5.8],[.2,0,5.4],p);shake(1.5*h,t);OV=()=>{x.save();x.translate(540,520);x.rotate(-.06);x.scale(1+.14*h,1+.14*h);txt('¡APRIETA!',0,0,190,'#ffe04a');x.restore();}}],
[C_(38),(t,p,d)=>{const h=Math.exp(-((d*2.9)%1)*5);esc(1.1+.05*h,540,900,()=>{x.fillStyle='#ffb0c0';x.fillRect(-300,-300,1800,2600);for(let i=0;i<16;i++){x.save();x.translate(540,860);x.rotate(i*.3927+t*.6);x.beginPath();x.moveTo(0,0);x.lineTo(-110,-1700);x.lineTo(110,-1700);x.closePath();x.fillStyle=i%2?'#ff6f8f':'#ffc4d0';x.fill();x.restore()}nervio(x,500,830,1.95+.1*h,t,{grita:1,rot:.08*Math.sin(t*26),mrot:0})})}],
[fin(38)+.03,(t,p,d)=>{const h=Math.exp(-((d*3.1)%1)*5);esc(lerp(1.0,1.05,p),520,1010,()=>{sent(t,{open:.9,brow:2.1,ang:-1,lid:1,lx:.5,ly:.6,L:'cheeks',R:[560,1260-50*h]},{infl:1+.55*h,rojo:1,rot:-.05*h},{j:40*h});nervio(x,830,880,.52,t,{grita:1,lx:-.6,ly:.5,flip:1,mrot:.45})},{sy:10*h})}],
// L07
[C_(39),(t,p,d)=>{esc(lerp(1.08,1.18,p),540,920,()=>{MA(540,960,.76,{open:mouth(t),brow:1.7,ang:-.9,lid:mouth(t)>.5?0:1,lx:0,ly:.7,L:[455,960],R:[455,960]},.04*Math.sin(t*18));for(const s of[-1,1])ondas(t,540,900,420,s>0?-.35:2.8,s>0?.35:3.5,'#fff',2)})}],
// L08
[C_(43),(t,p,d)=>{esc(lerp(1.0,1.08,p),540,960,()=>{despertador(x,540,1000,1.22,2+d*3,t,0);nervio(x,lerp(1200,850,back(d/.4)),620,.62,t,{grita:0,lx:-.8,ly:.6,flip:1,mrot:.45});zetas(x,200,700,1.1,t,3)})}],
[C_(47)-.25,(t,p,d)=>{cama(t,lerp(1.0,1.06,p),{open:.0,smile:1.2,brow:.8,lid:0,L:'down',R:'down'},null,{rot:.05*Math.sin(t*2),g:()=>zetas(x,760,720,1.1,t,3)})}],
[C_(49),(t,p,d)=>{const k=ss(.15,.8,p);esc(lerp(1.05,1.12,p),540,1060,()=>{colchon(1560);pierna(x,-80,1230,1.02,-.03,t,{infl:.15,punta:lerp(0,1,k)});const Y=lerp(560,930,k);x.beginPath();x.moveTo(-200,Y+110);x.bezierCurveTo(200,Y+90,420,Y-60,700,Y-50);x.bezierCurveTo(900,Y-40,1040,Y+120,1080,Y+420);x.lineTo(1400,2300);x.lineTo(-200,2300);x.closePath();x.save();x.globalAlpha=.55;x.fillStyle='#2fb0a8';x.fill();x.restore();traza(x,20);flecha(700,Y-330,140,1.571,'#ff3b3b',58)})}],
[C_(53),(t,p,d)=>{den(t,lerp(.16,.34,p),{gr:.78,lat:.25,largo:lerp(.95,.72,p)},[-.5,.6,8.4],[.3,0,7.6],p)}],
[C_(56),(t,p,d)=>{den(t,lerp(.34,1.05,ss(.2,.9,p)),{gr:.62,lat:.6,luz:.5*p},[.8,0,7.4],[1.0,-.2,6.6,.7,-.2],p);OV=()=>nervio(x,lerp(1180,800,eo(d/.4)),640,.95,t,{grita:p>.4?1:0,lx:-.7,ly:.5,flip:1,mrot:.45})}],
// L09
[C_(59),(t,p,d)=>{esc(lerp(1.06,1.14,p),540,930,()=>{MA(540,960,.74,{open:mouth(t),brow:2,ang:-1,lid:1,ly:-.7,L:'up',R:'up'},.05*Math.sin(t*14))})}],
[C_(61),(t,p,d)=>{const e=back(d/.28);esc(1,540,960,()=>{x.fillStyle='#35c4b5';x.fillRect(-300,-300,1800,2600);for(let i=0;i<16;i++){x.save();x.translate(540,930);x.rotate(i*.3927+t*.5);x.beginPath();x.moveTo(0,0);x.lineTo(-115,-1800);x.lineTo(115,-1800);x.closePath();x.fillStyle=i%2?'#62dccf':'#35c4b5';x.fill();x.restore()}platano(x,540,930,1.9*e,.1*Math.sin(t*9)+(1-Math.min(1,e))*3)})}],
// L10
[C_(62),(t,p,d)=>{esc(lerp(1.0,1.05,p),540,960,()=>{const b=(f)=>22*Math.abs(Math.sin(t*9+f));PE('senor',215,880-b(1),.46,{smile:1.5,open:.4,lid:1,lx:.5,L:[420,1560],R:[560,1560]});PE('chavo',865,880-b(2),.46,{smile:1.5,open:.4,lid:1,lx:-.5,L:[560,1560],R:[420,1560]});PE('abuela',540,1010-b(0),.50,{smile:1.5,open:.5,lid:1,L:[520,1600],R:[520,1600]});for(const[X,Y,f]of[[185,1180,1],[895,1180,2],[540,1320,0]])platano(x,X,Y-b(f),.56,.25*Math.sin(t*8+X))})}],
[C_(65),(t,p,d)=>{esc(lerp(1.0,1.05,p),520,1010,()=>{sent(t,{open:.0,smile:-1,brow:1.6,ang:-.6,lid:1,lx:.7,ly:.6,L:[420,1560],R:[470,1180]},{infl:1.2,rojo:1,lat:1});platano(x,470,1120,.42,.4)})}],
[C_(69),(t,p,d)=>{const m=Math.abs(Math.sin(t*15));esc(lerp(1.08,1.16,p),540,960,()=>{MA(540,960,.74,{open:.12+.25*m,soplo:.0,brow:1.2,ang:-.3,lid:1,lx:.4*Math.sin(t*3),ly:.4,L:[420,1300],R:[420,1300]});for(const e of[-1,1])platano(x,540+e*205,1180-20*m,.5,e>0?.3:-.5)})}],
[fin(72)+.03,(t,p,d)=>{esc(lerp(1.0,1.06,p),540,1010,()=>{const n=Math.min(9,3+Math.floor(d*9));MA(330,1000,.60,{open:.2+.3*Math.abs(Math.sin(t*16)),brow:1.8,ang:-.9,lid:1,lx:.7,ly:.5,rojo:0,L:[430,1560],R:[400,1330]});for(let i=0;i<n;i++)cascara(x,560+(i%3)*190+((i*53)%40),1560-Math.floor(i/3)*150,.95,.3*Math.sin(i*2.3));platano(x,520,1180,.44,.5)})}],
// L11
[C_(73),(t,p,d)=>{esc(lerp(1.06,1.14,p),540,920,()=>{MA(540,960,.76,{open:mouth(t)*.5,brow:1.8,ang:-.7,lid:1,lx:.7*Math.sin(d*5),L:[20,1060],R:[20,1060]})})}],
[fin(77)+.02,(t,p,d)=>{const a=d*7,X=lerp(900,560,Math.min(1,d/.55))+(d<.55?60*Math.sin(a*2):0),Y=lerp(560,938,Math.min(1,d/.55))+(d<.55?50*Math.cos(a*2):0);esc(lerp(1.3,1.42,p),540,900,()=>{MA(540,960,.76,{open:0,smile:-1,brow:1.8,ang:-.6,lid:1,lx:.0,ly:d>.5?.75:-.3,L:[20,1060],R:[20,1060]},d>.55?.012*Math.sin(t*60):0);mosca(x,X-20,Y,.9,t)})}],
// L12
[C_(78),(t,p,d)=>{esc(lerp(1.0,1.06,p),540,960,()=>{despertador(x,540,980,1.3,lerp(0,9,eo(p)),t,.5)})}],
[C_(80),(t,p,d)=>{esc(lerp(1.04,1.1,p),540,960,()=>{MA(540,900,.72,{open:0,brow:1.2,ang:-.4,lid:.7,L:[20,1060],R:[20,1060]});mano(540,900,.72,q=>barba(q));mosca(x,520,876,.8,t);for(const[a,b,r]of[[40,420,1],[1040,460,-1]]){x.save();x.translate(a,b);x.scale(r,1);for(let i=0;i<4;i++){x.beginPath();x.moveTo(-60,-60);x.lineTo(60+i*50,230-i*72);traza(x,7,'#fff')}for(let j=1;j<4;j++){x.beginPath();x.moveTo(-60+j*40,-60+j*92);x.quadraticCurveTo(j*34,-10+j*26,-60+j*88,-60+j*24);traza(x,7,'#fff')}x.restore()}})}],
// L13
[C_(82),(t,p,d)=>{const v=vibra(t,1.3);esc(lerp(1.2,1.38,eo(p*1.3)),540,890,()=>{MA(540+v[0],950+v[1],.76,{open:mouth(t),wide:1.25,brow:2.2,ang:-1,lid:1,L:'cheeks',R:'cheeks'})})}],
// L14
[C_(83),(t,p,d)=>{const k=eo(d/.5);esc(lerp(1.0,1.04,p),540,1010,()=>{sent(t,{open:.2,brow:1.6,ang:-.4,lid:1,lx:.9,ly:.5,L:[420,1640],R:[540,1290]},{infl:1.1,rojo:.9,lat:1,rot:lerp(-.5,0,k),punta:.3});flecha(560,1120,lerp(40,260,k),-.04,'#5df08a',62)})}],
[C_(87),(t,p,d)=>{const k=ss(.1,.6,p);esc(lerp(1.06,1.13,p),560,980,()=>{colchon(1500);pierna(x,-40,1180,1.06,-.04,t,{infl:.9,rojo:.7,lat:.6,punta:lerp(.5,-1,k)});x.beginPath();x.arc(640,1140,470,-.45,-1.75,true);traza(x,46,TIN);x.beginPath();x.arc(640,1140,470,-.45,-1.75,true);traza(x,26,'#5df08a');const a=-1.75;flecha(640+Math.cos(a)*470+20,1140+Math.sin(a)*470,40,Math.PI-.15,'#5df08a',54)})}],
[C_(90),(t,p,d)=>{const k=ss(0,.7,p);esc(lerp(1.05,1.1,p),540,1000,()=>{sent(t,{open:.1,brow:1.5,ang:-.3,lid:1,lx:.9,ly:.4,L:[420,1640],R:[lerp(560,640,k),lerp(1250,1130,k)]},{infl:1,rojo:.8,lat:1,punta:0},{rot:.10*k})})}],
[fin(91)+.03,(t,p,d)=>{const q=Math.sin(t*22),k=ss(0,.8,p);esc(lerp(1.35,1.6,p),660,1060,()=>{const s=sent(t,{open:.2,brow:1.9,ang:-.9,lid:1,lx:.9,ly:.3,L:[420,1640],R:[lerp(690,745,k)+4*q,lerp(1110,1080,k)]},{infl:1,rojo:.8,lat:1,punta:0},{rot:.14,cx:350});x.setLineDash([16,14]);x.beginPath();x.moveTo(800,1070);x.lineTo(870,1060);traza(x,11,'#fff');x.setLineDash([])})}],
// L15
[C_(92),(t,p,d)=>{const v=vibra(t,1.5);esc(lerp(1.16,1.28,p),540,900,()=>{MA(540+v[0],950+v[1],.76,{open:mouth(t),brow:1.4,ang:-.9,lid:mouth(t)>.4?0:1,lx:.8,L:'down',R:[-60,1330+20*Math.sin(t*25)],rojo:.3},.07);sudor(540,950,.76,t,4)})}],
// L16
[C_(94),(t,p,d)=>{const e=eo(d/.4);esc(lerp(1.0,1.06,p),540,960,()=>{MA(540,900,.66,{open:.1,smile:1.4,brow:1.7,ang:-.2,lid:1,ly:.3,L:[200,1180],R:[200,1180]});const Y=lerp(1700,1180,e);const pq=()=>{x.beginPath();x.moveTo(110,Y);for(let a=110;a<=970;a+=20)x.lineTo(a,Y+70*Math.sin((a-110)/860*3.14)+14*Math.sin(a*.02+t*9));for(let a=970;a>=110;a-=20)x.lineTo(a,Y+560+22*Math.sin(a*.016+t*7));x.closePath();};pq();x.fillStyle='#2fb0a8';x.fill();x.save();x.clip();for(let j=0;j<5;j++)for(let i=0;i<7;i++){elip(x,150+i*140+(j%2)*70,Y+150+j*120,30,30);x.fillStyle='#ffd23f';x.fill()}x.restore();pq();traza(x,20);for(const X of[150,930]){elip(x,X,Y+10,58,58);x.fillStyle='#f3c29b';x.fill();traza(x,14)}})}],
[fin(96)+.03,(t,p,d)=>{const u=clamp(d/.5),q=eo(u);esc(1,540,960,()=>{const pie=sent(t,{open:.4,brow:1.9,ang:-.4,lid:1,lx:.9,ly:-.2,L:'up',R:[580,1060]},{infl:1,rojo:.8,lat:1,punta:0},{});const X=lerp(560,pie[0]+10,q),Y=lerp(1040,pie[1]+40,q)-360*Math.sin(u*3.1);banda(x,580,1060,X,Y,.8);raf(t,X,Y,6,.4)})}],
// (pasala por el pie)
[C_(97),(t,p,d)=>{const e=back(d/.35);esc(lerp(1.06,1.13,p),600,960,()=>{colchon(1500);const s=1.06,pz=-.15;pierna(x,-40,1180,s,-.04,t,{infl:.9,rojo:.7,lat:.6,punta:pz});const P0=puntaPie(-40,1180,s,-.04,pz);const Y=lerp(300,P0[1]+90,Math.min(1,e));banda(x,-120,760,P0[0]+30,Y+10,1.15);x.beginPath();x.arc(P0[0],P0[1]+70,170,-.9,1.1);traza(x,30,TIN);x.beginPath();x.arc(P0[0],P0[1]+70,170,-.9,1.1);traza(x,15,'#5df08a')})}],
[C_(101),(t,p,d)=>{const k=ss(.1,.8,p);esc(lerp(1.0,1.06,p),540,1010,()=>{sent(t,{open:.15,brow:1.3,ang:-.3,lid:1,lx:.9,ly:.4,L:[520,1560],R:[lerp(600,500,k),lerp(1120,1150,k)]},{infl:1,rojo:.8,lat:1,punta:lerp(0,-.9,k)},{rot:-.10*k,band:1+k});flecha(790,760,150,Math.PI,'#5df08a',60)})}],
[fin(103)+.03,(t,p,d)=>{const v=vibra(t,1.4);esc(lerp(1.1,1.2,p),600,1060,()=>{colchon(1500);const pz=-.9-.1*Math.abs(Math.sin(t*12));pierna(x,-40+v[0],1180+v[1],1.06,-.04,t,{infl:1.2,rojo:1,lat:1,punta:pz});const P0=puntaPie(-40,1180,1.06,-.04,pz);banda(x,-160,720,P0[0]+30,P0[1]+70,1.15);for(let i=0;i<4;i++){const a=Math.floor(t*14)*1.3+i*1.7;x.beginPath();x.moveTo(250+Math.cos(a)*240,1350+Math.sin(a)*150);x.lineTo(250+Math.cos(a+.1)*330,1350+Math.sin(a+.1)*210);traza(x,15,'#ffe04a')}})}],
// L17
[C_(104),(t,p,d)=>{const v=vibra(t,2);esc(lerp(1.12,1.3,p),540,900,()=>{MA(540+v[0],950+v[1],.76,{open:mouth(t),wide:1.2,brow:1.5,ang:-1,lid:0,L:[420,1560],R:[420,1560],rojo:.5},.06*Math.sin(t*20));sudor(540,950,.76,t,4)})}],
// L18
[C_(108),(t,p,d)=>{esc(lerp(1.02,1.08,p),520,1000,()=>{sent(t,{open:0,smile:-1,brow:1.0,ang:.7,lid:.55,lx:.9,ly:.4,L:[520,1560],R:[480,1150]},{infl:1,rojo:.9,lat:1,punta:-1},{rot:-.14,band:2});});mas(()=>raf(t,760,1150,7,.35))}],
[fin(108)+.03,(t,p,d)=>{den(t,lerp(1.1,.86,ss(.1,.9,p)),{gr:.58,lat:.5,luz:.3},[0,.3,5.4],[.2,0,6.0],p);OV=()=>{for(const s of[-1,1]){const o=20*Math.sin(t*8);flecha(880,900+s*(150+o),150,s*1.571,'#5df08a',60)}}}],
[C_(110),(t,p,d)=>{den(t,lerp(.86,.55,ss(0,1,p)),{gr:.60,lat:.3},[-.8,-.3,6.6],[.5,.2,7.4],p)}],
[C_(113),(t,p,d)=>{const e=clamp(d/.9);den(t,lerp(.55,.48,p),{gr:.60,lat:.2},[1.6,-.8,7.6],[1.6,.4,7.2,1.2,.2],p);OV=()=>{const P=u=>[lerp(300,790,u)+50*Math.sin(u*7),lerp(1700,760,u)];for(const[w,c]of[[34,TIN],[17,'#ffe08a']]){x.beginPath();for(let i=0;i<=20;i++)x.lineTo(...P(i/20));traza(x,w,c)}nervio(x,800,620,.95,t,{grita:e<.9?1:0,lx:-.5,ly:.8,flip:1,mrot:.45});for(let i=0;i<4;i++){const u=e-i*.09;if(u>0&&u<1){const[a,b]=P(u);elip(x,a,b,46-i*8,46-i*8);x.fillStyle=i?'#9ff5bd':'#fff';x.fill();traza(x,11,'#1f9e56')}}}}],
[C_(117),(t,p,d)=>{const k=ss(.1,.7,p);esc(lerp(1.05,1.12,p),540,900,()=>{x.fillStyle=mezclaHex('#ff6f8f','#5a6bb0',k);x.fillRect(-300,-300,1800,2600);nervio(x,520,lerp(840,880,k),1.85,t,{grita:k<.3?1:0,dorm:lerp(0,.5,k),luz:lerp(1,.35,k),rot:.10*k,mrot:lerp(0,1.5,k),lx:0,ly:.5});});mas(()=>{const e=back((d-.12)/.25);if(e>0){x.save();x.translate(540,440);x.rotate(-.05);x.scale(e,e);txt('YA BASTA',0,60,170,'#5df08a');x.restore()}})}],
[fin(118)+.03,(t,p,d)=>{den(t,lerp(.48,.30,p),{gr:.62,lat:.15},[-.4,.4,7.6],[.2,0,8.0],p)}],
// L19
[C_(119),(t,p,d)=>{esc(lerp(1.16,1.24,p),540,900,()=>{MA(540,960,.76,{open:mouth(t)*.6,brow:1.9,ang:-.8,lid:d<.18?0:1,lx:.5,ly:.7,L:[420,1560],R:[420,1560]})})}],
// L20
[C_(120),(t,p,d)=>{esc(lerp(1.02,1.1,p),520,1010,()=>{sent(t,{open:0,smile:-1,brow:1.8,ang:-.8,lid:1,lx:.9,ly:.5,L:[520,1560],R:[480,1150]},{infl:lerp(.9,.7,p),rojo:.7,lat:.5,punta:-1},{rot:-.10,band:2})})}],
[C_(121),(t,p,d)=>{den(t,lerp(.30,.20,p)+.02*Math.sin(t*30),{gr:.62,lat:.1,luzL:'xr'},[.3,0,6.6],[0,0,5.6],p)}],
[fin(121)+.05,(t,p,d)=>{esc(lerp(1.3,1.5,p),540,890,()=>{MA(540,955,.76,{open:0,smile:-1,brow:2.1,ang:-1,lid:1,lx:.05*Math.sin(t*40),ly:.3,L:[420,1560],R:[420,1560]})});mas(()=>oscuro(.55*p,540,900,360))}],
[C_(122),(t,p,d)=>{const k=ss(0,.16,d);den(t,(1-k)*.20,{gr:lerp(.62,.80,k)*(1+.14*hit(d,.14,.5)*Math.sin(d*40)),lat:.1,frio:ss(.1,.6,p),bg:mezclaHex('#8a1830','#ff9aa6',ss(.1,.5,p)),sep:.25*ss(.2,1,p)},[0,0,6.2],[.2,0,8.4],eo(p));OV=()=>{fl(.7*hit(d,.10,.22));for(let i=0;i<22;i++){const u=clamp((d-.1)/1.1),a=i*2.4;if(u<=0||u>=1)continue;x.globalAlpha=1-u;elip(x,540+Math.cos(a)*(120+620*eo(u)),900+Math.sin(a)*(160+760*eo(u)),18+((i*7)%14),18+((i*7)%14));x.fillStyle=['#ffe04a','#fff','#5df08a','#ffb0c0'][i%4];x.fill();traza(x,7);x.globalAlpha=1}}}],
[fin(122)+.55,(t,p,d)=>{esc(lerp(1.06,1.12,p),540,1080,()=>{colchon(1500);const k=1-ss(0,.7,p);pierna(x,150,1180,1.02,-.05,t,{infl:1.1*k+.06*Math.sin(t*6),rojo:.9*k,punta:-.15});for(let i=0;i<5;i++){const u=(t*.8+i/5)%1;x.globalAlpha=(1-u)*.9;burbuja(x,260+i*90,1080-420*u,24+10*(i%3));x.globalAlpha=1}})}],
// L21
[C_(123),(t,p,d)=>{const k=ss(0,.8,p);cama(t,lerp(1.14,1.06,p),{open:mouth(t)*.8,smile:1.5,brow:1.2,lid:0,L:'down',R:'down'},null,{rot:lerp(0,.16,k),cy:lerp(900,985,k)})}],
[C_(124),(t,p,d)=>{cama(t,lerp(1.2,1.28,p),{open:mouth(t)*.6,smile:1.5,brow:.9,lid:.35,lx:-.2,L:'down',R:'down'},null,{rot:.16,cy:985,Y:900,g:()=>{for(let i=0;i<4;i++){const u=(t*.7+i/4)%1,X=250+i*200,Y=760-380*u;x.globalAlpha=1-u;x.beginPath();x.moveTo(X,Y+34);x.bezierCurveTo(X-80,Y-20,X-34,Y-74,X,Y-30);x.bezierCurveTo(X+34,Y-74,X+80,Y-20,X,Y+34);x.fillStyle='#ff4a6a';x.fill();traza(x,10);x.globalAlpha=1}}})}],
// L22
[C_(126),(t,p,d)=>{const w=Math.sin(t*6);esc(lerp(1.0,1.05,p),540,960,()=>{MA(lerp(470,560,p),930-12*Math.abs(w),.50,{open:0,smile:-1,brow:1.6,ang:-.8,lid:w>0?1:.4,ly:.6,legs:true,wob:4*w,L:[300,2250],R:[560,2360]},.05*w);x.beginPath();x.roundRect(-300,1965,1700,400,10);x.fillStyle='#e8a15a';x.fill();traza(x,18)},{B:BD})}],
[C_(131),(t,p,d)=>{const w=Math.sin(t*18);esc(lerp(1.0,1.06,p),540,960,()=>{x.fillStyle='#4fb8ff';x.fillRect(-300,-300,1800,1700);x.fillStyle='#e8604a';x.fillRect(-300,1330,1800,1400);for(let i=-2;i<=2;i++){x.beginPath();x.moveTo(540+i*120,1330);x.lineTo(540+i*420,2400);traza(x,16,'#fff')}x.beginPath();x.moveTo(-300,1330);x.lineTo(1400,1330);traza(x,16);for(let i=0;i<26;i++){const X=((i*173)%1200)-60,Y=1180+((i*67)%110)-14*Math.abs(Math.sin(t*9+i));elip(x,X,Y,48,56);x.fillStyle=['#ffd23f','#ff6f8f','#35c4b5','#a07bff','#fff'][i%5];x.fill();traza(x,10)}MA(540,870-30*Math.abs(w),.52,{open:.7,brow:1.4,ang:-.5,lid:1,legs:true,wob:6*w,L:[60,1500+110*w],R:[60,1500-110*w]},.05*w);mano(540,870-30*Math.abs(w),.52,q=>{q.beginPath();q.roundRect(440,640,720,92,40);q.fillStyle='#e2332b';q.fill();traza(q,16);q.beginPath();q.roundRect(620,1700,360,270,24);q.fillStyle='#fff';q.fill();traza(q,16);q.font=F(200);q.textAlign='center';q.textBaseline='alphabetic';q.fillStyle=TIN;q.fillText('42',800,1906)});sudor(540,870,.52,t,4)},{B:BD})}],
// L23
[C_(135)-.45,(t,p,d)=>{cama(t,lerp(1.0,1.07,p),{open:mouth(t),smile:1.5,brow:1,lid:lerp(1,.0,ss(.5,.9,p)),L:'down',R:'down'},null,{rot:.04*Math.sin(t*2)})}],
[fin(137)+.10,(t,p,d)=>{const h=Math.exp(-((d*2.6)%1)*5);esc(lerp(1.0,1.1,p),560,1120,()=>{cobija(x,1180,t);x.save();x.beginPath();x.moveTo(330,1290);x.bezierCurveTo(400,1040-50*h,690,1020-60*h,800,1290);x.closePath();x.fillStyle='#2fb0a8';x.fill();traza(x,20);const g=x.createRadialGradient(565,1230,20,565,1230,330+60*h);g.addColorStop(0,`rgba(255,40,40,${.55+.4*h})`);g.addColorStop(1,'rgba(255,40,40,0)');x.fillStyle=g;x.fillRect(100,800,960,900);x.restore();estrellas(x,565,1000,200,t,d>.35?4:0)})}],
[C_(138),(t,p,d)=>{cama(t,lerp(1.2,1.34,p),{open:mouth(t)*.5,smile:-1,brow:2.1,ang:-.9,lid:1,lx:.3,ly:.8,L:'down',R:'down'},null,{Y:900})}],
[C_(139),(t,p,d)=>{const j=90*Math.abs(Math.sin(d*9)),v=vibra(t,1.6);esc(lerp(1.0,1.06,p),540,960,()=>{sent(t,{open:Math.max(.5,mouth(t)),wide:1.3,brow:2.2,ang:-1,lid:1,lx:.5,ly:.5,L:[300,1180],R:[600+v[0],1275-j]},{infl:1.25,rojo:1,lat:1,rot:-.10},{j,rot:-.10+.04*Math.sin(t*40)})},{sx:v[0],sy:v[1]})}],
];
function back(u){u=clamp(u);const c=1.9;return 1+(c+1)*(u-1)**3+c*(u-1)**2}







export const cuts=S.map(s=>Math.round(s[0]*30)/30);
function counter(t){const X=540;const pop=t0=>back((t-t0)/.22);const on=(a,b)=>t>=a&&t<b;
 if(t<C_(6)){pill('¿CALAMBRE? NO HAGAS ESTO',X,262,82,'#ffd52e','#1c0a0c',lerp(1,1.03,Math.abs(Math.sin(t*4))));return}
 if(on(C_(6),C_(15))){pill('LA PUNTA DEL PIE: NO',X,262,86,'#e2332b','#fff',pop(C_(6)));return}
 if(on(C_(43),C_(62))){const e=C_(43);pill('MÁNDASELO AL QUE GRITA',X,222,72,'#ffd52e','#1c0a0c',pop(e));pill('DE MADRUGADA',X,328,72,'#ffffff','#1c0a0c',pop(e+.08));return}
 if(on(C_(83),C_(94))){pill('DEDOS HACIA TI',X,262,92,'#5df08a','#0c2a14',pop(C_(83)));return}
 if(on(C_(94),C_(109))){pill('EL TRUCO DE LA COBIJA',X,262,86,'#5df08a','#0c2a14',pop(C_(94)));return}}
const grp=[];{let g=[];words.forEach((w,i)=>{const n=words[i+1];g.push(i);const L=g.map(q=>words[q].w).join(' ').length;if(!n||n.l!==w.l||/[.!?…:,]$/.test(w.w)||g.length>=3||L+n.w.length>17){grp.push(g);g=[]}})}
function subs(t){let gi=-1;grp.forEach((g,i)=>{if(words[g[0]].a-.09<=t)gi=i});if(gi<0)return;const g=grp[gi],end=words[g[g.length-1]].b+.35;if(t>end&&gi<grp.length-1&&words[grp[gi+1][0]].a-t>.05&&t>end)return;const n=94,a=g.map(i=>words[i].w.toUpperCase());x.font=F(n);const sp=24;let w=a.map(q=>x.measureText(q).width),tot=w.reduce((p,q)=>p+q,0)+sp*(a.length-1);const k=Math.min(1,840/tot);const pop=lerp(.88,1,eo((t-words[g[0]].a+.05)/.12));x.save();x.translate(520,1480);x.scale(k*pop,k*pop);let X=-tot/2;const m=words[g[0]].s==='M';a.forEach((q,j)=>{const on=t>=words[g[j]].a-.04&&(j===g.length-1||t<words[g[j+1]].a-.04);txt(q,X+w[j]/2,0,n,on?(m?'#ff7ac0':'#ffd93b'):'#fff');X+=w[j]+sp});x.restore()}
export function frame(t,ov=1){let i=0;while(i<cuts.length-1&&t>=cuts[i+1]-1e-4)i++;const a=cuts[i],b=cuts[i+1]??DUR;reset();Q.T.value=t;S[i][1](t,clamp((t-a)/(b-a)),t-a);x.globalAlpha=1;if(D2)D2();else{cam.updateProjectionMatrix();cam.updateMatrixWorld();board.visible=mini.visible;if(mini.visible){pose.rot=(pose.rot||0)+gira;pinta();board.position.copy(mini.position);board.scale.copy(mini.scale);board.quaternion.copy(cam.quaternion)}draw(t);x.drawImage(gcv,0,0)}
 if(ov&&OV)OV();if(ov){counter(t);subs(t)}return cv.toDataURL('image/jpeg',.94)}







export function portada(){reset();Q.T.value=1.3;const t=1.3;x.setTransform(1,0,0,1,0,0);x.globalAlpha=1;x.drawImage(BR,-160,-190,1400,2300);
 x.save();x.translate(540,892);x.scale(.88,.88);x.translate(-540,-960);x.save();x.translate(0,95);sent(t,{open:.95,wide:1.3,brow:2.2,ang:-1,lid:1,lx:.5,ly:.4,L:[300,1180],R:[590,1270]},{infl:1.3,rojo:1,rot:-.10},{rot:-.06,cy:850,s:.60});x.restore();
 txt('¿TE DA UN',540,372,122,'#fff',.18);txt('CALAMBRE?',540,536,166,'#ffd52e',.16);x.save();x.translate(540,1725);x.rotate(-.035);pill('NO ESTIRES LA PUNTA',0,0,84,'#ffffff','#1c0a0c');x.restore();x.restore();return cv.toDataURL('image/png')}

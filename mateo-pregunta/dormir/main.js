import * as THREE from 'three';import {scene,cam} from './scene.js';import {draw,cv as gcv,post,R as REN} from './gl.js';
import {RoomEnvironment} from './node_modules/three/examples/jsm/environments/RoomEnvironment.js';
import {V,lerp,clamp,ss,eo,rng,noise1,mesh,cap,ell,hand,tex as Q0} from './lib.js';import {arroba2,ropa,mateo2d,OL as TIN,SK} from './puppet.js';import {persona,gota,cuarto,almohada,cobija,reloj4,celu,neurona,zetas,cerebro,calendario,casco,jersey,sala} from './gente.js';import * as Q from './mundo.js';import {mergeGeometries} from './node_modules/three/examples/jsm/utils/BufferGeometryUtils.js';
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







const FC=cuarto(),FS=sala(1);
// ---- ciudad de neuronas
const red=new THREE.Group(),NN=[];{const R=rng(21);const mk=(sd)=>{const r=rng(sd),gs=[];const b=new THREE.IcosahedronGeometry(.42,5),p=b.attributes.position,q=V(0,0,0);for(let i=0;i<p.count;i++){q.fromBufferAttribute(p,i).multiplyScalar(1+.12*Math.sin(q.x*9+sd)+.10*Math.sin(q.y*11));p.setXYZ(i,q.x,q.y,q.z)}b.computeVertexNormals();b.deleteAttribute('uv');gs.push(b);const rama=(o,d,L,w,k)=>{const e=o.clone().add(d.clone().multiplyScalar(L)).add(V(r()-.5,r()-.5,r()-.5).multiplyScalar(L*.5)),c=o.clone().lerp(e,.5).add(V(r()-.5,r()-.5,r()-.5).multiplyScalar(L*.45));const T=new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(o,c,e),10,w,7);const tp=T.attributes.position,cu=new THREE.QuadraticBezierCurve3(o,c,e);for(let i=0;i<=10;i++){const m=cu.getPoint(i/10),f=1-.62*i/10;for(let j=0;j<=7;j++){const n=i*8+j;q.fromBufferAttribute(tp,n).sub(m).multiplyScalar(f).add(m);tp.setXYZ(n,q.x,q.y,q.z)}}T.deleteAttribute('uv');gs.push(T.toNonIndexed());if(k>0)for(let z=0;z<2;z++)rama(e.clone(),d.clone().add(V(r()-.5,r()-.5,r()-.5).multiplyScalar(1.3)).normalize(),L*.6,w*.42,k-1);else{const s=new THREE.IcosahedronGeometry(w*1.5,1);s.translate(e.x,e.y,e.z);s.deleteAttribute('uv');gs.push(s)}};for(let i=0;i<7;i++){const a=r()*6.283,z=2*r()-1,h=Math.sqrt(1-z*z);rama(V(Math.cos(a)*h*.34,Math.sin(a)*h*.34,z*.34),V(Math.cos(a)*h,Math.sin(a)*h,z),1.0+r()*.7,.10,2)}return mergeGeometries(gs.map(g=>g.index?g.toNonIndexed():g))};const G5=[1,2,3,4,5].map(mk);const CO=['#ff6fb8','#ffb347','#6fd3ff','#b48cff','#ffe066'];for(let i=0;i<44;i++){const m=new THREE.MeshStandardMaterial({color:CO[i%5],emissive:CO[i%5],emissiveIntensity:.5,roughness:.45,envMapIntensity:.3}),h=new THREE.Mesh(G5[i%5],m);const a=i*2.399,r0=2.0+4.6*Math.sqrt((i*37%44)/44);h.position.set(Math.cos(a)*r0*.85,Math.sin(a)*r0*1.25,-i*.62);h.rotation.set(R()*6,R()*6,R()*6);h.scale.setScalar(.75+R()*.6);h.castShadow=false;red.add(h);NN.push({h,m,z:Math.floor(R()*6),c:new THREE.Color(CO[i%5]),r:R()*6})}}
const chM=new THREE.MeshBasicMaterial({color:'#fff6c8'}),chi=new THREE.InstancedMesh(new THREE.IcosahedronGeometry(.055,2),chM,70);chi.frustumCulled=false;red.add(chi);const mt=new THREE.Matrix4();
const OFF=new THREE.Color('#2b3160');
// on(i,n): luz 0..1 de cada neurona
function ciudad(t,s,on){L('xr',V(0,0,-s-3));red.visible=true;let suma=0;NN.forEach((n,i)=>{const k=clamp(on(i,n));suma+=k;n.m.color.copy(OFF).lerp(n.c,k);n.m.emissive.copy(OFF).lerp(n.c,k);n.m.emissiveIntensity=.10+(.62+.22*Math.sin(t*9+n.r))*k;n.h.rotation.y+=0});for(let i=0;i<70;i++){const a=NN[(i*7)%44].h.position,b=NN[(i*7+5+(i%3))%44].h.position,u=(t*(.8+.5*((i*13)%10)/10)+i*.37)%1,k=on((i*7)%44,NN[(i*7)%44])>.5?1:0;mt.makeScale(k,k,k);mt.setPosition(lerp(a.x,b.x,u)+.4*Math.sin(u*3.1),lerp(a.y,b.y,u)+.3*Math.sin(u*3.1),lerp(a.z,b.z,u));chi.setMatrixAt(i,mt)}chi.instanceMatrix.needsUpdate=true;REN.setClearColor('#0d1138',1);look([.4*Math.sin(t*.8),.3*Math.cos(t*.7),-s+3],[0,0,-s-4],t,2,.05*Math.sin(t*1.3));cam.fov=62;U.bl.value=.75;return suma/44}
const all=[red];all.forEach(o=>scene.add(o));bub.castShadow=false;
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
function esc(z,X,Y,f,sx=0,sy=0,B=FC,dy=0){D2=()=>{x.save();x.translate(540+sx,960+sy);x.scale(z,z);x.translate(-X,-Y);x.filter='blur(2px)';x.drawImage(B,540-700*.92,960-1150*.92+dy,1400*.92,2300*.92);x.filter='none';f();x.restore()}}
// luz del celular desde abajo
const luzC=(k=1,X=540,Y=1430)=>{x.save();x.fillStyle=`rgba(14,14,70,${.10*k})`;x.fillRect(-600,-600,2300,3200);x.globalCompositeOperation='lighter';const g=x.createRadialGradient(X,Y,60,X,Y,900);g.addColorStop(0,`rgba(120,190,255,${.34*k})`);g.addColorStop(.45,`rgba(80,130,255,${.07*k})`);g.addColorStop(1,'rgba(80,130,255,0)');x.fillStyle=g;x.fillRect(-600,-600,2300,3200);x.restore()};
const cama=(t,Y,f)=>{almohada(x,540,1010,1.02);f();cobija(x,Y,t)};
const hora=(t,s)=>reloj4(x,165,560,.62,s,.7+.3*Math.sin(t*8));
const S=[
// L0 «¿Y si hoy…»  3:59, un parpado se le cae
[0,(t,p)=>{const c=Math.abs(Math.sin(t*5.2)),l=lerp(.95,.42,ss(.55,1,c));esc(lerp(1.02,1.12,p),540,900,()=>{hora(t,'3:59');cama(t,1560,()=>MA(540,900,.80,{open:mouth(t),ojos:.85,lid:l,brow:.9,ang:-.2,smile:1,ly:.35,L:[560,1640],R:[560,1640],rot:.03*Math.sin(t*5)}));celu(x,540,1610,.92,.02*Math.sin(t*7));luzC(1)})}],
[A(3)-G,(t,p,d)=>{const l=d<.16?lerp(.7,.18,d/.16):1;esc(lerp(1.75,2.05,p),540,930,()=>{cama(t,1560,()=>MA(540+(d>.16?4*Math.sin(t*70):0),900,.80,{open:mouth(t),ojos:1,lid:l,wide:1.1,brow:d>.16?1.7:.4,ang:-.4,ly:.25,lx:d>.16?.5*Math.sin(t*13):0,L:'down',R:'down'}));luzC(.9)})}],
// «…duermo?»  dentro del cerebro, todo encendido
[A(5)-.05,(t,p,d)=>{ciudad(t,lerp(-1,5.5,eo(p)),()=>1)}],
// L1 «Tu cerebro se»
[A(7)-G,(t,p,d)=>{ciudad(t,6.5+p,(i,n)=>1-ss(.35+.05*n.z,.5+.05*n.z,p)*.75);const w=ss(.35,1,p);OV=()=>{neurona(x,540,940,1.35*back(d/.25),t,{dorm:w*.52,luz:1-.35*w,lx:.8*Math.sin(t*9)*(1-w),ly:.2,rot:.06*Math.sin(t*6)});}}],
// «…duerme sin ti»
[A(9)-G,(t,p,d)=>{ciudad(t,7.6+.6*p,(i,n)=>.25*(1-ss(0,.4,p)));const h=back((d-.02)/.22);OV=()=>{neurona(x,540,970+14*Math.sin(t*3),1.35*(1+.03*Math.sin(t*4)),t,{dorm:1,luz:.32*(1-ss(0,.5,p))+.12,rot:.10*Math.sin(t*2)});zetas(x,700,760,1.25,t);x.save();x.globalAlpha=1;x.restore()}}],
// L2 «¡¿Con los ojos abiertos?!»
[A(12)-G,(t,p,d)=>{const v=vibra(t,.8);esc(lerp(1.0,1.10,p),540,900,()=>{MA(540+v[0],930+v[1],.84,{open:mouth(t),wide:1.2,brow:.6,ang:-1,lid:1,ojos:.9,lx:.4*Math.sin(t*6),L:'cheeks',R:'cheeks'});cerebro(x,540+v[0],625+v[1],1.02,t,i=>[0,2,5].includes(i)?(d>.15?.0:1):.75+.25*Math.sin(t*12+i))},0,0)}],
// L3 «A pedacitos»
[A(16)-G,(t,p,d)=>{ciudad(t,lerp(9,11.5,p),(i,n)=>((Math.floor(d*3.4)+n.z)%3?1:.04));OV=()=>{const f=Math.floor(d*3.4)%2;[[290,760,.80,f,'#ff8fd0','#d1559f'],[770,900,.86,1-f,'#ffc15a','#d98a1e'],[380,1140,.78,1-f,'#7fd8ff','#3a9fd0']].forEach(([a,b,s,q,c,e],i)=>{neurona(x,a,b+8*Math.sin(t*5+i),s*back(d/.2+.3),t+i,{dorm:q,luz:q?.12:1,c,d:e,lx:.8*Math.sin(t*10+i),rot:q?.10*Math.sin(t*2):.08*Math.sin(t*12)});if(q)zetas(x,a+110,b-130,.8,t+i*.3,2)})}}],
// «y ni te enteras»  se peina con el celular
[A(18)-G,(t,p,d)=>{esc(lerp(1.0,1.07,p),540,900,()=>{const u=Math.sin(t*9),X=180+90*u,Y=640+60*Math.abs(u);const r=MA(540,930,.80,{open:.0,smile:1.4,brow:1.1,ang:-.2,lid:.55,ojos:.8,ly:-.3,L:'down',R:[lerp(470,330,.5+.5*u),700],rot:.05*u});celu(x,540+(1600-lerp(470,330,.5+.5*u)-800)*.80-40,930+(610-905)*.80,.62,1.2+.2*u);x.font=F(80);for(let i=0;i<3;i++){const k=(t*1.1+i/3)%1;x.globalAlpha=1-k;txt('♪',250+70*i,760-190*k,84,'#ffe04a',.16);x.globalAlpha=1}hora(t,'4:20')})}],
// L4 «¿Y si sigo?»
[A(22)-G,(t,p,d)=>{esc(lerp(1.02,1.12,p),540,900,()=>{cama(t,1560,()=>MA(540+3*Math.sin(t*60),900,.80,{open:mouth(t),ojos:1,lid:1,wide:1.1,brow:1,ang:.5,smile:1,L:[330,1400],R:[330,1400],lx:.3*Math.sin(t*14)}));for(const[a,s]of[[235,1],[845,-1]]){tazas(a,1420+6*Math.sin(t*50+s),.95,t,s)}luzC(.7)})}],
// L5 «Un chavo aguanto»
[A(25)-G,(t,p,d)=>{const N0=9,q=p*N0,n=1+Math.floor(q),f=q%1;esc(lerp(1.0,1.05,p),540,960,()=>{PE('chavo',540,lerp(1130,1105,p),.60,{lid:lerp(1,.45,p),ojos:p,brow:lerp(.8,.1,p),ang:-.4*p,smile:lerp(1,-1,p),ly:-.5,rot:.10*Math.sin(t*4)*p});calendario(x,540,640,.58,n,t,n>1?f:0)},0,0,FS)}],
// «once dias»
[A(28)-G,(t,p,d)=>{const e=d<.12?lerp(2.0,1,d/.12):1,h=hit(d,.12,.4);esc(lerp(1.10,1.20,p),540,900,()=>{calendario(x,540,900+0,1.12*e,11,t,0,1)},14*h*Math.sin(t*80),12*h*Math.sin(t*67),FS)}],
// L6 «¡¿Once?!»
[A(30)-G,(t,p,d)=>{const v=vibra(t,1.8);esc(lerp(1.15,1.70,eo(p*1.15)),540,930,()=>{cama(t,1560,()=>MA(540+v[0],880+v[1],.80,{open:mouth(t),wide:1.35,brow:2,ang:-1,lid:1,ojos:.9,L:'cheeks',R:'cheeks'}));luzC(.6)},v[0],v[1])}],
// L7 «Al cuarto, ya se»  el espejo
[A(31)-G,(t,p,d)=>{const k=ss(.38,.55,p);esc(lerp(1.0,1.08,p),540,900,()=>{espejo(t,k,540,820,1);nuca(540,1440,.62,t);calendario(x,170,420,.30,4,t,0,1)},0,0,FS)}],
// «creia otra persona»
[A(35)-G,(t,p,d)=>{esc(lerp(1.30,1.48,p),540,840,()=>{espejo(t,1,540,820,1);flashes(t)},0,0,FS)}],
// L8 «Oye…»
[A(38)-G,(t,p,d)=>{esc(lerp(1.10,1.16,p),520,900,()=>{cama(t,1560,()=>{MA(330,920,.70,{open:mouth(t),ojos:.9,lid:1,brow:1.3,ang:-.8,lx:lerp(.2,1,ss(.1,.5,p)),L:'down',R:'down'});});bulto(820,1560,t,.6*ss(.0,1,p));luzC(.8)})}],
// «¿y tu quien eres?»  hay otro Mateo
[A(39)-G,(t,p,d)=>{const e=back((d-.12)/.28)*(d>.12?1:0),v=vibra(t,.8);esc(lerp(1.0,1.08,p),540,900,()=>{cama(t,1560,()=>{MA(785,lerp(1750,930,e),.68,{open:0,smile:1.7,ojos:1,lid:1,brow:.7,ang:-.1,lx:lerp(-1,0,ss(.6,.9,p)),L:'down',R:'down',rot:-.05},0);MA(290+v[0],920+v[1],.68,{open:mouth(t),wide:1.2,ojos:.9,lid:1,brow:1.9,ang:-1,lx:1,L:'down',R:'down',rot:-.04})});luzC(.8)})}],
];
function tazas(X,Y,s,t,d){x.save();x.translate(X,Y);x.scale(s*d,s);for(let i=0;i<3;i++){const u=(t*.8+i/3)%1;x.globalAlpha=(1-u)*.7;x.beginPath();x.moveTo(-40+i*40,-110-120*u);x.quadraticCurveTo(-20+i*40,-140-120*u,-40+i*40,-170-120*u);x.strokeStyle='#fff';x.lineWidth=14;x.lineCap='round';x.stroke();x.globalAlpha=1}x.beginPath();x.arc(-112,0,48,0,7);x.strokeStyle=TIN;x.lineWidth=44;x.stroke();x.strokeStyle='#ff5470';x.lineWidth=18;x.stroke();x.beginPath();x.roundRect(-108,-96,216,200,[14,14,60,60]);x.fillStyle='#ff5470';x.fill();x.strokeStyle=TIN;x.lineWidth=16;x.stroke();x.beginPath();x.ellipse(0,-94,106,26,0,0,7);x.fillStyle='#4a2413';x.fill();x.stroke();x.restore()}
function bulto(X,Y,t,k){x.save();const w=30*Math.sin(t*9)*k;x.beginPath();x.moveTo(X-270,Y+120);x.bezierCurveTo(X-230,Y-330*k-60+w,X+210,Y-360*k-60-w,X+300,Y+120);x.closePath();x.fillStyle='#e9ecff';x.fill();x.strokeStyle=TIN;x.lineWidth=17;x.stroke();x.restore()}
// k: 0 reflejo normal, 1 futbolista
function espejo(t,k,X,Y,s){x.save();x.beginPath();x.ellipse(X,Y,400*s,500*s,0,0,7);x.fillStyle='#ffd23f';x.fill();x.strokeStyle=TIN;x.lineWidth=20;x.stroke();x.beginPath();x.ellipse(X,Y,346*s,446*s,0,0,7);x.save();x.clip();if(k<.5){x.fillStyle='#bfe6f5';x.fillRect(0,0,1100,1500);PE('chavo',X,Y+60,.60,{lid:.6,ojos:1,brow:.2,ang:-.5,smile:-1,rot:.05*Math.sin(t*3)})}else{const g=x.createLinearGradient(0,Y-450,0,Y+450);g.addColorStop(0,'#101a56');g.addColorStop(1,'#2a7a3e');x.fillStyle=g;x.fillRect(0,0,1100,1500);for(let i=0;i<9;i++){const a=t*.9+i*.698;x.beginPath();x.moveTo(X,Y);x.arc(X,Y,900,a,a+.30);x.closePath();x.fillStyle='rgba(255,236,150,.28)';x.fill()}const b=10*Math.abs(Math.sin(t*8));PE('chavo',X,Y+60-b,.60,{lid:1,brow:1.1,ang:.1,smile:1.6,open:0});mano(X,Y+60-b,.60,q=>{jersey(q);casco(q)});}x.restore();x.beginPath();x.ellipse(X,Y,346*s,446*s,0,0,7);x.strokeStyle=TIN;x.lineWidth=14;x.stroke();x.globalAlpha=.35;x.beginPath();x.moveTo(X-250,Y-60);x.lineTo(X-60,Y-330);x.moveTo(X-200,Y+40);x.lineTo(X+30,Y-300);x.strokeStyle='#fff';x.lineWidth=24;x.lineCap='round';x.stroke();x.globalAlpha=1;if(k>0&&k<1){x.fillStyle=`rgba(255,255,255,${1-Math.abs(k-.5)*2})`;x.beginPath();x.ellipse(X,Y,346*s,446*s,0,0,7);x.fill()}x.restore()}
function nuca(X,Y,s,t){mano(X,Y,s,q=>{q.strokeStyle=TIN;q.lineWidth=18;q.lineJoin='round';q.beginPath();q.moveTo(250,2900);q.lineTo(250,1900);q.bezierCurveTo(250,1580,470,1500,680,1470);q.lineTo(920,1470);q.bezierCurveTo(1130,1500,1350,1580,1350,1900);q.lineTo(1350,2900);q.closePath();q.fillStyle='#ef6a3a';q.fill();q.stroke();q.beginPath();q.rect(700,1200,200,300);q.fillStyle='#a56a44';q.fill();q.stroke();for(const e of[-1,1]){q.beginPath();q.ellipse(800+e*340,930,56,74,0,0,7);q.fillStyle='#c98a5e';q.fill();q.stroke()}q.beginPath();q.ellipse(800,890,350,390,0,0,7);q.fillStyle='#241a22';q.fill();q.stroke();for(let i=0;i<7;i++){const a=-2.7+i*.38+.05*Math.sin(t*5+i);q.beginPath();q.moveTo(800+Math.cos(a-.12)*330,890+Math.sin(a-.12)*370);q.lineTo(800+Math.cos(a)*450,890+Math.sin(a)*490);q.lineTo(800+Math.cos(a+.12)*330,890+Math.sin(a+.12)*370);q.fill();q.stroke()}},.04*Math.sin(t*3))}
function flashes(t){for(let i=0;i<5;i++){const u=(t*2.3+i*.21)%1,X=540+330*Math.cos(i*2.4),Y=800+400*Math.sin(i*2.4);if(u>.35)continue;const r=110*(1-u/.35);x.save();x.translate(X,Y);x.rotate(i);x.beginPath();for(let j=0;j<8;j++){const a=j*.785,q=j%2?r*.25:r;x.lineTo(Math.cos(a)*q,Math.sin(a)*q)}x.closePath();x.fillStyle='#fff';x.fill();x.restore()}}
function back(u){u=clamp(u);const c=1.9;return 1+(c+1)*(u-1)**3+c*(u-1)**2}





export const cuts=S.map(s=>Math.round(s[0]*30)/30);
function counter(t){const X=540,Y=300;const pop=t0=>back((t-t0)/.22);
 if(t<A(7)-G){pill('¿A QUÉ HORA TE DUERMES?',X,Y,80,'#ffd52e','#1c0a0c',lerp(1,1.04,Math.abs(Math.sin(t*4))));return}
 if(t>=A(28)+.05&&t<A(31)-G){pill('¡11 DÍAS SIN DORMIR!',X,Y,92,'#e2332b','#fff',pop(A(28)+.05)*(1+.03*Math.sin(t*22)));return}
 if(t>=A(18)-G&&t<A(28)-G){const e=A(18)-G;pill('MÁNDASELO AL QUE',X,238,72,'#ffd52e','#1c0a0c',pop(e));pill('SE DUERME A LAS 4',X,346,72,'#ffffff','#1c0a0c',pop(e+.08));return}}
const grp=[];{let g=[];words.forEach((w,i)=>{const n=words[i+1];g.push(i);const L=g.map(q=>words[q].w).join(' ').length;if(!n||n.l!==w.l||/[.!?…:,]$/.test(w.w)||g.length>=3||L+n.w.length>17){grp.push(g);g=[]}})}
function subs(t){let gi=-1;grp.forEach((g,i)=>{if(words[g[0]].a-.09<=t)gi=i});if(gi<0)return;const g=grp[gi],end=words[g[g.length-1]].b+.35;if(t>end&&gi<grp.length-1&&words[grp[gi+1][0]].a-t>.05&&t>end)return;const n=94,a=g.map(i=>words[i].w.toUpperCase());x.font=F(n);const sp=24;let w=a.map(q=>x.measureText(q).width),tot=w.reduce((p,q)=>p+q,0)+sp*(a.length-1);const k=Math.min(1,840/tot);const pop=lerp(.88,1,eo((t-words[g[0]].a+.05)/.12));x.save();x.translate(520,1480);x.scale(k*pop,k*pop);let X=-tot/2;const m=words[g[0]].s==='M';a.forEach((q,j)=>{const on=t>=words[g[j]].a-.04&&(j===g.length-1||t<words[g[j+1]].a-.04);txt(q,X+w[j]/2,0,n,on?(m?'#ff7ac0':'#ffd93b'):'#fff');X+=w[j]+sp});x.restore()}
export function frame(t,ov=1){let i=0;while(i<cuts.length-1&&t>=cuts[i+1]-1e-4)i++;const a=cuts[i],b=cuts[i+1]??DUR;reset();Q.T.value=t;S[i][1](t,clamp((t-a)/(b-a)),t-a);x.globalAlpha=1;if(D2)D2();else{cam.updateProjectionMatrix();cam.updateMatrixWorld();board.visible=mini.visible;if(mini.visible){pose.rot=(pose.rot||0)+gira;pinta();board.position.copy(mini.position);board.scale.copy(mini.scale);board.quaternion.copy(cam.quaternion)}draw(t);x.drawImage(gcv,0,0)}
 if(ov&&OV)OV();if(ov){counter(t);subs(t)}return cv.toDataURL('image/jpeg',.94)}





export function portada(){reset();Q.T.value=1.3;const t=1.3;x.setTransform(1,0,0,1,0,0);x.globalAlpha=1;x.drawImage(FC,540-700,-51,1400,2300);
 x.save();x.translate(540,892);x.scale(.88,.88);x.translate(-540,-960);
 almohada(x,540,1150,1.02);MA(540,1050,.76,{open:0,ojos:1,lid:1,wide:1,brow:1.3,ang:-.6,smile:-1,L:[560,1640],R:[560,1640]});cobija(x,1660,t);luzC(.8,540,1500);reloj4(x,165,760,.66,'3:59',1);
 txt('¿Y SI HOY NO',540,384,118,'#fff',.18);txt('TE DUERMES?',540,556,150,'#ffd52e',.16);x.save();x.translate(540,1600);x.rotate(-.035);pill('A UN CHAVO LE PASÓ ESTO',0,0,80,'#ffffff','#1c0a0c');x.restore();x.restore();return cv.toDataURL('image/png')}

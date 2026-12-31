import * as THREE from 'three';import {scene,cam} from './scene.js';import {draw,cv as gcv,post,R as REN} from './gl.js';
import {RoomEnvironment} from './node_modules/three/examples/jsm/environments/RoomEnvironment.js';
import {V,lerp,clamp,ss,eo,rng,noise1,mesh,cap,ell,hand,tex as Q0} from './lib.js';import {arroba2,ropa,mateo2d,OL as TIN,SK} from './puppet.js';import {persona,gota,crac,bano,puerta,coton,cera,pez,burbuja,radio} from './gente.js';import * as Q from './mundo.js';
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





const FC=bano();
// ---- oido por dentro: canal, timpano al fondo, algodon gigante
const can=Q.tunnel(0,20,1.7,{a:[.66,.30,.20],b:[1.0,.70,.56]});
const TS=11,tim=new THREE.Group();{const c=Q.ctr(TS);const d=new THREE.Mesh(new THREE.SphereGeometry(1.9,64,32,0,6.3,0,1.2),new THREE.MeshPhysicalMaterial({map:Q0(512,512,(y,w,h)=>{y.fillStyle='#e9c3b4';y.fillRect(0,0,w,h);y.strokeStyle='rgba(190,70,70,.5)';for(let i=0;i<26;i++){y.lineWidth=1+i%4;y.beginPath();y.moveTo(i*20,h);y.quadraticCurveTo(i*20+14,h*.5,i*20-6,h*.12);y.stroke()}}),roughness:.3,clearcoat:.8,side:THREE.DoubleSide}));d.rotation.x=-Math.PI/2;d.position.set(0,0,1.0);d.scale.set(1,.55,1);tim.add(d);tim.position.copy(c)}
const alg=new THREE.Group();{const R=rng(9),g=new THREE.IcosahedronGeometry(1,24),p=g.attributes.position;const q=V(0,0,0);for(let i=0;i<p.count;i++){q.fromBufferAttribute(p,i);const n=.05*Math.sin(q.x*9+q.y*7)+.04*Math.sin(q.z*13+q.y*11)+.03*Math.sin(q.x*23-q.z*19);q.multiplyScalar(1+n);p.setXYZ(i,q.x,q.y,q.z*1.35)}g.computeVertexNormals();const M=new THREE.MeshStandardMaterial({color:'#f6f8ff',roughness:.95,envMapIntensity:.5,emissive:'#aeb8d0',emissiveIntensity:.42});alg.add(new THREE.Mesh(g,M));const pel=[];for(let i=0;i<240;i++){const a=R()*6.283,b=Math.acos(2*R()-1),d=V(Math.sin(b)*Math.cos(a),Math.sin(b)*Math.sin(a),Math.cos(b)*1.35),e=V(R()-.5,R()-.5,R()-.5).multiplyScalar(.5),w=new THREE.Mesh(new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(d,d.clone().multiplyScalar(1.12).add(e.clone().multiplyScalar(.3)),d.clone().multiplyScalar(1.16).add(e)),6,.008,4),M);alg.add(w)}const s=new THREE.Mesh(new THREE.CylinderGeometry(.26,.26,14,24),new THREE.MeshStandardMaterial({color:'#5aaef5',roughness:.4}));s.rotation.x=Math.PI/2;s.position.z=8;s.name='palo';alg.add(s)}
const all=[can,tim,alg];all.forEach(o=>scene.add(o));bub.castShadow=false;
let D2=null,OV=null;function reset(){for(const o of all)o.visible=false;alg.getObjectByName('palo').visible=true;alg.rotation.set(0,0,0);mini.visible=true;bub.visible=false;mini.position.set(0,0,0);mini.rotation.set(0,0,0);mini.scale.setScalar(1);D2=OV=null;gira=0;res=.6;pose={};board.visible=true;board.material.uniforms.c.value.set(1,.97,.92);board.renderOrder=2;
 U.red.value=U.dark.value=U.ab.value=0;U.exp.value=1;U.bl.value=.45;cam.fov=50;cam.up.set(0,1,0);scene.background=null;REN.setClearColor('#fff1dc',1)}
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
function esc(z,X,Y,f,sx=0,sy=0,r=0){D2=()=>{x.save();x.translate(540+sx,960+sy);x.rotate(r);x.scale(z,z);x.translate(-X,-Y);x.filter='blur(2px)';x.drawImage(FC,540-700*.92,960-1150*.92,1400*.92,2300*.92);x.filter='none';f();x.restore()}}
// Mateo con el cotonete en la oreja derecha (pantalla). dx = cuanto falta para entrar
const limpia=(cx,cy,s,o={},dx=0,pe=0)=>{const H=[300-dx,955];MA(cx,cy,s,{L:'down',...o,R:H});mano(cx,cy,s,q=>{q.save();q.translate(800,1330);q.rotate(o.rot||0);q.translate(-800,-1330);q.save();q.beginPath();q.rect(1128,500,1400,900);q.clip();coton(q,1150+dx,935,0,1,330,pe);q.restore();q.restore()});MB(cx,cy,s,H)};
// la mano por delante del palito
const MB=(cx,cy,s,H)=>mano(cx,cy,s,q=>{const X=1600-H[0],Y=H[1];for(let i=0;i<3;i++){q.beginPath();q.roundRect(X-62+i*40,Y-62,38,92,19);q.fillStyle='#f3c29b';q.fill();q.strokeStyle=TIN;q.lineWidth=11;q.stroke()}});
const ENT=z=>{const c=Q.ctr(z);return[c.x,c.y,c.z]};
// mirando hacia la entrada (luz) o hacia el timpano
function canal(t,s,dir,sh=1){can.visible=true;const c=Q.ctr(s),q=Q.ctr(s+dir*3);L('in',c);can.material.uniforms.lp.value.set(c.x-.5,c.y+.9,c.z+dir*-.6);can.material.uniforms.lk.value=10;look([c.x,c.y,c.z],[q.x,q.y,q.z],t,2*sh,.03*Math.sin(t*6));cam.fov=68}
const pecera=(X,Y,r,t,f)=>{x.save();x.beginPath();x.arc(X,Y,r,0,7);x.clip();x.fillStyle='rgba(120,215,250,.30)';x.fillRect(X-r,Y-r,2*r,2*r);x.beginPath();x.moveTo(X-r,Y+r);for(let i=0;i<=40;i++){const u=X-r+i/40*2*r;x.lineTo(u,Y-r*.70+12*Math.sin(u*.02+t*5))}x.lineTo(X+r,Y+r);x.closePath();x.fillStyle='rgba(40,150,220,.36)';x.fill();for(let i=0;i<14;i++){const u=(t*.7+i*.173)%1;burbuja(x,X+r*.86*Math.sin(i*2.4),Y+r*(.95-1.6*u),9+(i*7)%22)}if(f)f();x.restore();x.beginPath();x.arc(X,Y,r,0,7);x.strokeStyle=TIN;x.lineWidth=20;x.stroke();x.beginPath();x.arc(X,Y,r-12,0,7);x.strokeStyle='rgba(255,255,255,.85)';x.lineWidth=10;x.stroke();x.beginPath();x.arc(X,Y,r*.84,3.5,4.3);x.strokeStyle='rgba(255,255,255,.9)';x.lineWidth=24;x.lineCap='round';x.stroke()};
const blub=(X,Y,t,d,n=6)=>{for(let i=0;i<n;i++){const u=(t*1.3+i/n)%1;x.globalAlpha=Math.min(1,(1-u)*3);burbuja(x,X+d*(40+210*u)+18*Math.sin(i*3+t*6),Y-120*u+20*Math.sin(i*2),14+(i*11)%26);x.globalAlpha=1}};
const S=[
// L0 «¿Y si me paso…»  la puerta va hacia el codo
[0,(t,p)=>{esc(lerp(1.0,1.06,p),540,900,()=>{limpia(440,900,.76,{lid:0,smile:1.3,brow:.9,ang:-.3,open:mouth(t)*.8,rot:.035*Math.sin(t*9)},14*Math.sin(t*22));const X=lerp(1000,945,p);puerta(x,X,330,1500,420)})}],
// «…con el cotonete?»  a un pelo del codo
[A(3)-G,(t,p,d)=>{const b=d>.62?hit(d,.62,.22):0,s=d>.62;esc(lerp(1.42,1.62,p),690,1010,()=>{limpia(440-22*b,900,.76,{lid:s?1:0,wide:s?1.2:1,smile:s?-1:1.3,brow:s?2:.9,ang:s?-1:-.3,open:s?.9:mouth(t)*.8,rot:.035*Math.sin(t*9)-.10*b},s?-62:14*Math.sin(t*22));const X=lerp(975,905,ss(0,.62,d));puerta(x,X,330,1500,420);if(s){x.save();x.translate(870,1180);x.rotate(d*.6);const k=back((d-.62)/.14);x.beginPath();for(let i=0;i<20;i++){const a=i*.314,r=(i%2?60:135)*k;x.lineTo(Math.cos(a)*r,Math.sin(a)*r)}x.closePath();x.fillStyle='#ffe04a';x.fill();x.strokeStyle='#e2332b';x.lineWidth=16;x.stroke();x.restore()}},12*b*Math.sin(t*80),10*b*Math.sin(t*67))}],
// dentro: el algodon entra como un tren
[A(6)+.18,(t,p,d)=>{canal(t,8.2,-1,2);tim.visible=false;const e=p*p,a=ENT(lerp(1.5,5.6,e));alg.visible=true;alg.position.set(a[0],a[1],a[2]);alg.scale.setScalar(1.28);alg.rotation.z=t*3;const m=ENT(6.0+.5*p);mini.position.set(m[0]+.06*Math.sin(t*17),m[1]-.12+.10*Math.abs(Math.sin(t*15)),m[2]);mini.scale.setScalar(.20);gira=.10*Math.sin(t*15);P({L:Math.sin(t*15)>0?'up':'fists',R:Math.sin(t*15)>0?'fists':'up',wob:2.4*Math.sin(t*15),brow:1.8,ang:-1,wide:1.25,lid:1,open:.95});shake(.7+.8*p,t)}],
// L1 «Empujas la cera»
[A(7)-G,(t,p,d)=>{canal(t,lerp(5.6,6.4,p),1);tim.visible=true;mini.visible=false;const pu=ss(.1,.75,p);OV=()=>{const Y=lerp(1180,830,pu);cera(x,540+8*Math.sin(t*60)*pu,Y-300,lerp(1.35,1.10,pu),t,.12*pu,1);coton(x,540,Y+30,Math.PI/2-.06,2.5,520)}}],
// «…y haces tapon»
[A(10)-G,(t,p,d)=>{canal(t,7.4,1);tim.visible=true;mini.visible=false;const t0=A(12)-A(10)+G,k=d<t0?0:back((d-t0)/.16);shake(1.4*hit(d,t0,.35),t);OV=()=>{const h=hit(d,t0,.25),b=Math.sin(Math.min(1,d/t0)*3.14*2)*40*(d<t0?1:0);cera(x,540,800+(d<t0?b:0),lerp(1.15,1.65,k),t,lerp(.05,.5,k)+.2*h,1);coton(x,540,lerp(1100+b*2,1010,k),Math.PI/2-.06,2.7,520)}}],
// L2 «¿Y me quedo sordo?»
[A(13)-G,(t,p,d)=>{esc(lerp(1.10,1.24,p),540,930,()=>{MA(540,880,.80,{open:mouth(t),brow:1.6,ang:-.9,lid:1,lx:.6*Math.sin(t*8),L:[250,1060],R:[250,1060]});sudor(540,880,.8,t,3)})}],
// L3 «Oyes como debajo del agua»
[A(17)-G,(t,p,d)=>{esc(lerp(1.0,1.05,p),540,900,()=>{PE('abuela',145,1050,.46,{lx:.8,brow:1.3,ang:.5,open:.5+.5*Math.sin(t*19)});PE('senor',945,1060,.46,{lx:-.8,brow:.4,ang:.8,open:.5+.5*Math.sin(t*17+1)});MA(540,870,.70,{brow:1.2,ang:-.7,lid:1,lx:.9*Math.sin(t*3),smile:-1,rot:.05*Math.sin(t*4)});pecera(540,820,400,t,()=>{pez(x,540+300*Math.sin(t*2.2),600,.8,'#ff8a3c',Math.cos(t*2.2)>0?1:-1,t);pez(x,540-290*Math.sin(t*1.8+1),1120,.6,'#ffd23f',Math.cos(t*1.8+1)>0?-1:1,t)});blub(205,1130,t,1);blub(885,1140,t+.3,-1)})}],
[A(19)-G,(t,p,d)=>{esc(lerp(1.30,1.45,p),540,840,()=>{MA(540,870,.70,{brow:1.5,ang:-.9,lid:1,lx:.7*Math.sin(t*6),open:.45+.35*Math.sin(t*9),L:'cheeks',R:'cheeks',rot:.07*Math.sin(t*5)});pecera(540,820,400,t,()=>{pez(x,540+330*Math.cos(d*2.6),680,1.0,'#ff8a3c',-1,t);blub(540,1060,t,.2,7)})})}],
// L4 «¿Y si se suelta el algodon?»  palito pelon
[A(22)-G,(t,p,d)=>{const e=eo(d/.28);esc(lerp(1.0,1.10,p),540,900,()=>{limpia(400,880,.74,{open:mouth(t),brow:1.7,ang:-.9,lid:1,wide:1.1,lx:1,ly:.2,L:'down'},lerp(-60,125,e)+5*Math.sin(t*40),1)})}],
[A(25)-G,(t,p,d)=>{D2=()=>{x.save();x.filter='blur(9px)';x.drawImage(FC,-250,-420,1600,2628);x.filter='none';const z=lerp(1,1.16,eo(p));x.translate(540,960);x.scale(z,z);x.translate(-540,-960);MA(540,930,1.02,{open:mouth(t),brow:2,ang:-1,lid:1,wide:1.2,lx:.15,ly:-.75,L:'down',R:'down'});coton(x,255,520,.08+.02*Math.sin(t*30),1.45,410,1);x.font=F(150);for(const[a,b,r]of[[185,650,-.2],[895,690,.15]]){x.save();x.translate(a,b);x.rotate(r);x.globalAlpha=Math.min(1,d*8);txt('?',0,50,150,'#ffe04a',.16);x.restore()}x.restore()}}],
// L5 «A uno se le quedo adentro»  a oscuras
[A(28)-G,(t,p,d)=>{canal(t,lerp(2.4,4.0,p),1,.6);tim.visible=true;mini.visible=false;alg.visible=true;alg.getObjectByName('palo').visible=false;const a=ENT(8.3);alg.position.set(...a);alg.scale.setScalar(.95);can.material.uniforms.lk.value=4.2;key.intensity=.35;U.exp.value=.62;OV=()=>{const g=x.createRadialGradient(540,860,180,540,860,980);g.addColorStop(0,'rgba(8,4,20,.10)');g.addColorStop(1,'rgba(8,4,20,.93)');x.fillStyle=g;x.fillRect(0,0,W,H);telas(.55)}}],
[A(32)-G,(t,p,d)=>{canal(t,lerp(4.3,5.0,p),1,.6);tim.visible=true;mini.visible=false;alg.visible=true;alg.getObjectByName('palo').visible=false;const a=ENT(8.4);alg.position.set(...a);alg.scale.setScalar(.95);can.material.uniforms.lk.value=4.2;key.intensity=.4;U.exp.value=.66;OV=()=>{const g=x.createRadialGradient(540,860,260,540,860,980);g.addColorStop(0,'rgba(8,4,20,.05)');g.addColorStop(1,'rgba(8,4,20,.93)');x.fillStyle=g;x.fillRect(0,0,W,H);telas(.7);const o=back((d-.16)/.2)*(d>.16?1:0)*(Math.abs(d-.72)<.05?.1:1);for(const s of[-1,1]){x.beginPath();x.ellipse(540+s*86,880,52,Math.max(3,60*o),0,0,7);x.fillStyle='#fff';x.fill();x.strokeStyle=TIN;x.lineWidth=12;x.stroke();if(o>.3){x.beginPath();x.arc(540+s*86+16*Math.sin(t*4),884,24,0,7);x.fillStyle='#d8231e';x.fill();x.beginPath();x.moveTo(540+s*26,800);x.lineTo(540+s*150,752);x.lineWidth=20;x.lineCap='round';x.strokeStyle=TIN;x.stroke()}}}}],
// L6 «¡¿Y que le paso?!»  pegado a la camara
[A(34)-G,(t,p,d)=>{const v=vibra(t,1.8);esc(lerp(1.25,1.80,eo(p*1.15)),540,940,()=>{MA(540+v[0],880+v[1],.80,{open:mouth(t),wide:1.35,brow:2,ang:-1,lid:1,L:'cheeks',R:'cheeks',rojo:.15})},v[0],v[1])}],
// L7 «La infeccion…»
[A(38)-G,(t,p,d)=>{D2=()=>{x.save();const z=lerp(1.0,1.06,p);x.translate(540,960);x.scale(z,z);x.translate(-540,-940);radio(x,t,.03+.34*ss(.1,1,p));x.restore();if(d<.12){x.fillStyle=`rgba(255,255,255,${.8*(1-d/.12)})`;x.fillRect(0,0,W,H)}}}],
[A(41)-G,(t,p,d)=>{const t0=A(43)-A(41)+G,h=hit(d,t0,.4);D2=()=>{x.save();const z=lerp(1.35,1.18,p)+.06*h;x.translate(540+16*h*Math.sin(t*83),960+14*h*Math.sin(t*71));x.scale(z,z);x.translate(-lerp(640,570,p),-880);radio(x,t,lerp(.37,1.0,ss(.0,.6,p)));x.restore();if(h>.05){x.fillStyle=`rgba(255,0,20,${.28*h})`;x.fillRect(0,0,W,H)}}}],
// L8 «¿Que?»
[A(44)-G,(t,p,d)=>{esc(lerp(1.12,1.18,p),540,900,()=>{PE('abuela',120,1060,.44,{lx:.8,brow:.2,ang:1,open:.5+.5*Math.sin(t*23)});PE('senor',965,1060,.44,{lx:-.8,brow:.2,ang:1,open:.5+.5*Math.sin(t*21+1)});MA(540,870,.76,{open:mouth(t),brow:1.0,ang:.4,lid:1,lx:-.7,rot:-.10,L:[250,1040],R:'down'})})}],
// «¡No oigo!»  otro cotonete: enlaza con el segundo 0
[A(45)-G,(t,p,d)=>{const e=ss(.05,.8,p);esc(lerp(1.0,1.0,p),540,900,()=>{limpia(440,900,.76,{open:mouth(t),brow:.9,ang:.2,lid:p>.88?0:1,smile:1.3,lx:.8*(1-e),L:'down'},lerp(190,16,e));puerta(x,lerp(1130,1000,ss(.3,1,p)),330,1500,420)})}],
];
function telas(k){x.save();x.globalAlpha=k;x.strokeStyle='#e8ecff';x.lineCap='round';for(const[cx,cy,sx,sy]of[[0,420,1,1],[1080,420,-1,1],[1080,1420,-1,-1]]){for(let i=0;i<6;i++){const a=i/5*1.5+.04;x.beginPath();x.moveTo(cx,cy);x.lineTo(cx+sx*Math.cos(a)*400,cy+sy*Math.sin(a)*400);x.lineWidth=5;x.stroke()}for(let r=1;r<5;r++){x.beginPath();for(let i=0;i<6;i++){const a=i/5*1.5+.04,R=r*88;const X=cx+sx*Math.cos(a)*R,Y=cy+sy*Math.sin(a)*R;if(!i)x.moveTo(X,Y);else{const b=(i-.5)/5*1.5+.04;x.quadraticCurveTo(cx+sx*Math.cos(b)*R*.84,cy+sy*Math.sin(b)*R*.84,X,Y)}}x.lineWidth=4;x.stroke()}}x.restore()}
function back(u){u=clamp(u);const c=1.9;return 1+(c+1)*(u-1)**3+c*(u-1)**2}



export const cuts=S.map(s=>Math.round(s[0]*30)/30);
function counter(t){const X=540,Y=300;const pop=t0=>back((t-t0)/.22);
 if(t<A(7)-G){pill('¿TÚ LOS USAS?',X,Y,100,'#ffd52e','#1c0a0c',lerp(1,1.04,Math.abs(Math.sin(t*4))));return}
 if(t>=A(22)-G&&t<A(38)-G){const e=A(22)-G;pill('MÁNDASELO AL QUE NO',X,238,70,'#ffd52e','#1c0a0c',pop(e));pill('SUELTA EL COTONETE',X,344,70,'#ffffff','#1c0a0c',pop(e+.08));return}
 if(t>=A(43)-.05&&t<A(44)-G){pill('¡HASTA EL CRÁNEO!',X,Y,100,'#e2332b','#fff',pop(A(43)-.05)*(1+.03*Math.sin(t*22)));return}}
const grp=[];{let g=[];words.forEach((w,i)=>{const n=words[i+1];g.push(i);const L=g.map(q=>words[q].w).join(' ').length;if(!n||n.l!==w.l||/[.!?…:,]$/.test(w.w)||g.length>=3||L+n.w.length>17){grp.push(g);g=[]}})}
function subs(t){let gi=-1;grp.forEach((g,i)=>{if(words[g[0]].a-.09<=t)gi=i});if(gi<0)return;const g=grp[gi],end=words[g[g.length-1]].b+.35;if(t>end&&gi<grp.length-1&&words[grp[gi+1][0]].a-t>.05&&t>end)return;const n=94,a=g.map(i=>words[i].w.toUpperCase());x.font=F(n);const sp=24;let w=a.map(q=>x.measureText(q).width),tot=w.reduce((p,q)=>p+q,0)+sp*(a.length-1);const k=Math.min(1,840/tot);const pop=lerp(.88,1,eo((t-words[g[0]].a+.05)/.12));x.save();x.translate(520,1480);x.scale(k*pop,k*pop);let X=-tot/2;const m=words[g[0]].s==='M';a.forEach((q,j)=>{const on=t>=words[g[j]].a-.04&&(j===g.length-1||t<words[g[j+1]].a-.04);txt(q,X+w[j]/2,0,n,on?(m?'#ff7ac0':'#ffd93b'):'#fff');X+=w[j]+sp});x.restore()}
export function frame(t,ov=1){let i=0;while(i<cuts.length-1&&t>=cuts[i+1]-1e-4)i++;const a=cuts[i],b=cuts[i+1]??DUR;reset();Q.T.value=t;S[i][1](t,clamp((t-a)/(b-a)),t-a);x.globalAlpha=1;if(D2)D2();else{cam.updateProjectionMatrix();cam.updateMatrixWorld();board.visible=mini.visible;if(mini.visible){pose.rot=(pose.rot||0)+gira;pinta();board.position.copy(mini.position);board.scale.copy(mini.scale);board.quaternion.copy(cam.quaternion)}draw(t);x.drawImage(gcv,0,0)}
 if(ov&&OV)OV();if(ov){counter(t);subs(t)}return cv.toDataURL('image/jpeg',.94)}



export function portada(){reset();Q.T.value=1.3;const t=1.3;x.setTransform(1,0,0,1,0,0);x.globalAlpha=1;x.drawImage(FC,540-700*.92,-110,1400*.92,2300*.92);
 x.save();x.translate(540,892);x.scale(.88,.88);x.translate(-540,-960);
 PE('abuela',90,1110,.42,{lx:.8,brow:1.5,open:.7,ang:-.8});limpia(500,1040,.76,{lid:1,wide:1.2,brow:1.9,ang:-1,open:.9,lx:.6},0);sudor(500,1040,.76,t,4);
 txt('¿TE LIMPIAS CON',540,372,112,'#fff',.18);txt('COTONETE?',540,520,160,'#ffd52e',.16);x.save();x.translate(540,1600);x.rotate(-.035);pill('A UNO SE LE QUEDÓ ADENTRO',0,0,78,'#ffffff','#1c0a0c');x.restore();x.restore();return cv.toDataURL('image/png')}

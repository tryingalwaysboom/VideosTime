import * as THREE from 'three';import {scene,cam} from './scene.js';import {draw,cv as gcv,post,R as REN} from './gl.js';
import {RoomEnvironment} from './node_modules/three/examples/jsm/environments/RoomEnvironment.js';
import {V,lerp,clamp,ss,eo,rng,noise1,mesh,cap,ell,hand,tex as Q0} from './lib.js';import {arroba2,ropa,mateo2d,OL as TIN,SK} from './puppet.js';import {persona,gota,crac,descarga,equis,elip,traza,mezclaHex,burbuja,agua,aro,bano2,sombrilla,marplaya,playamar,olas,rio,manoR,nadador,salvav,pelotaP,toalla,chanclas,torre,aguatop,olaG,splash} from './gente.js';import * as Q from './mundo.js';import {mergeGeometries} from './node_modules/three/examples/jsm/utils/BufferGeometryUtils.js';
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









const BM=marplaya(),BP=playamar(),BT=aguatop();
// ---- 3D: la playa desde arriba
const AU={time:Q.T,rojo:{value:0},br:{value:0}};
const aer=new THREE.Mesh(new THREE.PlaneGeometry(26,34),new THREE.ShaderMaterial({uniforms:AU,vertexShader:'varying vec2 p;void main(){p=position.xy;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:`varying vec2 p;uniform float time,rojo,br;
float h2(vec2 a){return fract(sin(dot(a,vec2(127.1,311.7)))*43758.5453);}float ns(vec2 a){vec2 i=floor(a),f=fract(a);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
float fb(vec2 a){return .5*ns(a)+.27*ns(a*2.1+3.)+.15*ns(a*4.3+7.)+.08*ns(a*8.7);}
float cen(float y){return .35*sin(y*.55+.6);}
float canal(vec2 q){float w=.95+.12*sin(q.y*1.7)+2.1*smoothstep(4.2,7.,q.y);float d=abs(q.x-cen(q.y))+.35*(fb(q*1.6)-.5);return (1.-smoothstep(w*.72,w,d))*smoothstep(-5.3,-4.3,q.y)*(1.-smoothstep(6.6,8.2,q.y+.5*fb(q)));}
float ola(vec2 q,out float cr){float c=canal(q);float f=q.y*.92+time*1.0+1.1*fb(vec2(q.x*.35,q.y*.15+time*.05))+.25*sin(q.x*.8);float s=fract(f);cr=s;float am=smoothstep(7.5,2.5,q.y)*(1.-.94*c);return am*(pow(1.-s,3.)+.12*sin(q.x*5.+q.y*9.+time*3.))+.16*fb(q*3.+vec2(0,-time*c*3.))+.05*fb(q*9.);}
void main(){vec2 q=p;float cr,c2;float h=ola(q,cr);float e=.05;vec3 N=normalize(vec3(h-ola(q+vec2(e,0),c2),h-ola(q+vec2(0,e),c2),e*1.5));vec3 Ld=normalize(vec3(-.5,.55,.8));float di=clamp(dot(N,Ld),0.,1.),sp=pow(clamp(dot(reflect(-Ld,N),vec3(0,0,1)),0.,1.),22.);
 float c=canal(q);float dp=smoothstep(-5.,7.5,q.y);vec3 sea=mix(vec3(.30,.83,.84),vec3(.04,.36,.66),dp);sea=mix(sea,mix(vec3(.03,.27,.52),vec3(.72,.06,.12),rojo),c*.86);sea*=.62+.62*di;sea+=sp*.35;
 float bz=smoothstep(4.6,1.5,q.y)*(1.-c);float fo=bz*(smoothstep(.34,.0,cr)*smoothstep(.30,.62,fb(q*vec2(3.,5.)+time*.3)+.34*(1.-cr*2.))+.55*smoothstep(.56,.72,fb(q*4.5+vec2(0,time*.5))));
 float st2=c*smoothstep(.57,.70,fb(vec2(q.x*5.,q.y*1.1-time*2.6)))*.75;fo=max(fo,st2);
 float ed=smoothstep(.15,.5,c)*(1.-smoothstep(.5,.85,c));sea+=br*ed*vec3(1.,.95,.5)*(.55+.45*sin(q.y*6.-time*9.));
 vec3 col=mix(sea,vec3(.97,1.,1.),clamp(fo,0.,1.));
 float sh=-5.15+.28*sin(q.x*.8+.5)+.22*sin(time*1.3+q.x*.5)+.18*fb(vec2(q.x*2.,time*.3));float sd=smoothstep(sh+.06,sh-.06,q.y);vec3 sa=vec3(.95,.82,.58)*(.86+.2*fb(q*6.)+.06*h2(floor(q*90.)));sa=mix(sa,vec3(.74,.58,.38),smoothstep(sh-1.0,sh-.1,q.y)*.75);col=mix(col,sa,sd);col=mix(col,vec3(1.),smoothstep(.16,.0,abs(q.y-sh))*.92);
 gl_FragColor=vec4(pow(col,vec3(1.35)),1.);}`}));
const vp=new THREE.Vector3();const pj=(a,b)=>{vp.set(a,b,0).project(cam);return[(vp.x*.5+.5)*W,(.5-vp.y*.5)*H]};
const ce=y=>.35*Math.sin(y*.55+.6);
// ---- 3D: fibras del brazo
const fib=new THREE.Group(),FI=[];{const ft=Q0(64,512,(y,w,h)=>{y.fillStyle='#fff';y.fillRect(0,0,w,h);for(let i=0;i<32;i++){y.fillStyle=i%2?'rgba(120,40,40,.22)':'rgba(255,235,225,.25)';y.fillRect(0,i*16,w,9)}for(let i=0;i<14;i++){y.fillStyle='rgba(90,10,20,.05)';y.fillRect((i*37)%w,0,3,h)}},3,5);const R=rng(5);
 for(let k=0;k<3;k++)for(let i=0;i<13;i++){const r=.30+R()*.07,g=new THREE.CylinderGeometry(r,r,16,20,60,true),P_=g.attributes.position;const o1=R()*6;for(let j=0;j<P_.count;j++){const y=P_.getY(j);P_.setX(j,P_.getX(j)+.10*Math.sin(y*.5+o1)+.02*Math.sin(y*7));P_.setZ(j,P_.getZ(j)+.06*Math.cos(y*.6+o1))}g.computeVertexNormals();const mt=new THREE.MeshPhysicalMaterial({map:ft,color:'#e0303c',roughness:.34,clearcoat:.7,clearcoatRoughness:.25,envMapIntensity:.55,emissive:'#ff5a20',emissiveIntensity:0});const q=new THREE.Mesh(g,mt);q.position.set((i-6)*.60+(k%2)*.3,0,-k*.46-.10*Math.abs(i-6)*.35);q.userData={q:R(),i,k,x:q.position.x};q.castShadow=q.receiveShadow=true;fib.add(q);FI.push(q)}
 const nv=(pts,r,c)=>new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(p=>V(...p))),90,r,10),new THREE.MeshPhysicalMaterial({color:c,roughness:.4,clearcoat:.5,envMapIntensity:.5}));fib.add(nv([[-4,5,.45],[-1.6,2.6,.5],[-.4,.3,.48],[1.1,-2.4,.5],[3.8,-5,.45]],.085,'#ffe08a'));fib.add(nv([[4,4.6,.4],[2.3,2.2,.46],[1.9,-.5,.46],[-.6,-3,.46],[-2,-6,.4]],.07,'#4a6fe0'));fib.rotation.z=.32}
const fibra=(t,vivo,luz)=>{fib.visible=true;FI.forEach(q=>{const u=q.userData,v=vivo(u),tr=v>.02&&v<.98?.05*Math.sin(t*60+u.q*9):0;q.material.color.set(mezclaHex('#4a4560','#e5303c',clamp(v)));q.material.emissive.set('#ff6a18');q.material.emissiveIntensity=luz*v*Math.max(0,Math.sin(t*14-u.i*.5+u.q*2))*.38;const c=1+.10*v*Math.sin(t*14-u.i*.5+u.q*2);q.scale.set(c,1,c);q.position.x=u.x+tr})};
// ---- 3D: pulmones y costillas
const tor=new THREE.Group(),PU=[],AR=[];{const pm=new THREE.MeshPhysicalMaterial({vertexColors:true,roughness:.42,clearcoat:.55,clearcoatRoughness:.3,envMapIntensity:.6});for(const s of[-1,1]){const g=new THREE.Group();g.add(mesh([ell([0,-.28,0],[.66,.92,.52],'#ff8f9f',.3),ell([-s*.08,.52,0],[.40,.62,.38],'#ff9fae',.35),ell([s*.16,-.78,.02],[.56,.46,.46],'#f27f92',.3)],.05,pm));g.position.set(s*.86,-.05,0);tor.add(g);PU.push(g)}
 const tq=[cap([0,2.5,0],[0,1.05,0],.17,.17,'#ffd9c9',.05),cap([0,1.1,0],[-.72,.42,.02],.13,.10,'#ffd0c0',.12),cap([0,1.1,0],[.72,.42,.02],.13,.10,'#ffd0c0',.12)];for(let i=0;i<7;i++)tq.push(ell([0,2.4-i*.19,0],[.205,.045,.205],'#fff0e6',.02));tor.add(mesh(tq,.04,pm));
 const hm=new THREE.MeshPhysicalMaterial({color:'#fff3dc',roughness:.45,clearcoat:.3,envMapIntensity:.5,transparent:true,opacity:.34});for(let i=0;i<5;i++)for(const s of[-1,1]){const y=1.25-i*.52,w=1.35+.42*Math.sin((i+1)*.5),pts=[];for(let j=0;j<=14;j++){const a=-1.5+j/14*2.9;pts.push(V(s*w*Math.cos(a)*1.05,y-.34*Math.sin(a+.4),.95*Math.sin(a)))}tor.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts),40,.07,10),hm))}
 for(const s of[-1,1]){const g=new THREE.Group();for(let i=0;i<8;i++){const q=new THREE.Mesh(new THREE.TorusGeometry(.72,.20,20,16,Math.PI/4+.01),new THREE.MeshPhysicalMaterial({color:i%2?'#ffffff':'#ff3a2e',roughness:.35,clearcoat:.8,envMapIntensity:.5}));q.rotation.z=i*Math.PI/4;q.castShadow=true;g.add(q)}g.rotation.x=1.12;g.position.set(s*.98,-.30,0);tor.add(g);AR.push(g)}}
const all=[aer,fib,tor];all.forEach(o=>scene.add(o));bub.castShadow=false;
let D2=null,OV=null;function reset(){for(const o of all)o.visible=false;AR.forEach(a=>a.visible=false);AU.rojo.value=AU.br.value=0;mini.visible=false;bub.visible=false;mini.position.set(0,0,0);mini.rotation.set(0,0,0);mini.scale.setScalar(1);D2=OV=null;gira=0;res=.6;pose={};board.visible=true;board.material.uniforms.c.value.set(1,.97,.92);board.renderOrder=2;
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




const G=.07;
// z zoom, X,Y centro; B fondo; fz zoom propio del fondo alrededor del horizonte
function esc(z,X,Y,f,o={}){const{sx=0,sy=0,B=BM,fz=1,bx=0,hy=709}=o;D2=()=>{x.save();x.translate(540+sx,960+sy);x.scale(z,z);x.translate(-X,-Y);x.save();x.translate(540+bx,hy);x.scale(fz,fz);x.translate(-540,-hy);x.fillStyle=B===BT?'#3cc4e2':'#2ba7ea';x.fillRect(-3000,-3000,7000,hy+3000);x.fillStyle=B===BM?'#11649f':B===BP?'#f7e0b0':'#1a93c8';x.fillRect(-3000,hy,7000,5000);x.filter='blur(1.5px)';for(const q of[-1,1]){x.save();x.translate(540+q*1284,0);x.scale(-1,1);x.drawImage(B,-644,-98,1288,2116);x.restore()}x.drawImage(B,-104,-98,1288,2116);x.filter='none';x.restore();f();x.restore()}}
const fl=(k,c='255,255,255')=>{if(k>.02){x.fillStyle=`rgba(${c},${Math.min(1,k)})`;x.fillRect(0,0,W,H)}};
const mas=(f)=>{if(D2){const q=D2;D2=()=>{q();f()}}else{const o=OV;OV=()=>{o&&o();f()}}};
const gotas=(cx,cy,s,t)=>{for(let i=0;i<6;i++){const u=(t*.9+i*.17)%1,a=i*2.4;x.globalAlpha=1-u;gota(x,cx+Math.sin(a)*330*s,cy+(-150+260*u+90*Math.cos(a))*s,.55*s+.1);x.globalAlpha=1}};
const estela=(t,Y,n=7)=>{x.strokeStyle='rgba(255,255,255,.85)';x.lineCap='round';for(let i=0;i<n;i++){const u=(t*2.3+i/n)%1,X=i*171%1080;x.globalAlpha=Math.sin(u*3.1);x.lineWidth=8+14*u;x.beginPath();x.moveTo(540+(X-540)*(.5+u*.6),Y+40+420*u);x.lineTo(540+(X-540)*(.55+u*.75),Y+110+560*u);x.stroke()}x.globalAlpha=1};
// Mateo en el agua: agua por delante desde wy
const MW=(t,cx,cy,s,wy,o={},rot=0,al=.72)=>{MA(cx,cy,s,o,rot);agua(x,t,wy,al)};
const nada=(t,k=11)=>{const a=Math.sin(t*k);return{L:a>0?[70,1130+500*(1-a)]:[120,1900],R:a<0?[70,1130+500*(1+a)]:[120,1900]}};
const B2=(k,cx,cy,s,o={},rot=0)=>mano(cx,cy,s,q=>bano2(q,k,{lid:blink(Q.T.value+k.length*.37),...o}),rot);
const flecha=(X,Y,L,rot,c='#fff',w=54,k=1)=>{x.save();x.translate(X,Y);x.rotate(rot);x.beginPath();const l=L*k;x.moveTo(0,-w*.42);x.lineTo(l,-w*.42);x.lineTo(l,-w);x.lineTo(l+w*1.5,0);x.lineTo(l,w);x.lineTo(l,w*.42);x.lineTo(0,w*.42);x.closePath();x.fillStyle=c;x.fill();traza(x,13);x.restore()};
// camara aerea
const AE=(t,y,z,o={})=>{aer.visible=true;AU.rojo.value=o.rojo||0;AU.br.value=o.br||0;cam.fov=46;look([o.x||0,y-z*.28,z],[o.x||0,y,0],t,.6,o.roll||0);U.bl.value=.1;cam.updateProjectionMatrix();cam.updateMatrixWorld()};
const nad=(a,b,s,rot,t,o)=>{const[u,v]=pj(a,b);nadador(x,u,v,s,rot,t,o)};
const somA=(a,b,s,c)=>{const[u,v]=pj(a,b);for(let i=0;i<8;i++){x.beginPath();x.moveTo(u,v);x.arc(u,v,80*s,i*.785,(i+1)*.785);x.closePath();x.fillStyle=i%2?'#fff':c;x.fill()}elip(x,u,v,80*s,80*s);traza(x,9)};
const playaA=()=>{somA(-2.6,-6.6,1,'#ff5470');somA(2.5,-6.9,1.1,'#ffc53a');somA(.2,-7.4,.9,'#5a7bff')};
// corte del mar de lado. wy linea del agua
function lado(t,o={}){const{wy=880,off=0,fl:k=1}=o;const g=x.createLinearGradient(0,0,0,wy);g.addColorStop(0,'#2ba7ea');g.addColorStop(1,'#d9f5ff');x.fillStyle=g;x.fillRect(-300,-300,1700,2600);x.save();x.translate(-off,0);x.beginPath();x.moveTo(-900,wy-90);x.lineTo(-60,wy-70);x.quadraticCurveTo(120,wy-40,300,wy+70);x.lineTo(-900,wy+200);x.fillStyle='#f5dca8';x.fill();traza(x,13);sombrilla(x,-90,wy-76,.9,'#ff5470');x.restore()}
function ladoA(t,o={}){const{wy=880,off=0,fl:k=1}=o;agua(x,t,wy,.62,1500);const g=x.createLinearGradient(0,wy,0,2100);g.addColorStop(0,'rgba(20,110,180,0)');g.addColorStop(1,'rgba(6,40,96,.85)');x.fillStyle=g;x.fillRect(-300,wy,1700,1500);x.beginPath();x.moveTo(-500,2400);x.lineTo(-500,wy+330-off*.5);x.bezierCurveTo(0,wy+420-off*.3,300,wy+760,1400,wy+800);x.lineTo(1400,2400);x.closePath();x.fillStyle='#d9b87a';x.fill();traza(x,14);for(let i=0;i<6;i++){const u=(t*.75+i/6)%1,X=lerp(-240,1180,u),Y=wy+[150,290,420][i%3];x.globalAlpha=Math.sin(u*3.14)*k;flecha(X,Y,150,.02*Math.sin(t*4+i),'#bff0ff',52);x.globalAlpha=1}}
const gente=(t,L)=>L.forEach(([k,X,Y,s,o])=>B2(k,X,Y,s,o));
const ARE=(t,o)=>{olas(x,t,o)};
const C_=(i)=>A(i)-G;const fin=i=>words[i].b;
const S=[
// L01
[0,(t,p)=>{const v=vibra(t,.7);esc(lerp(1.0,1.05,p),540,900,()=>{rio(x,810,760,.62,t,{ex:0,lx:-.7,ly:.4});MA(470+v[0],880+v[1],.74,{open:mouth(t),brow:2,ang:-1,lid:1,lx:-.5,ly:-.1,L:[70,1130],R:[60,1400]},-.05);manoR(x,700,1330,.95,-.12,t);agua(x,t,1370,.74);estela(t,1370);gotas(470,820,.74,t)},{fz:lerp(1.35,1.0,p)})}],
[C_(3),(t,p)=>{esc(1,540,900,()=>{const Y=lerp(940,1060,p),s=lerp(.34,.46,p);MA(500,Y,s,{open:1,brow:2,ang:-1,lid:1,L:'up',R:'up'},.06*Math.sin(t*12));agua(x,t,Y+440*s,.6);rio(x,540,1520,.86,t,{ex:1,ly:-.9,L:[-260,-330],R:[250,-350]});estela(t,1500)},{fz:lerp(.95,.72,p)})}],
// L02
[C_(5),(t,p,d)=>{AE(t,-1.0,lerp(12.4,11.4,p));OV=()=>{playaA();nad(ce(0),lerp(-.6,.2,p),1.25,Math.PI,t);const[a,b]=pj(ce(-2),-1.6);flecha(a,b,150,1.57,'#ff3b3b',60,back(d/.2));equis(x,a,b+110,.8,(d-.22)/.2)}}],
[C_(7),(t,p,d)=>{esc(lerp(1.02,1.1,p),540,900,()=>{MA(540,900-10*Math.abs(Math.sin(t*11)),.66,{open:.7,brow:1.9,ang:-.8,lid:1,...nada(t)},.10*Math.sin(t*11));agua(x,t,1330,.74);estela(t,1330);splash(x,250,1330,.7,(t*1.75)%1);splash(x,830,1330,.7,(t*1.75+.5)%1)},{fz:lerp(1.1,.86,p)})}],
// L03
[C_(10),(t,p,d)=>{esc(lerp(1.22,1.32,eo(d/.3)),540,870,()=>{MW(t,540,880,.76,1330,{open:mouth(t),wide:1.1,brow:2.1,ang:.1,lid:1,ly:-.4,lx:.4,L:'down',R:'down'})})}],
[C_(11),(t,p,d)=>{esc(lerp(1.0,1.16,p),540,1290,()=>{ARE(t);toalla(x,540,1330,1.25);chanclas(x,860,1500,.72,'#ff8a3a',.3);pelotaP(x,250,1230,.72,.2);x.save();x.translate(560,1290);x.rotate(-.1);x.beginPath();x.roundRect(-120,-28,105,64,28);x.roundRect(15,-28,105,64,28);x.fillStyle='#241a3a';x.fill();traza(x,10,'#ff5470');x.beginPath();x.moveTo(-16,-6);x.lineTo(16,-6);traza(x,11,'#ff5470');x.restore()},{B:BP,hy:564})}],
[C_(14),(t,p,d)=>{esc(lerp(1.05,1.12,p),540,900,()=>{MW(t,620,890,.72,1340,{open:mouth(t),brow:1.9,ang:-.7,lid:1,lx:-.9,ly:-.3,L:[-90,1010],R:'down'},-.05);toalla(x,150,800,.28)},{fz:lerp(.84,.78,p)})}],
// L04
[C_(16),(t,p,d)=>{AE(t,lerp(-1.4,-.2,p),lerp(15,12,eo(p)),{br:ss(.2,.7,p)});OV=()=>{playaA();nad(ce(.6),.7,1.0,Math.PI,t)}}],
[C_(19),(t,p,d)=>{const e=back(d/.4);esc(lerp(1.0,1.07,p),540,860,()=>{rio(x,540,lerp(1700,700,e),1.02,t,{ex:d>.7?1:0,ly:.7,L:[-330,-40],R:[330,-60]});MA(540,1160,.38,{open:.8,brow:2,ang:-1,lid:1,lx:.3,ly:-.9,L:'cheeks',R:'cheeks'});agua(x,t,1370,.76);splash(x,540,1360,1.5,d/.8)})}],
[C_(21),(t,p,d)=>{esc(1,540,900,()=>{MA(540,lerp(930,1000,p),lerp(.40,.72,p*p),{open:1,brow:2.1,ang:-1,lid:1,L:'up',R:'up'},.1*Math.sin(t*17));manoR(x,lerp(660,720,p),lerp(1180,1360,p),lerp(.5,.95,p),-.1,t);agua(x,t,lerp(1150,1400,p),.74);estela(t*1.6,1250,10)},{fz:lerp(1.3,.62,p)});mas(()=>raf(t*1.7,540,760,26,.75))}],
[C_(24),(t,p,d)=>{const sl=p*p;esc(lerp(1.06,1.0,p),540,900,()=>{B2('campeon',540,930+20*Math.sin(t*9),lerp(.78,.64,sl),{open:.5+.4*Math.sin(t*12),brow:1.4,ang:1,lid:1,...nada(t,14)},.10*Math.sin(t*14));agua(x,t,lerp(1390,1290,sl),.74);splash(x,230,1370,.9,(t*2.2)%1);splash(x,850,1370,.9,(t*2.2+.5)%1)},{fz:lerp(1.2,.8,p)})}],
[C_(27),(t,p,d)=>{AE(t,.4,lerp(10.6,11.2,p),{br:.7});OV=()=>{playaA();const y=lerp(-1.6,3.4,p*.75+p*p*.25);nad(ce(y),y,1.35,Math.PI,t*1.5,{sk:'#e8b088',ro:'#e8b088',gor:'#f4f8ff'});for(let i=0;i<4;i++){const[a,b]=pj(ce(y)+(i%2?.9:-.9),y-.6-i*.5);flecha(a,b,90,-1.57,'rgba(255,255,255,.9)',34)}}}],
// L05
[C_(29),(t,p,d)=>{esc(lerp(1.12,1.3,p),540,840,()=>{MA(540,880-14*Math.abs(Math.sin(t*12)),.74,{open:mouth(t),smile:1.3,brow:.3,ang:1,lid:1,L:[300,1180],R:[300,1180]},.05*Math.sin(t*12));agua(x,t,1380,.74);splash(x,540,1380,1,(d*1.6)%1)})}],
// L06 por dentro
[C_(32),(t,p,d)=>{const k=ss(.35,1,p);esc(lerp(1,2.5,k*k),lerp(540,255,k),lerp(900,1130,k),()=>{MA(560,930,.74,{open:.3,brow:1.8,ang:-.6,lid:1,lx:-.9,ly:.3,L:[30,1100],R:'down'});agua(x,t,1400,.74);const[a,b]=[255,1130];x.beginPath();x.arc(a,b,130+10*Math.sin(t*12),0,7);traza(x,26,TIN);x.beginPath();x.arc(a,b,130+10*Math.sin(t*12),0,7);traza(x,13,'#ffd93b')},{fz:.9});mas(()=>fl(ss(.86,1,p)*.9,'200,20,40'))}],
[C_(34),(t,p,d)=>{L('in',V(0,0,0));REN.setClearColor('#3a0612',1);fibra(t,()=>1,1);look([lerp(-.5,.5,p),lerp(-1,.6,p),lerp(11.5,9.5,p)],[0,0,0],t,2);cam.fov=46;U.bl.value=.7;OV=()=>fl(.9*Math.exp(-d*9),'200,20,40')}],
[C_(37),(t,p,d)=>{L('in',V(0,0,0));REN.setClearColor('#240716',1);fibra(t,u=>1-clamp((p*1.25-(u.i*.37%1)*.85)/.12),1.3);look([lerp(.6,-.3,p),lerp(.8,-.3,p),lerp(10.4,9.2,p)],[0,0,0],t,2.5);cam.fov=46;U.bl.value=.7}],
[C_(40),(t,p,d)=>{L('xr',V(0,0,0));REN.setClearColor('#0e0a1e',1);fibra(t,u=>u.i===6&&u.k===0?1-ss(.55,.75,p):0,2);look([0,lerp(-.3,.1,p),lerp(8.4,6.6,p)],[0,0,0],t,1.5);cam.fov=46;U.bl.value=.8}],
// L07
[C_(42),(t,p,d)=>{esc(lerp(1.08,1.15,p),540,880,()=>{MA(540,lerp(950,985,p),.74,{open:mouth(t),brow:1.9,ang:-1,lid:.62,ly:.3,smile:-1,L:[120,1600+60*Math.sin(t*4)],R:'down'},.05*Math.sin(t*3));agua(x,t,1370,.76);gotas(540,930,.74,t);sudor(540,950,.74,t,3)},{fz:.8})}],
[C_(43),(t,p,d)=>{esc(1,540,960,()=>{const y=lerp(1000,1050,p);rio(x,760,900,.5,t,{ex:0,lx:-.6,ly:.5});MA(500,y,.46,{open:mouth(t),brow:1.9,ang:-1,lid:.5,smile:-1,L:'down',R:'down'},.09*Math.sin(t*2.5));agua(x,t,lerp(1235,1225,p),.78)},{fz:lerp(.72,.66,p)})}],
[C_(44),(t,p,d)=>{const k=ss(.1,.9,p);esc(lerp(1.2,1.34,p),540,1010,()=>{MA(540,lerp(1030,1150,k),.74,{open:mouth(t)*.7,brow:1.9,ang:-1,lid:lerp(.5,.14,k),smile:-1,L:'down',R:'down'},.07*k);agua(x,t,1305,.82);for(let i=0;i<6;i++){const u=(t*1.1+i/6)%1;x.globalAlpha=k*(1-u);burbuja(x,540+70*Math.sin(i*2.3),1330-60*u,12+i*3);x.globalAlpha=1}},{fz:.7});mas(()=>oscuro(.55*k,540,1000,360))}],
// L08
[C_(45),(t,p,d)=>{AE(t,.2,lerp(12.6,11.6,p),{});U.dark.value=.0;OV=()=>{playaA();[[-.45,-.2,1],[.55,1.1,2],[-.1,2.4,3],[.75,-1.4,4]].forEach(([a,b,k])=>{const y=b+p*.9;nad(ce(y)+a*.8,y,1.0,Math.PI+.1*Math.sin(t*7+k),t*.8+k,{ro:['','#ffc929','#3f8be8','#ef6a3a','#a45bb0'][k],pe:['','#4a2e20','#2b1f2a','#d9d6e0','#241a22'][k]})});oscuro(.45,540,900,420)}}],
[C_(49),(t,p,d)=>{esc(lerp(1.0,1.1,p),540,880,()=>{rio(x,540,880+12*Math.sin(t*20),1.28,t,{ex:1,lx:.1,ly:.2,L:[-120,260],R:[120,300]});agua(x,t,1480,.7)},{fz:.8})}],
// L09
[C_(50),(t,p,d)=>{const v=vibra(t,1.4);esc(lerp(1.0,1.09,p),540,960,()=>{rio(x,540,660,lerp(1.0,1.28,p),t,{ex:4,ly:.9,L:[-360,120],R:[360,120]});MA(540+v[0],1190+v[1],.44,{open:mouth(t),wide:1.2,brow:2.2,ang:-1,lid:1,ly:-.6,L:'up',R:'up'});agua(x,t,1440,.76)},{sx:v[0],sy:v[1],fz:.8})}],
// L10
[C_(54),(t,p,d)=>{D2=()=>{x.save();x.translate(540,960);x.scale(1.02,1.02);x.translate(-540,-960);lado(t,{off:120});MA(560,770+10*Math.sin(t*4),.42,{open:.25,brow:1.7,ang:-.3,lid:1,ly:.6,legs:true,wob:4*Math.sin(t*8),L:[20,1560],R:[20,1560]});ladoA(t,{off:120});x.save();const e=back((d-.1)/.25);if(e>0){x.translate(560,1690);x.scale(e,e);x.beginPath();x.restore();x.save()}x.restore();x.restore()}}],
[C_(57),(t,p,d)=>{const o=lerp(150,760,eo(p));D2=()=>{x.save();lado(t,{off:o});MA(lerp(470,690,p),770+10*Math.sin(t*4),.42,{open:.7,brow:2,ang:-1,lid:1,lx:-.9,legs:true,wob:5*Math.sin(t*9),L:'up',R:'up'},.08);ladoA(t,{off:o});x.setLineDash([34,24]);x.beginPath();x.moveTo(20,640);x.lineTo(lerp(300,560,p),640);traza(x,16,'#fff');x.setLineDash([]);x.restore()};mas(()=>raf(t,540,900,8,.4))}],
// L11
[C_(59),(t,p,d)=>{const w=Math.sin(t*18);esc(1,540,960,()=>{ARE(t);toalla(x,210,1420,.7);B2('amigo',lerp(880,560,p),lerp(960,900,p)-20*Math.abs(w),lerp(.60,.50,p),{open:.8,brow:1.6,ang:-.6,lid:1,ly:-.3,legs:true,paso:w,L:[40,1400+120*w],R:[40,1400-120*w]})},{B:BP,hy:564})}],
[C_(62),(t,p,d)=>{esc(lerp(1.05,1.12,p),540,900,()=>{B2('amigo',820,760,.15,{open:.8,legs:true,paso:Math.sin(t*18),L:'up',R:'up'});MW(t,480,920,.72,1370,{open:mouth(t),smile:1.5,brow:1.5,ang:-.2,lid:1,lx:.6,L:'up',R:[260,1000+60*Math.sin(t*14)]},.05*Math.sin(t*9))},{fz:.95})}],
// L12
[C_(64),(t,p,d)=>{const e=clamp(d/.18);esc(1+.05*hit(d,.02,.3),540,960,()=>{ARE(t,{rojo:e});B2('amigo',540,1090,.50,{open:.5,brow:2.1,ang:-.6,lid:1,ly:-.2,legs:true,L:[10,1500],R:[10,1500]},-.05*(1-e));},{B:BP,hy:564});mas(()=>{const k=back((d-.08)/.22);if(k>0){x.save();x.translate(540,625);x.rotate(-.06);x.scale(k*.86,k*.86);x.beginPath();for(let i=0;i<8;i++){const a=i*.7854+.3927;x.lineTo(Math.cos(a)*250,Math.sin(a)*250)}x.closePath();x.fillStyle='#e2332b';x.fill();traza(x,18);x.beginPath();for(let i=0;i<8;i++){const a=i*.7854+.3927;x.lineTo(Math.cos(a)*218,Math.sin(a)*218)}x.closePath();traza(x,13,'#fff');txt('ALTO',0,62,168,'#fff',0);x.restore()}})}],
[C_(68),(t,p,d)=>{esc(lerp(1.05,1.16,p),540,1260,()=>{ARE(t,{rojo:.0});const u=.5+.5*Math.sin(t*2.2-1);chanclas(x,330,1330,.95,'#ff8a3a',-.12);chanclas(x,690,1370,.95,'#39b6e0',.14);x.globalAlpha=.75;for(let i=0;i<9;i++){elip(x,i*140-20,1180+u*130+18*Math.sin(i*1.7),100,34);x.fillStyle='#fff';x.fill()}x.globalAlpha=1},{B:BP,hy:564});mas(()=>{x.fillStyle='rgba(20,24,80,.34)';x.fillRect(0,0,W,H);oscuro(.55,540,1000,380)})}],
[C_(71),(t,p,d)=>{esc(lerp(1.0,1.06,p),540,960,()=>{ARE(t);torre(x,800,1180,.84,()=>{x.save();x.beginPath();x.rect(-500,-1400,1000,1080);x.clip();x.translate(0,-620);x.scale(.56,.56);x.translate(-800,-905);bano2(x,'guardia',{lid:1,open:.0,brow:1.6,lx:-.8,ly:.5,L:[40,1560],R:'down'});x.restore()});B2('amigo',300,1080,.54,{open:.5+.5*Math.abs(Math.sin(t*16)),brow:1.8,ang:-.7,lid:1,lx:.9,ly:-.5,legs:true,L:'up',R:[360,1290]})},{B:BP,hy:564});mas(()=>{for(let i=0;i<3;i++){x.beginPath();x.arc(420,1120,60+i*50+30*((t*3)%1),-1.1,-.1);traza(x,15,'#fff')}})}],
[C_(75),(t,p,d)=>{const u=clamp(d/.75);esc(1,540,960,()=>{ARE(t);B2('guardia',540,960,.54,{open:.5,brow:.6,ang:.8,lid:1,legs:true,L:u<.25?[160,1000]:[10,1420],R:u<.25?[160,1000]:[10,1420]})},{B:BP,hy:564});mas(()=>{const q=u*u;salvav(x,lerp(540,500,q),lerp(660,1050,q)-260*Math.sin(u*3.1),lerp(.7,3.6,q),t*5,lerp(.6,.9,q))})}],
[C_(77),(t,p,d)=>{const u=clamp(d/.32),dn=d>.32;esc(lerp(1.0,1.08,p),540,960,()=>{MA(360,960,.60,{open:dn?.3:.8,smile:1,brow:1.9,ang:-.5,lid:1,lx:.8,ly:dn?.2:-.6,L:'up',R:[10,1180]});agua(x,t,1330,.72);const X=lerp(1000,760,u),Y=lerp(300,1330,u*u)+(dn?14*Math.sin(t*6):0);salvav(x,X,Y,.95,(1-u)*4,dn?.42:.8);splash(x,760,1330,1.2,(d-.32)/.6)},{fz:.9})}],
// L13
[C_(80),(t,p,d)=>{esc(lerp(1.15,1.32,p),540,860,()=>{MW(t,540,900,.76,1365,{open:mouth(t),brow:1.9,ang:-1,lid:1,lx:.3*Math.sin(t*3),ly:-.3,smile:-1,L:'cheeks',R:'cheeks'},.04*Math.sin(t*4))},{fz:.86})}],
// L14
[C_(84),(t,p,d)=>{const k=eo((d-.08)/.5);D2=()=>{lado(t,{off:620});MA(lerp(540,400,k),lerp(780,845,k)+8*Math.sin(t*4),.44,{open:0,smile:k>.6?1.2:-1,brow:1.5,lid:1,ly:k>.5?-.9:0,legs:true,L:k>.5?[20,1560]:'down',R:k>.5?[20,1560]:'down'},-1.50*k);ladoA(t,{off:620,wy:1010})}}],
[C_(86),(t,p,d)=>{L('out',V(0,0,0));REN.setClearColor('#0d6f9e',1);tor.visible=true;const k=lerp(.74,1.12,ss(.1,.9,p));PU.forEach(g=>g.scale.set(k,lerp(.9,1.05,ss(.1,.9,p)),k));tor.rotation.y=lerp(-.35,.25,p);look([0,.35,lerp(7.6,6.8,p)],[0,.25,0],t,1.5);cam.fov=46;OV=()=>{for(let i=0;i<16;i++){const u=(t*1.3+i/16)%1;x.globalAlpha=Math.sin(u*3.1);const s=i%2?1:-1,a=u<.45?0:(u-.45)/.55;burbuja(x,540+s*190*a+12*Math.sin(i*3),lerp(150,760,Math.min(1,u/.45))+330*a*a*.6,16);x.globalAlpha=1}}}],
[C_(89),(t,p,d)=>{L('out',V(0,0,0));REN.setClearColor('#0d6f9e',1);tor.visible=true;const k=1.08+.03*Math.sin(t*5);PU.forEach(g=>g.scale.set(k,1.04,k));AR.forEach((g,i)=>{const e=back((d-.04-i*.14)/.26);g.visible=e>.01;g.scale.setScalar(Math.max(.01,e));g.position.y=-.3+(1-Math.min(1,e))*2});tor.rotation.y=.25*Math.sin(t*2.4);tor.position.y=0;look([0,1.5,lerp(6.9,6.3,p)],[0,.15,0],t,1.5);cam.fov=46;OV=()=>{for(let i=0;i<12;i++){const u=(t*.8+i*.083)%1;x.globalAlpha=Math.sin(u*3.1)*.8;burbuja(x,60+((i*263)%960),1800-1750*u,14+(i%4)*7);x.globalAlpha=1}}}],
// (sube como corcho)
[fin(90)+.03,(t,p,d)=>{const u=clamp(d/.5),y=lerp(1750,560,eo(u))+ (u>=1?ss(0,1,(d-.5)/.4)*300:0);D2=()=>{lado(t,{off:700});MA(540,y,.52,{open:.9,smile:1.4,brow:2,ang:-.3,lid:1,ly:-.6,legs:true,wob:6*Math.sin(t*16),L:'up',R:'up'},.1*Math.sin(t*9));ladoA(t,{off:700,wy:1000,fl:.6});for(let i=0;i<14;i++){x.globalAlpha=1-u*.8;burbuja(x,540+150*Math.sin(i*2.1),Math.min(1720,y+420+i*50),16+(i%4)*8);x.globalAlpha=1}splash(x,540,1000,1.7,(d-.22)/.75)}}],
// L15
[C_(91),(t,p,d)=>{esc(lerp(1.12,1.0,p),540,960,()=>{for(let i=0;i<3;i++){const u=(t*.5+i/3)%1;x.globalAlpha=(1-u)*.8;elip(x,540,1000,300+420*u,420+440*u);traza(x,14,'#fff');x.globalAlpha=1}x.save();x.globalAlpha=.25;elip(x,580,1040,330,620);x.fillStyle='#05406e';x.fill();x.restore();MA(540,800+10*Math.sin(t*3),.60,{open:mouth(t),smile:1.5,brow:1.3,lid:mouth(t)>.3?1:.25,legs:true,wob:3*Math.sin(t*3),L:[20,1450],R:[20,1450]},.05*Math.sin(t*1.9))},{B:BT,fz:1.1})}],
// L16
[C_(93),(t,p,d)=>{AE(t,.3,lerp(11.6,10.8,p),{br:.5});OV=()=>{playaA();const X=lerp(ce(1),2.5,ss(.3,1,p));const[a,b]=pj(ce(1)+.55,1.9);nad(X,1,1.35,1.57,t);flecha(a,b,230,0,'#5df08a',66,back((d-.1)/.3))}}],
[C_(97),(t,p,d)=>{esc(1,540,900,()=>{const w=Math.sin(t*10);MA(540,930-12*Math.abs(w),.64,{open:.2,smile:1.2,brow:.8,ang:.3,lid:1,lx:1,L:w>0?[200,1050]:[130,1850],R:w>0?[20,1500]:[30,1050]},.20);agua(x,t,1320,.74);for(let i=0;i<7;i++){const u=(t*1.6+i/7)%1;x.globalAlpha=1-u;elip(x,360-420*u,1340+30*Math.sin(i*2),50+40*u,22+14*u);x.fillStyle='#fff';x.fill();x.globalAlpha=1}flecha(740,690,170+14*Math.sin(t*9),0,'#5df08a',58)},{fz:1.3,bx:lerp(190,-190,p)})}],
// L17
[C_(100),(t,p,d)=>{esc(lerp(1.06,1.14,p),540,880,()=>{MW(t,650,900,.70,1350,{open:mouth(t),brow:1.5,ang:.5,lid:1,lx:-.9,ly:-.1,L:[-110,1180+40*Math.sin(t*12)],R:'down'},-.04)},{fz:1.25,bx:-60})}],
[C_(103),(t,p,d)=>{esc(lerp(1.28,1.36,p),540,870,()=>{MW(t,540,890,.76,1350,{open:mouth(t),wide:1.1,brow:1.9,ang:-.6,lid:1,lx:d>.45?-.9:.1,ly:-.1,L:[20,1060],R:[20,1060]},.05*Math.sin(t*7))},{fz:1.2})}],
// L18
[C_(106),(t,p,d)=>{AE(t,-.6,lerp(13,12,p),{br:1});OV=()=>{playaA();const k=eo(d/.35);for(const s of[-1,1]){const[a,b]=pj(s*1.05,-.4);flecha(a+s*(330-120*k),b,110,s>0?Math.PI:0,'#ffd93b',62)}nad(ce(2.2),2.2,1.05,1.57,t)}}],
[C_(110),(t,p,d)=>{const k=ss(.1,.65,p);esc(lerp(1.0,1.05,p),540,930,()=>{rio(x,lerp(560,250,ss(0,.3,p)),880,.80,t,{ex:d>.75?2:3,lx:.9,ly:.2,L:null,R:[lerp(250,420,Math.min(1,k*2)),lerp(200,120,k)]});MA(lerp(600,800,k),980-60*Math.sin(k*3.1),.50,{open:.4,smile:1.5,brow:1.2,ang:.4,lid:1,lx:.8,L:[60,1200],R:[20,1100]},.28);agua(x,t,1330,.74);splash(x,lerp(600,800,k),1330,1,(d-.2)/.7)},{fz:1.0})}],
[C_(115),(t,p,d)=>{esc(1,540,960,()=>{const y=lerp(1180,1060,eo(p))+14*Math.sin(t*6);MA(430,y-330,.52,{open:.9,smile:1.5,brow:1.8,ang:-.2,lid:1,legs:false,L:'up',R:'up'},.14+.05*Math.sin(t*8));olaG(x,540,y+10,1.0,t)},{fz:lerp(1.0,1.5,p)})}],
[C_(119),(t,p,d)=>{const y=lerp(1.2,-4.4,p*p*.6+p*.4);AE(t,lerp(-.8,-2.4,p),11,{});OV=()=>{playaA();const[a,b]=pj(1.75,y+.5);x.save();for(let i=0;i<9;i++){const u=i/8-.5;elip(x,a+u*520,b-34+60*u*u*3+6*Math.sin(t*14+i),56,34);x.fillStyle='#fff';x.fill()}x.restore();nad(1.75,y,1.35,Math.PI,t,{});const[c,e]=pj(1.75,y-1.1);flecha(c,e,110,1.57,'#5df08a',54)}}],
// L19
[C_(122),(t,p,d)=>{const e=back((d-.35)/.3);esc(lerp(1.12,1.24,p),540,880,()=>{MA(500,910,.74,{open:mouth(t),brow:2,ang:-1,lid:1,lx:d>.5?.9:0,ly:d>.5?.5:-.3,smile:-1,L:'cheeks',R:'down'});if(d>.35)manoR(x,lerp(1100,760,e),1180,.85,-.05,t);agua(x,t,1370,.74)},{fz:.8})}],
// L20
[C_(127),(t,p,d)=>{esc(lerp(1.5,1.62,p),540,780,()=>{for(let i=0;i<3;i++){const u=(t*.5+i/3)%1;x.globalAlpha=(1-u)*.8;elip(x,540,900,300+420*u,360+440*u);traza(x,12,'#fff');x.globalAlpha=1}MA(540,820+8*Math.sin(t*3),.56,{open:0,smile:1,brow:1,lid:.45,legs:true,L:[30,1350],R:[30,1350]},-.06+.04*Math.sin(t*2))},{B:BT,fz:1.3})}],
[C_(129),(t,p,d)=>{esc(lerp(1.0,1.06,p),540,900,()=>{const k=eo(d/.25);MA(500,950,.66,{open:.2,brow:1.7,ang:-.6,lid:1,ly:-.2,L:'down',R:[lerp(325,250,k)+50*Math.sin(t*11),lerp(2180,900,k)]},.03*Math.sin(t*6));agua(x,t,1350,.74);torre(x,190,840,.34)},{fz:.9})}],
[C_(132),(t,p,d)=>{const v=vibra(t,1);esc(lerp(1.2,1.34,p),540,860,()=>{MA(540+v[0],930+v[1],.76,{open:1,wide:1.25,brow:2,ang:-1,lid:1,L:[360,1290],R:[330,1030]});agua(x,t,1390,.74)},{fz:.85});mas(()=>{for(const s of[-1,1])for(let i=0;i<3;i++){const r=(t*3+i/3)%1;x.globalAlpha=1-r;x.beginPath();x.arc(540,1060,430+240*r,s>0?-.5:2.64,s>0?.5:3.64);traza(x,20,'#fff');x.globalAlpha=1}})}],
// (la ola lo escupe en la arena)
[fin(133)+.03,(t,p,d)=>{const u=clamp(d/.62),q=u*u,dn=d>.62;esc(1,540,960,()=>{ARE(t);const X=lerp(180,430,u),Y=lerp(820,1330,q)-240*Math.sin(u*3.1);if(!dn)olaG(x,420,lerp(880,1180,q),.55,t);MA(X,Y,.42,{open:dn?0:1,brow:1.9,ang:-.6,lid:dn?.0:1,legs:true,L:'up',R:'up'},lerp(.6,-1.5,u));if(dn)for(let i=0;i<8;i++){x.globalAlpha=Math.exp(-(d-.62)*4);elip(x,210+i*100,1480-90*(d-.62)*3,60,38);x.fillStyle='#f3d9a4';x.fill();x.globalAlpha=1}},{B:BP,hy:564,sy:dn?12*hit(d,.62,.3)*Math.sin(t*78):0})}],
// L21
[C_(134),(t,p,d)=>{esc(lerp(1.3,1.42,p),540,860,()=>{ARE(t);MA(540,930,.72,{open:mouth(t),smile:1.5,brow:1.9,ang:-.5,lid:1,ly:.7,L:[300,1230],R:[300,1230]});for(const e of[-1,1])for(let i=0;i<8;i++){const u=(t*1.3+i/8)%1;elip(x,540+e*(250+i*9-36),1190+340*u,9,12);x.fillStyle='#eac788';x.fill();}for(const e of[-1,1]){elip(x,540+e*285,1150,92,52);x.fillStyle='#f2d59c';x.fill();traza(x,11)}},{B:BP,hy:564})}],
[C_(135),(t,p,d)=>{esc(lerp(1.15,1.25,p),470,1230,()=>{ARE(t);const b=Math.max(0,Math.sin(t*9));MA(330,1290+12*b,.56,{open:0,smile:1.5,brow:1,lid:0,legs:true,L:[20,1400],R:[20,1400]},-1.42);for(let i=0;i<5;i++){const u=(t*.9+i/5)%1;x.globalAlpha=1-u;const X=420+i*70,Y=1090-320*u;x.beginPath();x.moveTo(X,Y+34);x.bezierCurveTo(X-80,Y-20,X-34,Y-74,X,Y-30);x.bezierCurveTo(X+34,Y-74,X+80,Y-20,X,Y+34);x.fillStyle='#ff4a6a';x.fill();traza(x,10);x.globalAlpha=1}x.beginPath();x.moveTo(-200,1560);x.quadraticCurveTo(300,1490,1300,1570);x.lineTo(1300,2000);x.lineTo(-200,2000);x.fillStyle='#f5dca8';x.fill()},{B:BP,hy:564})}],
// L22
[C_(137),(t,p,d)=>{esc(lerp(1.0,1.10,p),540,lerp(960,900,p),()=>{ARE(t);sombrilla(x,120,1420,1.05,'#ff5470');sombrilla(x,985,1400,.9,'#ffc53a')},{B:BP,hy:564})}],
[C_(140),(t,p,d)=>{esc(lerp(1.1,1.2,p),540,880,()=>{ARE(t);MA(540,980,.74,{open:.15,brow:1.5,ang:.5,lid:.8,lx:.9*Math.sin(t*5),ly:-.2,L:'down',R:[420,1010]});},{B:BP,hy:564});mas(()=>{for(let i=0;i<3;i++){const e=back((d-.1-i*.14)/.22);if(e>0){x.save();x.translate([190,540,890][i],[640,480,640][i]);x.rotate([-.2,0,.2][i]);x.scale(e,e);txt('?',0,60,210,'#ffd93b');x.restore()}}})}],
[C_(143),(t,p,d)=>{esc(lerp(1.12,1.45,p),540,lerp(900,880,p),()=>{ARE(t,{rojo:0});const k=(t*3)%1;x.globalAlpha=.9;elip(x,540,880,150+40*k,90+24*k);traza(x,16,'#ffd93b');x.globalAlpha=1;flecha(540,540+18*Math.sin(t*10),130,1.57,'#ffd93b',62)},{B:BP,hy:564})}],
[C_(145),(t,p,d)=>{const k=ss(.05,.5,p),e=back((d-.35)/.35);esc(lerp(1.3,1.36,p),540,900,()=>{ARE(t,{rojo:k});x.save();x.beginPath();x.rect(-200,0,1500,1180);x.clip();if(e>0)rio(x,540,lerp(1500,850,e),.56,t,{ex:0,ly:.3,lx:.2*Math.sin(t*5)});x.restore();x.globalAlpha=.8;for(let i=0;i<7;i++){elip(x,370+i*58,1175+8*Math.sin(t*6+i),50,20);x.fillStyle='#fff';x.fill()}x.globalAlpha=1},{B:BP,hy:564})}],
// L23
[C_(149),(t,p,d)=>{const v=vibra(t,.8);esc(lerp(1.18,1.32,p),540,880,()=>{ARE(t);MA(540+v[0],960+v[1],.76,{open:mouth(t),wide:1.15,brow:2,ang:.2,lid:1,ly:-.1,L:[20,1500],R:[20,1500]})},{B:BP,hy:564})}],
[C_(152),(t,p,d)=>{esc(lerp(1.05,1.12,p),540,960,()=>{ARE(t);PE('abuela',540,1000,.46,{smile:1.5,lid:.15,brow:.6,legs:true,L:[30,1500],R:[30,1500]},.03*Math.sin(t*3));for(let i=0;i<3;i++){const u=(t*1.1+i/3)%1;x.globalAlpha=1-u;txt('♪',780+50*Math.sin(u*6+i),900-260*u,110,'#fff');x.globalAlpha=1}},{B:BP,hy:564})}],
// L24
[C_(155),(t,p,d)=>{const w=Math.sin(t*12);esc(lerp(1.0,1.07,p),540,960,()=>{ARE(t,{rojo:.25});PE('abuela',lerp(330,420,p),lerp(1010,930,p),.36,{smile:1.5,lid:1,ly:-.3,legs:true,paso:w,L:[60,1500],R:[60,1500]});B2('amigo',lerp(760,640,p),lerp(1060,960,p),.38,{smile:1.5,open:.3,lid:1,legs:true,paso:-w,L:'up',R:[60,1500]});PE('chavo',lerp(980,830,p),lerp(1180,1070,p),.40,{smile:1.5,lid:1,legs:true,paso:w,L:[60,1500],R:'up'})},{B:BP,hy:564})}],
[C_(158),(t,p,d)=>{esc(lerp(1.0,1.1,p),540,960,()=>{rio(x,540,930,1.2,t,{ex:1,ly:-.9,L:[-330,-170],R:[330,-170]});for(let i=0;i<4;i++){const X=200+i*225,a=.06*Math.sin(t*7+i);x.save();x.translate(X,300);x.rotate(a);for(const e of[-1,1]){x.beginPath();x.moveTo(e*34,-330);x.lineTo(e*36,90+16*Math.sin(t*9+i+e));traza(x,58,TIN);x.beginPath();x.moveTo(e*34,-330);x.lineTo(e*36,90+16*Math.sin(t*9+i+e));traza(x,38,['#e8b088','#c98a5e','#f3c29b','#b87a50'][i]);elip(x,e*44,118+16*Math.sin(t*9+i+e),42,26);x.fillStyle=['#e8b088','#c98a5e','#f3c29b','#b87a50'][i];x.fill();traza(x,10)}x.restore()}},{B:BT,fz:1.2});mas(()=>{x.fillStyle='rgba(8,40,110,.28)';x.fillRect(0,0,W,H);for(let i=0;i<9;i++){const u=(t*.7+i/9)%1;x.globalAlpha=.8*(1-u);burbuja(x,90+((i*277)%920),1850-1700*u,14+(i%3)*9);x.globalAlpha=1}})}],
// L25
[C_(161),(t,p,d)=>{const u=clamp(d/.95),b=Math.abs(Math.sin(u*6.3))*(1-u*.6);esc(lerp(1.0,1.06,p),540,960,()=>{ARE(t);MA(300,1060,.52,{open:mouth(t),brow:1.9,ang:-.4,lid:1,lx:.9,ly:-.4,legs:true,L:'down',R:[10,1150]});pelotaP(x,lerp(640,720,u),lerp(1420,880,u)-260*b,lerp(1.0,.42,u),t*7)},{B:BP,hy:564})}],
[C_(163),(t,p,d)=>{const k=clamp(d/.62),e=back((d-.42)/.3);esc(lerp(1.0,1.0,p),540,900,()=>{if(d>.42)rio(x,810,lerp(1500,760,e),.62,t,{ex:0,lx:-.7,ly:.4});MA(lerp(430,470,k),lerp(820,880,k)-26*Math.abs(Math.sin(t*15))*(1-k),.74,{open:mouth(t),smile:1.5,brow:1.2,lid:1,L:[330,1440],R:[330,1440]},.06*Math.sin(t*15)*(1-k));pelotaP(x,lerp(430,470,k),lerp(1290,1330,k)-26*Math.abs(Math.sin(t*15))*(1-k),.95,.3);agua(x,t,lerp(1560,1400,k),.74)},{fz:1.35})}],
];
function back(u){u=clamp(u);const c=1.9;return 1+(c+1)*(u-1)**3+c*(u-1)**2}







export const cuts=S.map(s=>Math.round(s[0]*30)/30);
function counter(t){const X=540;const pop=t0=>back((t-t0)/.22);const on=(a,b)=>t>=a&&t<b;
 if(t<C_(16)){pill('NO NADES HACIA LA ORILLA',X,262,84,'#ffd52e','#1c0a0c',lerp(1,1.03,Math.abs(Math.sin(t*4))));return}
 if(on(C_(59),C_(80))){const e=C_(59);pill('MÁNDASELO AL QUE SE METE',X,222,70,'#ffd52e','#1c0a0c',pop(e));pill('A SALVAR A TODOS',X,326,70,'#ffffff','#1c0a0c',pop(e+.08));return}
 if(on(C_(84),C_(93))){pill('1. FLOTA BOCA ARRIBA',X,262,84,'#5df08a','#0c2a14',pop(C_(84)));return}
 if(on(C_(93),C_(106))){pill('2. NADA DE LADO',X,262,90,'#5df08a','#0c2a14',pop(C_(93)));return}
 if(on(C_(127),fin(133)+.03)){pill('SI NO SALES: PIDE AYUDA',X,262,80,'#ff4a3a','#fff',pop(C_(127)));return}
 if(on(C_(143),C_(161))){pill('AQUÍ ESTÁ LA TRAMPA',X,262,90,'#e2332b','#fff',pop(C_(143)));return}}
const grp=[];{let g=[];words.forEach((w,i)=>{const n=words[i+1];g.push(i);const L=g.map(q=>words[q].w).join(' ').length;if(!n||n.l!==w.l||/[.!?…:,]$/.test(w.w)||g.length>=3||L+n.w.length>17){grp.push(g);g=[]}})}
function subs(t){let gi=-1;grp.forEach((g,i)=>{if(words[g[0]].a-.09<=t)gi=i});if(gi<0)return;const g=grp[gi],end=words[g[g.length-1]].b+.35;if(t>end&&gi<grp.length-1&&words[grp[gi+1][0]].a-t>.05&&t>end)return;const n=94,a=g.map(i=>words[i].w.toUpperCase());x.font=F(n);const sp=24;let w=a.map(q=>x.measureText(q).width),tot=w.reduce((p,q)=>p+q,0)+sp*(a.length-1);const k=Math.min(1,840/tot);const pop=lerp(.88,1,eo((t-words[g[0]].a+.05)/.12));x.save();x.translate(520,1480);x.scale(k*pop,k*pop);let X=-tot/2;const m=words[g[0]].s==='M';a.forEach((q,j)=>{const on=t>=words[g[j]].a-.04&&(j===g.length-1||t<words[g[j+1]].a-.04);txt(q,X+w[j]/2,0,n,on?(m?'#ff7ac0':'#ffd93b'):'#fff');X+=w[j]+sp});x.restore()}
export function frame(t,ov=1){let i=0;while(i<cuts.length-1&&t>=cuts[i+1]-1e-4)i++;const a=cuts[i],b=cuts[i+1]??DUR;reset();Q.T.value=t;S[i][1](t,clamp((t-a)/(b-a)),t-a);x.globalAlpha=1;if(D2)D2();else{cam.updateProjectionMatrix();cam.updateMatrixWorld();board.visible=mini.visible;if(mini.visible){pose.rot=(pose.rot||0)+gira;pinta();board.position.copy(mini.position);board.scale.copy(mini.scale);board.quaternion.copy(cam.quaternion)}draw(t);x.drawImage(gcv,0,0)}
 if(ov&&OV)OV();if(ov){counter(t);subs(t)}return cv.toDataURL('image/jpeg',.94)}







export function portada(){reset();Q.T.value=1.3;const t=1.3;x.setTransform(1,0,0,1,0,0);x.globalAlpha=1;x.drawImage(BM,-160,-190,1400,2300);
 x.save();x.translate(540,892);x.scale(.88,.88);x.translate(-540,-960);rio(x,540,900,1.12,t,{ex:1,ly:.8,L:[-330,200],R:[330,200]});
 MA(540,1250,.50,{open:.95,wide:1.25,brow:2.1,ang:-1,lid:1,ly:-.3,L:'up',R:'up'});agua(x,t,1530,.8);
 txt('¿POR QUÉ EL MAR',540,372,118,'#fff',.18);txt('NO ME SUELTA?',540,528,146,'#ffd52e',.16);x.save();x.translate(540,1620);x.rotate(-.035);pill('NO NADES A LA ORILLA',0,0,84,'#ffffff','#1c0a0c');x.restore();x.restore();return cv.toDataURL('image/png')}

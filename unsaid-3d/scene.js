import * as THREE from 'three';import {RoomEnvironment} from './node_modules/three/examples/jsm/environments/RoomEnvironment.js';
export const W=1080,H=1920;export const scene=new THREE.Scene();scene.background=new THREE.Color('#070a12');
export const cam=new THREE.PerspectiveCamera(45,W/H,.05,60);scene.add(cam);
export const B=(x,y,z)=>new THREE.Vector3(x,z,-y);
const TL=new THREE.TextureLoader(),TC={};export const tex=(n,mir)=>{const k=n+(mir?'m':'');if(!TC[k]){const t=TL.load('tex/'+n+'.png');t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;if(mir)t.wrapS=t.wrapT=THREE.MirroredRepeatWrapping;TC[k]=t}return TC[k]};
export const loadAll=()=>Promise.all(Object.values(TC).map(t=>new Promise(r=>{const f=()=>t.image&&t.image.complete?r():setTimeout(f,20);f()})));
export const Z={};export let env=null;
const C=c=>new THREE.Color().setRGB(...c);
function mat(n,m){if(n==='flame')return new THREE.MeshBasicMaterial({color:new THREE.Color(7,3.2,.9)});
 const o={roughness:Math.max(.12,m.rough-(m.coat||0)*.12),metalness:m.metal,color:m.tex?0xffffff:C(m.col)};if(m.tex)o.map=tex(m.tex,m.tex[0]==='w');
 if(m.emit){o.emissive=m.tex?new THREE.Color(1,1,1):C(m.col);o.emissiveIntensity=n.startsWith('Bsky')?1.25:n==='shade'?.9:n==='sky'?.8:Math.min(m.emit,n==='bulb'?5:2.2);if(m.tex){o.emissiveMap=o.map;o.color=new THREE.Color(0,0,0)}}
 if(m.trans){o.transparent=true;o.opacity=.35}
 const M=new THREE.MeshStandardMaterial(o);M.envMapIntensity=m.metal>.5?1.1:.22+.35*(m.coat||0);if(n==='green'||n==='gr2'||n.startsWith('lf')||n==='shade')M.side=THREE.DoubleSide;M.name=n;return M}
export async function load(n){const j=await(await fetch(`geo/${n}.json`)).json(),b=await(await fetch(`geo/${n}.bin`)).arrayBuffer();const g=new THREE.Group();g.visible=false;scene.add(g);const A={},MM={},K=[];
 for(const[k,a]of Object.entries(j.anchors)){const o=new THREE.Group();const m=new THREE.Matrix4().set(...a.M.flat());m.decompose(o.position,o.quaternion,o.scale);A[k.slice(2)]=o}
 for(const[k,a]of Object.entries(j.anchors))(a.par?A[a.par.slice(2)]:g).add(A[k.slice(2)]);
 for(const m of j.meshes){const q=new THREE.BufferGeometry();let o=m.o;q.setAttribute('position',new THREE.BufferAttribute(new Float32Array(b,o,m.n*3),3));o+=m.n*12;q.setAttribute('normal',new THREE.BufferAttribute(new Float32Array(b,o,m.n*3),3));o+=m.n*12;q.setAttribute('uv',new THREE.BufferAttribute(new Float32Array(b,o,m.n*2),2));o+=m.n*8;q.setIndex(new THREE.BufferAttribute(new Uint32Array(b,o,m.i),1));
  const d=j.mats[m.m]||{col:[.8,.8,.8],rough:.6,metal:0};const M=MM[m.m]||(MM[m.m]=mat(m.m,d));const s=new THREE.Mesh(q,M);s.castShadow=!(d.emit||d.trans);s.receiveShadow=true;(m.a?A[m.a.slice(2)]:g).add(s)}
 const L=[];const sh=[...j.lights].filter(l=>l.t!=='POINT').sort((a,b)=>b.e-a.e).slice(0,2);
 for(const l of j.lights){let o;const c=C(l.c);
  if(l.t==='SUN'){o=new THREE.DirectionalLight(c,l.e*.62);const p=new THREE.Vector3(0,.8,-.3);o.position.copy(p).addScaledVector(new THREE.Vector3(...l.d),-12);o.target.position.copy(p);const s=o.shadow.camera;s.left=s.bottom=-5;s.right=s.top=5;s.far=30}
  else if(l.t==='POINT'){o=new THREE.PointLight(c,l.e*.0796*.62,0,2)}
  else{o=new THREE.SpotLight(c,l.e*.318*.40,0,1.25,1,2);o.target.position.set(...l.p).add(new THREE.Vector3(...l.d));o.shadow.camera.near=.2;o.shadow.camera.far=22}
  if(l.t!=='SUN')o.position.set(...l.p);
  if(sh.includes(l)){o.castShadow=true;o.shadow.mapSize.set(l.t==='SUN'?2048:1024,l.t==='SUN'?2048:1024);o.shadow.radius=5;o.shadow.bias=-.0006;o.shadow.normalBias=.012}
  g.add(o);if(o.target)g.add(o.target);o.userData.i=o.intensity;L.push(o)}
 const h=new THREE.HemisphereLight(C(j.world[0]),C(j.world[0].map((v,i)=>v*.6+[.12,.07,.03][i])),j.world[1]*3.14*(j.lights.some(l=>l.t==='SUN')?.55:.34)+.10);h.userData.i=h.intensity;g.add(h);
 return Z[n]={g,A,L,h,Q:Object.fromEntries(Object.entries(j.quads).map(([k,v])=>[k,v.map(p=>new THREE.Vector3(...p))])),M:MM}}
export function initEnv(R){const p=new THREE.PMREMGenerator(R);env=p.fromScene(new RoomEnvironment(),.04).texture;scene.environment=env;scene.environmentIntensity=.26}
// plano sobre un cuadrilatero: u0,v0,u1,v1 (v hacia abajo)
export function qplane(q,m,r=[0,0,1,1],off=.004){const P=(u,v)=>q[0].clone().lerp(q[1],u).lerp(q[3].clone().lerp(q[2],u),v);const n=new THREE.Vector3().crossVectors(q[1].clone().sub(q[0]),q[3].clone().sub(q[0])).normalize().negate();const p=[P(r[0],r[1]),P(r[2],r[1]),P(r[2],r[3]),P(r[0],r[3])].map(v=>v.addScaledVector(n,off));const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(new Float32Array(p.flatMap(v=>[v.x,v.y,v.z])),3));g.setAttribute('normal',new THREE.BufferAttribute(new Float32Array([0,1,2,3].flatMap(()=>[n.x,n.y,n.z])),3));g.setAttribute('uv',new THREE.BufferAttribute(new Float32Array([0,1,1,1,1,0,0,0]),2));g.setIndex([0,3,2,0,2,1]);const o=new THREE.Mesh(g,m);o.userData.n=n;return o}

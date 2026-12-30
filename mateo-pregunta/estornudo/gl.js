import * as THREE from 'three';
import {scene,cam,W,H} from './scene.js';
export const cv=document.createElement('canvas');cv.width=W;cv.height=H;
export const R=new THREE.WebGLRenderer({canvas:cv,antialias:false,preserveDrawingBuffer:true,powerPreference:'high-performance'});R.setPixelRatio(1);R.setSize(W,H,false);R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFShadowMap;
const o={type:THREE.HalfFloatType,colorSpace:THREE.LinearSRGBColorSpace};
const rt=new THREE.WebGLRenderTarget(W,H,{...o,samples:4}),b1=new THREE.WebGLRenderTarget(W/4,H/4,o),b2=new THREE.WebGLRenderTarget(W/4,H/4,o);
const q=new THREE.Mesh(new THREE.PlaneGeometry(2,2)),qs=new THREE.Scene(),qc=new THREE.OrthographicCamera(-1,1,1,-1,0,1);qs.add(q);q.frustumCulled=false;
const vs='varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}';
const blur=new THREE.ShaderMaterial({vertexShader:vs,depthTest:false,uniforms:{t:{value:null},d:{value:new THREE.Vector2()},th:{value:0}},fragmentShader:`varying vec2 u;uniform sampler2D t;uniform vec2 d;uniform float th;void main(){vec3 c=vec3(0.);float w=0.;for(int i=-10;i<=10;i++){float g=exp(-float(i*i)/40.);vec3 s=texture2D(t,u+d*float(i)).rgb;s=th>0.?max(s-th,0.)*min(1.,1.):s;c+=min(s,vec3(4.))*g;w+=g;}gl_FragColor=vec4(c/w,1.);}`});
export const post=new THREE.ShaderMaterial({vertexShader:vs,depthTest:false,uniforms:{t:{value:null},b:{value:null},time:{value:0},red:{value:0},dark:{value:0},ab:{value:0},exp:{value:1},bl:{value:1}},fragmentShader:`varying vec2 u;uniform sampler2D t,b;uniform float time,red,dark,ab,exp,bl;
float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233))+time*13.7)*43758.5453);}
vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
void main(){vec2 c=u-.5;vec2 o=c*(.0012+ab)*dot(c,c)*4.;vec3 s=vec3(texture2D(t,u+o).r,texture2D(t,u).g,texture2D(t,u-o).b);s+=texture2D(b,u).rgb*.85*bl;s*=exp;s=aces(s*1.05);
float l=dot(s,vec3(.3,.6,.1));s=mix(vec3(l),s,1.12);s+=mix(vec3(.010,.018,.030),vec3(0.),smoothstep(0.,.35,l));
float v=smoothstep(1.05,.28,length(c*vec2(1.05,.92))*1.25);s*=mix(.42,1.,v);s=mix(s,vec3(l*1.1+.12,l*.12,l*.1),red*.62);s*=1.-dark;s=pow(max(s,0.),vec3(1./2.2));s+=(h(floor(u*vec2(720.,1280.)))-.5)*.028;vec4 fl=texture2D(t,u);vec3 pl=pow(clamp(fl.rgb,0.,1.),vec3(1./2.2));pl=mix(12.92*fl.rgb,1.055*pow(max(fl.rgb,0.),vec3(1./2.4))-.055,step(.0031308,fl.rgb));gl_FragColor=vec4(mix(pl*mix(.86,1.,v),s,clamp(fl.a,0.,1.)),1.);}`});
export function draw(time){R.toneMapping=THREE.NoToneMapping;R.setRenderTarget(rt);R.render(scene,cam);
 q.material=blur;blur.uniforms.t.value=rt.texture;blur.uniforms.th.value=1.0;blur.uniforms.d.value.set(5/W,0);R.setRenderTarget(b1);R.render(qs,qc);blur.uniforms.th.value=0;blur.uniforms.t.value=b1.texture;blur.uniforms.d.value.set(0,5/H);R.setRenderTarget(b2);R.render(qs,qc);
 blur.uniforms.t.value=b2.texture;blur.uniforms.d.value.set(14/W,0);R.setRenderTarget(b1);R.render(qs,qc);blur.uniforms.t.value=b1.texture;blur.uniforms.d.value.set(0,14/H);R.setRenderTarget(b2);R.render(qs,qc);
 q.material=post;post.uniforms.t.value=rt.texture;post.uniforms.b.value=b2.texture;post.uniforms.time.value=time%7;R.setRenderTarget(null);R.render(qs,qc)}

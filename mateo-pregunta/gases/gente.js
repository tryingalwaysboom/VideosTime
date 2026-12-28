// Vecinos del elevador, nube de gas y escenarios planos. Mismas proporciones y trazo que Mateo 2D (cabeza en 800,905).
import {lerp,clamp} from './lib.js';import {OL,brazo,mezcla,FV,ARMS} from './puppet.js';
const el=(x,a,b,r,s,rot=0)=>{x.beginPath();x.ellipse(a,b,Math.max(.1,r),Math.max(.1,s),rot,0,7)};
const st=(x,w=14,c=OL)=>{x.strokeStyle=c;x.lineWidth=w;x.lineCap='round';x.lineJoin='round';x.stroke()};
const TI={
 senor:{sk:'#eab48a',sh:'#c88a62',ro:'#4b5a86',rs:'#37436a',cu:'#ffffff',pe:'#54484a',ps:'#3a3032',lab:'#8d3b3b',pant:'#37436a'},
 abuela:{sk:'#f0c4a4',sh:'#cf9a7a',ro:'#a45bb0',rs:'#7e3f8a',cu:'#f6e6fa',pe:'#d9d6e0',ps:'#b3aec0',lab:'#c4546a',pant:'#5a4a70'},
 chavo:{sk:'#c98a5e',sh:'#a56a44',ro:'#ef6a3a',rs:'#c44c22',cu:'#ef6a3a',pe:'#241a22',ps:'#17101a',lab:'#7d3a34',pant:'#2f6ab0'}};
export function persona(x,k,o={}){const T=TI[k],{open=0,smile=1,lx=0,ly=0,lid=1,brow=0,ang=0,verde=0,L,R,rot=0,legs=false,paso=0,infla=0}=o;const sk=mezcla(T.sk,FV,verde),sh=mezcla(T.sh,FV,verde);
 if(legs)for(const s of[-1,1]){const d=s*paso*90;x.beginPath();x.moveTo(800+s*200,2650);x.lineTo(800+s*200+d*.4,3080-Math.max(0,s*paso)*130);st(x,250);x.strokeStyle=T.pant;x.lineWidth=222;x.stroke();const Y=3080-Math.max(0,s*paso)*130;x.beginPath();x.roundRect(800+s*220-150+d*.4,Y,300,130,60);x.fillStyle='#2b2333';x.fill();st(x)}
 x.save();x.translate(800,1400);x.rotate(rot);x.translate(-800,-1400);
 x.restore();
 // cuerpo
 const B=()=>{x.beginPath();x.moveTo(310,2750);x.lineTo(310,1950);x.bezierCurveTo(310,1580,470,1520,680,1480);x.lineTo(920,1480);x.bezierCurveTo(1130,1520,1290,1580,1290,1950);x.lineTo(1290,2750);x.closePath()};B();x.fillStyle=T.ro;x.fill();x.save();x.clip();x.fillStyle=T.rs;x.fillRect(1150,1400,200,1400);x.restore();B();st(x);
 x.save();x.translate(800,1400);x.rotate(rot);x.translate(-800,-1400);
 x.beginPath();x.rect(695,1200,210,320);x.fillStyle=sh;x.fill();st(x);x.restore();
 if(k==='senor'){x.beginPath();x.moveTo(640,1470);x.lineTo(800,1640);x.lineTo(960,1470);x.lineTo(1010,1560);x.lineTo(820,2300);x.lineTo(780,2300);x.lineTo(590,1560);x.closePath();x.fillStyle='#fff';x.fill();st(x,12);x.beginPath();x.moveTo(760,1610);x.lineTo(840,1610);x.lineTo(825,1690);x.lineTo(870,2120);x.lineTo(800,2210);x.lineTo(730,2120);x.lineTo(775,1690);x.closePath();x.fillStyle='#d8433e';x.fill();st(x,12)}
 else{x.beginPath();x.moveTo(650,1465);x.quadraticCurveTo(800,1680,950,1465);x.lineTo(1000,1520);x.quadraticCurveTo(800,1790,600,1520);x.closePath();x.fillStyle=T.cu;x.fill();st(x,12)}
 x.save();x.translate(800,1400);x.rotate(rot);x.translate(-800,-1400);
 for(const s of[-1,1]){el(x,800+s*338,930,58,76);x.fillStyle=s>0?sh:sk;x.fill();st(x)}
 const F=()=>el(x,800,900,345,385);F();x.fillStyle=sk;x.fill();x.save();x.clip();x.beginPath();x.rect(400,400,900,1000);x.ellipse(715,870,370,420,0,0,7);x.fillStyle=sh;x.fill('evenodd');for(const s of[-1,1]){el(x,800+s*225,1060,80,50);x.fillStyle=verde>.3?`rgba(90,140,60,${.4*verde})`:'rgba(232,96,96,.34)';x.fill()}
 if(k==='abuela'||k==='senor'){x.strokeStyle=sh;x.lineWidth=11;x.lineCap='round';for(const s of[-1,1]){x.beginPath();x.moveTo(800+s*110,1090);x.quadraticCurveTo(800+s*150,1130,800+s*140,1190);x.stroke()}}x.restore();F();st(x);
 for(const s of[-1,1]){const X=800+s*140,Y=890,q=76;if(lid>.1){el(x,X,Y,q,q);x.fillStyle='#fff';x.fill();x.save();x.clip();el(x,X+lx*34,Y+ly*32,38,38);x.fillStyle='#2a1a1c';x.fill();el(x,X+lx*34+15,Y+ly*32-16,13,13);x.fillStyle='#fff';x.fill();if(lid<.97){const y=Y-q+(1-lid)*2*q;x.fillStyle=sk;x.fillRect(X-90,Y-90,180,y-Y+90);x.beginPath();x.moveTo(X-80,y);x.lineTo(X+80,y);st(x,13)}x.restore();el(x,X,Y,q,q);st(x,11)}else{x.beginPath();x.moveTo(X-62,Y+4);x.quadraticCurveTo(X,Y+36,X+62,Y+4);st(x,15)}
  const by=-brow*24,i=[800+s*48,738+by+ang*46],e=[800+s*238,780+by-ang*30];x.beginPath();x.moveTo(...i);x.quadraticCurveTo(800+s*150,Math.min(i[1],e[1])-6,...e);st(x,k==='senor'?40:26,k==='abuela'?'#9b95aa':T.ps);
  if(k==='abuela'){el(x,X,Y,104,104);st(x,13,'#e8a13a')}}
 if(k==='abuela'){x.beginPath();x.moveTo(764,890);x.lineTo(836,890);st(x,13,'#e8a13a')}
 x.beginPath();x.moveTo(790,930);x.quadraticCurveTo(745,1040,775,1055);x.quadraticCurveTo(810,1068,835,1045);st(x,13);
 const my=k==='senor'?1190:1165;
 if(infla>0){for(const s of[-1,1]){el(x,800+s*235,1105,105+30*infla,88+24*infla);x.fillStyle=sk;x.fill();x.beginPath();x.ellipse(800+s*235,1105,105+30*infla,88+24*infla,0,s>0?-1.5:1.65,s>0?1.5:4.65);st(x,11)}el(x,800,my,28,17);x.fillStyle=T.lab;x.fill();st(x,11)}
 else if(open>.06){const w=60+20*open,h=14+66*open;el(x,800,my+h*.25,w,h);x.fillStyle='#6e1928';x.fill();x.save();x.clip();el(x,800,my+h*1.1,w*.78,h*.55);x.fillStyle='#e1646e';x.fill();x.restore();el(x,800,my+h*.25,w,h);st(x,12)}
 else{x.beginPath();x.moveTo(730,my-14*smile);x.quadraticCurveTo(800,my+34*smile,870,my-14*smile);st(x,15,k==='abuela'?T.lab:OL)}
 if(k==='senor'){x.beginPath();x.moveTo(800,1085);x.bezierCurveTo(700,1050,620,1110,600,1165);x.bezierCurveTo(680,1160,750,1160,800,1135);x.bezierCurveTo(850,1160,920,1160,1000,1165);x.bezierCurveTo(980,1110,900,1050,800,1085);x.closePath();x.fillStyle=T.pe;x.fill();st(x,11)}
 // pelo
 x.fillStyle=T.pe;if(0){x.beginPath();x.moveTo(440,900);x.bezierCurveTo(400,430,700,400,840,440);x.bezierCurveTo(1100,420,1210,600,1160,900);x.bezierCurveTo(1130,760,1040,660,900,600);x.bezierCurveTo(760,690,560,700,440,900);x.closePath();x.fill();st(x)}
 if(k==='senor')for(const s of[-1,1]){x.beginPath();x.moveTo(800+s*330,960);x.bezierCurveTo(800+s*420,800,800+s*390,640,800+s*265,610);x.bezierCurveTo(800+s*300,720,800+s*310,820,800+s*330,960);x.closePath();x.fill();st(x)}
 if(k==='senor'){el(x,690,610,58,24,-.5);x.fillStyle='rgba(255,255,255,.55)';x.fill()}
 if(k==='abuela'){el(x,800,430,150,130);x.fill();st(x);x.beginPath();x.moveTo(450,880);x.bezierCurveTo(410,430,1190,430,1150,880);x.bezierCurveTo(1090,700,960,650,800,650);x.bezierCurveTo(640,650,510,700,450,880);x.closePath();x.fill();st(x)}
 if(k==='chavo'){x.beginPath();x.moveTo(450,800);x.bezierCurveTo(420,420,1180,420,1150,800);x.closePath();x.fillStyle='#3aa0d8';x.fill();st(x);x.beginPath();x.roundRect(560,730,560,80,40);x.fillStyle='#2b7fb4';x.fill();st(x);for(const s of[-1,1]){x.beginPath();x.roundRect(800+s*365-55,820,110,200,45);x.fillStyle='#2b2333';x.fill();st(x)}}
 x.restore();
 const K={c:T.ro,cu:T.cu,sk,sks:sh};const A=(v,s)=>{const a=Array.isArray(v)?v:ARMS[v];return[s<0?a[0]:1600-a[0],a[1]]};if(L)brazo(x,-1,A(L,-1),K);if(R)brazo(x,1,A(R,1),K)}
// nube de gas con cara. ex: 0 normal, 1 empujando (enojada), 2 feliz, 3 sorprendida
export function nube(x,X,Y,s,t=0,ex=0,rot=0,al=1){x.save();x.globalAlpha*=al;x.translate(X,Y);x.rotate(rot);x.scale(s,s);const P=[[0,0,150],[-140,30,105],[140,30,110],[-75,-95,105],[70,-105,115],[-60,85,95],[75,90,95],[-200,70,55],[205,75,58]];const w=i=>8*Math.sin(t*5+i*1.9);
 x.fillStyle='#2c5a16';for(const[i,p]of P.entries()){el(x,p[0]+w(i),p[1]+w(i+3),p[2]+13,p[2]+13);x.fill()}x.fillStyle='#8fd23f';for(const[i,p]of P.entries()){el(x,p[0]+w(i),p[1]+w(i+3),p[2],p[2]);x.fill()}x.fillStyle='#b9ea6a';for(const[i,p]of P.entries()){if(p[1]>40)continue;el(x,p[0]+w(i)-18,p[1]+w(i+3)-20,p[2]*.68,p[2]*.68);x.fill()}
 for(const e of[-1,1]){el(x,e*62,-22,36,ex===3?46:38);x.fillStyle='#fff';x.fill();st(x,9);el(x,e*62+(ex===1?10:0),-16,16,18);x.fillStyle=OL;x.fill();x.beginPath();if(ex===1){x.moveTo(e*26,-58);x.lineTo(e*104,-88)}else{x.moveTo(e*34,-84);x.quadraticCurveTo(e*66,-104,e*100,-82)}st(x,13)}
 if(ex===2){x.beginPath();x.moveTo(-52,44);x.quadraticCurveTo(0,118,52,44);x.closePath();x.fillStyle='#4a1626';x.fill();st(x,10)}else if(ex===3){el(x,0,66,20,26);x.fillStyle='#4a1626';x.fill();st(x,10)}else if(ex===1){x.beginPath();x.moveTo(-40,72);x.lineTo(-18,56);x.lineTo(4,72);x.lineTo(26,56);x.lineTo(46,72);st(x,11)}else{x.beginPath();x.moveTo(-34,54);x.quadraticCurveTo(0,80,34,54);st(x,11)}x.restore()}
export function gota(x,X,Y,s,rot=0){x.save();x.translate(X,Y);x.rotate(rot);x.scale(s,s);x.beginPath();x.moveTo(0,-60);x.bezierCurveTo(44,-6,44,46,0,46);x.bezierCurveTo(-44,46,-44,-6,0,-60);x.fillStyle='#8fdcff';x.fill();st(x,9);el(x,-12,14,7,13,.3);x.fillStyle='#fff';x.fill();x.restore()}
// interior del elevador (1400x2300)
export function elevador(){const c=document.createElement('canvas');c.width=1400;c.height=2300;const x=c.getContext('2d');x.fillStyle='#b9c4d6';x.fillRect(0,0,1400,2300);
 for(let i=0;i<5;i++){const X=i*280;const g=x.createLinearGradient(X,0,X+280,0);g.addColorStop(0,'#aab7cc');g.addColorStop(.5,'#cfd8e6');g.addColorStop(1,'#a3b0c6');x.fillStyle=g;x.fillRect(X,230,280,1720);x.beginPath();x.moveTo(X,230);x.lineTo(X,1950);st(x,9,'#6f7d99')}
 x.fillStyle='#e9eef6';x.fillRect(0,0,1400,230);for(const X of[260,700,1140]){x.beginPath();x.roundRect(X-150,70,300,80,40);x.fillStyle='#fff6c9';x.fill();st(x,9)}x.beginPath();x.moveTo(0,232);x.lineTo(1400,232);st(x,11);
 x.save();x.globalAlpha=.35;x.fillStyle='#fff';for(const X of[120,820]){x.beginPath();x.moveTo(X,1950);x.lineTo(X+330,240);x.lineTo(X+430,240);x.lineTo(X+100,1950);x.closePath();x.fill()}x.restore();
 x.beginPath();x.roundRect(-40,1330,1480,56,28);x.fillStyle='#e0a83e';x.fill();st(x,11);for(const X of[180,1220]){x.beginPath();x.rect(X-22,1386,44,54);x.fillStyle='#a87524';x.fill();st(x,9)}
 x.fillStyle='#7d5a48';x.fillRect(0,1950,1400,350);x.fillStyle='#8f6a56';for(let i=0;i<8;i++)x.fillRect(i*190,1950,95,350);x.beginPath();x.moveTo(0,1950);x.lineTo(1400,1950);st(x,11);return c}
// fachada con puertas que se abren. k=apertura 0..1; dentro(x)=lo que se ve en la cabina
export function fachada(x,k,EL,dentro,piso,ding){x.fillStyle='#f2dcb8';x.fillRect(0,0,1080,1920);x.fillStyle='#ead0a6';for(let i=0;i<6;i++)x.fillRect(i*200,0,100,1580);x.fillStyle='#c9825a';x.fillRect(0,1580,1080,340);x.fillStyle='#d6946c';for(let i=0;i<7;i++){x.beginPath();x.moveTo(540+(i-3.5)*170,1580);x.lineTo(540+(i-3)*170,1580);x.lineTo(540+(i-3)*420,1920);x.lineTo(540+(i-3.5)*420,1920);x.closePath();x.fill()}
 const X0=130,X1=950,Y0=600,Y1=1620;x.fillStyle='#8a94aa';x.beginPath();x.rect(X0-46,Y0-46,X1-X0+92,Y1-Y0+46);x.fill();st(x,12);x.save();x.beginPath();x.rect(X0,Y0,X1-X0,Y1-Y0);x.clip();x.drawImage(EL,0,0,1400,2300,X0-60,Y0-120,X1-X0+120,Y1-Y0+290);dentro(x);for(const s of[-1,1]){const w=(X1-X0)/2,X=s<0?X0-k*w:540+k*w;const g=x.createLinearGradient(X,0,X+w,0);g.addColorStop(0,'#9aa7be');g.addColorStop(.5,'#d3dbe8');g.addColorStop(1,'#93a1b9');x.fillStyle=g;x.fillRect(X,Y0,w,Y1-Y0);x.beginPath();x.rect(X,Y0,w,Y1-Y0);st(x,11)}x.restore();x.beginPath();x.rect(X0,Y0,X1-X0,Y1-Y0);st(x,12);
 x.beginPath();x.roundRect(440,455,200,66,16);x.fillStyle='#2b2333';x.fill();st(x,9);x.font='50px Anton';x.textAlign='center';x.textBaseline='alphabetic';x.fillStyle=ding?'#ffe04a':'#ff6a4a';x.fillText(piso,540,507)}

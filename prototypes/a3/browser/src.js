import * as THREE from "/node_modules/three/build/three.module.js";
import {gsap} from "/node_modules/gsap/index.js";
const q=new URLSearchParams(location.search), kind=q.get("scene")||"mountain";
const W=720,H=1280,scene=new THREE.Scene();scene.background=new THREE.Color(kind==="forest"?0x9eb8c5:0x0a1424);
scene.fog=new THREE.Fog(kind==="forest"?0x9eb8c5:0x0a1424,kind==="forest"?16:24,kind==="forest"?75:100);
const camera=new THREE.PerspectiveCamera(42,W/H,.1,180);camera.position.set(0,5,18);
const renderer=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
renderer.setPixelRatio(1);renderer.setSize(W,H);renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;
renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.15;
document.body.appendChild(renderer.domElement);
scene.add(new THREE.HemisphereLight(0xbfdcff,0x253044,2.0));
const sun=new THREE.DirectionalLight(0xffd9a0,3.2);sun.position.set(-8,14,9);sun.castShadow=true;sun.shadow.mapSize.set(1024,1024);scene.add(sun);
const mat=(c,r=.8,m=0)=>new THREE.MeshStandardMaterial({color:c,roughness:r,metalness:m});
function box(x,y,z,sx,sy,sz,m){const o=new THREE.Mesh(new THREE.BoxGeometry(sx,sy,sz),m);o.position.set(x,y,z);o.castShadow=true;o.receiveShadow=true;scene.add(o);return o}
function sphere(x,y,z,sx,sy,sz,m){const o=new THREE.Mesh(new THREE.SphereGeometry(1,24,16),m);o.position.set(x,y,z);o.scale.set(sx,sy,sz);o.castShadow=true;scene.add(o);return o}
function terrain(x,y,z,sx,sy,sz,color){const o=new THREE.Mesh(new THREE.ConeGeometry(sx,sy,7),mat(color));o.position.set(x,y,z);o.scale.z=sz/sx;o.rotation.y=.2;o.castShadow=true;scene.add(o);return o}
let movers=[];
if(kind==="mountain"){
scene.background=new THREE.Color(0x91b3ca);scene.fog.color.set(0x91b3ca);
terrain(-8,1,-10,9,13,8,0x536c78);terrain(7,0,-13,12,16,9,0x405d6b);
terrain(-1,1,-5,9,13,8,0x657a79);
const ground=box(0,-4,0,20,1,30,mat(0x354b3b));ground.rotation.z=-.24;
for(let i=0;i<28;i++){let x=(i%7-3)*2.8,z=3-Math.floor(i/7)*4;let rock=sphere(x,-3.3+(x*.12),z,.6+((i*7)%4)*.2,.35,.6,mat(i%2?0x65716d:0x7b8177));rock.rotation.z=i*.7}
const skin=mat(0xd99b75),cloth=mat(0x1c4567),pants=mat(0x202c3b),boot=mat(0x181d25);
const hip=new THREE.Group();hip.position.set(-.8,-1.6,2);scene.add(hip);
sphere(0,.45,0,.42,.58,.28,cloth);sphere(0,1.25,0,.27,.29,.25,skin);
const head=sphere(0,1.27,.05,.27,.29,.25,skin);sphere(0,1.48,0,.29,.12,.27,mat(0x1b2732));
const limb=(x,y,z,len,m)=>{let o=box(x,y,z,.2,len,.2,m);return o};
const l1=limb(-.22,-.25,0,.9,cloth),l2=limb(.22,-.25,0,.9,cloth);
const legs=[limb(-.22,-.9,0,1,pants),limb(.22,-.9,0,1,pants)];
for(const [i,l] of legs.entries()){box(i? .22:-.22,-1.45,.13,.3,.18,.55,boot)}
movers.push({hip,legs,l1,l2});
camera.position.set(0,3,16);camera.lookAt(0,-.6,-1);
document.querySelector("#label").textContent="THE CLIMB";
document.querySelector("#sub").textContent="Weight shifts. Feet find purchase. The camera follows the ascent.";
gsap.to(hip.position,{y:1.4,duration:9.5,ease:"sine.inOut"});
gsap.to(camera.position,{y:5.4,z:13,duration:10,ease:"sine.inOut"});
legs.forEach((l,i)=>gsap.to(l.rotation,{x:i?-.5:.5,duration:.8,repeat:11,yoyo:true,ease:"sine.inOut"}));
gsap.to(hip.rotation,{z:-.1,duration:1.4,yoyo:true,repeat:7});
}else if(kind==="forest"){
scene.background=new THREE.Color(0x9eb8c5);
const floor=box(0,-4,-10,50,1,55,mat(0x425b49));
for(let i=0;i<45;i++){let row=Math.floor(i/9),col=i%9;let x=(col-4)*3.2+(row%2)*1.1,z=-row*7-2;let h=4+(i*7%5);let trunk=box(x,-2+h/2,z,.35,h,.35,mat(0x594938));sphere(x,-2+h*.8,z,1.6,2,1.4,mat(row<2?0x315e4b:0x54785c));}
for(let i=0;i<7;i++)terrain((i-3)*7,2,-30-i*3,6,10,6,0x607b83);
const shafts=[];for(let i=0;i<5;i++){let beam=new THREE.Mesh(new THREE.CylinderGeometry(.2,1.5,24,12,1,true),new THREE.MeshBasicMaterial({color:0xffe5aa,transparent:true,opacity:.08,side:THREE.DoubleSide}));beam.position.set(-8+i*4,6,-10);beam.rotation.z=.25;scene.add(beam);shafts.push(beam)}
camera.position.set(0,3,19);camera.lookAt(0,2,-12);
document.querySelector("#label").textContent="A WORLD IN LAYERS";
document.querySelector("#sub").textContent="Foreground foliage, a living midground and distant ridges create depth.";
gsap.to(camera.position,{x:3,y:4,z:8,duration:10,ease:"sine.inOut"});
}else{
scene.background=new THREE.Color(0x101925);
const metal=mat(0x8c9eaa,.28,.78),dark=mat(0x263747,.5,.65),gold=mat(0xe9a93c,.35,.65),red=mat(0xd64b43,.4,.5);
box(0,0,-1,5.6,8,1,dark);
const cyl=new THREE.Mesh(new THREE.CylinderGeometry(1.45,1.45,6,48,1,true),metal);cyl.rotation.x=Math.PI/2;cyl.position.set(0,1,1);scene.add(cyl);
const piston=box(0,1.1,1.15,2.5,.65,2.5,mat(0xb7c6ce,.25,.8));
const rod=box(0,-1.2,1.1,.3,3,.3,metal);
const crank=new THREE.Group();crank.position.set(0,-3.2,1.1);scene.add(crank);
const wheel=new THREE.Mesh(new THREE.TorusGeometry(1.2,.16,16,48),gold);wheel.rotation.y=Math.PI/2;crank.add(wheel);
const pin=sphere(0,1,0,.28,.28,.28,red);pin.position.set(0,0,0);
const valve1=box(-.75,4.25,1,.25,1.2,.25,red),valve2=box(.75,4.25,1,.25,1.2,.25,gold);
const intake=box(-.75,5,1,.9,.22,.9,mat(0x378dc4)),exhaust=box(.75,5,1,.9,.22,.9,mat(0xc65b48));
camera.position.set(9,5,14);camera.lookAt(0,.2,0);
gsap.to(piston.position,{y:-1.1,duration:1.25,repeat:3,yoyo:true,ease:"sine.inOut"});
gsap.to(rod.rotation,{z:.28,duration:1.25,repeat:3,yoyo:true,ease:"sine.inOut"});
gsap.to(crank.rotation,{x:Math.PI*4,duration:5,ease:"none"});
gsap.to(valve1.position,{y:3.6,duration:.5,repeat:3,yoyo:true,ease:"sine.inOut"});
document.querySelector("#label").textContent="FOUR-STROKE ENGINE";
document.querySelector("#sub").textContent="Intake → compression → power → exhaust";
}
window.renderAt=(t)=>{gsap.globalTimeline.time(t,false);renderer.render(scene,camera)};
window.renderAt(0);
const gl = renderer.getContext();
const debugInfo = gl.getExtension("WEBGL_debug_renderer_info");
window.motionDiagnostics = {
  webgl_version: gl.getParameter(gl.VERSION),
  shading_language: gl.getParameter(gl.SHADING_LANGUAGE_VERSION),
  renderer: debugInfo ? gl.getParameter(debugInfo.UNMASKED_RENDERER_WEBGL) : "unavailable",
  vendor: debugInfo ? gl.getParameter(debugInfo.UNMASKED_VENDOR_WEBGL) : "unavailable",
  antialias: gl.getContextAttributes()?.antialias ?? null,
  max_texture_size: gl.getParameter(gl.MAX_TEXTURE_SIZE)
};

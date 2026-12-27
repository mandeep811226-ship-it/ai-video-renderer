import * as THREE from "/node_modules/three/build/three.module.js";
import { gsap } from "/node_modules/gsap/index.js";

const params = new URLSearchParams(location.search);
const kind = params.get("scene") || "mountain";
const brief = JSON.parse(decodeURIComponent(params.get("brief") || "null"));
const expectedSceneIds = {
  mountain: "a3-mountain-climb",
  forest: "a3-cinematic-environment",
  engine: "a3-four-stroke-engine"
};
if (!brief || brief.scene_id !== expectedSceneIds[kind] ||
    brief.duration_frames !== 300 || brief.fps !== 30 ||
    !Array.isArray(brief.subject?.required_attributes) ||
    !Array.isArray(brief.quality_requirements)) {
  throw new Error("Missing or incompatible canonical A3 scene brief for " + kind);
}
const W = 720, H = 1280;
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(38, W / H, .1, 220);
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(W, H);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.2;
document.body.appendChild(renderer.domElement);

scene.add(new THREE.HemisphereLight(0xc8e4ff, 0x26313b, 1.7));
const key = new THREE.DirectionalLight(0xffdfb0, 3.6);
key.position.set(-9, 15, 10); key.castShadow = true;
key.shadow.mapSize.set(2048, 2048);
key.shadow.camera.left = -24; key.shadow.camera.right = 24;
key.shadow.camera.top = 24; key.shadow.camera.bottom = -24;
scene.add(key);
const fill = new THREE.DirectionalLight(0x7ba8df, 1.15);
fill.position.set(10, 5, -8); scene.add(fill);

const material = (color, roughness=.72, metalness=0) =>
  new THREE.MeshStandardMaterial({ color, roughness, metalness });
const add = (parent, geometry, mat, x=0, y=0, z=0) => {
  const mesh = new THREE.Mesh(geometry, mat);
  mesh.position.set(x,y,z); mesh.castShadow=true; mesh.receiveShadow=true;
  parent.add(mesh); return mesh;
};
const group = (parent,x=0,y=0,z=0) => {
  const g = new THREE.Group(); g.position.set(x,y,z); parent.add(g); return g;
};
const sphereGeo = new THREE.SphereGeometry(1, 24, 16);
const cylinderBetween = (parent, a, b, radius, mat) => {
  const start = new THREE.Vector3(...a), end = new THREE.Vector3(...b);
  const delta = new THREE.Vector3().subVectors(end,start);
  const mesh = add(parent,new THREE.CylinderGeometry(radius,radius,delta.length(),12),mat);
  mesh.position.copy(start).add(end).multiplyScalar(.5);
  mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),delta.normalize());
  return mesh;
};
const setText = (title, subtitle) => {
  document.querySelector("#label").textContent=title;
  document.querySelector("#sub").textContent=subtitle;
};

let update = () => {};
if (kind === "mountain") {
  scene.background = new THREE.Color(0x91b5cc);
  scene.fog = new THREE.Fog(0x91b5cc, 26, 105);
  const rock = material(0x536b76), snow = material(0xe2e8e6), slate = material(0x354852);
  const peak = (x,y,z,r,h,m) => {
    const p=add(scene,new THREE.ConeGeometry(r,h,7),m,x,y,z);
    p.rotation.y=.25; p.rotation.z=.04; return p;
  };
  peak(-10,1,-26,13,25,rock); peak(9,0,-30,15,28,slate);
  peak(-1,3,-18,11,22,rock);
  peak(-1,12,-18,5,5,snow);
  const ridge=add(scene,new THREE.CylinderGeometry(1,1,1,5),material(0x657b7c),0,-4,-5);
  ridge.scale.set(12,.7,24); ridge.rotation.z=-.16;
  const path=add(scene,new THREE.BoxGeometry(12,.45,28),material(0x756f60),-1,-3.8,4);
  path.rotation.z=-.17; path.rotation.x=-.06;
  for(let i=0;i<42;i++){
    const x=((i*37)%19)-9, z=8-((i*13)%35);
    const s=.22+(i%4)*.12;
    const r=add(scene,sphereGeo,material(i%3?0x78817d:0x485b61),x,-3.35+(x*.13),z);
    r.scale.set(s*1.6,s*.6,s*1.2); r.rotation.z=i*.7;
  }
  // A jointed climber: torso, head, upper/lower arms and legs all pivot at anatomy joints.
  const climber=group(scene,-1.3,-1.7,4.2);
  const jacket=material(0xd65b37), pants=material(0x233b55), skin=material(0xc98d6a);
  const boot=material(0x171e27,.45,.25), pack=material(0xe3a33c);
  add(climber,new THREE.CapsuleGeometry(.43,.72,5,12),jacket,0,.25,0);
  add(climber,sphereGeo,skin,0,1.12,0).scale.set(.29,.34,.28);
  add(climber,new THREE.SphereGeometry(.31,20,12),material(0x25313a),0,1.36,-.02).scale.set(1,.55,1);
  add(climber,new THREE.BoxGeometry(.58,.82,.28),pack,-.48,.35,-.22);
  const makeLimb=(parent,x,y,len,r,mat)=>{
    const pivot=group(parent,x,y,0);
    const bone=add(pivot,new THREE.CylinderGeometry(r*.72,r,len,12),mat,0,-len/2,0);
    return {pivot,bone};
  };
  const armL=makeLimb(climber,-.42,.62,.58,.14,jacket);
  const foreL=makeLimb(armL.pivot,0,-.58,.48,.105,jacket);
  const armR=makeLimb(climber,.42,.62,.58,.14,jacket);
  const foreR=makeLimb(armR.pivot,0,-.58,.48,.105,jacket);
  const legL=makeLimb(climber,-.23,-.25,.68,.18,pants);
  const shinL=makeLimb(legL.pivot,0,-.68,.58,.135,pants);
  const legR=makeLimb(climber,.23,-.25,.68,.18,pants);
  const shinR=makeLimb(legR.pivot,0,-.68,.58,.135,pants);
  [foreL,foreR].forEach(o=>{add(o.pivot,new THREE.SphereGeometry(.13,12,10),skin,0,-.5,0)});
  [shinL,shinR].forEach(o=>add(o.pivot,new THREE.BoxGeometry(.3,.16,.48),boot,0,-.57,.12));
  // Rope and a visible ice axe make the action readable at portrait scale.
  const ropePts=[new THREE.Vector3(-2,-2,3.7),new THREE.Vector3(-1.6,-.5,4.3),new THREE.Vector3(-1.3,.8,4.2)];
  const rope=add(scene,new THREE.TubeGeometry(new THREE.CatmullRomCurve3(ropePts),32,.035,8,false),material(0xe6c58a));
  const axe=group(climber,.55,.5,.28);
  cylinderBetween(axe,[0,0,0],[.08,.95,0],.045,material(0x242d38,.4,.6));
  cylinderBetween(axe,[.08,.92,0],[-.2,1.02,0],.045,material(0xb9c4cb,.3,.8));
  const ledge=add(scene,new THREE.BoxGeometry(4,.35,2),material(0x63767b),-.8,1.8,3.5);
  ledge.rotation.z=-.12;
  camera.position.set(0,3.6,17); camera.lookAt(-.5,-.1,-4);
  setText(brief.learning_objective || "THE CLIMB",
    brief.narration?.text || "A climber reaches for the next hold as the camera tracks upward.");
  update=t=>{
    const cycle=t*1.25, phase=Math.sin(cycle);
    climber.position.y=-1.7 + t*.30 + Math.max(0,phase)*.18;
    climber.rotation.z=.045*Math.sin(cycle);
    armL.pivot.rotation.z=-.8+.38*Math.sin(cycle);
    foreL.pivot.rotation.z=-.35-.28*Math.sin(cycle);
    armR.pivot.rotation.z=.7-.35*Math.sin(cycle);
    foreR.pivot.rotation.z=-.2+.3*Math.sin(cycle);
    legL.pivot.rotation.z=.42*Math.sin(cycle);
    shinL.pivot.rotation.z=-.25+Math.max(0,phase)*.35;
    legR.pivot.rotation.z=-.42*Math.sin(cycle);
    shinR.pivot.rotation.z=-.25+Math.max(0,-phase)*.35;
    camera.position.y=3.6+t*.18; camera.position.x=.15*Math.sin(t*.22);
    camera.lookAt(-.5+t*.04,-.1+t*.22,-4);
  };
} else if (kind === "forest") {
  scene.background=new THREE.Color(0x9eb9c2);
  scene.fog=new THREE.Fog(0x9eb9c2,18,92);
  const groundMat=material(0x334c3d), bark=material(0x594535), leafMats=[
    material(0x244b3d),material(0x35634a),material(0x547956),material(0x6c895b)
  ];
  const floor=add(scene,new THREE.PlaneGeometry(100,120),groundMat,0,-3.7,-32);
  floor.rotation.x=-Math.PI/2;
  // The canonical environment brief requires a visible distant mountain ridge.
  // Place a layered silhouette behind the tree line so fog separates all three depth planes.
  const ridgeFar = material(0x718b91);
  const ridgeNear = material(0x536f75);
  const makeRidgePeak = (x, y, z, radius, height, mat, sides) => {
    const peak = add(scene, new THREE.ConeGeometry(radius, height, sides), mat, x, y, z);
    peak.rotation.z = (x % 2 ? 1 : -1) * .035;
    return peak;
  };
  makeRidgePeak(-18, 2.0, -72, 17, 23, ridgeFar, 7);
  makeRidgePeak(2, 3.2, -78, 21, 28, ridgeFar, 8);
  makeRidgePeak(23, 1.5, -70, 16, 21, ridgeFar, 7);
  makeRidgePeak(-8, 0.8, -62, 13, 17, ridgeNear, 7);
  makeRidgePeak(15, 1.2, -64, 14, 19, ridgeNear, 8);
  // Undulating forest floor and mossy stones.
  for(let i=0;i<36;i++){
    const x=((i*17)%31)-15,z=7-((i*19)%72),s=.35+(i%4)*.18;
    const stone=add(scene,sphereGeo,material(i%2?0x65776a:0x52695c),x,-3.45,z);
    stone.scale.set(s*1.8,s*.55,s);
  }
  const trees=[];
  for(let i=0;i<64;i++){
    const row=Math.floor(i/8),col=i%8;
    const x=(col-3.5)*4.5+(row%2)*1.7;
    const z=8-row*9;
    const h=5.5+((i*7)%7)*.55, radius=1.15+((i*11)%5)*.18;
    const tree=group(scene,x,-3.7,z);
    add(tree,new THREE.CylinderGeometry(.16,.34,h,10),bark,0,h/2,0);
    const crown=group(tree,0,h*.77,0);
    for(let j=0;j<5;j++){
      const angle=j*2.4+i*.31;
      const puff=add(crown,sphereGeo,leafMats[(i+j)%leafMats.length],
        Math.cos(angle)*radius*.45,(j%2)*.45,Math.sin(angle)*radius*.45);
      puff.scale.set(radius*(.75+(j%3)*.12),radius*(.85+(j%2)*.18),radius*.78);
    }
    trees.push({crown,phase:i*.7});
  }
  // Foreground ferns frame the moving camera and create strong parallax.
  const fernMat=material(0x47734b);
  for(let i=0;i<14;i++){
    const x=(i%2?1:-1)*(5.5+(i%4)*.5),z=5-Math.floor(i/2)*1.4;
    const fern=group(scene,x,-3.4,z);
    for(let j=0;j<7;j++){
      const blade=add(fern,new THREE.ConeGeometry(.12,1.5,5),fernMat,
        Math.cos(j*.9)*.48,.55,Math.sin(j*.9)*.48);
      blade.rotation.z=Math.cos(j*.9)*.75; blade.rotation.x=Math.sin(j*.9)*.45;
    }
  }
  // Sun shafts are translucent layered cones, not flat graphic streaks.
  for(let i=0;i<5;i++){
    const beam=add(scene,new THREE.CylinderGeometry(.15,2.1,24,16,1,true),
      new THREE.MeshBasicMaterial({color:0xffe8b4,transparent:true,opacity:.055,depthWrite:false,side:THREE.DoubleSide}),
      -9+i*4.5,7,-20-i*3);
    beam.rotation.z=.24; beam.rotation.x=-.12;
  }
  camera.position.set(0,2.0,25); camera.lookAt(0,1,-22);
  setText(brief.learning_objective || "A WORLD IN LAYERS",
    brief.narration?.text || "Foreground foliage, trees and a distant mountain ridge create depth.");
  update=t=>{
    camera.position.x=1.6*Math.sin(t*.22);
    camera.position.z=25-t*.45;
    camera.position.y=2.0+.22*Math.sin(t*.5);
    camera.lookAt(.4*Math.sin(t*.18),.5,-22);
    trees.forEach(({crown,phase})=>{crown.rotation.z=.035*Math.sin(t*1.7+phase);crown.rotation.x=.025*Math.cos(t*1.3+phase)});
  };
} else {
  scene.background=new THREE.Color(0x101b29);
  scene.fog=new THREE.Fog(0x101b29,30,90);
  const steel=material(0x93a8b5,.28,.78), dark=material(0x263747,.48,.65);
  const pistonMat=material(0xc4d0d5,.24,.82), gold=material(0xe8ad48,.32,.68);
  const red=material(0xc64d42,.38,.5), blue=material(0x3995c5,.35,.45);
  // Transparent cutaway block exposes cylinder, piston and ports.
  const block=add(scene,new THREE.BoxGeometry(6.2,8.1,1.25),
    new THREE.MeshStandardMaterial({color:0x405565,metalness:.45,roughness:.38,transparent:true,opacity:.32}),0,.5,-.9);
  const liner=add(scene,new THREE.CylinderGeometry(1.48,1.48,6.1,64,1,true),steel,0,1.2,.25);
  const bore=add(scene,new THREE.CylinderGeometry(1.3,1.3,5.9,48,1,true),
    new THREE.MeshBasicMaterial({color:0x0b1420,side:THREE.DoubleSide}),0,1.2,.3);
  const piston=group(scene,0,-.45,.65);
  add(piston,new THREE.CylinderGeometry(1.25,1.25,.72,48),pistonMat,0,0,0);
  add(piston,new THREE.TorusGeometry(1.22,.055,10,48),dark,0,.22,0);
  add(piston,new THREE.TorusGeometry(1.22,.055,10,48),dark,0,.05,0);
  // Crankshaft and connecting rod share a true slider-crank geometry.
  const crankCenter=new THREE.Vector3(0,-3.25,.7), crankRadius=1.05, rodLength=3.35;
  const crankGroup=group(scene,crankCenter.x,crankCenter.y,crankCenter.z);
  const shaft=add(crankGroup,new THREE.CylinderGeometry(.32,.32,4.8,32),gold);
  shaft.rotation.z=Math.PI/2;
  const web1=add(crankGroup,new THREE.CylinderGeometry(.13,.13,1.5,20),gold,0,0,0);
  web1.rotation.x=Math.PI/2;
  const pin=add(crankGroup,new THREE.SphereGeometry(.23,24,16),red,0,crankRadius,0);
  const flywheel=add(crankGroup,new THREE.TorusGeometry(1.45,.14,18,64),gold,0,0,-.5);
  flywheel.rotation.y=Math.PI/2;
  const rod=add(scene,new THREE.CylinderGeometry(.17,.22,rodLength,24),steel);
  const bigEnd=add(scene,new THREE.TorusGeometry(.32,.09,12,32),gold);
  const smallEnd=add(scene,new THREE.TorusGeometry(.24,.075,12,32),gold);
  const valveGroup=group(scene,0,0,.45);
  const intakeValve=add(valveGroup,new THREE.CylinderGeometry(.09,.09,.75,16),blue,-.72,4.65,0);
  const exhaustValve=add(valveGroup,new THREE.CylinderGeometry(.09,.09,.75,16),red,.72,4.65,0);
  add(valveGroup,new THREE.CylinderGeometry(.55,.55,.18,32),dark,-.72,5.04,0);
  add(valveGroup,new THREE.CylinderGeometry(.55,.55,.18,32),dark,.72,5.04,0);
  const intakePort=add(scene,new THREE.CylinderGeometry(.35,.35,1.6,24),blue,-1.4,5.1,.2);
  intakePort.rotation.z=Math.PI/2;
  const exhaustPort=add(scene,new THREE.CylinderGeometry(.35,.35,1.6,24),red,1.4,5.1,.2);
  exhaustPort.rotation.z=Math.PI/2;
  const flame=add(scene,new THREE.SphereGeometry(.62,24,16),
    new THREE.MeshBasicMaterial({color:0xffa52f,transparent:true,opacity:.0}),0,3.8,.7);
  const glow=new THREE.PointLight(0xff7a24,0,8); glow.position.set(0,3.7,1.5); scene.add(glow);
  const flowMat=(c)=>new THREE.MeshBasicMaterial({color:c,transparent:true,opacity:.0});
  const flowIn=add(scene,new THREE.ConeGeometry(.28,.8,16),flowMat(0x58c9ff),-.72,4.1,.9);
  const flowOut=add(scene,new THREE.ConeGeometry(.28,.8,16),flowMat(0xff775e),.72,4.1,.9);
  const phaseRing=add(scene,new THREE.TorusGeometry(2.0,.035,8,80),material(0x5e7181,.5,.4),0,1.2,-.4);
  camera.position.set(9,5,16); camera.lookAt(0,.2,0);
  setText(brief.learning_objective || "FOUR-STROKE ENGINE",
    brief.narration?.text || "One complete cycle: intake · compression · power · exhaust");
  update=t=>{
    // Slider-crank geometry: fixed crank radius and connecting-rod length.
    // Start at TDC; one four-stroke cycle takes two crank revolutions.
    const theta=(t/10)*Math.PI*4+Math.PI/2;
    const crankX=crankRadius*Math.cos(theta), crankY=crankRadius*Math.sin(theta);
    const sliderY=crankCenter.y+crankY+Math.sqrt(rodLength*rodLength-crankX*crankX);
    const crankPin=new THREE.Vector3(crankX,crankY,crankCenter.z);
    const pistonPin=new THREE.Vector3(0,sliderY,crankCenter.z);
    piston.position.y=sliderY+.25;
    rod.position.copy(crankPin).add(pistonPin).multiplyScalar(.5);
    const delta=new THREE.Vector3().subVectors(pistonPin,crankPin);
    // Keep the connecting rod at its designed length; only orient it.
    rod.scale.y=1;
    rod.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),delta.clone().normalize());
    bigEnd.position.copy(crankPin); smallEnd.position.copy(pistonPin);
    // The pin is authored on local +Y, so offset the group angle by -90 degrees.
    crankGroup.rotation.z=theta-Math.PI/2;
    const deg=((theta-Math.PI/2)%(Math.PI*4)+Math.PI*4)%(Math.PI*4);
    const stroke= Math.floor(deg/Math.PI);
    const local=(deg%Math.PI)/Math.PI;
    const intakeOpen=stroke===0, exhaustOpen=stroke===3;
    intakeValve.position.y=4.65+(intakeOpen ? 0.42 : 0);
    exhaustValve.position.y=4.65+(exhaustOpen ? 0.42 : 0);
    flame.material.opacity=stroke===2?(.35+.55*Math.sin(local*Math.PI)):0;
    glow.intensity=stroke===2?2.2*Math.sin(local*Math.PI):0;
    flowIn.material.opacity=intakeOpen ? 0.7 : 0;
    flowOut.material.opacity=exhaustOpen ? 0.7 : 0;
    flowIn.position.y=4.25-.6*local;
    flowOut.position.y=4.25+.6*local;
    phaseRing.material.color.set(stroke===0?0x48bce8:stroke===1?0xe4bd58:stroke===2?0xff7747:0xd47a62);
    camera.position.x=9+.35*Math.sin(t*.25);
    camera.lookAt(0,.15,0);
  };
}

window.renderAt=t=>{ update(t); renderer.render(scene,camera); };
window.renderAt(0);
const gl=renderer.getContext();
const debugInfo=gl.getExtension("WEBGL_debug_renderer_info");
window.motionDiagnostics={
  webgl_version:gl.getParameter(gl.VERSION),
  shading_language:gl.getParameter(gl.SHADING_LANGUAGE_VERSION),
  renderer:debugInfo?gl.getParameter(debugInfo.UNMASKED_RENDERER_WEBGL):"unavailable",
  vendor:debugInfo?gl.getParameter(debugInfo.UNMASKED_VENDOR_WEBGL):"unavailable",
  antialias:gl.getContextAttributes()?.antialias??null,
  max_texture_size:gl.getParameter(gl.MAX_TEXTURE_SIZE)
};

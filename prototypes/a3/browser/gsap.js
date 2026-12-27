import { gsap } from "/node_modules/gsap/index.js";
const q=new URLSearchParams(location.search),kind=q.get("scene")||"mountain",brief=JSON.parse(q.get("brief")||"null");
const ids={mountain:"a3-mountain-climb",forest:"a3-cinematic-environment",engine:"a3-four-stroke-engine"};
if(!brief||brief.scene_id!==ids[kind]||brief.fps!==30||brief.duration_frames!==300)throw Error("Invalid canonical A3 brief");
const svg=document.querySelector("#stage"),NS="http://www.w3.org/2000/svg";
function el(tag,attrs={},parent=svg){const n=document.createElementNS(NS,tag);for(const [k,v] of Object.entries(attrs))n.setAttribute(k,v);parent.appendChild(n);return n}
function txt(x,y,value,size=28,fill="#fff"){const n=el("text",{x,y,"font-size":size,fill,"font-weight":"700"});n.textContent=value;return n}
el("rect",{width:720,height:1280,fill:kind==="mountain"?"#8fb4ca":kind==="forest"?"#9bb9c0":"#101d2c"});
txt(48,90,String(brief.learning_objective||kind.toUpperCase()).slice(0,52),30);
txt(48,132,String(brief.narration?.text||"").slice(0,72),16,"#e6edf0");
const timeline=gsap.timeline({paused:true,defaults:{ease:"none"}});
if(kind==="mountain"){
 el("path",{d:"M0 850 L150 340 300 700 470 230 720 780 V1280 H0Z",fill:"#506b78"});
 el("path",{d:"M350 570 L470 230 590 590 510 530 470 570Z",fill:"#e5eeee"});
 el("path",{d:"M0 960 L220 760 440 900 720 740 V1280 H0Z",fill:"#53665e"});
 el("path",{d:"M80 1120 L230 970 390 850 560 690",stroke:"#d7b98c","stroke-width":16,fill:"none"});
 const g=el("g",{transform:"translate(250 870)"});el("circle",{cx:0,cy:-62,r:22,fill:"#c98b68"},g);el("rect",{x:-29,y:-40,width:58,height:90,rx:14,fill:"#d65b37"},g);el("path",{d:"M-18 45 L-52 125 M18 45 L50 120 M-25 -15 L-75 -75 M25 -15 L70 -80",stroke:"#263b52","stroke-width":22,"stroke-linecap":"round",fill:"none"},g);
 timeline.to(g,{y:-105,rotation:4,duration:10},0).to(g,{x:28,duration:10},0);
}else if(kind==="forest"){
 el("path",{d:"M0 760 L120 400 260 660 420 300 580 620 720 370 V900 H0Z",fill:"#718d91"});el("rect",{x:0,y:800,width:720,height:480,fill:"#304e3c"});
 for(let i=0;i<28;i++){const x=(i*97)%760-20,depth=i%4,y=820-depth*55,h=250+depth*45,tree=el("g",{transform:"translate("+x+" "+y+")"});el("path",{d:"M0 0 L0 "+(-h),stroke:"#594535","stroke-width":14-depth*2},tree);for(let j=0;j<3;j++)el("circle",{cx:Math.sin(i+j)*25,cy:-h+j*42,r:70-depth*7,fill:["#244b3d","#35634a","#547956"][(i+j)%3]},tree);timeline.to(tree,{rotation:i%2?2:-2,duration:2.3,repeat:3,yoyo:true},(i%7)*.08)}
 const mist=el("rect",{x:0,y:500,width:720,height:250,fill:"#d4e1dc",opacity:.1});timeline.to(mist,{opacity:.28,duration:5,yoyo:true,repeat:1},0);
}else{
 el("rect",{x:185,y:260,width:350,height:650,rx:30,fill:"#263e51",stroke:"#91a8b5","stroke-width":10});
 const piston=el("rect",{x:250,y:420,width:220,height:90,fill:"#c4d0d5",stroke:"#243747","stroke-width":8});
 const rod=el("path",{d:"M360 510 L360 1020",stroke:"#e8ad48","stroke-width":24});
 el("circle",{cx:360,cy:1050,r:100,fill:"none",stroke:"#e8ad48","stroke-width":20});
 const labels=["INTAKE","COMPRESSION","POWER","EXHAUST"],colors=["#48bce8","#e4bd58","#ff7747","#d47a62"];
 labels.forEach((label,i)=>{const l=txt(360,190,label,36,colors[i]);l.setAttribute("text-anchor","middle");l.setAttribute("opacity","0");timeline.to(l,{opacity:1,duration:.01},i*2.5).to(l,{opacity:0,duration:.01},i*2.5+2.49)});
 timeline.to(piston,{y:340,duration:2.5},0).to(piston,{y:0,duration:2.5},2.5).to(piston,{y:340,duration:2.5},5).to(piston,{y:0,duration:2.5},7.5);
 timeline.to(rod,{attr:{d:"M360 430 L360 1020"},duration:2.5},0).to(rod,{attr:{d:"M360 510 L360 1020"},duration:2.5},2.5).to(rod,{attr:{d:"M360 430 L360 1020"},duration:2.5},5).to(rod,{attr:{d:"M360 510 L360 1020"},duration:2.5},7.5);
}
window.motionTimeline=timeline;window.renderAt=t=>timeline.time(Math.max(0,Math.min(10,t)),false);window.renderAt(0);

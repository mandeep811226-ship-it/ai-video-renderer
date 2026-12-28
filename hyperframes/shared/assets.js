/* MOTION local inline-SVG asset loader. All motion is authored on the caller's paused GSAP timeline. */
(function(global){
"use strict";
const catalogUrl="assets/catalog.json";
const prefixFor=()=> "motionAsset"+(++global.MotionAssets._instance);
function required(condition,message){if(!condition)throw new Error(message);}
function rewriteIds(svg,prefix){
 const map=new Map();
 svg.querySelectorAll("[id]").forEach(node=>{const old=node.id,next=prefix+"_"+old;map.set(old,next);node.id=next;});
 const all=[svg,...svg.querySelectorAll("*")];
 all.forEach(node=>Array.from(node.attributes||[]).forEach(attr=>{
   let value=attr.value;
   for(const [old,next] of map){value=value.replaceAll("url(#"+old+")","url(#"+next+")");if(value==="#"+old)value="#"+next;}
   if((attr.name==="href"||attr.name==="xlink:href")&&value.startsWith("#")&&map.has(value.slice(1)))value="#"+map.get(value.slice(1));
   if(value!==attr.value)node.setAttribute(attr.name,value);
 }));
}
function finite(v,n){return Number.isFinite(Number(v))?Number(v):n;}
function animate(tl,asset,action,start,duration){
 const get=id=>asset.querySelector("#"+asset.dataset.prefix+"_"+id);
 const part=id=>{const n=get(id);required(n,"Asset action '"+action+"' requires missing part '"+id+"'");return n;};
 const repeat=Math.max(0,Math.floor(duration/0.8)-1);
 const add=(target,from,to,at=start,cycle=duration)=>tl.fromTo(target,from,{...to,duration:cycle,ease:"none"},at);
 switch(action){
 case "static": break;
 case "idle":
   add(part("leftArm"),{rotation:0},{rotation:4,repeat:Math.max(0,Math.floor(duration/1)-1),yoyo:true},start,1);
   add(part("rightArm"),{rotation:0},{rotation:-4,repeat:Math.max(0,Math.floor(duration/1)-1),yoyo:true},start,1);
   break;
 case "walk": {
   const cycle=0.8, stepLength=50.1, swing=16;
   const limb=(id,phase,amplitude)=> {
     const node=part(id);
     // Each articulated SVG group is translated to its anatomical joint:
     // arms at shoulder, legs at hip. Rotate around that local (0,0) origin.
     const pivots={leftLeg:"65 136",rightLeg:"95 136",leftArm:"50 72",rightArm:"110 72"};
     gsap.set(node,{svgOrigin:pivots[id]});
     const offset=phase?cycle/2:0;
     tl.fromTo(node,{rotation:amplitude*Math.sin((offset/cycle)*Math.PI*2)},
       {keyframes:[
         {rotation:amplitude*Math.sin(((offset+cycle*.25)/cycle)*Math.PI*2)},
         {rotation:amplitude*Math.sin(((offset+cycle*.5)/cycle)*Math.PI*2)},
         {rotation:amplitude*Math.sin(((offset+cycle*.75)/cycle)*Math.PI*2)},
         {rotation:amplitude*Math.sin(((offset+cycle)/cycle)*Math.PI*2)}
       ],duration:cycle,ease:"none",repeat:Math.max(0,Math.ceil(duration/cycle)-1)},start);
   };
   limb("leftLeg",0,swing);
   limb("rightLeg",1,swing);
   limb("leftArm",1,-swing*.78);
   limb("rightArm",0,-swing*.78);
   // The character advances exactly one stepLength per gait cycle.
   // Scene travel must use the same ratio: distance = duration / cycle * stepLength.
   const travel=duration/cycle*stepLength;
   tl.fromTo(asset,{y:0},{y:-4,duration:cycle/2,ease:"sine.inOut",yoyo:true,repeat:Math.max(0,Math.ceil(duration/cycle)*2-1)},start);
   asset.dataset.walkCycle=String(cycle);
   asset.dataset.walkStepLength=String(stepLength);
   asset.dataset.walkDistance=String(travel);
   break;
 }
 case "fly":
   add(part("wing"),{rotation:-20},{rotation:28,repeat:Math.max(0,Math.floor(duration/0.45)-1),yoyo:true},start,0.45);
   tl.fromTo(asset,{y:0},{y:-Math.min(24,asset.clientHeight*.15),duration:duration/2,ease:"sine.inOut",yoyo:true,repeat:1},start);
   break;
 case "sway":
   add(part("canopy"),{rotation:-4},{rotation:4,repeat:Math.max(0,Math.floor(duration/2)-1),yoyo:true},start,2);
   break;
 case "drift":
   tl.fromTo(asset,{x:0},{x:Math.min(90,duration*9),duration,ease:"none"},start);
   break;
 case "glow":
   add(part("rays"),{rotation:0,scale:1},{rotation:18,scale:1.08,repeat:Math.max(0,Math.floor(duration/2)-1),yoyo:true},start,2);
   break;
 case "draw":
   {const shaft=part("shaft");const length=Number(shaft.getAttribute("x2"))-Number(shaft.getAttribute("x1"));tl.fromTo(shaft,{attr:{"stroke-dasharray":length,"stroke-dashoffset":length}},{attr:{"stroke-dasharray":length,"stroke-dashoffset":0},duration,ease:"none"},start);tl.fromTo(asset,{autoAlpha:1},{autoAlpha:1,duration},start);}
   break;
 case "appear":
   tl.fromTo(asset,{autoAlpha:0,scale:.88},{autoAlpha:1,scale:1,duration:Math.min(.45,duration),ease:"back.out(1.5)"},start);
   break;
 default: throw new Error("Unsupported action '"+action+"' for asset '"+asset.dataset.assetName+"'");
 }
}
async function add(timeline,options){
 const {name,x=0,y=0,size=100,facing="right",action="idle",start=0,duration=1,container=document.body,preview=false}=options||{};
 required(timeline&&typeof timeline.add==="function","A GSAP timeline is required.");
 required(typeof name==="string"&&name,"Asset name is required.");
 const response=await fetch(catalogUrl);required(response.ok,"Cannot load local asset catalog: "+catalogUrl);
 const catalog=await response.json(),entry=catalog.assets.find(a=>a.name===name);
 required(entry,"Asset '"+name+"' is missing from catalog.");
 required(preview===true||entry.approved===true, "Asset "+name+" is not approved for production use.");
 required(Array.isArray(entry.actions)&&entry.actions.includes(action),"Action "+action+" is not catalogued for asset "+name+".");
 const path="assets/"+entry.category+"/"+name+".svg";
 const svgResponse=await fetch(path);required(svgResponse.ok,"Asset '"+name+"' is missing at "+path);
 const markup=await svgResponse.text(),parsed=new DOMParser().parseFromString(markup,"image/svg+xml");
 required(!parsed.querySelector("parsererror"),"Invalid SVG for asset '"+name+"'.");
 const svg=parsed.documentElement;required(svg.localName==="svg","Asset '"+name+"' is not an SVG root.");
 const prefix=prefixFor();rewriteIds(svg,prefix);
 const view=svg.viewBox.baseVal;required(view&&view.width>0&&view.height>0,"Asset '"+name+"' has no valid viewBox.");
 const wrapper=document.createElement("div");wrapper.dataset.assetName=name;wrapper.dataset.prefix=prefix;wrapper.style.cssText="position:absolute;left:"+finite(x,0)+"px;top:"+finite(y,0)+"px;width:"+finite(size,100)+"px;pointer-events:none;transform-origin:center center;";
 wrapper.style.height=(finite(size,100)*view.height/view.width)+"px";
 svg.dataset.prefix=prefix;svg.dataset.assetName=name;svg.setAttribute("width","100%");svg.setAttribute("height","100%");svg.style.overflow="visible";
 wrapper.appendChild(document.importNode(svg,true));container.appendChild(wrapper);
 wrapper.dataset.prefix=prefix;wrapper.dataset.assetName=name;
 if(facing==="left")wrapper.style.transform="scaleX(-1)";else required(facing==="right","Asset facing must be 'left' or 'right'.");
 const actual=wrapper.querySelector("svg");actual.dataset.prefix=prefix;
 if(entry.approved===true)wrapper.dataset.approved="true";else wrapper.dataset.approved="false";
 if(action==="idle"){
   ["leftArm","rightArm"].forEach(id=>{const n=wrapper.querySelector("#"+prefix+"_"+id);if(n)gsap.set(n,{svgOrigin:id==="leftArm"?"50 72":"110 72"});});
 }
 if(action==="sway")gsap.set(wrapper.querySelector("#"+prefix+"_canopy"),{transformOrigin:"50% 100%"});
 if(action==="fly")gsap.set(wrapper.querySelector("#"+prefix+"_wing"),{transformOrigin:"10% 80%"});
 animate(timeline,wrapper,action,finite(start,0),Math.max(.001,finite(duration,1)));
 return wrapper;
}
global.MotionAssets={_instance:0,add,load:async function(items,timeline,container){return Promise.all(items.map(item=>add(timeline,{...item,container:container||document.body})));}};
})(window);

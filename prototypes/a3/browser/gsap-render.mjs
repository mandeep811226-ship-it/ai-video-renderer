import { chromium } from "playwright";
import { spawn } from "node:child_process";
import { mkdir,rm,readFile,writeFile,stat } from "node:fs/promises";
import { join,resolve } from "node:path";
import { performance } from "node:perf_hooks";
import os from "node:os";
import { createServer } from "node:http";
const root=resolve(new URL(".",import.meta.url).pathname),out=join(root,"output-gsap");
const scenes=[["mountain","../../../benchmarks/a3/scene_mountain_climb.json"],["forest","../../../benchmarks/a3/scene_cinematic_environment.json"],["engine","../../../benchmarks/a3/scene_four_stroke_engine.json"]];
const fps=30,frames=300,width=720,height=1280;
await rm(out,{recursive:true,force:true});await mkdir(out,{recursive:true});
const server=createServer(async(req,res)=>{try{const p=new URL(req.url,"http://localhost").pathname,file=resolve(root,"."+p);if(!file.startsWith(root))throw Error();const data=await readFile(file);res.writeHead(200,{"content-type":p.endsWith(".js")?"text/javascript":p.endsWith(".html")?"text/html":"application/octet-stream"});res.end(data)}catch{res.writeHead(404);res.end()}});
await new Promise(r=>server.listen(4174,"127.0.0.1",r));const browser=await chromium.launch({headless:true,args:["--no-sandbox","--disable-dev-shm-usage"]}),runs=[];
try{for(const [scene,briefPath] of scenes)for(const repetition of ["warmup","run-1","run-2","run-3"]){
 const brief=JSON.parse(await readFile(join(root,briefPath),"utf8"));if(brief.fps!==fps||brief.duration_frames!==frames)throw Error(scene+": canonical timing mismatch");
 const page=await browser.newPage({viewport:{width,height},deviceScaleFactor:1});const pageErrors=[];page.on("pageerror",e=>pageErrors.push(e.stack||e.message));page.on("console",m=>{if(m.type()==="error")pageErrors.push(m.text())});page.on("requestfailed",r=>pageErrors.push("REQUEST "+r.url()+" "+r.failure()?.errorText));page.on("response",r=>{if(r.status()>=400)pageErrors.push("HTTP "+r.status()+" "+r.url())});
 await page.goto("http://127.0.0.1:4174/gsap.html?scene="+scene+"&brief="+encodeURIComponent(JSON.stringify(brief)),{waitUntil:"networkidle"});
 try{await page.waitForFunction(()=>typeof window.renderAt==="function"&&typeof window.motionTimeline?.time==="function",null,{timeout:15000})}catch(e){const state=await page.evaluate(()=>({readyState:document.readyState,script:[...document.scripts].map(s=>s.src),renderAt:typeof window.renderAt,timeline:typeof window.motionTimeline,body:document.body?.innerText}));throw Error("GSAP page failed to initialise for "+scene+": "+pageErrors.join("\\n")+"; state="+JSON.stringify(state)+"; "+e.message)}
 const dir=join(out,scene);await mkdir(dir,{recursive:true});const start=performance.now();
 for(let i=0;i<frames;i++){await page.evaluate(t=>window.renderAt(t),i/fps);await page.locator("#stage").screenshot({path:join(dir,"frame-"+String(i).padStart(4,"0")+".png")})}
 const capture=(performance.now()-start)/1000,mp4=join(out,"gsap-"+scene+"-"+repetition+".mp4"),enc=performance.now();
 await new Promise((resolve,reject)=>{const p=spawn("ffmpeg",["-hide_banner","-loglevel","error","-y","-framerate",String(fps),"-i",join(dir,"frame-%04d.png"),"-frames:v",String(frames),"-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",mp4],{stdio:"inherit"});p.on("error",reject);p.on("exit",c=>c===0?resolve():reject(Error("ffmpeg exit "+c)))});
 const encode=(performance.now()-enc)/1000,bytes=(await stat(mp4)).size;
 if(repetition!=="warmup")runs.push({candidate:"hyperframes_gsap",scene,repetition,frames,fps,width,height,capture_wall_seconds:+capture.toFixed(3),encode_wall_seconds:+encode.toFixed(3),output_bytes:bytes,node_rss_bytes:process.memoryUsage().rss,platform:os.platform(),arch:os.arch()});
 await page.close();await rm(dir,{recursive:true,force:true});if(repetition==="warmup")await rm(mp4,{force:true});
}}finally{await browser.close();server.close()}
await writeFile(join(out,"gsap-benchmark.json"),JSON.stringify({candidate:"hyperframes_gsap",runs},null,2));console.log(JSON.stringify(runs,null,2));

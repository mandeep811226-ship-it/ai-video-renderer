import { chromium } from "playwright";
import { spawn } from "node:child_process";
import { mkdir, rm, writeFile, readFile, stat } from "node:fs/promises";
import { createServer } from "node:http";
import { extname, join, normalize } from "node:path";
import { performance } from "node:perf_hooks";
import os from "node:os";
const root = new URL(".", import.meta.url).pathname;
const out = join(root, "output"), scenes = ["mountain","forest","engine"];
const fps=30, frames=300, width=720, height=1280;
await rm(out,{recursive:true,force:true}); await mkdir(out,{recursive:true});
const mime={".html":"text/html",".js":"text/javascript",".json":"application/json"};
const server=createServer(async(req,res)=>{try{const p=decodeURIComponent(new URL(req.url,"http://localhost").pathname);const file=normalize(join(root,p==="/"?"index.html":p));if(!file.startsWith(root))throw Error("path");const body=await readFile(file);res.writeHead(200,{"content-type":mime[extname(file)]||"application/octet-stream"});res.end(body)}catch{res.writeHead(404);res.end("not found")}});
await new Promise(r=>server.listen(4173,"127.0.0.1",r));
const browser=await chromium.launch({headless:true,args:["--no-sandbox","--disable-dev-shm-usage"]}),results=[];
try{for(const scene of scenes){const page=await browser.newPage({viewport:{width,height},deviceScaleFactor:1});await page.goto("http://127.0.0.1:4173/?scene="+scene,{waitUntil:"networkidle"});await page.waitForFunction(()=>typeof window.renderAt==="function");const dir=join(out,scene);await mkdir(dir,{recursive:true});const times=[];
for(let i=0;i<frames;i++){const t=i/fps,start=performance.now();await page.evaluate(t=>window.renderAt(t),t);await page.locator("canvas").screenshot({path:join(dir,"frame-"+String(i).padStart(4,"0")+".png")});times.push(performance.now()-start)}
const enc=performance.now(),mp4=join(out,"threejs-"+scene+".mp4");await new Promise((resolve,reject)=>{const p=spawn("ffmpeg",["-hide_banner","-loglevel","error","-y","-framerate",String(fps),"-i",join(dir,"frame-%04d.png"),"-frames:v",String(frames),"-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p",mp4],{stdio:"inherit"});p.on("error",reject);p.on("exit",c=>c===0?resolve():reject(Error("ffmpeg exit "+c)))});
const f=await stat(mp4),sorted=[...times].sort((a,b)=>a-b);results.push({candidate:"threejs",scene,frames,fps,width,height,render_capture_wall_seconds:Number((times.reduce((a,b)=>a+b,0)/1000).toFixed(3)),mean_frame_capture_ms:Number((times.reduce((a,b)=>a+b,0)/times.length).toFixed(2)),p95_frame_capture_ms:Number(sorted[Math.floor(times.length*.95)].toFixed(2)),encode_wall_seconds:Number(((performance.now()-enc)/1000).toFixed(3)),output_bytes:f.size,node_rss_bytes:process.memoryUsage().rss,platform:os.platform(),arch:os.arch()});await page.close();await rm(dir,{recursive:true,force:true})}}
finally{await browser.close();server.close()}
await writeFile(join(out,"threejs-benchmark.json"),JSON.stringify({candidate:"threejs",runs:results},null,2));console.log(JSON.stringify(results,null,2));

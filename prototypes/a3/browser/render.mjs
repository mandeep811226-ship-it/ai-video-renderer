import { chromium } from "playwright";
import { spawn } from "node:child_process";
import { mkdir, rm, writeFile, readFile, stat } from "node:fs/promises";
import { createServer } from "node:http";
import { extname, join, normalize } from "node:path";
import { performance } from "node:perf_hooks";
import os from "node:os";

const root = new URL(".", import.meta.url).pathname;
const out = join(root, "output"), scenes = [
  { kind: "mountain", brief: "../../../benchmarks/a3/scene_mountain_climb.json" },
  { kind: "forest", brief: "../../../benchmarks/a3/scene_cinematic_environment.json" },
  { kind: "engine", brief: "../../../benchmarks/a3/scene_four_stroke_engine.json" },
];
const fps = 30, frames = 300, width = 720, height = 1280, batchSize = 10;
const jpegQuality = 0.92;
await rm(out, { recursive: true, force: true });
await mkdir(out, { recursive: true });
const mime = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json" };
const server = createServer(async (req, res) => {
  try {
    const p = decodeURIComponent(new URL(req.url, "http://localhost").pathname);
    const file = normalize(join(root, p === "/" ? "index.html" : p));
    if (!file.startsWith(root)) throw Error("path");
    const body = await readFile(file);
    res.writeHead(200, { "content-type": mime[extname(file)] || "application/octet-stream" });
    res.end(body);
  } catch { res.writeHead(404); res.end("not found"); }
});
await new Promise(resolve => server.listen(4173, "127.0.0.1", resolve));
const browser = await chromium.launch({ headless: true, args: ["--no-sandbox", "--disable-dev-shm-usage"] });
const results = [];
try {
  for (const entry of scenes) {
    const scene = entry.kind;
    for (const repetition of ["warmup", "run-1", "run-2", "run-3"]) {
    const brief = JSON.parse(await readFile(join(root, entry.brief), "utf8"));
    if (brief.fps !== fps || brief.duration_frames !== frames)
      throw new Error(scene + ": canonical brief timing does not match benchmark manifest");
    const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: 1 });
    const briefParam = encodeURIComponent(JSON.stringify(brief));
    console.log(`[A3] ${scene}: loading page and canonical brief`);
    await page.goto("http://127.0.0.1:4173/?scene=" + scene + "&brief=" + briefParam, { waitUntil: "networkidle", timeout: 30000 });
    await page.waitForFunction(() => typeof window.renderAt === "function");
    const dir = join(out, scene);
    await mkdir(dir, { recursive: true });
    console.log(`[A3] ${scene}: starting ${frames} frames in batches of ${batchSize}`);
    const captureStarted = performance.now();
    const renderSamples = [], jpegEncodeSamples = [];
    const diagnostics = await page.evaluate(() => window.motionDiagnostics || {});
    for (let start = 0; start < frames; start += batchSize) {
      const batch = await page.evaluate(async ({ fps, start, frames, batchSize, jpegQuality }) => {
        const canvas = document.querySelector("canvas");
        if (!canvas) throw new Error("Three.js canvas not found");
        const output = [], renderMs = [], jpegEncodeMs = [];
        for (let i = start; i < Math.min(start + batchSize, frames); i++) {
          const t0 = performance.now();
          window.renderAt(i / fps);
          renderMs.push(performance.now() - t0);
          const t1 = performance.now();
          const blob = await new Promise((resolve, reject) =>
            canvas.toBlob(value => value ? resolve(value) : reject(new Error("canvas.toBlob returned null")), "image/jpeg", jpegQuality));
          jpegEncodeMs.push(performance.now() - t1);
          const bytes = new Uint8Array(await blob.arrayBuffer());
          let binary = "";
          for (let offset = 0; offset < bytes.length; offset += 0x8000)
            binary += String.fromCharCode(...bytes.subarray(offset, Math.min(offset + 0x8000, bytes.length)));
          output.push({ index: i, base64: btoa(binary) });
        }
        return { frames: output, renderMs, jpegEncodeMs };
      }, { fps, start, frames, batchSize, jpegQuality });
      console.log(`[A3] ${scene}: captured ${Math.min(start + batchSize, frames)}/${frames} frames`);
      renderSamples.push(...batch.renderMs);
      jpegEncodeSamples.push(...batch.jpegEncodeMs);
      for (const frame of batch.frames) {
        await writeFile(join(dir, "frame-" + String(frame.index).padStart(4, "0") + ".jpg"),
          Buffer.from(frame.base64, "base64"));
      }
    }
    const summary = values => {
      const sorted = [...values].sort((a,b)=>a-b);
      return { mean_ms: Number((values.reduce((a,b)=>a+b,0)/values.length).toFixed(2)),
        p95_ms: Number(sorted[Math.min(sorted.length-1, Math.floor(sorted.length*.95))].toFixed(2)) };
    };
    const captureWall = (performance.now() - captureStarted) / 1000;
    const encodeStarted = performance.now();
    const mp4 = join(out, "threejs-" + scene + "-" + repetition + ".mp4");
    await new Promise((resolve, reject) => {
      const p = spawn("ffmpeg", ["-hide_banner", "-loglevel", "error", "-y", "-framerate", String(fps),
        "-i", join(dir, "frame-%04d.jpg"), "-frames:v", String(frames), "-c:v", "libx264",
        "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", mp4], { stdio: "inherit" });
      p.on("error", reject);
      p.on("exit", code => code === 0 ? resolve() : reject(Error("ffmpeg exit " + code)));
    });
    const encodeWall = (performance.now() - encodeStarted) / 1000;
    const file = await stat(mp4);
    console.log(`[A3] ${scene}: encoded ${frames} frames; ${file.size} bytes in ${encodeWall.toFixed(2)}s`);
    if (repetition !== "warmup") results.push({ candidate: "threejs", scene, repetition, frames, fps, width, height,
      browser_capture_wall_seconds: Number(captureWall.toFixed(3)),
      frame_format: "jpeg", jpeg_quality: jpegQuality,
      browser_render: summary(renderSamples), jpeg_encode: summary(jpegEncodeSamples),
      encode_wall_seconds: Number(encodeWall.toFixed(3)), output_bytes: file.size,
      node_rss_bytes: process.memoryUsage().rss, browser: diagnostics,
      platform: os.platform(), arch: os.arch() });
    await page.close();
    await rm(dir, { recursive: true, force: true });
    if (repetition === "warmup") await rm(mp4, { force: true });
    console.log(`[A3] ${scene}: ${repetition} complete`);
    }
  }
} finally { await browser.close(); server.close(); }
await writeFile(join(out, "threejs-benchmark.json"),
  JSON.stringify({ candidate: "threejs", capture_pipeline: "browser-side render + bounded JPEG batches transferred to Node", runs: results }, null, 2));
console.log(JSON.stringify(results, null, 2));

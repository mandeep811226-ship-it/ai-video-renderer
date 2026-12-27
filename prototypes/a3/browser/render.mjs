import { chromium } from "playwright";
import { spawn } from "node:child_process";
import { mkdir, rm, writeFile, readFile, stat } from "node:fs/promises";
import { createServer } from "node:http";
import { extname, join, normalize } from "node:path";
import { performance } from "node:perf_hooks";
import os from "node:os";

const root = new URL(".", import.meta.url).pathname;
const out = join(root, "output"), scenes = ["mountain", "forest", "engine"];
const fps = 30, frames = 300, width = 720, height = 1280;
await rm(out, { recursive: true, force: true });
await mkdir(out, { recursive: true });

const mime = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json" };
const server = createServer(async (req, res) => {
  try {
    const url = new URL(req.url, "http://localhost");
    if (req.method === "POST" && url.pathname.startsWith("/frame/")) {
      const [, , scene, frameName] = url.pathname.split("/");
      if (!scenes.includes(scene) || !/^\d{4}\.png$/.test(frameName)) {
        res.writeHead(400); res.end("invalid frame path"); return;
      }
      const dir = join(out, scene);
      await mkdir(dir, { recursive: true });
      const chunks = [];
      let bytes = 0;
      for await (const chunk of req) {
        bytes += chunk.length;
        if (bytes > 8 * 1024 * 1024) throw new Error("frame exceeds 8 MiB");
        chunks.push(chunk);
      }
      if (!bytes) throw new Error("empty frame");
      await writeFile(join(dir, frameName), Buffer.concat(chunks));
      res.writeHead(204); res.end(); return;
    }
    const p = decodeURIComponent(url.pathname);
    const file = normalize(join(root, p === "/" ? "index.html" : p));
    if (!file.startsWith(root)) throw Error("path");
    const body = await readFile(file);
    res.writeHead(200, { "content-type": mime[extname(file)] || "application/octet-stream" });
    res.end(body);
  } catch (error) {
    res.writeHead(500); res.end(String(error));
  }
});
await new Promise(resolve => server.listen(4173, "127.0.0.1", resolve));

const browser = await chromium.launch({ headless: true, args: ["--no-sandbox", "--disable-dev-shm-usage"] });
const results = [];
try {
  for (const scene of scenes) {
    const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: 1 });
    await page.goto("http://127.0.0.1:4173/?scene=" + scene, { waitUntil: "networkidle" });
    await page.waitForFunction(() => typeof window.renderAt === "function");
    const captureStarted = performance.now();
    const capture = await page.evaluate(async ({ scene, fps, frames }) => {
      const canvas = document.querySelector("canvas");
      if (!canvas) throw new Error("Three.js canvas not found");
      const renderMs = [], pngEncodeMs = [], transferMs = [];
      const blobFromCanvas = () => new Promise((resolve, reject) => {
        canvas.toBlob(blob => blob ? resolve(blob) : reject(new Error("canvas.toBlob returned null")), "image/png");
      });
      for (let i = 0; i < frames; i++) {
        const frameStart = performance.now();
        window.renderAt(i / fps);
        renderMs.push(performance.now() - frameStart);
        const encodeStart = performance.now();
        const blob = await blobFromCanvas();
        pngEncodeMs.push(performance.now() - encodeStart);
        const transferStart = performance.now();
        const response = await fetch("/frame/" + scene + "/" + String(i).padStart(4, "0") + ".png", {
          method: "POST", headers: { "content-type": "image/png" }, body: blob
        });
        if (!response.ok) throw new Error("Frame upload failed: " + response.status);
        transferMs.push(performance.now() - transferStart);
      }
      const sorted = values => [...values].sort((a, b) => a - b);
      const summary = values => ({
        mean_ms: Number((values.reduce((a, b) => a + b, 0) / values.length).toFixed(2)),
        p95_ms: Number(sorted(values)[Math.floor(values.length * .95)].toFixed(2))
      });
      return { frames_written: frames, render: summary(renderMs), png_encode: summary(pngEncodeMs), local_transfer: summary(transferMs),
        diagnostics: window.motionDiagnostics || {} };
    }, { scene, fps, frames });
    const captureWall = (performance.now() - captureStarted) / 1000;
    const encodeStarted = performance.now();
    const mp4 = join(out, "threejs-" + scene + ".mp4");
    await new Promise((resolve, reject) => {
      const p = spawn("ffmpeg", ["-hide_banner", "-loglevel", "error", "-y", "-framerate", String(fps),
        "-i", join(out, scene, "frame-%04d.png"), "-frames:v", String(frames), "-c:v", "libx264",
        "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", mp4], { stdio: "inherit" });
      p.on("error", reject);
      p.on("exit", code => code === 0 ? resolve() : reject(Error("ffmpeg exit " + code)));
    });
    const encodeWall = (performance.now() - encodeStarted) / 1000;
    const file = await stat(mp4);
    results.push({ candidate: "threejs", scene, frames, fps, width, height,
      browser_capture_wall_seconds: Number(captureWall.toFixed(3)),
      browser_render: capture.render, png_encode: capture.png_encode, local_transfer: capture.local_transfer,
      encode_wall_seconds: Number(encodeWall.toFixed(3)), output_bytes: file.size,
      node_rss_bytes: process.memoryUsage().rss, browser: capture.diagnostics,
      platform: os.platform(), arch: os.arch() });
    await page.close();
    await rm(join(out, scene), { recursive: true, force: true });
  }
} finally {
  await browser.close();
  server.close();
}
await writeFile(join(out, "threejs-benchmark.json"), JSON.stringify({ candidate: "threejs", capture_pipeline: "browser-side deterministic render + canvas.toBlob + local HTTP frame sink", runs: results }, null, 2));
console.log(JSON.stringify(results, null, 2));

// render.mjs - the home page's car pictures, drawn from the car's scene (03-cad C11, D-670)
//
//   node 02-PROJECTS/03-cad/model/render.mjs [OUT_DIR]
//
// Loads 02-APP/app/public/design/00-CAR/scene.json and every glb it names with the app's own
// three.js (the same loader as render_check.mjs), hangs each part under its parent at its place,
// and rasterises two views - side (from the left, the front to the left) and threequarter (from
// ahead-left and above) - in software, no WebGL: each mesh in its material's colour, lit by a key
// and a fill, drawn at twice the size and averaged down so the edges are smooth, on a transparent
// background. Writes OUT_DIR/side.webp, OUT_DIR/threequarter.webp (1800 x 900, the home page's
// size) and OUT_DIR/views.json - each picture's camera as a matrix from the car's frame (mm) to the
// picture (D-421), which the Manual's car view uses to pin parts on it. OUT_DIR defaults to
// 02-APP/app/public/car/. WebP is written by cwebp, or Pillow if cwebp is missing; with neither,
// the PNGs are left beside them and the exit is 1.
// Exit 0 written; 1 a glb failed to load or no WebP encoder; 3 a crash.
// Owns no table (R6): it reads scene.json only.
import fs from "node:fs";
import path from "node:path";
import os from "node:os";
import zlib from "node:zlib";
import { execFileSync } from "node:child_process";
import { fileURLToPath, pathToFileURL } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, "..", "..", "..");
const APP = path.join(ROOT, "02-APP", "app");
const THREE = await import(pathToFileURL(path.join(APP, "node_modules", "three", "build", "three.module.js")).href);
const { GLTFLoader } = await import(pathToFileURL(path.join(APP, "node_modules", "three", "examples", "jsm", "loaders", "GLTFLoader.js")).href);
const DIR = path.join(APP, "public", "design", "00-CAR");
const OUT = process.argv[2] || path.join(APP, "public", "car");
const W = 1800, H = 900, SS = 2;            // the home page's size; drawn at twice and averaged down
const MARGIN = 0.05;                         // a twentieth of the picture clear round the car
const scene = JSON.parse(fs.readFileSync(path.join(DIR, "scene.json"), "utf8"));

// ----------------------------------------------------------------------------------- the scene --
const loader = new GLTFLoader();
const parse = (buf) => new Promise((res, rej) =>
  loader.parse(buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.byteLength), "", res, rej));
const root = new THREE.Group();
const objs = {};
let failed = 0;
for (const p of scene.parts) {
  const g = new THREE.Group();
  g.name = p.id;
  const d = THREE.MathUtils.degToRad;
  g.position.set(p.place.x, p.place.y, p.place.z);
  g.rotation.set(d(p.place.rx), d(p.place.ry), d(p.place.rz), "XYZ");
  if (p.glb) {
    try {
      g.add((await parse(fs.readFileSync(path.join(DIR, p.glb)))).scene);
    } catch (e) {
      console.error(`${p.id}: ${p.glb} failed to load: ${e.message || e}`);
      failed++;
    }
  }
  objs[p.id] = g;
}
for (const p of scene.parts) (p.parent && objs[p.parent] ? objs[p.parent] : root).add(objs[p.id]);
root.updateMatrixWorld(true);

// Every triangle once, in the car's frame, with its colour and how see-through it is.
const tris = [];
{
  const v = new THREE.Vector3();
  root.traverse((o) => {
    if (!o.isMesh) return;
    const mat = Array.isArray(o.material) ? o.material[0] : o.material;
    const col = mat?.color ? [mat.color.r, mat.color.g, mat.color.b] : [0.6, 0.6, 0.6];
    const alpha = mat ? (mat.transparent ? mat.opacity : 1) * (1 - (mat.transmission || 0) * 0.7) : 1;
    const metal = mat?.metalness ?? 0;
    const pos = o.geometry.attributes.position, idx = o.geometry.index;
    const n = idx ? idx.count : pos.count;
    for (let i = 0; i + 2 < n; i += 3) {
      const t = [];
      for (let k = 0; k < 3; k++) { v.fromBufferAttribute(pos, idx ? idx.getX(i + k) : i + k).applyMatrix4(o.matrixWorld); t.push([v.x, v.y, v.z]); }
      tris.push({ t, col, alpha, metal });
    }
  });
}
console.log(`loaded ${scene.parts.length} parts, ${tris.length} triangles, ${failed} failed`);

// ------------------------------------------------------------------------------------ the views --
// A view is three rows over the car's frame: screen right, screen up, towards the eye.
const norm = (a) => { const l = Math.hypot(...a); return a.map((x) => x / l); };
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
function viewFrom(eye) {           // eye: the direction from the car to the viewer; z is up
  const back = norm(eye);
  const right = norm(cross([0, 0, 1], back));
  const up = cross(back, right);
  return { right, up, back };
}
// The car's frame (render_check.mjs's views): the length along y with the front at +y, x across
// with the left at -x, z up - from the left with the front to the left is an eye on -x; the
// three-quarter is from ahead-left and above.
const VIEWS = {
  side: viewFrom([-1, 0, 0.06]),
  threequarter: viewFrom([-0.62, 0.72, 0.34]),
};
const LIGHTS = [{ dir: norm([-0.4, -0.5, 0.8]), k: 0.75 }, { dir: norm([0.6, 0.3, 0.4]), k: 0.25 }];

function draw(name, view) {
  const w = W * SS, h = H * SS;
  // fit: the car's projected extent, with the margin, centred
  let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity;
  for (const { t } of tris) for (const p of t) {
    const sx = dot(p, view.right), sy = dot(p, view.up);
    if (sx < x0) x0 = sx; if (sx > x1) x1 = sx; if (sy < y0) y0 = sy; if (sy > y1) y1 = sy;
  }
  const s = Math.min((w * (1 - 2 * MARGIN)) / (x1 - x0), (h * (1 - 2 * MARGIN)) / (y1 - y0));
  const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2;
  const toPx = (p) => [w / 2 + (dot(p, view.right) - cx) * s, h / 2 - (dot(p, view.up) - cy) * s, dot(p, view.back)];
  const rgba = new Float32Array(w * h * 4);
  const zb = new Float32Array(w * h).fill(-Infinity);
  // opaque first, then the see-through ones over them, far to near
  const order = [...tris].sort((a, b) => (a.alpha < 0.99) - (b.alpha < 0.99));
  const glass = [];
  for (const tri of order) {
    const q = tri.t.map(toPx);
    const e1 = tri.t[1].map((x, i) => x - tri.t[0][i]), e2 = tri.t[2].map((x, i) => x - tri.t[0][i]);
    let nrm = norm(cross(e1, e2));
    if (!isFinite(nrm[0])) continue;
    if (dot(nrm, view.back) < 0) nrm = nrm.map((x) => -x);
    let light = 0.22;
    for (const L of LIGHTS) light += L.k * Math.max(0, dot(nrm, L.dir));
    const spec = tri.metal > 0.3 ? Math.pow(Math.max(0, dot(nrm, norm(LIGHTS[0].dir.map((x, i) => x + view.back[i])))), 24) * 0.5 * tri.metal : 0;
    const c = tri.col.map((x) => Math.min(1, x * light + spec));
    if (tri.alpha < 0.99) { glass.push({ q, c, a: tri.alpha }); continue; }
    fill(q, (k, z) => {
      if (z <= zb[k]) return;
      zb[k] = z;
      rgba[k * 4] = c[0]; rgba[k * 4 + 1] = c[1]; rgba[k * 4 + 2] = c[2]; rgba[k * 4 + 3] = 1;
    });
  }
  glass.sort((a, b) => Math.min(...a.q.map((p) => p[2])) - Math.min(...b.q.map((p) => p[2])));
  for (const { q, c, a } of glass) fill(q, (k, z) => {
    if (z <= zb[k]) return;
    const oa = rgba[k * 4 + 3], na = a + oa * (1 - a);
    for (let i = 0; i < 3; i++) rgba[k * 4 + i] = na ? (c[i] * a + rgba[k * 4 + i] * oa * (1 - a)) / na : 0;
    rgba[k * 4 + 3] = na;
  });
  function fill(q, plot) {
    const minx = Math.max(0, Math.floor(Math.min(q[0][0], q[1][0], q[2][0]))), maxx = Math.min(w - 1, Math.ceil(Math.max(q[0][0], q[1][0], q[2][0])));
    const miny = Math.max(0, Math.floor(Math.min(q[0][1], q[1][1], q[2][1]))), maxy = Math.min(h - 1, Math.ceil(Math.max(q[0][1], q[1][1], q[2][1])));
    const den = (q[1][1] - q[2][1]) * (q[0][0] - q[2][0]) + (q[2][0] - q[1][0]) * (q[0][1] - q[2][1]);
    if (Math.abs(den) < 1e-9) return;
    for (let y = miny; y <= maxy; y++) for (let x = minx; x <= maxx; x++) {
      const px = x + 0.5, py = y + 0.5;
      const w0 = ((q[1][1] - q[2][1]) * (px - q[2][0]) + (q[2][0] - q[1][0]) * (py - q[2][1])) / den;
      const w1 = ((q[2][1] - q[0][1]) * (px - q[2][0]) + (q[0][0] - q[2][0]) * (py - q[2][1])) / den;
      const w2 = 1 - w0 - w1;
      if (w0 < 0 || w1 < 0 || w2 < 0) continue;
      plot(y * w + x, w0 * q[0][2] + w1 * q[1][2] + w2 * q[2][2]);
    }
  }
  // averaged down to the picture's size, premultiplied so the edges blend into transparency
  const out = Buffer.alloc(W * H * 4);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    let r = 0, g = 0, b = 0, a = 0;
    for (let j = 0; j < SS; j++) for (let i = 0; i < SS; i++) {
      const k = ((y * SS + j) * w + x * SS + i) * 4, al = rgba[k + 3];
      r += rgba[k] * al; g += rgba[k + 1] * al; b += rgba[k + 2] * al; a += al;
    }
    const o = (y * W + x) * 4;
    if (a > 0) { out[o] = srgb(r / a); out[o + 1] = srgb(g / a); out[o + 2] = srgb(b / a); }
    out[o + 3] = Math.round((a / (SS * SS)) * 255);
  }
  // the camera: clip = M [x y z 1], pixel x = (clip.x + 1) / 2 W, y = (1 - clip.y) / 2 H (D-421)
  const sp = s / SS;
  const rowX = [...view.right.map((v) => (2 * sp * v) / W), (-2 * sp * cx) / W];
  const rowY = [...view.up.map((v) => (2 * sp * v) / H), (-2 * sp * cy) / H];
  const matrix = [rowX, rowY, [...view.back.map((v) => v / 10000), 0], [0, 0, 0, 1]].map((r) => r.map((v) => +v.toPrecision(9)));
  return { name, png: pngRGBA(W, H, out), matrix };
}
const srgb = (v) => Math.round(255 * (v <= 0.0031308 ? 12.92 * v : 1.055 * Math.pow(v, 1 / 2.4) - 0.055));

function pngRGBA(w, h, data) {
  const table = []; for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; table[n] = c >>> 0; }
  const crc = (b) => { let x = 0xffffffff; for (const v of b) x = table[(x ^ v) & 0xff] ^ (x >>> 8); return (x ^ 0xffffffff) >>> 0; };
  const chunk = (type, d) => { const len = Buffer.alloc(4); len.writeUInt32BE(d.length);
    const td = Buffer.concat([Buffer.from(type), d]); const c = Buffer.alloc(4); c.writeUInt32BE(crc(td)); return Buffer.concat([len, td, c]); };
  const raw = Buffer.alloc((w * 4 + 1) * h);
  for (let y = 0; y < h; y++) { raw[y * (w * 4 + 1)] = 0; data.copy(raw, y * (w * 4 + 1) + 1, y * w * 4, (y + 1) * w * 4); }
  const ih = Buffer.alloc(13); ih.writeUInt32BE(w, 0); ih.writeUInt32BE(h, 4); ih[8] = 8; ih[9] = 6;
  return Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk("IHDR", ih), chunk("IDAT", zlib.deflateSync(raw)), chunk("IEND", Buffer.alloc(0))]);
}

function webp(png, dest) {
  const tmp = path.join(os.tmpdir(), `rx7-render-${process.pid}-${path.basename(dest)}.png`);
  fs.writeFileSync(tmp, png);
  const tries = [
    ["cwebp", ["-quiet", "-q", "88", "-alpha_q", "100", "-exact", tmp, "-o", dest]],
    ["/usr/bin/python3", ["-c", "import sys; from PIL import Image; Image.open(sys.argv[1]).save(sys.argv[2], 'WEBP', quality=88)", tmp, dest]],
    ["python3", ["-c", "import sys; from PIL import Image; Image.open(sys.argv[1]).save(sys.argv[2], 'WEBP', quality=88)", tmp, dest]],
  ];
  for (const [cmd, args] of tries) {
    try { execFileSync(cmd, args, { stdio: "ignore" }); fs.unlinkSync(tmp); return true; } catch { /* the next one */ }
  }
  fs.renameSync(tmp, dest.replace(/\.webp$/, ".png"));
  return false;
}

// ---------------------------------------------------------------------------------------- main --
fs.mkdirSync(OUT, { recursive: true });
const views = {};
let encoded = true;
for (const [name, view] of Object.entries(VIEWS)) {
  const r = draw(name, view);
  encoded = webp(r.png, path.join(OUT, `${name}.webp`)) && encoded;
  views[name] = { height: H, matrix: r.matrix, width: W };
  console.log(`drew ${name}`);
}
fs.writeFileSync(path.join(OUT, "views.json"), JSON.stringify({
  about: "clip = matrix @ [x, y, z, 1] for a point in mm (the car's frame, 02-PROJECTS/03-cad/model/README.md); pixel x = (clip.x / clip.w + 1) / 2 * width, y = (1 - clip.y / clip.w) / 2 * height (D-421); written by render.mjs (C11)",
  views,
}, null, 1) + "\n");
console.log(`wrote ${Object.keys(VIEWS).map((n) => n + ".webp").join(", ")} and views.json to ${OUT}`);
process.exit(failed || !encoded ? 1 : 0);

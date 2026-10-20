#!/usr/bin/env python3
"""du_fonts.py - the DU screen's typefaces (D-750, Y146): Inter (SIL Open Font License 1.1, the app's own, from
02-APP/app/node_modules/@fontsource-variable/inter) rasterised at the sizes the drive page uses, sixteen levels of
coverage a pixel, into display-unit/firmware/du/fonts.h - the firmware's, the simulator's and the tests' one copy.

The browser engine the app already carries (Playwright's Chromium) draws each glyph on a canvas; this script packs
what it reads into C arrays. Sizes are in the firmware's 1280 x 480 canvas (the concept's 1920 x 720 over 1.5).

    python3 tools/du_fonts.py          exit 0 written, 1 the browser failed, 3 Node or the app's packages missing

Owns no fact of the record.
"""
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DESIGN = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(DESIGN, "..", "..", ".."))
APP = os.path.join(ROOT, "02-APP", "app")
WOFF = os.path.join(APP, "node_modules", "@fontsource-variable", "inter", "files", "inter-latin-wght-normal.woff2")
OUT = os.path.join(DESIGN, "display-unit", "firmware", "du", "fonts.h")

UPPER = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
DIGITS = "0123456789"
# (C name, px, weight, the characters it carries, what it is for)
FONTS = [
    ("FONT_SPEED", 178, 200, DIGITS + "-", "the speed"),
    ("FONT_VAL30", 30, 300, DIGITS + ".-+ °NESWR", "the rpm, the heading, the G, the gauges' figures"),
    ("FONT_VAL26", 26, 300, DIGITS + ".-+ " + "NR", "the 2 x 2 grid's figures: gear, AFR, odometer, trip"),
    ("FONT_TICK16", 16, 300, DIGITS, "the tach's figures (24 px)"),
    ("FONT_MPH20", 20, 400, "MPH", "the speed's unit"),
    ("FONT_LAB18", 18, 400, UPPER + " ", "the gauges' labels, the brake warning"),
    ("FONT_UNIT15", 15, 400, UPPER + "abcdefghijklmnopqrstuvwxyz %°", "the units and the small labels"),
]

JS = r"""
import { chromium } from '@playwright/test';
import fs from 'fs';
const [woff, specPath, outPath] = process.argv.slice(2);
const spec = JSON.parse(fs.readFileSync(specPath, 'utf8'));
const b = await chromium.launch();
const p = await b.newPage();
const font = fs.readFileSync(woff).toString('base64');
const res = await p.evaluate(async ({ font, spec }) => {
  const ff = new FontFace('InterR', `url(data:font/woff2;base64,${font})`, { weight: '100 900' });
  document.fonts.add(await ff.load());
  const out = [];
  for (const f of spec) {
    await document.fonts.load(`${f.weight} ${f.px}px InterR`);
    const c = document.createElement('canvas'); const W = f.px * 3, H = f.px * 3; c.width = W; c.height = H;
    const g = c.getContext('2d', { willReadFrequently: true });
    g.font = `${f.weight} ${f.px}px InterR`;
    const m0 = g.measureText('H');
    const glyphs = {};
    for (const ch of f.chars) {
      g.clearRect(0, 0, W, H); g.fillStyle = '#fff'; g.textBaseline = 'alphabetic';
      const ox = f.px, base = Math.round(f.px * 2);
      g.fillText(ch, ox, base);
      const adv = g.measureText(ch).width;
      const d = g.getImageData(0, 0, W, H).data;
      let x0 = W, y0 = H, x1 = -1, y1 = -1;
      for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) if (d[(y * W + x) * 4 + 3] > 8) {
        if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
      if (x1 < 0) { glyphs[ch] = { w: 0, h: 0, xoff: 0, top: 0, adv, data: [] }; continue; }
      const data = [];
      for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) data.push(Math.round(d[(y * W + x) * 4 + 3] * 15 / 255));
      glyphs[ch] = { w: x1 - x0 + 1, h: y1 - y0 + 1, xoff: x0 - ox, top: base - y0, adv, data };
    }
    out.push({ ...f, cap: Math.round(m0.actualBoundingBoxAscent), glyphs });
  }
  return out;
}, { font, spec });
fs.writeFileSync(outPath, JSON.stringify(res));
await b.close();
"""


def main():
    node = shutil.which("node")
    if not node or not os.path.exists(WOFF):
        print("Node or the app's packages are missing (npm install in 02-APP/app)")
        return 3
    tmp_js = os.path.join(APP, ".du-fonts-tmp.mjs")             # beside the app's node_modules, removed after
    tmp_spec = os.path.join(APP, ".du-fonts-spec.json")
    tmp_out = os.path.join(APP, ".du-fonts-out.json")
    spec = [{"name": n, "px": px, "weight": w, "chars": ch} for (n, px, w, ch, _d) in FONTS]
    try:
        open(tmp_js, "w").write(JS)
        open(tmp_spec, "w").write(json.dumps(spec))
        if subprocess.call([node, tmp_js, WOFF, tmp_spec, tmp_out], cwd=APP) != 0:
            return 1
        res = json.load(open(tmp_out))
    finally:
        for f in (tmp_js, tmp_spec, tmp_out):
            if os.path.exists(f):
                os.remove(f)
    lines = ["/*", " * fonts.h - the DU screen's typefaces: Inter (SIL Open Font License 1.1), rasterised by tools/du_fonts.py",
             " * at the drive page's sizes, sixteen levels of coverage a pixel, two pixels a byte (high nibble first).",
             " * Generated - edit tools/du_fonts.py and run it, never this file (D-750, Y146).", " */",
             "#ifndef DU_FONTS_H", "#define DU_FONTS_H", "#include <stdint.h>",
             "#ifndef PROGMEM", "#define PROGMEM        /* the host: the Teensy keeps the glyphs in flash, not RAM1 */", "#endif", "",
             "typedef struct { uint16_t code; uint8_t w, h; int16_t xoff, top; uint8_t adv; uint32_t off; } du_glyph_t;",
             "typedef struct { const du_glyph_t *g; uint8_t n; uint8_t px, cap; const uint8_t *bits; } du_font_t;", ""]
    total = 0
    for f, (name, px, w, chars, what) in zip(res, FONTS):
        bits = bytearray()
        recs = []
        for ch in sorted(f["glyphs"], key=lambda c: ord(c)):
            gl = f["glyphs"][ch]
            off = len(bits)
            data = gl["data"]
            for i in range(0, len(data), 2):
                hi = data[i]
                lo = data[i + 1] if i + 1 < len(data) else 0
                bits.append((hi << 4) | lo)
            recs.append("    {%d, %d, %d, %d, %d, %d, %du}," % (ord(ch), gl["w"], gl["h"], gl["xoff"], gl["top"],
                                                                 int(round(gl["adv"])), off))
        total += len(bits)
        lines.append("/* %s: %d px, weight %d - %s */" % (name, px, w, what))
        lines.append("static const uint8_t %s_BITS[%d] PROGMEM = {" % (name, max(1, len(bits))))
        for i in range(0, len(bits), 24):
            lines.append("    " + ", ".join("%d" % b for b in bits[i:i + 24]) + ",")
        lines.append("};")
        lines.append("static const du_glyph_t %s_G[%d] PROGMEM = {" % (name, len(recs)))
        lines += recs
        lines.append("};")
        lines.append("static const du_font_t %s = { %s_G, %d, %d, %d, %s_BITS };" % (name, name, len(recs), px, f["cap"], name))
        lines.append("")
    lines += ["#endif /* DU_FONTS_H */", ""]
    open(OUT, "w").write("\n".join(lines))
    print("wrote %s: %d fonts, %d bytes of glyphs" % (os.path.relpath(OUT, DESIGN), len(res), total))
    return 0


if __name__ == "__main__":
    sys.exit(main())

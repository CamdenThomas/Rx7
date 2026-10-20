"""textures.py - the few surface textures the app's models carry (Y103: the CU as it will look), drawn here, never
downloaded: each is a small tiling PNG made from a fixed seed, so a rebuild writes the same bytes.

    leather   the vinyl's grain (D-707, D-717): a cellular pebble, as a normal map and a faint colour mottle
    brushed   brushed aluminium (the side brackets, D-712): fine streaks along u
    layers    a printed part's layer lines (ASA, 0.2 mm layers): ridges along v
    braid     the pigtail's sleeve: a two-over-two diagonal weave
    du-drive  the DU's screen, the firmware's drive page as tools/du_screen.py renders it (an image, not drawn here)

Used by export_glb.write_glb through a material's "tex": {"normal": name, "color": name or None, "mm": tile size}.
Owns no fact of the record.
"""
import math
import os
import random
import struct
import zlib


def png(w, h, rows):
    """An RGB PNG from rows of (r, g, b) tuples, 0-255."""
    raw = b"".join(b"\x00" + bytes(c for px in row for c in px) for row in rows)

    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) +
            chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def _normals(hmap, n, strength):
    rows = []
    for y in range(n):
        row = []
        for x in range(n):
            dx = (hmap[y][(x + 1) % n] - hmap[y][(x - 1) % n]) * strength
            dy = (hmap[(y + 1) % n][x] - hmap[(y - 1) % n][x]) * strength
            l = math.sqrt(dx * dx + dy * dy + 1.0)
            row.append((int(127.5 * (-dx / l + 1)), int(127.5 * (-dy / l + 1)), int(127.5 * (1.0 / l + 1))))
        rows.append(row)
    return rows


def _cells(n, count, seed):
    """Tiling cellular height: the distance to the nearest of `count` points, wrapped."""
    rnd = random.Random(seed)
    pts = [(rnd.random() * n, rnd.random() * n) for _ in range(count)]
    h = []
    for y in range(n):
        row = []
        for x in range(n):
            best = 1e9
            for (px, py) in pts:
                dx = min(abs(x - px), n - abs(x - px))
                dy = min(abs(y - py), n - abs(y - py))
                best = min(best, dx * dx + dy * dy)
            row.append(math.sqrt(best))
        h.append(row)
    mx = max(max(r) for r in h)
    return [[v / mx for v in r] for r in h]


def leather(n=128):
    h = _cells(n, 70, 7)
    h = [[1.0 - v ** 0.6 for v in r] for r in h]                 # pebbles up, the creases between them down
    normal = png(n, n, _normals(h, n, 2.2))
    color = png(n, n, [[(int(225 + 30 * v),) * 3 for v in r] for r in h])     # multiplies the black: a faint sheen
    return normal, color


def brushed(n=128):
    rnd = random.Random(11)
    streak = [rnd.random() for _ in range(n)]
    h = [[streak[y] * 0.6 + 0.4 * rnd.random() * 0.2 for x in range(n)] for y in range(n)]
    return png(n, n, _normals(h, n, 1.5)), None


def layers(n=64, per_tile=10):
    h = [[0.5 + 0.5 * math.cos(2 * math.pi * per_tile * y / n) for x in range(n)] for y in range(n)]
    return png(n, n, _normals(h, n, 0.9)), None


def braid(n=64):
    h = []
    for y in range(n):
        row = []
        for x in range(n):
            a = ((x + y) // 8) % 2
            b = ((x - y) // 8) % 2
            row.append(0.5 + 0.5 * math.sin(math.pi * ((x + y) % 8) / 8.0) if a == b else
                       0.5 + 0.5 * math.sin(math.pi * ((x - y) % 8) / 8.0))
        h.append(row)
    return png(n, n, _normals(h, n, 1.2)), None


def du_drive():
    """The DU's screen: the firmware's own drive page (tools/du_screen.py writes it), fitted to the glass's active area,
    lit - no normal map."""
    p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "display-unit", "diagrams",
                     "du-screen-drive.png")
    return None, open(p, "rb").read()


MAKERS = {"leather": leather, "brushed": brushed, "layers": layers, "braid": braid, "du-drive": du_drive}
_cache = {}


def get(name):
    """(normal PNG bytes, colour PNG bytes or None) for a texture name."""
    if name not in _cache:
        _cache[name] = MAKERS[name]()
    return _cache[name]

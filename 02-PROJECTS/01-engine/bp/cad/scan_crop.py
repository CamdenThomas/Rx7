"""scan_crop.py - CX01: a window of the aligned NB2 scan as a height map, and height profiles across it (01-engine CD02).

  python scan_crop.py SCAN.stl OUT_PREFIX ANGLE X0 X1 Y0 Y1 [ZMIN]
ANGLE is scan_align.py's rotation; X/Y the window in the aligned frame (mm). Writes OUT_PREFIX.pgm (2 mm cells,
50 mm grid, brighter = higher, only points above ZMIN) and prints, for every 50 mm across x, the highest z and the
y span of points within 40 mm of that height - the engine's top surfaces stand out as the plateaus.
"""
import sys
import numpy as np
from scan_align import load


def main():
    path, out = sys.argv[1], sys.argv[2]
    ang, x0, x1, y0, y1 = map(float, sys.argv[3:8])
    zmin = float(sys.argv[8]) if len(sys.argv) > 8 else -1e9
    v = load(path)
    a = np.radians(ang)
    R = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    v = v @ R.T
    m = (v[:, 0] >= x0) & (v[:, 0] <= x1) & (v[:, 1] >= y0) & (v[:, 1] <= y1) & (v[:, 2] >= zmin)
    v = v[m]
    cell = 2.0
    ix = ((v[:, 0] - x0) / cell).astype(int)
    iy = ((v[:, 1] - y0) / cell).astype(int)
    W, H = int((x1 - x0) / cell) + 1, int((y1 - y0) / cell) + 1
    img = np.full((H, W), -1e9)
    np.maximum.at(img, (iy, ix), v[:, 2])
    zlo, zhi = v[:, 2].min(), v[:, 2].max()
    g = np.where(img < -1e8, 0, (img - zlo) / (zhi - zlo) * 225 + 30).astype(np.uint8)
    s = int(50 / cell)
    g[::s, :] = np.maximum(g[::s, :], 90)
    g[:, ::s] = np.maximum(g[:, ::s], 90)
    with open(out + ".pgm", "wb") as f:
        f.write(("P5 %d %d 255\n" % (W, H)).encode())
        f.write(g[::-1].tobytes())
    print("window x %.0f..%.0f y %.0f..%.0f, z %.0f..%.0f, image %dx%d" % (x0, x1, y0, y1, zlo, zhi, W, H))
    for xs in np.arange(x0, x1, 50):
        b = v[(v[:, 0] >= xs) & (v[:, 0] < xs + 50)]
        if len(b) < 50:
            continue
        zt = np.percentile(b[:, 2], 99)
        top = b[b[:, 2] > zt - 40]
        print("x %5.0f..%5.0f  top z %4.0f  y span of the top %5.0f..%5.0f" % (xs, xs + 50, zt, top[:, 1].min(), top[:, 1].max()))


if __name__ == "__main__":
    main()

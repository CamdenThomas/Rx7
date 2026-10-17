"""scan_align.py - CX01's first step: the NB2 bay scan squared to its own axes, as a height map (01-engine CD02).

Reads the scan named by 00-CAR cad miata-nb2-engine-bay-scan-sketchfab-alexsmith99 (a binary STL in mm).
Run with FreeCAD's python (numpy):
  /Applications/FreeCAD.app/Contents/Resources/bin/python scan_align.py SCAN.stl OUT_PREFIX [angle_deg]
Writes OUT_PREFIX.pgm (top-down height map, 3 mm cells, a 100 mm grid) and prints the rotation used and the
aligned extents. The angle defaults to the long axis found by PCA on the upper half of the points.
"""
import sys
import numpy as np


def load(path):
    with open(path, "rb") as f:
        f.read(80)
        n = int(np.frombuffer(f.read(4), dtype="<u4")[0])
        d = np.frombuffer(f.read(n * 50), dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]))
    return d["v"].reshape(-1, 3).astype(np.float64)


def heightmap(v, out, cell=3.0, grid=100.0):
    lo, hi = v.min(0), v.max(0)
    ix = ((v[:, 0] - lo[0]) / cell).astype(int)
    iy = ((v[:, 1] - lo[1]) / cell).astype(int)
    W, H = ix.max() + 1, iy.max() + 1
    img = np.full((H, W), -1e9)
    np.maximum.at(img, (iy, ix), v[:, 2])
    img[img < -1e8] = lo[2]
    g = ((img - lo[2]) / (hi[2] - lo[2]) * 230 + 20).astype(np.uint8)
    s = int(grid / cell)
    g[::s, :] = 255
    g[:, ::s] = 255
    g = g[::-1]
    with open(out, "wb") as f:
        f.write(("P5 %d %d 255\n" % (W, H)).encode())
        f.write(g.tobytes())
    return W, H, lo, hi


def main():
    v = load(sys.argv[1])
    v = v[::3]                                   # every third vertex is plenty for alignment
    if len(sys.argv) > 3:
        ang = float(sys.argv[3])
    else:
        top = v[v[:, 2] > np.percentile(v[:, 2], 50)]
        xy = top[:, :2] - top[:, :2].mean(0)
        w, vec = np.linalg.eigh(np.cov(xy.T))
        major = vec[:, np.argmax(w)]
        ang = np.degrees(np.arctan2(major[1], major[0]))
    a = np.radians(-ang)
    R = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    va = v @ R.T
    W, H, lo, hi = heightmap(va, sys.argv[2] + ".pgm")
    print("rotation about z: %.1f deg; aligned extents x %.0f..%.0f y %.0f..%.0f z %.0f..%.0f; image %dx%d (3 mm cells)"
          % (-ang, lo[0], hi[0], lo[1], hi[1], lo[2], hi[2], W, H))


if __name__ == "__main__":
    main()

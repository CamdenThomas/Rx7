#!/usr/bin/env python3
"""du_screen.py - the DU's screen as it will look, for its 3D model (Y122): builds the firmware's own headless renderer
(display-unit/firmware/du_sim/render_pages.cpp - cluster_core.h, the car's code, the simulator's demo state), runs it,
and writes the drive page as display-unit/diagrams/du-screen-drive.png. textures.py serves it to the app's model as the
glass's picture (export_glb_fc: the colour "picture"). Owns no fact of the record.

    python3 tools/du_screen.py        exit 0 written, 1 the build or the run failed, 3 no g++
"""
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
DESIGN = os.path.dirname(HERE)
SRC = os.path.join(DESIGN, "display-unit", "firmware", "du_sim", "render_pages.cpp")
OUT = os.path.join(DESIGN, "display-unit", "diagrams", "du-screen-drive.png")
sys.path.insert(0, HERE)
import textures  # noqa: E402


def read_ppm(path):
    data = open(path, "rb").read()
    parts = data.split(b"\n", 3)
    w, h = (int(v) for v in parts[1].split())
    raw = parts[3]
    rows = [[tuple(raw[(y * w + x) * 3:(y * w + x) * 3 + 3]) for x in range(w)] for y in range(h)]
    return w, h, rows


def main():
    gxx = shutil.which("g++")
    if not gxx:
        print("g++ not found")
        return 3
    env = dict(os.environ)
    sdk = "/Library/Developer/CommandLineTools/SDKs/MacOSX26.5.sdk"      # the Mac's pinned SDK (tests/run.sh)
    if sys.platform == "darwin" and "SDKROOT" not in env and os.path.isdir(sdk):
        env["SDKROOT"] = sdk
    with tempfile.TemporaryDirectory() as tmp:
        exe = os.path.join(tmp, "render_pages")
        if subprocess.call([gxx, SRC, "-o", exe, "-std=c++17", "-O2"], env=env) != 0:
            return 1
        if subprocess.call([exe], cwd=tmp, stdout=subprocess.DEVNULL) != 0:
            return 1
        w, h, rows = read_ppm(os.path.join(tmp, "page0_drive.ppm"))
    open(OUT, "wb").write(textures.png(w, h, rows))
    print("wrote %s (%d x %d)" % (os.path.relpath(OUT, DESIGN), w, h))
    return 0


if __name__ == "__main__":
    sys.exit(main())

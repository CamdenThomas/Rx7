#!/usr/bin/env python3
"""fabpack.py BOARD.kicad_pcb  - plot one board's fab package (Y42, kept in the tree since Y44) into the fab/ folder beside it
(cad/<board>/fab/: only what the board house needs; the assembly drawings and the fab BOM are in the part's
diagrams/ and data/),
as bench revision A was plotted (Y17; the options were found by re-plotting the untouched upper
board and the panel until every file matched but its date lines), and write the zip whole.

  kicad-cli pcb export gerbers --no-x2 --no-netlist --subtract-soldermask
      --layers F.Cu,B.Cu,F.Mask,B.Mask,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts
  kicad-cli pcb export drill --format excellon --excellon-separate-th --generate-map --map-format gerberx2
  <board>-revA-gerbers.zip = the fourteen files, flat
"""
import os
import re
import shutil
import subprocess
import sys
import zipfile

REV = os.environ.get("FAB_REV", "A")   # Y102: the CU plan's boards are revision B; bench revision A's zips stay beside them
CLI = os.environ.get("KICAD_CLI") or shutil.which("kicad-cli") or "/opt/homebrew/bin/kicad-cli"
LAYERS = "F.Cu,B.Cu,F.Mask,B.Mask,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts"
FILES = ["-B_Cu.gbl", "-B_Mask.gbs", "-B_Paste.gbp", "-B_Silkscreen.gbo", "-Edge_Cuts.gm1", "-F_Cu.gtl",
         "-F_Mask.gts", "-F_Paste.gtp", "-F_Silkscreen.gto", "-NPTH-drl_map.gbr", "-PTH-drl_map.gbr",
         "-job.gbrjob", "-NPTH.drl", "-PTH.drl"]


def main():
    pcb = os.path.abspath(sys.argv[1])
    name = os.path.basename(pcb)[: -len(".kicad_pcb")]
    fab = os.path.join(os.path.dirname(pcb), "fab")
    os.makedirs(fab, exist_ok=True)
    # a four-layer board (the CUR's, Y71) carries its inner planes too: In1.Cu (.g1), In2.Cu (.g2)
    inner = sorted(set(re.findall(r'\((\d+) "(In\d+\.Cu)" (?:signal|power|mixed)\)', open(pcb, encoding="utf-8").read())), key=lambda x: int(x[0]))
    layers = LAYERS + "".join("," + nm for _n, nm in inner)
    files = FILES + ["-%s.g%d" % (nm.replace(".", "_"), i + 1) for i, (_n, nm) in enumerate(inner)]
    for cmd in ([CLI, "pcb", "export", "gerbers", "--no-x2", "--no-netlist", "--subtract-soldermask",
                 "--layers", layers, "-o", fab + "/", pcb],
                [CLI, "pcb", "export", "drill", "--format", "excellon", "--excellon-separate-th",
                 "--generate-map", "--map-format", "gerberx2", "-o", fab + "/", pcb]):
        r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        assert r.returncode == 0, (cmd, r.stderr[-400:])
    z = os.path.join(fab, name + "-rev%s-gerbers.zip" % REV)
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as out:
        for suffix in files:
            p = os.path.join(fab, name + suffix)
            assert os.path.getmtime(p) >= os.path.getmtime(pcb), p + " is older than the board"
            out.write(p, name + suffix)
    with zipfile.ZipFile(z) as chk:
        assert chk.testzip() is None and len(chk.namelist()) == len(files)
    print("%s: %d files, %d bytes" % (os.path.relpath(z), len(files), os.path.getsize(z)))


main()

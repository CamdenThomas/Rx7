"""lines/geometry.py - the pipes, hoses, cables and the fuel line as bent round bars along their routes (FreeCAD only).

build(P) -> {part id: [(node name, shape, colour)]}; P is lines/params.py's, routes() its paths. CAR_FRAME.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import partlib as L  # noqa: E402
from lines.params import routes  # noqa: E402

CAR_FRAME = True
SIZE = {"PT569-L": "hose_d", "PT569-R": "hose_d", "PT570": "hose_d", "PT584": "cable_d", "PT585": "cable_d",
        "PT586": "cable_d", "PT176": "fuel_d", "PT177": "return_d", "PT178": "return_d"}
COL = {"PT569-L": "tyre", "PT569-R": "tyre", "PT570": "tyre", "PT584": "rail", "PT585": "rail", "PT586": "rail",
       "PT176": "nut", "PT177": "nut", "PT178": "nut", "PT568": "hub", "PT578": "tyre"}


def build(P):
    out = {}
    for pid, path in routes(P).items():
        if pid == "PT568":
            sh = L.beam(path[0], path[1], 50, 40)
        elif pid == "PT578":
            sh = L.beam(path[0], path[1], 40, 30).fuse(L.beam((0, path[0][1] + 40, path[0][2] - 30), (0, path[0][1] - 40, path[0][2] - 30), 60, 30))
        else:
            sh = L.rods(path, P.v(SIZE.get(pid, "pipe_d")) / 2)
        out[pid] = [("part:" + pid, sh, COL.get(pid, "steel"))]
    return out

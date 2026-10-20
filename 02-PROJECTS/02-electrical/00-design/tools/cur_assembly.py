"""cur_assembly.py - the Control Unit Remote's 3D model (work row Y113; D-602, D-615, D-707, D-713, D-717, D-721, D-722,
D-727, D-752 to D-754, D-759, D-760). Run by mockup.py (and export_glb_fc.py for the app) through FreeCAD's headless
interpreter, never on its own:

    /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd 02-PROJECTS/02-electrical/00-design/tools/mockup.py --pass cur-assembly

Holds NO dimension: every number is control-unit-remote/data/cur_assembly_params.py's, the face's size and the board's
place in it are cur_board_sch.py's (FACE_W x FACE_H, BOARD_IN), and the board is read twice - its footprints from
cad/cur-board/cur-board.kicad_pcb as text (each cap's dashed outline, the well, the knob, the LEDs, every part behind),
its solids from cur-board.step (the board with the makers' switch models, Y112). TE's DT04-12PA comes from 03-cad.

What it draws, in the params' frame (X across the face from its left seen from the driver, Y back from the face's
front, Z up from the face's bottom):

  the case       the body - the printed face (0.6 under on every edge), its four walls, the ledge under the board - the
                 vinyl wrap over the face's front and round its edges, D-727's green stitching on it, the rear cover with
                 its lip, posts, grommet hole and the two inserts' bosses
  the insides    the board (its own STEP; the app draws it from the board's glb), the caps (printed clear, painted,
                 each symbol left clear and lit), the hazard's guide pins and their sleeves, the trim rings, the
                 screen knob on its shaft (no nut, D-759), the mirror control's knob, the light pipes LED to symbol,
                 the side screws and the inserts
  outside        the grommet and the pigtail to its DT04-12PA (TE's model), the bracket behind the dash and its screws
                 (nothing seen from the cabin, D-721), the dash's skin round the cut-out as a reference

Then it checks every inside solid against every case solid, the moving parts against the board and each other, that
every LED reaches its symbol, and writes the model. Exit codes as mockup.py says. Owns no fact in the record: the CUR is
the box CUR, parts P156 / P198 / P199 / P200 / P204 / P219 / P226 / P249 / P250 / P274, DP-CUR on its pigtail.
"""
import copy
import importlib.util
import math
import os
import re
import sys

import FreeCAD
import Part
from FreeCAD import Vector as V

import enclosure_lib as L
import parts

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
_spec = importlib.util.spec_from_file_location("cu_unit_lib", os.path.join(_HERE, "unit_case_lib.py"))
CU = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(CU)
import cur_board_sch as G  # noqa: E402  (the face's geometry: plain Python, no pcbnew at import)

NS, n, num = CU.NS, CU.n, CU.num
NAME = "cur-assembly"
ROOT = os.path.abspath(os.path.join(_HERE, "..", "..", "..", ".."))
LIB = os.path.join(ROOT, "02-PROJECTS", "03-cad", "model", "library", "electrical")
DT12 = os.path.join(LIB, "deutsch-dt04-12pa-te", "c-dt04-12pa-a-3d.stp")
CASE_PARTS = ("body", "wrap", "stitching", "lid")
OUTPUTS = ("%s.FCStd" % NAME, "%s.step" % NAME, "%s-exploded.step" % NAME) + tuple("%s-%s.step" % (NAME, p) for p in CASE_PARTS)
VIEWS = ("front", "back", "side", "top")
BOOLS = ("STITCH",)
WORDS = ("MATERIAL",)
TABLES = ("BACK_HEIGHTS", "FRONT_HEIGHTS", "ENVELOPE", "SYMBOLS", "LIGHTS")
COUNTS = ("KNOB_FLUTES",)
ZERO_OK = ("CAP_CLEAR", "CAP_TRAVEL", "KNOB_HOLE_CLEAR", "COVER_CLEAR", "KNOB_FLOAT", "CAP_NECK", "HAZ_GUIDE_CLEAR",
           "DASH_CLEAR")
WINK, HAZARD, KEY = "SW_E-Switch_TL2230_DPDT", "SW_E-Switch_TL2230_DPDT_Hazard", "SW_APEM_TLL62_LED"
STICK, ENCODER = "SW_ALPS_SKRHABE010", "RotaryEncoder_Alps_EC09E-Switch_Vertical"


# ------------------------------------------------------------------------------------ the board --
def _sexp(txt):
    toks = re.findall(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()]+', txt)
    stack = [[]]
    for t in toks:
        if t == "(":
            stack.append([])
        elif t == ")":
            done = stack.pop()
            stack[-1].append(done)
        else:
            stack[-1].append(t[1:-1] if t.startswith('"') else t)
    return stack[0][0]


def _kids(node, name):
    return [k for k in node[1:] if isinstance(k, list) and k and k[0] == name]


def _one(node, name):
    k = _kids(node, name)
    return k[0] if k else None


def _xy(node):
    return float(node[1]), float(node[2])


def read_board(path):
    """The CUR board in KiCad's frame (mm, x right, y DOWN, seen from the front): outline box, thickness, and per
    footprint its ref, library name, side, place and graphics (in board coordinates)."""
    root = _sexp(open(path, encoding="utf-8").read())
    gen = _one(root, "general")
    out = {"thickness": float(_one(gen, "thickness")[1]) if gen and _one(gen, "thickness") else None, "footprints": {}}
    xs, ys = [], []
    for g in root[1:]:
        if not (isinstance(g, list) and g and g[0] in ("gr_line", "gr_arc", "gr_rect")):
            continue
        lay = _one(g, "layer")
        if not lay or lay[1] != "Edge.Cuts":
            continue
        pts = [_xy(_one(g, k)) for k in ("start", "mid", "end") if _one(g, k)]
        xs += [p[0] for p in pts]
        ys += [p[1] for p in pts]
    if not xs:
        return out
    out["outline"] = [min(xs), max(xs), min(ys), max(ys)]
    for fp in _kids(root, "footprint"):
        at = _one(fp, "at")
        X, Y = _xy(at)
        a = math.radians(float(at[3])) if len(at) > 3 else 0.0
        back = (_one(fp, "layer") or [None, "F.Cu"])[1].startswith("B.")
        c, s = math.cos(a), math.sin(a)

        def tr(lx, ly, X=X, Y=Y, c=c, s=s, back=back):
            if back:                           # a flipped footprint: its local x mirrored
                lx = -lx
            return (X + lx * c + ly * s, Y - lx * s + ly * c)
        props = {p[1]: p[2] for p in _kids(fp, "property") if len(p) > 2}
        gfx = []
        for g in fp[1:]:
            if not (isinstance(g, list) and g and g[0] in ("fp_line", "fp_rect", "fp_circle", "fp_poly")):
                continue
            lay = (_one(g, "layer") or [None, ""])[1]
            stroke = _one(g, "stroke")
            dashed = bool(stroke and _one(stroke, "type") and _one(stroke, "type")[1] == "dash")
            if g[0] == "fp_circle":
                cx, cy = _xy(_one(g, "center"))
                ex, ey = _xy(_one(g, "end"))
                gfx.append({"kind": "circle", "layer": lay, "dashed": dashed, "c": tr(cx, cy), "r": math.hypot(ex - cx, ey - cy)})
                continue
            if g[0] == "fp_rect":
                (x0, y0), (x1, y1) = _xy(_one(g, "start")), _xy(_one(g, "end"))
                pts = [tr(x0, y0), tr(x1, y0), tr(x1, y1), tr(x0, y1)]
            elif g[0] == "fp_poly":
                pts = [tr(*_xy(q)) for q in _kids(_one(g, "pts"), "xy")]
            else:
                pts = [tr(*_xy(_one(g, k))) for k in ("start", "end") if _one(g, k)]
            gfx.append({"kind": g[0][3:], "layer": lay, "dashed": dashed,
                        "box": [min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)]})
        out["footprints"][props.get("Reference", "?")] = {
            "ref": props.get("Reference", "?"), "name": fp[1].split(":")[-1], "side": "back" if back else "front",
            "at": (X, Y), "rot": float(at[3]) if len(at) > 3 else 0.0, "value": props.get("Value", ""), "gfx": gfx}
    return out


def _boxes(f, layer_end, dashed=None, kind="rect"):
    return [g["box"] for g in f["gfx"] if g["kind"] in ((kind,) if kind else ("rect", "line", "poly"))
            and g["layer"].endswith(layer_end) and (dashed is None or g["dashed"] == dashed)]


def _union(boxes):
    return [min(b[0] for b in boxes), max(b[1] for b in boxes), min(b[2] for b in boxes), max(b[3] for b in boxes)] if boxes else None


def load_source(cad_dir, P):
    src = {"problems": [], "notes": [], "board": None, "step": None, "dt12": None}
    pcb = parts.board_file("cur-board", "kicad_pcb")
    if not os.path.exists(pcb):
        src["problems"].append("cad/cur-board/cur-board.kicad_pcb is not there: lay it out first (tools/cur_board_pcb.py).")
        return src
    b = read_board(pcb)
    if "outline" not in b or not b["thickness"]:
        src["problems"].append("cur-board.kicad_pcb has no Edge.Cuts outline or no thickness: lay it out again.")
        return src
    src["board"] = b
    step = parts.board_file("cur-board", "step")
    if os.path.exists(step):
        try:
            src["step"] = Part.read(step)
        except Exception as e:  # noqa: BLE001
            src["notes"].append("cur-board.step unreadable (%s): a slab stands in for the board" % e)
    else:
        src["notes"].append("cur-board.step is not there (kicad-cli pcb export step, RX7_MODELS set): a slab stands in")
    if os.path.exists(DT12):
        src["dt12"] = Part.read(DT12)
    else:
        src["notes"].append("TE's DT04-12PA model is not in 03-cad's library: a block stands in")
    return src


# -------------------------------------------------------------------------------------- types --
def check_types(P, U):
    bad = []
    for name in U.UNIT:
        if name not in P:
            bad.append("%s is missing from the parameters." % name)
    for name in P:
        if name not in U.UNIT and name != "ENVELOPE":
            bad.append("%s is not a parameter of cur_assembly_params.py: check the spelling." % name)
    for name, v in P.items():
        if name in WORDS or name in TABLES:
            continue
        if name in BOOLS:
            if not isinstance(v, bool):
                bad.append("%s is %r: it must be True or False." % (name, v))
            continue
        if name in COUNTS:
            if not isinstance(v, int) or v < 0:
                bad.append("%s is %r: it must be a whole number, 0 or more." % (name, v))
            continue
        if not num(v):
            bad.append("%s is %r: it must be a number in %s." % (name, v, U.UNIT.get(name, "mm")))
        elif v < 0 or (v == 0 and name not in ZERO_OK):
            bad.append("%s is %s: it must be more than 0. Raise it." % (name, n(v)))
    env = P.get("ENVELOPE")
    if env is not None and not (isinstance(env, dict) and all(num(env.get(k)) and env[k] > 0
                                                              for k in ("OPENING_W", "OPENING_H", "DEPTH"))):
        bad.append("ENVELOPE must be None or {OPENING_W, OPENING_H, DEPTH} in mm.")
    return bad


# ------------------------------------------------------------------------------------- derive --
def derive(P, src):
    """Every position in the unit, in the unit's frame, from the parameters and the board. Arithmetic only."""
    B = src["board"]
    fps = B["footprints"]
    D = NS(problems=[], notes=[])
    D.face_w, D.face_h = G.FACE_W, G.FACE_H
    ox = oy = G.BOARD_IN                          # the board's corner on the face, from the face's top-left (D-759)
    x0, x1, y0, y1 = B["outline"]
    D.bw, D.bh, D.t = x1 - x0, y1 - y0, B["thickness"]

    def X(bx, x0=x0, ox=ox):
        return ox + (bx - x0)

    def Z(by, y0=y0, oy=oy, fh=D.face_h):
        return fh - oy - (by - y0)
    D.X, D.Z, D.ox, D.oy = X, Z, ox, oy
    D.bxl, D.bxr, D.bzt, D.bzb = X(x0), X(x1), Z(y0), Z(y1)
    # the face and the shell, in X / Z
    ov, w = P["BEZEL_OVERLAP"], P["WALL"]
    D.y_face = P["WRAP_T"] + P["FACE_T"]
    D.print_box = (ov, D.face_w - ov, ov, D.face_h - ov)                    # the printed face: 0.6 under the wrap
    D.body = D.print_box                                                     # the walls' outside
    D.inner = (ov + w, D.face_w - ov - w, ov + w, D.face_h - ov - w)
    D.body_w, D.body_h = D.body[1] - D.body[0], D.body[3] - D.body[2]
    # the controls, from the footprints
    D.caps, D.leds, D.backs, D.fronts = [], [], [], []
    D.stick = D.knob = D.j1 = None
    for ref in sorted(fps):
        f = fps[ref]
        nm = f["name"]
        cy = _union(_boxes(f, "CrtYd", kind=None))
        if f["side"] == "back":
            if cy is None:
                continue
            key = ref if ref in P["BACK_HEIGHTS"] else re.sub(r"\d+$", "", ref)
            h = P["BACK_HEIGHTS"].get(key)
            if h is None:
                D.problems.append("%s on the board's back has no height in BACK_HEIGHTS: add it." % ref)
                continue
            D.backs.append(NS(ref=ref, box=cy, h=h))
            continue
        D.fronts.append(NS(ref=ref, box=cy))
        c = (X(f["at"][0]), Z(f["at"][1]))
        if nm in (WINK, HAZARD, KEY):
            dash = _boxes(f, "Fab", True)
            if not dash:
                D.problems.append("%s (%s) has no dashed cap outline on F.Fab: regenerate the footprints." % (ref, nm))
                continue
            cb = dash[0]
            sw_h = {WINK: P["WINK_SW_H"], HAZARD: P["HAZ_SW_H"], KEY: P["KEY_SW_H"]}[nm]
            D.caps.append(NS(ref=ref, kind={WINK: "wink", HAZARD: "hazard", KEY: "key"}[nm], c=c,
                             w=cb[1] - cb[0], h=cb[3] - cb[2], sw_h=sw_h, value=f["value"]))
        elif nm == STICK:
            circ = [g for g in f["gfx"] if g["kind"] == "circle" and g["dashed"]]
            D.stick = NS(ref=ref, c=c, well_d=2 * circ[0]["r"] if circ else None)
        elif nm == ENCODER:
            circ = [g for g in f["gfx"] if g["kind"] == "circle" and g["dashed"]]
            D.knob = NS(ref=ref, c=c, d=2 * circ[0]["r"] if circ else None)
        elif nm.startswith("LED"):
            D.leds.append(NS(ref=ref, c=c, h=P["FRONT_HEIGHTS"]["LED"]))
        elif nm.startswith("Pigtail"):
            D.j1 = NS(ref=ref, box=cy)
    if len(D.caps) != 5 or D.stick is None or D.knob is None or not D.stick.well_d or not D.knob.d:
        D.problems.append("The board has %d capped switches, %s mirror control and %s screen knob: the CUR needs the hazard, "
                          "two winks, two keys, the SKRH and the EC09E (cur_board_pcb.py)." % (
                              len(D.caps), "a" if D.stick else "no", "a" if D.knob else "no"))
        return D
    # the depths: the tallest switch under its cap sets the board's front (Y)
    D.y_flange0 = D.y_face + P["CAP_TRAVEL"]                       # a cap's flange's front at rest
    D.y_flange1 = D.y_flange0 + P["CAP_FLANGE_T"]
    D.y_b0 = D.y_flange1 + P["CAP_NECK"] + max(c.sw_h for c in D.caps)
    D.y_b1 = D.y_b0 + D.t
    D.y_c = D.y_b1 + P["BACK_ROOM"]                                # the shell's open end = the cover plate's inner face
    D.y_out = D.y_c + P["COVER_T"]
    for c in D.caps:
        c.y_top = D.y_b0 - c.sw_h                                  # its switch's top
    # the knobs
    kx, kz = D.knob.c
    D.knob.column = D.knob.d                                     # the face's 12.7 column (D-602)
    D.knob.d = P["KNOB_D"]                                       # the knob in it (D-761)
    D.knob_back = -P["KNOB_FLOAT"]
    D.knob_front = -(P["KNOB_FLOAT"] + P["KNOB_PROUD"])
    D.shaft_tip = D.y_b0 - P["ENC_SHAFT_CUT"]                 # the shaft as cut (D-739, D-761)
    D.bush_tip = D.y_b0 - P["ENC_BUSHING_TOP"]
    D.stick_top = D.y_b0 - P["STICK_SW_H"]
    # the light: each pipe from its LED to its control's symbol
    by_ref = {c.ref: c for c in D.caps}
    D.pipes = []
    for led in D.leds:
        to = P["LIGHTS"].get(led.ref)
        if to is None:
            continue
        yl = D.y_b0 - led.h - P["PIPE_GAP"]
        if to in by_ref:
            D.pipes.append(NS(led=led.ref, to=to, d=P["PIPE_D"], pts=[(led.c[0], yl, led.c[1]), (led.c[0], D.y_flange1 + P["PIPE_TOP_GAP"], led.c[1])],
                              end="the back of %s's cap" % to))
        elif to == D.stick.ref:            # up beside the well, then under the mirror symbol in its floor
            sx, sz = D.stick.c
            D.mirror_sym = (sx + P["STICK_KNOB_D"] / 2 + 1.2, sz)
            mx, mz = D.mirror_sym
            D.pipes.append(NS(led=led.ref, to=to, d=P["PIPE_D"], pts=[(led.c[0], yl, led.c[1]), (led.c[0], D.y_face + 3.0, led.c[1]),
                                                       (mx, D.y_face + 0.8, mz), (mx, P["WELL_DEPTH"] + 0.05, mz)],
                              end="the mirror symbol in the well's floor"))
        elif to == D.knob.ref:             # up, then in under the knob's rim to its clear back, outside the shaft's hole
            r = (P["ENC_SHAFT_D"] / 2 + P["KNOB_HOLE_CLEAR"] + D.knob.d / 2) / 2
            D.knob_pipe_r = r
            D.pipes.append(NS(led=led.ref, to=to, d=P["KNOB_PIPE_D"], pts=[(led.c[0], yl, led.c[1]), (led.c[0], D.y_face + 3.0, led.c[1]),
                                                       (kx + r, D.y_face + 0.8, kz), (kx + r, 0.0, kz)],
                              end="the knob's clear back, under its rim"))
    lit = {p.led for p in D.pipes}
    D.dark = [l_.ref for l_ in D.leds if l_.ref not in lit]
    # the hazard's guide pins (D-721), the rear cover, its posts, the grommet, the inserts
    hz = by_ref.get("SW5")
    D.guides = [(hz.c[0] + s * P["HAZ_GUIDE_DX"], hz.c[1]) for s in (-1, 1)] if hz else []
    i = P["POST_INSET"]
    D.posts = [(D.bxl + i, D.bzt - i), (D.bxr - i, D.bzt - i), (D.bxl + i, D.bzb + i), (D.bxr - i, D.bzb + i)]
    D.screw_y = D.y_c - P["COVER_LIP"] / 2.0
    D.screw_z = D.face_h / 2.0
    D.grommet = (D.face_w / 2.0, D.face_h / 2.0)
    D.lip_out = (D.inner[0] + P["COVER_CLEAR"], D.inner[1] - P["COVER_CLEAR"], D.inner[2] + P["COVER_CLEAR"],
                 D.inner[3] - P["COVER_CLEAR"])
    D.lip_in = (D.lip_out[0] + P["COVER_LIP_T"], D.lip_out[1] - P["COVER_LIP_T"], D.lip_out[2] + P["COVER_LIP_T"],
                D.lip_out[3] - P["COVER_LIP_T"])
    D.bosses = [(D.face_w / 2.0 + s * P["BOSS_DX"], D.face_h / 2.0) for s in (-1, 1)]
    D.ledges = ledge_runs(P, D)
    gx, gz = D.grommet
    R_ = P["PIGTAIL_BEND_R"]
    y1 = D.y_out + P["BOSS_H"] + P["BRACKET_T"] + 4.0
    a = V(gx, D.y_c - P["GROMMET_FLANGE_T"], gz)
    b = V(gx, y1, gz)
    c = V(gx, y1 + R_, gz - R_)
    run = P["PIGTAIL_L"] - (b.sub(a).Length + c.sub(b).Length)
    e = V(gx, y1 + R_, gz - R_ - max(run, 10.0))
    D.pig = [a, b, c, e]
    rec = src.get("dt12")
    D.dt_len = rec.BoundBox.ZLength if rec is not None else 45.0
    face = e.add(V(0, 0, -D.dt_len))
    # the scene draws DP-CUR's DT04-12P and its plug at the pigtail's end (export_glb.py, as the CU's pigtail plugs): its
    # mating face, the leg's axis straight down (+Y onto -Z)
    D.conns = [NS(name="DP-CUR", X=face.x, Y=face.y, Z=face.z, tip_y=face.y, part="DT04-12PA", row="pigtail",
                  rx=-90.0, rz=0.0, fitted=True)]
    D.cut = (D.body[0] - P["DASH_CLEAR"], D.body[1] + P["DASH_CLEAR"], D.body[2] - P["DASH_CLEAR"], D.body[3] + P["DASH_CLEAR"])
    D.dash = (D.y_face, D.y_face + P["DASH_T"])
    return D


def ledge_runs(P, D):
    """The ledge's stretches along the board's four edges, in the unit's frame: (x0, x1, z0, z1) each - the band LEDGE_W in
    from the walls, broken wherever a front part's courtyard reaches it, stretches shorter than LEDGE_MIN dropped."""
    lw, i = P["LEDGE_W"], D.inner
    boxes = [(D.X(f.box[0]), D.X(f.box[1]), D.Z(f.box[3]), D.Z(f.box[2])) for f in D.fronts if f.box is not None]
    runs = []
    for (along, lo, hi, fix0, fix1) in (("x", i[0], i[1], i[3] - lw, i[3]), ("x", i[0], i[1], i[2], i[2] + lw),
                                        ("z", i[2] + lw, i[3] - lw, i[0], i[0] + lw), ("z", i[2] + lw, i[3] - lw, i[1] - lw, i[1])):
        blocked = []
        for (bx0, bx1, bz0, bz1) in boxes:
            if along == "x" and bz1 > fix0 and bz0 < fix1:
                blocked.append((bx0, bx1))
            if along == "z" and bx1 > fix0 and bx0 < fix1:
                blocked.append((bz0, bz1))
        u = lo
        for (b0, b1) in sorted(blocked) + [(hi, hi)]:
            if b0 - u >= P["LEDGE_MIN"]:
                runs.append((u, b0, fix0, fix1) if along == "x" else (fix0, fix1, u, b0))
            u = max(u, b1)
    return runs


# ----------------------------------------------------------------------------------- validate --
def validate(P, src, U):
    """The fit rules. Each refusal names the parameter and the way to move it."""
    bad = list(src["problems"])
    if bad:
        return bad, None, None
    bad = check_types(P, U)
    if bad:
        return bad, None, None
    D = derive(P, src)
    bad = list(D.problems)
    if bad:
        return bad, D, None
    eps = P["EPS"]
    # the board inside the walls
    if min(D.bxl - D.inner[0], D.inner[1] - D.bxr, D.inner[3] - D.bzt, D.bzb - D.inner[2]) < P["GAP"] - eps:
        bad.append("WALL %s with BEZEL_OVERLAP %s leaves less than GAP %s round the board (its edge %s inside the face's, "
                   "D-759): lower WALL." % (n(P["WALL"]), n(P["BEZEL_OVERLAP"]), n(P["GAP"]), n(G.BOARD_IN)))
    # every cap: its flange inside the walls, no two flanges or trim lips meeting, room for its stem
    fl, tw = P["CAP_FLANGE"], P["TRIM_W"]
    for c in D.caps:
        if c.c[0] - c.w / 2 - fl < D.inner[0] - eps or c.c[0] + c.w / 2 + fl > D.inner[1] + eps or \
                c.c[1] - c.h / 2 - fl < D.inner[2] - eps or c.c[1] + c.h / 2 + fl > D.inner[3] + eps:
            bad.append("%s's cap with its flange (CAP_FLANGE %s) reaches into the shell's wall: lower CAP_FLANGE or WALL."
                       % (c.ref, n(fl)))
    if P["CAP_NECK"] < 0.3 - eps:
        bad.append("CAP_NECK %s: a cap's stem needs 0.3 at least past its flange before its switch - raise CAP_NECK." % n(P["CAP_NECK"]))
    for i, a in enumerate(D.caps):
        for b in D.caps[i + 1:]:
            gx = abs(a.c[0] - b.c[0]) - (a.w + b.w) / 2
            gz = abs(a.c[1] - b.c[1]) - (a.h + b.h) / 2
            g = max(gx, gz)
            if g < 2 * fl - eps:
                bad.append("the flanges of %s's and %s's caps meet (CAP_FLANGE %s in a %s gap): lower CAP_FLANGE."
                           % (a.ref, b.ref, n(fl), n(g)))
            if g < 2 * tw + 0.2 - eps:
                bad.append("the trim rings of %s and %s meet (TRIM_W %s in a %s gap): lower TRIM_W." % (a.ref, b.ref, n(tw), n(g)))
    # the stitching clear of every trim ring
    edge = min(min(c.c[0] - c.w / 2, D.face_w - c.c[0] - c.w / 2, c.c[1] - c.h / 2, D.face_h - c.c[1] - c.h / 2) for c in D.caps)
    edge = min(edge, D.stick.c[0] - D.stick.well_d / 2, D.knob.c[0] - D.knob.d / 2, D.face_h - D.knob.c[1] - D.knob.d / 2)
    if P["STITCH"] and P["STITCH_IN"] + P["STITCH_W"] / 2 > edge - tw - 0.2 + eps:
        bad.append("STITCH_IN %s runs under the trim rings (the openings %s from the face's edge, TRIM_W %s): lower STITCH_IN."
                   % (n(P["STITCH_IN"]), n(edge), n(tw)))
    if P["STITCH"] and P["STITCH_IN"] - P["STITCH_W"] / 2 < 0.3 - eps:
        bad.append("STITCH_IN %s puts the stitches on the face's edge: raise it." % n(P["STITCH_IN"]))
    # the ledge: some under the top edge and some under the bottom, enough of it all round
    tops = [r for r in D.ledges if r[3] >= D.inner[3] - eps]
    bots = [r for r in D.ledges if r[2] <= D.inner[2] + eps]
    total = sum(max(r[1] - r[0], r[3] - r[2]) for r in D.ledges)
    if not tops or not bots or total < 30.0:
        bad.append("LEDGE_MIN %s leaves the board %s mm of ledge (%d stretch%s along its top, %d along its bottom): lower LEDGE_MIN "
                   "or LEDGE_W." % (n(P["LEDGE_MIN"]), n(total), len(tops), "" if len(tops) == 1 else "es", len(bots)))
    # the posts clear of the back's parts
    for (px, pz) in D.posts:
        r = P["POST_D"] / 2.0
        for b in D.backs:
            bx0, bx1, bz0, bz1 = D.X(b.box[0]), D.X(b.box[1]), D.Z(b.box[3]), D.Z(b.box[2])
            if bx0 < px + r and bx1 > px - r and bz0 < pz + r and bz1 > pz - r:
                bad.append("a cover post at the board's corner (POST_INSET %s) lands on %s behind: move POST_INSET." % (n(P["POST_INSET"]), b.ref))
    # the knobs
    if D.bush_tip < D.y_face + 0.3 - eps:
        bad.append("the EC09E's bushing reaches the face's back: the board is too near (CAP_NECK, the switches' heights).")
    if (P["KNOB_D"] - P["ENC_SHAFT_D"]) / 2 < 1.5 - eps:
        bad.append("KNOB_D %s leaves %s of wall round the 6 mm shaft's bore: 1.5 at least - raise KNOB_D." % (
            n(P["KNOB_D"]), n((P["KNOB_D"] - P["ENC_SHAFT_D"]) / 2)))
    if P["ENC_SHAFT_CUT"] > P["ENC_SHAFT_TOP"] + eps:
        bad.append("ENC_SHAFT_CUT %s is longer than the shaft (%s): lower it." % (n(P["ENC_SHAFT_CUT"]), n(P["ENC_SHAFT_TOP"])))
    r_in = P["ENC_SHAFT_D"] / 2 + P["KNOB_HOLE_CLEAR"]
    if D.get("knob_pipe_r") is not None and (D.knob_pipe_r - P["KNOB_PIPE_D"] / 2 < r_in + 0.2 - eps or
                                             D.knob_pipe_r + P["KNOB_PIPE_D"] / 2 > D.knob.d / 2 - 0.1 + eps):
        bad.append("KNOB_PIPE_D %s does not fit between the shaft's hole and the knob's rim: lower it or raise KNOB_D." % n(P["KNOB_PIPE_D"]))
    grip = D.knob_back - D.shaft_tip
    if grip < P["KNOB_GRIP"] - eps:
        bad.append("the screen knob grips only %s of its shaft (KNOB_GRIP %s): the board is too deep - lower CAP_NECK." % (n(grip), n(P["KNOB_GRIP"])))
    if D.shaft_tip < D.knob_front + 1.0 - eps:
        bad.append("KNOB_PROUD %s with ENC_SHAFT_CUT %s: the shaft's tip comes to the knob's face - raise KNOB_PROUD or cut "
                   "the shaft shorter." % (n(P["KNOB_PROUD"]), n(P["ENC_SHAFT_CUT"])))
    if P["STICK_KNOB_D"] >= D.stick.well_d - 1.0:
        bad.append("STICK_KNOB_D %s does not move in its %s well: lower it." % (n(P["STICK_KNOB_D"]), n(D.stick.well_d)))
    # the back
    tallest = max([b.h for b in D.backs] + [P["PIN_TAIL"], P["SOLDER_JOINT_H"]])
    if P["BACK_ROOM"] < tallest + P["GROMMET_FLANGE_T"] + 0.5 - eps or P["BACK_ROOM"] <= P["COVER_LIP"] + eps:
        bad.append("BACK_ROOM %s: the joints, the leads (PIN_TAIL %s), the back's tallest part, the grommet's inner lip and the "
                   "cover's lip (COVER_LIP %s) do not fit behind the board - raise BACK_ROOM." % (
                       n(P["BACK_ROOM"]), n(P["PIN_TAIL"]), n(P["COVER_LIP"])))
    gx, gz = D.grommet
    r = P["GROMMET_FLANGE_D"] / 2.0
    if gx - r < D.lip_in[0] - eps or gx + r > D.lip_in[1] + eps or gz - r < D.lip_in[2] - eps or gz + r > D.lip_in[3] + eps:
        bad.append("GROMMET_FLANGE_D %s is wider than the cover inside its lip: lower it." % n(P["GROMMET_FLANGE_D"]))
    if P["PIGTAIL_D"] + 2 * P["GROMMET_WEB"] > P["GROMMET_HOLE_D"] + eps:
        bad.append("PIGTAIL_D %s with GROMMET_WEB %s does not fit the grommet's hole %s: a bigger hole or a thinner cable."
                   % (n(P["PIGTAIL_D"]), n(P["GROMMET_WEB"]), n(P["GROMMET_HOLE_D"])))
    for (bx, bz) in D.bosses:
        if math.hypot(bx - gx, bz - gz) < P["BOSS_D"] / 2 + P["GROMMET_FLANGE_D"] / 2 + 0.5:
            bad.append("BOSS_DX %s puts an insert's boss on the grommet: raise BOSS_DX." % n(P["BOSS_DX"]))
    env = P["ENVELOPE"]
    if env:
        if D.body_w > env["OPENING_W"] - eps or D.body_h > env["OPENING_H"] - eps:
            bad.append("the shell, %s x %s, does not pass the opening %s x %s." % (n(D.body_w), n(D.body_h), n(env["OPENING_W"]), n(env["OPENING_H"])))
        if D.face_w < env["OPENING_W"] or D.face_h < env["OPENING_H"]:
            bad.append("the face, %s x %s, does not cover the opening %s x %s." % (n(D.face_w), n(D.face_h), n(env["OPENING_W"]), n(env["OPENING_H"])))
        if D.y_out + P["BOSS_H"] + P["BRACKET_T"] > env["DEPTH"]:
            bad.append("the box is %s deep behind the face with its bracket, more than DEPTH %s." % (
                n(D.y_out + P["BOSS_H"] + P["BRACKET_T"]), n(env["DEPTH"])))
    return bad, D, None


# ------------------------------------------------------------------------------------- solids --
def _box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def _cyl_y(cx, cz, d, y0, y1):
    return Part.makeCylinder(d / 2.0, y1 - y0, V(cx, y0, cz), V(0, 1, 0))


def _cyl_x(cy, cz, d, x0, x1):
    return Part.makeCylinder(d / 2.0, x1 - x0, V(x0, cy, cz), V(1, 0, 0))


def _prism(pts, y0, y1):
    """A plate in the face's plane: the polygon of (x, z) points from y0 to y1."""
    w = Part.makePolygon([V(x, y0, z) for x, z in pts] + [V(pts[0][0], y0, pts[0][1])])
    return Part.Face(w).extrude(V(0, y1 - y0, 0))


def _ring_xz(cx, cz, r0, r1, y0, y1):
    return _cyl_y(cx, cz, 2 * r1, y0, y1).cut(_cyl_y(cx, cz, 2 * r0, y0 - 1, y1 + 1))


def _tube(pts, r):
    pts = [V(*p) for p in pts]
    segs = []
    for a, b in zip(pts, pts[1:]):
        d = b.sub(a)
        if d.Length > 1e-6:
            segs.append(Part.makeCylinder(r, d.Length, a, d))
    segs += [Part.makeSphere(r, p) for p in pts[1:-1]]
    out = segs[0]
    for s in segs[1:]:
        out = out.fuse(s)
    return out.removeSplitter()


def symbol(kind, cx, cz, s, y0, y1):
    """A control's symbol as a solid window from y0 to y1, centred at (cx, cz), about s across (D-713: left clear and lit)."""
    h = s / 2.0
    if kind in ("arrow left", "arrow right"):
        k = -1 if kind == "arrow left" else 1
        head = _prism([(cx + k * h, cz), (cx + k * 0.1 * s, cz + 0.36 * s), (cx + k * 0.1 * s, cz - 0.36 * s)], y0, y1)
        return head.fuse(_box(min(cx - k * h, cx + k * 0.12 * s), max(cx - k * h, cx + k * 0.12 * s), y0, y1, cz - 0.1 * s, cz + 0.1 * s))
    if kind == "triangle":
        a = 1.15 * h
        outer = _prism([(cx, cz + h), (cx - a, cz - 0.8 * h), (cx + a, cz - 0.8 * h)], y0, y1)
        inner = _prism([(cx, cz + 0.45 * h), (cx - 0.5 * a, cz - 0.5 * h), (cx + 0.5 * a, cz - 0.5 * h)], y0 - 1, y1 + 1)
        return outer.cut(inner)
    if kind == "hatch":                    # the car's tail with its hatch lifted
        body = _prism([(cx - h, cz - 0.55 * h), (cx + h, cz - 0.55 * h), (cx + 0.75 * h, cz + 0.1 * h), (cx - 0.75 * h, cz + 0.1 * h)], y0, y1)
        body = body.cut(_prism([(cx - 0.7 * h, cz - 0.35 * h), (cx + 0.7 * h, cz - 0.35 * h), (cx + 0.5 * h, cz - 0.05 * h),
                                (cx - 0.5 * h, cz - 0.05 * h)], y0 - 1, y1 + 1))
        lid = _prism([(cx - 0.75 * h, cz + 0.25 * h), (cx + 0.6 * h, cz + 0.85 * h), (cx + 0.7 * h, cz + 0.7 * h), (cx - 0.6 * h, cz + 0.12 * h)], y0, y1)
        return body.fuse(lid)
    if kind == "fuel":                     # the pump and its hose
        pump = _box(cx - 0.75 * h, cx + 0.2 * h, y0, y1, cz - h, cz + 0.8 * h).cut(_box(cx - 0.55 * h, cx, y0 - 1, y1 + 1, cz + 0.15 * h, cz + 0.6 * h))
        hose = _box(cx + 0.45 * h, cx + 0.62 * h, y0, y1, cz - 0.55 * h, cz + 0.45 * h).fuse(_box(cx + 0.2 * h, cx + 0.62 * h, y0, y1, cz + 0.3 * h, cz + 0.45 * h))
        return pump.fuse(hose)
    if kind == "bulb":                     # drawn round so it reads at any angle (D-721)
        return _ring_xz(cx, cz + 0.2 * h, 0.35 * h, 0.62 * h, y0, y1).fuse(_box(cx - 0.25 * h, cx + 0.25 * h, y0, y1, cz - 0.85 * h, cz - 0.35 * h))
    if kind == "mirror":                   # the door mirror's head on its arm
        head = _ring_xz(cx, cz, 0.45 * h, 0.75 * h, y0, y1)
        return head.fuse(_box(cx - 0.12 * h, cx + 0.12 * h, y0, y1, cz - h, cz - 0.6 * h))
    return _cyl_y(cx, cz, s / 2, y0, y1)


def _item(name, shape, kind="part", colour="part", **kw):
    d = {"name": name, "shape": shape, "kind": kind, "colour": colour}
    d.update(kw)
    return d


def board_solid(D, src, standin=False):
    """The board with its parts from its STEP (KiCad's frame: x right, y = -KiCad y, z up from its back), turned into the
    unit's: X = BOARD_IN + x, Y = the board's back - z, Z = the face's height - BOARD_IN + y."""
    m = FreeCAD.Matrix(1, 0, 0, D.ox, 0, 0, -1, D.y_b1, 0, 1, 0, D.face_h - D.oy, 0, 0, 0, 1)
    if src.get("step") is None or standin:
        return _box(D.bxl, D.bxr, D.y_b0, D.y_b1, D.bzb, D.bzt), True
    s = src["step"].copy()
    s.transformShape(m, True)
    return s, False


def build_insides(P, D, src, standin=False):
    out = []
    add = lambda name, shape, kind="part", colour="part", **kw: out.append(_item(name, shape, kind, colour, **kw))  # noqa: E731
    sh, stand = board_solid(D, src, standin)
    add("CUR board", sh, "plate", "board", standin=stand)
    cl, fl, sock = P["CAP_CLEAR"], P["CAP_FLANGE"], P["CAP_SOCKET"]
    # the caps: through the face, a flange behind it, a stem down over the switch; painted, the symbol left clear (D-713)
    for c in D.caps:
        x, z = c.c
        body = _box(x - c.w / 2 + cl, x + c.w / 2 - cl, -P["CAP_PROUD"], D.y_flange0, z - c.h / 2 + cl, z + c.h / 2 - cl)
        flange = _box(x - c.w / 2 - fl, x + c.w / 2 + fl, D.y_flange0, D.y_flange1, z - c.h / 2 - fl, z + c.h / 2 + fl)
        if c.kind == "key":                # over the TLL62's 2.9 x 4.04 stem, its white LED shining up it
            s = P["KEY_STEM"] / 2
            stem = _box(x - s, x + s, D.y_flange1, c.y_top + sock, z - s, z + s)
            stem = stem.cut(_box(x - 1.55, x + 1.55, c.y_top - 0.5, c.y_top + sock + 0.01, z - 2.12, z + 2.12))
        else:                              # over the TL2230's 3.0 x 2.0 plunger
            sw, sh_ = P["CAP_STEM_W"] / 2, P["CAP_STEM_H"] / 2
            stem = _box(x - sw, x + sw, D.y_flange1, c.y_top + sock, z - sh_, z + sh_)
            stem = stem.cut(_box(x - 1.6, x + 1.6, c.y_top - 0.5, c.y_top + sock + 0.01, z - 1.1, z + 1.1))
        cap = body.fuse(flange).fuse(stem)
        if c.kind == "hazard":             # its two guide pins (D-721)
            for (gx, gz) in D.guides:
                cap = cap.fuse(_cyl_y(gx, gz, P["HAZ_PIN_D"], D.y_flange1, D.y_b0 - (D.y_b0 - D.y_flange1) + P["HAZ_PIN_IN"] + 6.0))
        kind_s = P["SYMBOLS"].get(c.ref, "")
        size = P["SYMBOL"] if c.kind != "hazard" else 5.5
        sym = symbol(kind_s, x, z, size, -P["CAP_PROUD"] - 0.02, -P["CAP_PROUD"] + P["SYMBOL_DEPTH"])
        cap = cap.cut(sym).removeSplitter()
        add("%s cap (printed clear, painted; %s)" % (c.ref, c.value), cap, "part", "cap", moves=True)
        add("%s cap's symbol (%s, lit)" % (c.ref, kind_s), sym, "part", "symbol_red" if c.kind == "hazard" else "symbol", moves=True)
        # its trim ring over the vinyl's cut edge (D-707)
        tw = P["TRIM_W"]
        lip = _box(x - c.w / 2 - tw, x + c.w / 2 + tw, -P["TRIM_PROUD"], 0.0, z - c.h / 2 - tw, z + c.h / 2 + tw)
        sleeve = _box(x - c.w / 2 - P["TRIM_SLEEVE"], x + c.w / 2 + P["TRIM_SLEEVE"], 0.0, P["WRAP_T"],
                      z - c.h / 2 - P["TRIM_SLEEVE"], z + c.h / 2 + P["TRIM_SLEEVE"])
        ring = lip.fuse(sleeve).cut(_box(x - c.w / 2, x + c.w / 2, -1, P["WRAP_T"] + 1, z - c.h / 2, z + c.h / 2))
        add("%s trim ring (printed)" % c.ref, ring.removeSplitter(), "part", "trim")
    # the hazard's guide sleeves, glued on the board (D-721)
    for (gx, gz) in D.guides:
        sl = _cyl_y(gx, gz, P["HAZ_SLEEVE_D"], D.y_flange1 + 1.8 + 0.4, D.y_b0).cut(
            _cyl_y(gx, gz, P["HAZ_PIN_D"] + 2 * P["HAZ_GUIDE_CLEAR"], D.y_flange1, D.y_b0 + 1))
        add("hazard guide sleeve at X %s (printed, glued on the board)" % n(gx), sl, "part", "trim")
    # the mirror control: its knob on a stem to the SKRH's square stem; its well's trim ring
    sx, sz = D.stick.c
    st = P["STICK_STEM_SQ"] / 2 + 0.1
    sock = _box(sx - st, sx + st, D.stick_top - 0.5, D.stick_top + P["CAP_SOCKET"] + 0.01, sz - st, sz + st)
    sock.rotate(V(sx, 0, sz), V(0, 1, 0), 45)              # the SKRH stands turned 45 degrees (D-754)
    stem = _cyl_y(sx, sz, P["STICK_SHAFT_D"], P["WELL_DEPTH"] - 0.6, D.stick_top + P["CAP_SOCKET"]).cut(sock)
    kn = _cyl_y(sx, sz, P["STICK_KNOB_D"], -P["STICK_KNOB_PROUD"], P["WELL_DEPTH"] - 0.6)
    kn = kn.cut(_cyl_y(sx, sz, P["STICK_KNOB_D"] - 2.0, -P["STICK_KNOB_PROUD"] - 0.1, -P["STICK_KNOB_PROUD"] + 0.5))   # dished
    add("mirror control's knob (printed, D-713)", kn.fuse(stem).removeSplitter(), "part", "knob", moves=True)
    wr = D.stick.well_d / 2
    ring = _ring_xz(sx, sz, wr, wr + P["TRIM_W"], -P["TRIM_PROUD"], 0.0).fuse(_ring_xz(sx, sz, wr, wr + P["TRIM_SLEEVE"], 0.0, P["WRAP_T"]))
    add("mirror well's trim ring (printed)", ring, "part", "trim")
    mx, mz = D.mirror_sym
    add("mirror symbol in the well's floor (clear, lit)", symbol("mirror", mx, mz, 2.6, P["WELL_DEPTH"] - 0.02, P["WELL_DEPTH"] + 0.4),
        "part", "symbol")
    # the screen knob: as the CU's (D-713) - printed clear, painted, fluted, the bulb left clear; a D bore on the shaft
    kx, kz = D.knob.c
    r = D.knob.d / 2
    k = _cyl_y(kx, kz, D.knob.d, D.knob_front, D.knob_back)
    for i in range(P["KNOB_FLUTES"]):
        a = 2 * math.pi * i / max(P["KNOB_FLUTES"], 1)
        k = k.cut(_cyl_y(kx + r * math.cos(a), kz + r * math.sin(a), 0.6, D.knob_front + 1.0, D.knob_back + 0.1))
    bore = _cyl_y(kx, kz, P["ENC_SHAFT_D"] + 0.1, D.shaft_tip - 0.2, D.knob_back + 0.1).cut(
        _box(kx - 4, kx + 4, D.shaft_tip - 0.3, D.knob_back + 0.2, kz + P["ENC_FLAT"] - P["ENC_SHAFT_D"] / 2 + 0.05, kz + 4))
    k = k.cut(bore)
    bulb = symbol("bulb", kx, kz, 0.5 * D.knob.d, D.knob_front - 0.02, D.knob_front + P["SYMBOL_DEPTH"])
    k = k.cut(bulb).removeSplitter()
    add("screen knob %s x %s (printed clear, painted, D-713, D-761; ALPS EC09E's shaft cut, D-759)" % (n(D.knob.d), n(P["KNOB_PROUD"])),
        k, "part", "knob", moves=True)
    add("screen knob's bulb symbol (lit, D-721)", bulb, "part", "symbol", moves=True)
    # no trim ring at the shaft's hole: the knob covers the vinyl's cut edge, and its light pipe stands there
    # the light pipes, printed clear, each from its LED to its symbol
    for p in D.pipes:
        add("light pipe %s to %s" % (p.led, p.end), _tube(p.pts, p.d / 2), "part", "light")
    # the room behind for the pigtail's joints and the leads
    if D.j1 and D.j1.box:
        x0, x1, z0, z1 = D.X(D.j1.box[0]), D.X(D.j1.box[1]), D.Z(D.j1.box[3]), D.Z(D.j1.box[2])
        add("pigtail joints J1 (room)", _box(x0, x1, D.y_b1, D.y_b1 + P["SOLDER_JOINT_H"], z0, z1), "keepout")
    # the side screws into the cover's lip, the inserts in its back
    for x0, x1 in ((D.body[0] - P["SCREW_HEAD_H"], D.lip_in[0] + 0.2), (D.lip_in[1] - 0.2, D.body[1] + P["SCREW_HEAD_H"])):
        left = x0 < D.body[0]
        head = _cyl_x(D.screw_y, D.screw_z, P["SCREW_HEAD_D"], D.body[0] - P["SCREW_HEAD_H"], D.body[0]) if left else \
            _cyl_x(D.screw_y, D.screw_z, P["SCREW_HEAD_D"], D.body[1], D.body[1] + P["SCREW_HEAD_H"])
        core = P["SCREW_PILOT_D"]                        # a self-tapping screw drawn at its core: its thread cuts the pilot
        shank = _cyl_x(D.screw_y, D.screw_z, core, D.body[0], D.lip_in[0] + 0.2) if left else \
            _cyl_x(D.screw_y, D.screw_z, core, D.lip_in[1] - 0.2, D.body[1])
        add("M2 screw, the %s wall into the cover's lip" % ("left" if left else "right"), head.fuse(shank), "part", "metal")
    for (bx, bz) in D.bosses:
        add("M2 heat-set insert in the cover's back", _cyl_y(bx, bz, P["INSERT_D"], D.y_out + P["BOSS_H"] - P["INSERT_L"],
                                                             D.y_out + P["BOSS_H"]).cut(_cyl_y(bx, bz, 1.6, D.y_out, D.y_out + P["BOSS_H"] + 1)),
            "part", "brass")
    out += outside(P, D, src)
    return out


def outside(P, D, src):
    """The grommet, the pigtail to its DT04-12PA, the bracket behind the dash with its screws, the dash's skin."""
    out = []
    gx, gz = D.grommet
    gr = _cyl_y(gx, gz, P["GROMMET_HOLE_D"], D.y_c, D.y_out)
    gr = gr.fuse(_cyl_y(gx, gz, P["GROMMET_FLANGE_D"], D.y_c - P["GROMMET_FLANGE_T"], D.y_c))
    gr = gr.fuse(_cyl_y(gx, gz, P["GROMMET_FLANGE_D"], D.y_out, D.y_out + P["GROMMET_FLANGE_T"]))
    out.append(_item("grommet (rubber)", gr.cut(_cyl_y(gx, gz, P["PIGTAIL_D"], D.y_c - 5, D.y_out + 5)).removeSplitter(), "part", "boot"))
    # the pigtail: straight out through the bracket, then down behind the dash; its length to the receptacle
    a, b, c, d = D.pig
    out.append(_item("pigtail (P200, nine 20 AWG, about %s mm)" % n(P["PIGTAIL_L"]),
                     _tube([(q.x, q.y, q.z) for q in D.pig], P["PIGTAIL_D"] / 2.0), "part", "cable"))
    rec = src.get("dt12")
    if rec is not None:
        r = rec.copy()
        bb = r.BoundBox
        r.translate(V(-bb.Center.x, -bb.Center.y, -bb.ZMax))          # TE's model along its Z, its cable end on top
        name = "DT04-12PA receptacle (TE's model), DP-CUR (D-721)"
    else:
        r = _box(-12.0, 12.0, -10.0, 10.0, -45.0, 0.0)
        name = "DT04-12PA receptacle (a block: TE's model not here)"
    r = r.copy()
    r.translate(d)
    out.append(_item(name, r, "part", "dt", scene=rec is not None))
    # the bracket behind the dash (D-721): a plate on the cover's two inserts, its arms forward to the dash's back past the
    # cut-out, a foot screwed there each side - nothing of it seen from the cabin
    yb0, yb1 = D.y_out + P["BOSS_H"], D.y_out + P["BOSS_H"] + P["BRACKET_T"]
    zc, hw = D.face_h / 2.0, P["BRACKET_W"] / 2.0
    xl, xr = D.cut[0] - P["BRACKET_REACH"], D.cut[1] + P["BRACKET_REACH"]
    plate = _box(xl, xr, yb0, yb1, zc - hw, zc + hw)
    plate = plate.cut(_cyl_y(gx, gz, P["GROMMET_FLANGE_D"] + 2.0, yb0 - 1, yb1 + 1))
    arms = []
    for (x0, x1) in ((xl, xl + P["BRACKET_T"]), (xr - P["BRACKET_T"], xr)):
        arms.append(_box(x0, x1, D.dash[1], yb1, zc - hw, zc + hw))
    feet = [_box(xl, D.cut[0] - 0.5, D.dash[1], D.dash[1] + P["BRACKET_T"], zc - hw, zc + hw),
            _box(D.cut[1] + 0.5, xr, D.dash[1], D.dash[1] + P["BRACKET_T"], zc - hw, zc + hw)]
    br = plate
    for s in arms + feet:
        br = br.fuse(s)
    for (bx, bz) in D.bosses:
        br = br.cut(_cyl_y(bx, bz, 2.2, yb0 - 1, yb1 + 1))
    fx = [(xl + D.cut[0] - 0.5) / 2.0, (D.cut[1] + 0.5 + xr) / 2.0]
    for x in fx:
        br = br.cut(_cyl_y(x, zc, 2.4, D.dash[1] - 1, D.dash[1] + P["BRACKET_T"] + 1))
    out.append(_item("bracket behind the dash (printed ASA, D-721)", br.removeSplitter(), "part", "bracketprint"))
    for (bx, bz) in D.bosses:
        out.append(_item("M2 screw, the bracket into its insert", _cyl_y(bx, bz, P["SCREW_HEAD_D"], yb1, yb1 + P["SCREW_HEAD_H"]).fuse(
            _cyl_y(bx, bz, 2.0, yb0 - P["INSERT_L"] + 0.5, yb1)), "part", "metal"))
    for x in fx:
        out.append(_item("M2 screw, the bracket's foot into the dash's back", _cyl_y(x, zc, P["SCREW_HEAD_D"], D.dash[1] + P["BRACKET_T"],
                                                                                   D.dash[1] + P["BRACKET_T"] + P["SCREW_HEAD_H"]).fuse(
            _cyl_y(x, zc, 2.0, D.dash[0] + 0.6, D.dash[1] + P["BRACKET_T"])), "part", "metal"))
    # the dash's skin round the cut-out - a reference, not the CUR's
    m = P["DASH_MARGIN"]
    skin = _box(D.cut[0] - m, D.cut[1] + m, D.dash[0], D.dash[1], D.cut[2] - m, D.cut[3] + m).cut(
        _box(D.cut[0], D.cut[1], D.dash[0] - 1, D.dash[1] + 1, D.cut[2], D.cut[3]))
    for x in fx:
        skin = skin.cut(_cyl_y(x, zc, 1.6, D.dash[0] + 0.5, D.dash[1] + 1))
    out.append(_item("the dash's skin round the cut-out (a reference)", skin, "part", "ghost", ghost=True, scene=True))
    return out


def build_case(P, D):
    oc = P["OVERCUT"]
    wt = P["WRAP_T"]
    px0, px1, pz0, pz1 = D.print_box
    # the body: the printed face, the four walls, the ledge under the board's free edges
    face = _box(px0, px1, wt, D.y_face, pz0, pz1)
    holes = []
    for c in D.caps:
        holes.append(_box(c.c[0] - c.w / 2, c.c[0] + c.w / 2, -oc, D.y_face + oc, c.c[1] - c.h / 2, c.c[1] + c.h / 2))
    sx, sz = D.stick.c
    well = _cyl_y(sx, sz, D.stick.well_d, -oc, P["WELL_DEPTH"])
    stem_hole = _cyl_y(sx, sz, P["STICK_SHAFT_D"] + 2 * P["WELL_HOLE_CLEAR"], -oc, D.y_face + oc)
    kx, kz = D.knob.c
    shaft_hole = _cyl_y(kx, kz, P["ENC_SHAFT_D"] + 2 * P["KNOB_HOLE_CLEAR"], -oc, D.y_face + oc)
    pipe_holes = [_tube(p.pts, p.d / 2 + 0.1) for p in D.pipes]
    mx, mz = D.mirror_sym
    face = face.cut(well).cut(stem_hole).cut(shaft_hole).cut(symbol("mirror", mx, mz, 2.6, P["WELL_DEPTH"] - 0.1, P["WELL_DEPTH"] + 0.45))
    for h in holes + pipe_holes:
        face = face.cut(h)
    b, i = D.body, D.inner
    walls = _box(b[0], b[1], D.y_face, D.y_c, b[2], b[3]).cut(_box(i[0], i[1], D.y_face - oc, D.y_c + oc, i[2], i[3]))
    pads = [_box(x0, x1, D.y_b0 - P["LEDGE_H"], D.y_b0, z0, z1) for (x0, x1, z0, z1) in D.ledges]
    body = face.fuse(walls)
    for s in pads:
        body = body.fuse(s)
    for x0, x1 in ((b[0] - oc, i[0] + oc), (i[1] - oc, b[1] + oc)):
        body = body.cut(_cyl_x(D.screw_y, D.screw_z, P["SCREW_D"], x0, x1))
    body = body.removeSplitter()
    # the wrap: over the face's front and round its edges (D-707, D-717); cut at each opening for its trim ring's sleeve
    wrap = _box(0, D.face_w, 0, D.y_face, 0, D.face_h).cut(_box(px0, px1, wt, D.y_face + oc, pz0, pz1))
    for c in D.caps:
        s = P["TRIM_SLEEVE"]
        wrap = wrap.cut(_box(c.c[0] - c.w / 2 - s, c.c[0] + c.w / 2 + s, -oc, wt + 0.01, c.c[1] - c.h / 2 - s, c.c[1] + c.h / 2 + s))
    wrap = wrap.cut(_cyl_y(sx, sz, D.stick.well_d + 2 * P["TRIM_SLEEVE"], -oc, wt + 0.01))
    wrap = wrap.cut(_cyl_y(kx, kz, P["ENC_SHAFT_D"] + 2 * P["KNOB_HOLE_CLEAR"], -oc, wt + 0.01))
    for h in pipe_holes:
        wrap = wrap.cut(h)
    wrap = wrap.removeSplitter()
    # the stitching (D-727): a row of green stitches STITCH_IN from the face's edge, all round
    stitches = []
    if P["STITCH"]:
        si, L_, pit, sw = P["STITCH_IN"], P["STITCH_L"], P["STITCH_PITCH"], P["STITCH_W"] / 2
        y0, y1 = -P["STITCH_PROUD"], 0.0
        for (a0, a1, fixed, along) in ((si, D.face_w - si, si, "x"), (si, D.face_w - si, D.face_h - si, "x"),
                                       (si + pit, D.face_h - si - pit, si, "z"), (si + pit, D.face_h - si - pit, D.face_w - si, "z")):
            k = int((a1 - a0 - L_) // pit) + 1
            start = a0 + (a1 - a0 - (k - 1) * pit - L_) / 2.0
            for j in range(k):
                u = start + j * pit
                stitches.append(_box(u, u + L_, y0, y1, fixed - sw, fixed + sw) if along == "x" else
                                _box(fixed - sw, fixed + sw, y0, y1, u, u + L_))
    stitching = Part.makeCompound(stitches) if stitches else None
    # the rear cover: plate, lip, posts, grommet hole, screw pilots, the inserts' bosses behind
    plate = _box(b[0], b[1], D.y_c, D.y_out, b[2], b[3])
    lo, li = D.lip_out, D.lip_in
    lip = _box(lo[0], lo[1], D.y_c - P["COVER_LIP"], D.y_c, lo[2], lo[3]).cut(
        _box(li[0], li[1], D.y_c - P["COVER_LIP"] - oc, D.y_c + oc, li[2], li[3]))
    lid = plate.fuse(lip)
    for (px, pz) in D.posts:
        lid = lid.fuse(_cyl_y(px, pz, P["POST_D"], D.y_b1, D.y_c))
    for (bx, bz) in D.bosses:
        lid = lid.fuse(_cyl_y(bx, bz, P["BOSS_D"], D.y_out, D.y_out + P["BOSS_H"]))
        lid = lid.cut(_cyl_y(bx, bz, P["INSERT_D"], D.y_out + P["BOSS_H"] - P["INSERT_L"], D.y_out + P["BOSS_H"] + oc))   # as melted in
    gx, gz = D.grommet
    lid = lid.cut(_cyl_y(gx, gz, P["GROMMET_HOLE_D"], D.y_c - oc, D.y_out + oc))
    lid = lid.cut(_cyl_x(D.screw_y, D.screw_z, P["SCREW_PILOT_D"], lo[0] - oc, li[0] + oc))
    lid = lid.cut(_cyl_x(D.screw_y, D.screw_z, P["SCREW_PILOT_D"], li[1] - oc, lo[1] + oc))
    case = {"body": body, "wrap": wrap, "lid": lid.removeSplitter()}
    if stitching is not None:
        case["stitching"] = stitching
    return case, {}


# -------------------------------------------------------------------------------------- check --
def _vol(a, b):
    try:
        return a.common(b).Volume
    except Exception:  # noqa: BLE001
        return 0.0


def check(P, D, insides, case):
    res = []
    eps = P["VOLUME_EPS"]
    hits = []
    for it in insides:
        if it["kind"] == "keepout" or it.get("ghost"):
            continue
        for cname, cs in case.items():
            if cname == "stitching" or it["name"].startswith(("M2 screw, the left", "M2 screw, the right")) and cname == "body":
                continue
            v = _vol(it["shape"], cs)
            if v > eps:
                hits.append("%s in the %s (%.3f mm3)" % (it["name"], cname, v))
    res.append({"name": "interference, every inside part against the case", "ok": not hits,
                "detail": "; ".join(hits) if hits else "none - %d parts against %s" % (len(insides), ", ".join(sorted(case)))})
    board = next(it for it in insides if it["name"] == "CUR board")
    movers = [it for it in insides if it.get("moves") or it["colour"] in ("light", "trim")]
    hits = []
    if not board.get("standin"):
        for it in movers:
            v = _vol(it["shape"], board["shape"])
            if v > eps:
                hits.append("%s into the board's parts (%.3f mm3)" % (it["name"], v))
    for i, a in enumerate(movers):
        for b in movers[i + 1:]:
            if ("symbol" in a["name"]) or ("symbol" in b["name"]):
                continue
            v = _vol(a["shape"], b["shape"])
            if v > eps:
                hits.append("%s against %s (%.3f mm3)" % (a["name"], b["name"], v))
    res.append({"name": "the caps, knobs, pipes and rings against the board's parts and each other", "ok": not hits,
                "detail": "; ".join(hits) if hits else ("none - %d parts%s" % (len(movers), " (the board a stand-in: its parts not checked)"
                                                                                    if board.get("standin") else ""))})
    res.append({"name": "every lit LED reaches its symbol", "ok": not D.dark,
                "detail": ("unlit: " + ", ".join(D.dark)) if D.dark else ", ".join("%s to %s" % (p.led, p.end) for p in D.pipes)})
    v = case["body"].Volume + case["lid"].Volume
    res.append({"name": "the case's plastic", "ok": None, "detail": "%.1f cm3 of %s, the body and the cover" % (v / 1000.0, P["MATERIAL"])})
    return res


def numbers(P, D):
    return {"face_w": D.face_w, "face_h": D.face_h, "body_w": D.body_w, "body_h": D.body_h, "board": [D.bw, D.bh, D.t],
            "board_front": D.y_b0, "box_depth": D.y_out, "depth_overall": D.y_out + P["BOSS_H"] + P["BRACKET_T"] - D.knob_front,
            "cut_out": [D.cut[1] - D.cut[0], D.cut[3] - D.cut[2]],
            "front_install_line": "INSTALL: from the front - the shell (%s x %s) through a cut-out %s x %s in the dash, the face (%s x %s) "
                                  "over its edge; behind, the bracket on the cover's two inserts and its two feet on the dash's back "
                                  "(D-721)." % (n(D.body_w), n(D.body_h), n(D.cut[1] - D.cut[0]), n(D.cut[3] - D.cut[2]), n(D.face_w), n(D.face_h))}


def export_boards(D):
    """Where the app's model (export_glb.py) puts the board's own glb: behind the face (child_place)."""
    return {"plate": [D.bxl, D.bxr, D.y_b0, D.y_b1, D.bzb, D.bzt]}


def run(P, src, U):
    res = {"rc": 1, "problems": [], "checks": [], "numbers": None, "notes": list(src["notes"]), "insides": None, "case": None, "D": None}
    problems, D, _M = validate(P, src, U)
    res["D"] = D
    if problems:
        res["problems"] = problems
        return res
    insides = build_insides(P, D, src)
    case, _f = build_case(P, D)
    res["checks"] = check(P, D, insides, case)
    res["numbers"] = numbers(P, D)
    res["notes"] += D.notes
    res["insides"], res["case"] = insides, case
    res["rc"] = 1 if any(c["ok"] is False for c in res["checks"]) else 0
    return res


# ------------------------------------------------------------------------------------ outputs --
def clear_outputs(outdir):
    gone = []
    for name in OUTPUTS + tuple("%s-view-%s.svg" % (NAME, v) for v in VIEWS) + ("%s-front_shell.step" % NAME, "%s-rear_cover.step" % NAME):
        path = os.path.join(outdir, name)
        if os.path.exists(path):
            os.remove(path)
            gone.append(name)
    return gone


def write_model(outdir, insides, case):
    """cur-assembly.FCStd, the assembly STEP, one STEP per case part, an exploded STEP and parts/<name>.step each."""
    for old in ("front_shell", "rear_cover"):                     # Y71's names
        p = os.path.join(outdir, "%s-%s.step" % (NAME, old))
        if os.path.exists(p):
            os.remove(p)
    files = []
    doc = FreeCAD.newDocument("cur_unit")
    shapes = []
    for name, s in case.items():
        o = doc.addObject("Part::Feature", "case_" + name)
        o.Shape = s
        shapes.append(s)
        q = os.path.join(outdir, "%s-%s.step" % (NAME, name))
        s.exportStep(q)
        files.append(q)
    for it in insides:
        if it["kind"] == "keepout":
            continue
        o = doc.addObject("Part::Feature", CU._safe(it["name"])[:60])
        o.Label = it["name"]
        o.Shape = it["shape"]
        shapes.append(it["shape"])
    p = os.path.join(outdir, "%s.FCStd" % NAME)
    if os.path.exists(p):
        os.remove(p)
    doc.saveAs(p)
    files.append(p)
    Part.makeCompound(shapes).exportStep(os.path.join(outdir, "%s.step" % NAME))
    files.append(os.path.join(outdir, "%s.step" % NAME))
    ex = []
    for name, sh in case.items():
        ex.append(sh.translated({"lid": V(0, 30, 0), "wrap": V(0, -45, 0), "stitching": V(0, -45, 0)}.get(name, V(0, 0, 0))))
    for it in insides:
        if it["kind"] == "keepout" or it.get("ghost"):
            continue
        c, nm = it["colour"], it["name"]
        d = V(0, -70, 0) if c in ("cap", "symbol", "symbol_red", "knob", "trim") else V(0, -25, 0) if c == "light" else \
            V(0, 15, 0) if nm == "CUR board" else V(0, 55, 0) if nm.startswith(("bracket", "M2 screw, the bracket", "M2 heat")) else V(0, 0, 0)
        ex.append(it["shape"].translated(d))
    Part.makeCompound(ex).exportStep(os.path.join(outdir, "%s-exploded.step" % NAME))
    files.append(os.path.join(outdir, "%s-exploded.step" % NAME))
    pd = os.path.join(outdir, "parts")
    os.makedirs(pd, exist_ok=True)
    for f in os.listdir(pd):
        if f.endswith(".step"):
            os.remove(os.path.join(pd, f))
    seen = {}
    for name, sh in [("case " + k, v) for k, v in case.items()] + [(it["name"], it["shape"]) for it in insides
                                                                  if it["kind"] != "keepout" and not it.get("ghost")]:
        base = CU._safe(name).lower()[:60]
        seen[base] = seen.get(base, 0) + 1
        sh.exportStep(os.path.join(pd, base + ("" if seen[base] == 1 else "-%d" % seen[base]) + ".step"))
    files.append(pd + os.sep + "(%d parts)" % sum(seen.values()))
    FreeCAD.closeDocument(doc.Name)
    return files


def write_views(P, outdir, insides, case, D):
    """Four orthographic line drawings by hidden-line projection: parts in black (hidden edges grey dashes), rooms kept
    clear in blue; on the front view the board's outline in orange."""
    import TechDraw
    M = FreeCAD.Matrix
    looks = {"front": M(1, 0, 0, 0, 0, 0, 1, 0, 0, -1, 0, 0, 0, 0, 0, 1), "back": M(-1, 0, 0, 0, 0, 0, 1, 0, 0, 1, 0, 0, 0, 0, 0, 1),
             "side": M(0, 1, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 0, 0, 0, 1), "top": M(1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1)}
    said = {"front": "from the driver's seat", "back": "from behind, the pigtail leaving",
            "side": "from the right, the face to the left", "top": "from above, the face down"}
    keep = [it for it in insides if not it.get("ghost") and it["kind"] != "keepout" and not it["name"].startswith(("pigtail (", "DT04"))]
    solids = Part.makeCompound([it["shape"] for it in keep] + [s for k, s in case.items() if k != "stitching"])
    rooms = Part.makeCompound([it["shape"] for it in insides if it["kind"] == "keepout"])
    files = []
    m, sw, dfl = P["VIEW_MARGIN"], P["VIEW_STROKE"], P["VIEW_DEFLECTION"]
    for view in VIEWS:
        a = solids.copy()
        a.transformShape(looks[view])
        b = rooms.copy()
        b.transformShape(looks[view])
        bb = FreeCAD.BoundBox(a.BoundBox)
        bb.add(b.BoundBox)
        pa = TechDraw.projectEx(a, V(0, 0, 1))
        pb = TechDraw.projectEx(b, V(0, 0, 1)) if view in ("side", "top", "back") else None
        flip = bb.YMax + bb.YMin
        w, h = bb.XLength + 2 * m, bb.YLength + 4 * m
        svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="%.1fmm" height="%.1fmm" viewBox="%.2f %.2f %.2f %.2f">'
               % (w, h, bb.XMin - m, bb.YMin - m, w, h), "<title>Control Unit Remote (CUR) - %s</title>" % view,
               '<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="white"/>' % (bb.XMin - m, bb.YMin - m, w, h)]
        svg.append('<g fill="none" stroke="#9a9a9a" stroke-width="%.3f" stroke-dasharray="%.2f %.2f">' % (sw / 2.0, 4 * sw, 4 * sw))
        svg += ['<path d="%s"/>' % d for k in (5, 8) for d in CU._paths(pa[k], flip, dfl)]
        svg.append("</g>")
        if pb:
            svg.append('<g fill="none" stroke="#2f6fb5" stroke-width="%.3f" stroke-dasharray="%.2f %.2f">' % (sw, 8 * sw, 4 * sw))
            svg += ['<path d="%s"/>' % d for k in (0, 3) for d in CU._paths(pb[k], flip, dfl)]
            svg.append("</g>")
        svg.append('<g fill="none" stroke="black" stroke-width="%.3f" stroke-linecap="round">' % sw)
        svg += ['<path d="%s"/>' % d for k in (0, 3) for d in CU._paths(pa[k], flip, dfl)]
        svg.append("</g>")
        extra = "; blue = room kept for the pigtail's joints" if pb else ""
        if view == "front":
            svg.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="none" stroke="#d9730d" stroke-width="%.3f" '
                       'stroke-dasharray="%.2f %.2f"/>' % (D.bxl, flip - D.bzt, D.bw, D.bh, sw, 8 * sw, 4 * sw))
            extra = "; orange = the board's %s x %s outline" % (n(D.bw), n(D.bh))
        for k, line in enumerate(("CUR - %s (%s), %.1f x %.1f mm" % (view, said[view], bb.XLength, bb.YLength),
                                  "the D-602 face in vinyl (D-707, D-721); the board rev %s (fab B), the makers' switches" % G.REV,
                                  "nothing measured or bought (R11)%s" % extra)):
            svg.append('<text x="%.2f" y="%.2f" font-family="sans-serif" font-size="%.2f">%s</text>'
                       % (bb.XMin, bb.YMax + (1.2 + 0.55 * k) * m, m / 4.0, line))
        svg.append("</svg>")
        path = os.path.join(outdir, "%s-view-%s.svg" % (NAME, view))
        with open(path, "w") as f:
            f.write("\n".join(svg) + "\n")
        files.append(path)
    return files


# ------------------------------------------------------------------------------------- report --
def report_json(path, P, U, res, files, views_note):
    def plain(v):
        if isinstance(v, (list, tuple)):
            return [plain(x) for x in v]
        if isinstance(v, dict):
            return {k: plain(x) for k, x in v.items()}
        return v
    L.save(path, {"what": "Control Unit Remote (CUR) 3D model (Y113; D-602, D-721, D-759) - nothing measured (R11)",
                  "rc": res["rc"], "built": res["case"] is not None, "problems": res["problems"], "notes": res["notes"],
                  "numbers": res["numbers"], "checks": res["checks"], "parameters": {k: plain(v) for k, v in P.items()},
                  "confirm": U.CONFIRM, "files": [os.path.basename(f) for f in files], "views": views_note})


def print_report(P, U, res, files, views_note, gone):
    D, N = res["D"], res["numbers"]
    bar = "=" * 96
    print(bar)
    print("Control Unit Remote (CUR) - 3D MODEL (Y113; D-602, D-721, D-759) - nothing measured (R11)")
    print(bar)
    if res["problems"]:
        print("REFUSED - %d fit rule%s failed; nothing was built:" % (len(res["problems"]), "" if len(res["problems"]) == 1 else "s"))
        for p in res["problems"]:
            print("  - " + p)
        if gone:
            print("removed the stale outputs of the last good build: " + ", ".join(gone))
        print("exit code 1")
        return
    print(N["front_install_line"])
    print("SIZE: face %s x %s; shell %s x %s; board %s x %s x %s." % (n(D.face_w), n(D.face_h), n(D.body_w), n(D.body_h), n(D.bw), n(D.bh), n(D.t)))
    print("DEPTH: the board's front %s behind the face's front (the TL2230s under their caps), the box %s deep, %s with "
          "the bracket and the knob." % (n(D.y_b0), n(D.y_out), n(N["depth_overall"])))
    for note in res["notes"]:
        print("NOTE: " + note)
    print()
    print("checks:")
    for c in res["checks"]:
        mark = {True: "ok  ", False: "FAIL", None: "--  "}[c["ok"]]
        print("  %s %s: %s" % (mark, c["name"], c["detail"]))
    print()
    print("confirm (guesses until measured or bought - %d)" % len(U.CONFIRM))
    for f in files:
        print("  wrote %-36s %s" % (os.path.basename(f), ("%9d bytes" % os.path.getsize(f)) if os.path.isfile(f) else ""))
    if views_note:
        print("  views: " + views_note)
    print("exit code %d" % res["rc"])


# ------------------------------------------------------------------------------------ selftest --
OUTCOMES = CU.OUTCOMES


def selftest(U, src):
    """Rebuild under each parameter set of the table's SELFTEST, in memory (no files written), and hold each to the
    outcome stored with it. Exit 0 every set as expected; 1 an outcome differs; 3 a set crashed."""
    import traceback
    rows, crashed = [], False
    quick = dict(src, step=None)                    # the board as a slab: the fit rules and the case, quickly
    for label, over, expect in U.SELFTEST:
        P = copy.deepcopy(U.P)
        P.update(copy.deepcopy(over))
        want = OUTCOMES.get(expect, "?? %r" % (expect,))
        try:
            res = run(P, quick, U)
        except Exception:  # noqa: BLE001
            traceback.print_exc()
            rows.append((label, want, "CRASH", "see the traceback above", []))
            crashed = True
            continue
        if res["problems"]:
            rows.append((label, want, "REFUSED", "%d fit rule%s" % (len(res["problems"]), "" if len(res["problems"]) == 1 else "s"), res["problems"]))
            continue
        fails = [c for c in res["checks"] if c["ok"] is False]
        N = res["numbers"]
        size = "face %s x %s, shell %s x %s, %s deep" % (n(N["face_w"]), n(N["face_h"]), n(N["body_w"]), n(N["body_h"]), n(N["box_depth"]))
        rows.append((label, want, "BUILT, FAILS" if fails else "BUILT CLEAR", size, ["%s: %s" % (c["name"], c["detail"]) for c in fails]))
    print("=" * 96)
    print("Control Unit Remote (CUR) 3D model - self-test: %d parameter sets" % len(rows))
    print("=" * 96)
    wrong = 0
    for label, want, got, size, why in rows:
        same = want == got
        wrong += 0 if same else 1
        print("%-5s %-13s %-13s %s" % ("ok" if same else "DIFF", want, got, label))
        print("%-33s %s" % ("", size))
        for w in why:
            print("%-33s - %s" % ("", w))
    rc = 3 if crashed else (1 if wrong else 0)
    print("-" * 96)
    print("%s - exit code %d" % ("a parameter set CRASHED" if crashed else
                                 ("%d of %d sets did NOT come out as expected" % (wrong, len(rows))) if wrong else
                                 "all %d sets came out as expected" % len(rows), rc))
    return rc

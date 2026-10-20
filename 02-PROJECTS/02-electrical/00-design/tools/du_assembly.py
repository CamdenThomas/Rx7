"""du_assembly.py - the Display Unit's 3D model (DU plan Y116 / Y122; D-724, D-725, D-721, D-742). Run by mockup.py (and
export_glb_fc.py for the app) through FreeCAD's headless interpreter:

    /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd 02-PROJECTS/02-electrical/00-design/tools/mockup.py --pass du-assembly

Holds no dimension: every number is display-unit/data/du_assembly_params.py's; the carrier and the HDMI bridge are read
from their own STEPs when they are laid out (a slab with its parts stands in before), the pigtail's receptacles from
TE's DT 12 models in 03-cad's library. What it draws, in the params' frame (X across the face from its left seen by
the driver, Y back from the face's front, Z up from the face's bottom):

  the case      the body (side walls, the tray the boards stand on with its cable slots, the lid's corner columns, the
                fixing tabs), the rear lid with the plugs' opening, the printed face (the bezel) and its vinyl wrap,
                the hood over the plugs that tapers into the pigtail's boot
  the insides   the HannStar panel; the ME817EV, the HDMI bridge, the scaler and the LVDS converter (their outlines and
                fixings from the makers' figures, their parts as blocks where no model is), the carrier; every lead
                between them - the RGB FFC, the HDMI coupler, the LVDS cable, the scaler's 12 V feed, the host ribbon,
                the antenna and its coax, the Teensy's USB lead; the vertical Micro-Fit headers and their plugs; screws
                and inserts
  outside       the pigtail's trunk and two legs to TE's DT04-12PB / -12PC, each leg turned to face the harness

Then it holds every inside solid against the case and the boards and the parts against each other, and writes the
model. Exit codes as mockup.py says.
"""
import json
import math
import os

import FreeCAD
import Part
from FreeCAD import Vector as V

import parts
from cu_assembly import NS, n, box, cyl_y, cyl_z, cyl_x, fuse, placed, tube, slug, fp_at  # noqa: F401

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))
LIB = os.path.join(ROOT, "02-PROJECTS", "03-cad", "model", "library", "electrical")
DT = {"B": os.path.join(LIB, "deutsch-dt04-12pa-te", "c-dt04-12pa-a-3d.stp"),
      "C": os.path.join(LIB, "deutsch-dt04-12pa-te", "c-dt04-12pa-a-3d.stp")}      # key B / C share key A's body
NAME = "du-assembly"
CASE_PARTS = ("body", "lid", "face", "wrap", "hood")
OUTPUTS = tuple("%s%s" % (NAME, e) for e in (".FCStd", ".step", "-exploded.step")) + tuple(
    "%s-%s.step" % (NAME, p) for p in CASE_PARTS)
TOL = 0.5


def _item(name, shape, kind="part", colour="part", **kw):
    d = {"name": name, "shape": shape, "kind": kind, "colour": colour}
    d.update(kw)
    return d


def flat_ribbon(pts, w, t=0.3, normal=V(0, 1, 0), vert_across=V(1, 0, 0)):
    """A flat cable along a polyline, lying with its face square to `normal` (the boards' plane): its width across the
    path in that plane; a leg along the normal itself stands its width along X."""
    segs = []
    pts = [p if isinstance(p, FreeCAD.Vector) else V(*p) for p in pts]
    for a, b in zip(pts, pts[1:]):
        d = b.sub(a)
        if d.Length < 1e-6:
            continue
        across = d.cross(normal)
        if across.Length < 1e-6:
            across = V(vert_across.x, vert_across.y, vert_across.z)
        across.normalize()
        thick = across.cross(d)
        thick.normalize()
        c = [a.add(across * (w / 2)), a.sub(across * (w / 2)), b.sub(across * (w / 2)), b.add(across * (w / 2))]
        face = Part.Face(Part.makePolygon(c + [c[0]]))
        segs.append(face.extrude(thick * t))
    return Part.makeCompound(segs)


# ------------------------------------------------------------------------------------------------- sources --
def load_source(cad_dir, P):
    src = {"problems": [], "notes": [], "steps": {}, "dt": {}}
    for b in ("du-carrier", "du-hdmi-bridge"):
        p = parts.board_file(b, "step")
        if os.path.exists(p):                                # the boards as laid out (Y121, the bridge's rev 0.02)
            try:
                src["steps"][b] = Part.read(p)
            except Exception as e:  # noqa: BLE001
                src["notes"].append("%s.step unreadable (%s): its blocks stand in" % (b, e))
        else:
            src["notes"].append("%s.step is not there (kicad-cli pcb export step): its blocks stand in" % b)
    for k, p in DT.items():
        if os.path.exists(p):
            src["dt"][k] = Part.read(p)
        else:
            src["notes"].append("TE's DT04-12PA model is not in 03-cad's library: a block stands in")
    return src


# ------------------------------------------------------------------------------------------------- numbers --
def derive(P):
    D = NS(notes=[], problems=[])
    D.FT = P["FACE_PRINT_T"] + P["WRAP_T"]
    side = P["DISP_CLR"] + P["SIDE_ROOM"] + P["WALL"]
    top = P["DISP_CLR"] + P["TOP_ROOM"] + P["WALL"]
    D.CW, D.CH = P["DISP_W"] + 2 * side, P["DISP_H"] + 2 * top
    D.face_w, D.face_h = D.CW + 2 * P["BORDER"], D.CH + 2 * P["BORDER"]
    D.x0, D.x1 = P["BORDER"], P["BORDER"] + D.CW
    D.z0, D.z1 = P["BORDER"], P["BORDER"] + D.CH
    D.dx0, D.dz0 = D.x0 + side, D.z0 + top                     # the display's outline, bottom-left
    D.yg0 = D.FT + P["TAPE"]                                    # the glass's front
    D.yg1 = D.yg0 + P["DISP_T"]
    D.yt0 = D.yg0 + P["DISP_T_MAX"] + P["TRAY_GAP"]             # the tray
    D.yt1 = D.yt0 + P["TRAY_T"]
    D.yb0 = D.yt1 + P["STANDOFF"]                               # the boards' underside
    D.yb1 = D.yb0 + P["BOARD_T"]
    tallest = max([b[5] for b in P["BOARDS"]] + [P["CARRIER_PARTS_H"]])
    D.yl0 = D.yb1 + tallest + P["LID_CLR"]                      # the lid
    D.y_back = D.yl0 + P["LID"]
    # the carrier and its headers in the unit's frame
    D.cx0, D.cz0 = D.dx0 + P["CARRIER_X"], D.dz0 + P["CARRIER_Z"]
    D.cw, D.ch = P["CARRIER_W"], P["CARRIER_H"]
    D.heads = [(D.cx0 + hx, D.cz0 + hz) for (hx, hz) in P["HEADERS"]]
    D.plug_top = D.yb1 + P["HEADER_H"] + P["PLUG_H"]
    hw, hh, hd = P["HOOD"]
    hxc = sum(x for x, _ in D.heads) / len(D.heads)
    hzc = sum(z for _, z in D.heads) / len(D.heads)
    D.hood = (hxc - hw / 2, hzc - hh / 2, hxc + hw / 2, hzc + hh / 2, hd)
    D.boot_c = V(hxc, D.y_back + hd + P["BOOT_L"], hzc)
    D.legs = legs(P, D)
    D.conns = [NS(name="DP-ICU-%s" % k, X=g["face"].x, Y=g["face"].y, Z=g["face"].z, rx=g["rx"], rz=g["rz"],
                  part="DT04-12P%s" % k, fitted=True, row="pigtail") for k, g in D.legs.items()]
    return D


def legs(P, D):
    """The pigtail's two legs out of the trunk's end, each turned to face where the harness comes from (HARNESS_FROM),
    B to one side and C to the other (as the CU's, cu_assembly.pigtail_legs)."""
    T = D.boot_c.add(V(0, P["TRUNK_L"], 0))
    h = V(*P["HARNESS_FROM"])
    out = {}
    for key, s, L in (("B", -1, P["LEG_B_L"]), ("C", 1, P["LEG_C_L"])):
        d0 = h.sub(T)
        d0.normalize()
        u = d0.cross(V(0, 0, 1))
        if u.Length < 1e-6:
            u = V(1, 0, 0)
        u.normalize()
        start = T.add(V(0, 10.0, 0))
        knee = start.add(u * (s * P["LEG_DX"]))
        d = h.sub(knee)
        d.normalize()
        end = knee.add(d * L)
        face = end.add(d * 36.3)                                # TE's DT04-12PA, cable end to mating face
        out[key] = {"path": [V(T.x, T.y - 4.0, T.z), start, knee, knee.add(d * 6.0), end], "end": end, "face": face,
                    "d": d, "rz": round(math.degrees(math.asin(max(-1.0, min(1.0, -d.x)))), 2),
                    "rx": round(math.degrees(math.atan2(d.z, d.y)), 2)}
    return out


def validate(P, src, U=None):
    problems = []
    for k in ("WALL", "LID", "TRAY_T", "STANDOFF", "BOARD_T", "FACE_PRINT_T", "WRAP_T"):
        if not isinstance(P.get(k), (int, float)) or P[k] <= 0:
            problems.append("%s is %r: it must be a positive number of mm" % (k, P.get(k)))
    if problems:
        return problems, NS(notes=[], conns=[]), None
    D = derive(P)
    # every board inside the display's outline, none over another (they lie in one layer, D-724)
    rects = [(b[0], b[6], b[7], b[6] + b[2], b[7] + b[3]) for b in P["BOARDS"]]
    rects.append(("carrier", P["CARRIER_X"], P["CARRIER_Z"], P["CARRIER_X"] + P["CARRIER_W"], P["CARRIER_Z"] + P["CARRIER_H"]))
    for nm, a0, b0, a1, b1 in rects:
        if a0 < -0.01 or b0 < -0.01 or a1 > P["DISP_W"] + 0.01 or b1 > P["DISP_H"] + 0.01:
            problems.append("%s (%s..%s across, %s..%s up) runs past the display's %s x %s: move or shrink it"
                            % (nm, n(a0), n(a1), n(b0), n(b1), n(P["DISP_W"]), n(P["DISP_H"])))
    for i, r in enumerate(rects):
        for q in rects[i + 1:]:
            if r[1] < q[3] - 0.01 and q[1] < r[3] - 0.01 and r[2] < q[4] - 0.01 and q[2] < r[4] - 0.01:
                problems.append("%s and %s overlap in the boards' layer: move one" % (r[0], q[0]))
    if P["HOOD"][2] < D.plug_top - D.y_back + 2.0:
        problems.append("the hood's %s behind the lid is less than the plugs' %s past it and 2 of air: deepen HOOD"
                        % (n(P["HOOD"][2]), n(D.plug_top - D.y_back)))
    D.notes.append("the box %s x %s x %s (the face %s x %s), the boards' layer %s to %s behind the face"
                   % (n(D.CW), n(D.CH), n(D.y_back), n(D.face_w), n(D.face_h), n(D.yb0), n(D.yl0)))
    D.problems = problems
    return problems, D, None


# ------------------------------------------------------------------------------------------------- insides --
def board_world(P, D, x0, z0):
    """A board placed in the display's frame (its bottom-left at x0, z0): a function (bx, bz, by) -> the unit's frame,
    bx / bz on the board from its bottom-left, by the height over its top (negative under it)."""
    def to(bx, bz, by=0.0):
        return V(D.dx0 + x0 + bx, D.yb1 + by, D.dz0 + z0 + bz)
    return to


def blk(to, bx0, bz0, bx1, bz1, h0, h1):
    a, b = to(bx0, bz0, h0), to(bx1, bz1, h1)
    return box(min(a.x, b.x), min(a.y, b.y), min(a.z, b.z), max(a.x, b.x), max(a.y, b.y), max(a.z, b.z))


# each board's parts the boards carry no model of, (name, bx0, bz0, bx1, bz1, height, colour) on its back face; the
# places on the ME817EV off its own figure (00-CAR SP-8281), the rest the makers' classes - confirm on the parts in hand
PARTS = {
    "ME817EV": [("BT817 (QFN-64)", 73.1, 74.5, 82.1, 83.5, 0.9, "chip"), ("CN1 RGB 50-pin FFC", 65.7, 58.0, 95.7, 63.5, 2.5, "ffcconn"),
                ("LVDS 40-pin FFC", 17.5, 94.0, 42.5, 98.5, 2.0, "ffcconn"), ("CN7 2 x 8 header", 114.2, 65.2, 119.3, 85.5, 8.5, "header"),
                ("CN8 2 x 8 host header", 103.2, 40.5, 108.3, 60.8, 8.5, "header"),
                ("USB-C 1", 72.1, -0.8, 81.1, 6.6, 3.2, "usbc"), ("USB-C 2", 124.7, -0.8, 133.7, 6.6, 3.2, "usbc"),
                ("flash (SOIC-16)", 30.0, 71.0, 44.0, 77.0, 1.75, "chip"), ("audio amp", 152.0, 60.0, 158.0, 73.0, 1.6, "chip"),
                ("DIP switch", 10.0, 38.0, 18.0, 48.0, 4.0, "switch"), ("buck inductor", 63.0, 18.0, 69.0, 24.0, 3.0, "chip"),
                ("CTP 10-pin x 3", 80.0, 93.0, 126.0, 97.5, 2.0, "ffcconn"), ("TS CTP 10-pin", 148.0, 93.0, 158.0, 97.5, 2.0, "ffcconn")],
    "HDMI bridge": [("HDMI type-A receptacle (Molex 2086581001)", 15.5, 52.0, 30.5, 63.0, 6.1, "hdmi"),
                    ("FH12-50S (the RGB FFC from CN1)", -0.5, 16.0, 5.0, 46.0, 2.3, "ffcconn"),
                    ("TFP410 (HTQFP-64)", 17.0, 22.0, 29.0, 34.0, 1.2, "chip"), ("AP2112K-3.3", 35.0, 10.0, 38.0, 13.0, 1.1, "chip"),
                    ("J3 5 V in (JST XH 2-way)", 36.0, 45.0, 43.5, 50.75, 7.0, "header")],
    "scaler": [("HDMI type-A receptacle", 15.5, -1.0, 30.5, 10.5, 6.1, "hdmi"), ("USB-A", 40.0, -1.0, 54.5, 13.0, 6.6, "usba"),
               ("micro-SD slot", 60.0, 2.0, 74.0, 17.0, 2.0, "switch"), ("DC jack 5.5 / 2.1", 96.0, 2.0, 107.5, 16.0, 11.0, "jack"),
               ("scaler (QFP-128) and its heatsink", 42.0, 22.0, 56.0, 36.0, 7.0, "heatsink"),
               ("LVDS out 2 x 15 header", 38.0, 43.0, 68.0, 47.5, 6.0, "header"),
               ("backlight 6-pin", 88.0, 40.0, 100.0, 45.0, 6.0, "header"), ("keypad 7-pin", 6.0, 41.0, 20.0, 45.5, 6.0, "header")],
    "LVDS converter": [("50-pin LVDS FFC to the panel", 2.0, 5.0, 6.5, 35.0, 2.3, "ffcconn"),
                       ("2 x 15 from the scaler", 12.0, 5.0, 16.5, 35.0, 6.0, "header")],
}


def build_insides(P, D, src, standin=False):
    out = []
    # ---- the display: the glass (black), its frame behind, the LVDS PCB's bump along its bottom (where it is: confirm)
    dx0, dz0 = D.dx0, D.dz0
    W, H = P["DISP_W"], P["DISP_H"]
    glass = box(dx0, D.yg0, dz0, dx0 + W, D.yg0 + 1.1, dz0 + H)
    frame = box(dx0, D.yg0 + 1.1, dz0, dx0 + W, D.yg1, dz0 + H)
    bump = box(dx0 + 10.0, D.yg1, dz0 + 1.0, dx0 + W - 10.0, D.yg0 + P["DISP_T_MAX"], dz0 + 14.0)
    lv = box(dx0 + P["LVDS_X"] - 15.0, D.yg0 + P["DISP_T_MAX"] - 0.1, dz0 + 4.0, dx0 + P["LVDS_X"] + 15.0,
             D.yg0 + P["DISP_T_MAX"], dz0 + 9.0)
    out.append(_item("HannStar HSD123KPW2-D10 glass (00-CAR SP-8279)", glass, "part", "glass"))
    # the picture on the active area (Y122): the firmware's drive page (tools/du_screen.py), a skin on the glass's front
    ax0 = dx0 + (W - P["ACTIVE_W"]) / 2.0
    az0 = dz0 + (H - P["ACTIVE_H"]) / 2.0 + P["ACTIVE_DZ"]
    out.append(_item("the screen's picture - the drive page as the firmware draws it", box(ax0, D.yg0 - 0.05, az0, ax0 + P["ACTIVE_W"],
                                                                                         D.yg0 - 0.01, az0 + P["ACTIVE_H"]),
                     "part", "picture"))
    out.append(_item("the panel's frame and backlight", fuse([frame, bump]).cut(lv), "part", "panel"))
    out.append(_item("the panel's 50-pin LVDS connector", lv, "part", "ffcconn"))
    # ---- the four boards and the carrier on their standoffs
    for (name, part, w, h, t, ph, x0, z0, holes, colour) in P["BOARDS"]:
        to = board_world(P, D, x0, z0)
        step = None if standin else (src.get("steps", {}).get("du-hdmi-bridge") if name == "HDMI bridge" else None)
        if step is not None:                                # its own STEP, seen from its component side (KiCad's frame)
            o = to(0, 0, 0)
            out.append(_item("%s (%s)" % (name, part), placed(step, step_rows(o, w, h, t)), "board", colour))
            for (hx, hz) in holes:
                c = to(hx, hz, 0)
                out.append(_item("%s standoff M3 x %s" % (name, n(P["STANDOFF"])), cyl_y(c.x, c.z, 2.75, D.yt1, D.yb0), "part", "brass"))
            continue
        slab = blk(to, 0, 0, w, h, -t, 0)
        for (hx, hz) in holes:
            c = to(hx, hz, 0)
            slab = slab.cut(cyl_y(c.x, c.z, 1.6, D.yb0 - 0.1, D.yb1 + 0.1))
        out.append(_item("%s (%s)" % (name, part), slab, "board", colour))
        if step is None:
            for (pn, a0, b0, a1, b1, hh, col) in PARTS.get(name, []):
                out.append(_item("%s: %s" % (name, pn), blk(to, a0, b0, a1, b1, 0, hh), "part", col))
        for (hx, hz) in holes:
            c = to(hx, hz, 0)
            out.append(_item("%s standoff M3 x %s" % (name, n(P["STANDOFF"])), cyl_y(c.x, c.z, 2.75, D.yt1, D.yb0), "part", "brass"))
            out.append(_item("%s screw M3" % name, fuse([cyl_y(c.x, c.z, 1.5, D.yb0 - 2.0, D.yb1),
                                                         cyl_y(c.x, c.z, 2.75, D.yb1, D.yb1 + 2.0)]), "part", "metal"))
    out += carrier(P, D, None if standin else src)
    out += leads(P, D)
    if not standin:
        out += outside(P, D, src)
    else:
        out += outside(P, D, {})
    return out


def step_rows(o, w, h, t):
    """A board's STEP (x = KiCad's x, y = -KiCad's y, z up from its underside), KiCad's frame being the board seen from
    its component side - from behind the DU, x toward the driver's left - put with its bottom-left (as the driver sees
    it) at o: world X = o.x + w - x, Z = o.z + h + y, Y = the underside + z."""
    return [[-1, 0, 0, o.x + w], [0, 0, 1, o.y - t], [0, 1, 0, o.z + h]]


WIRE_COLOUR = {"RED": "wire", "BLK": "wire_black", "YEL": "wire_yellow", "GRN": "wire_green", "GRY": "wire_grey",
               "WHT": "wire_white"}


def mated_plugs(P, D, to):
    """The pigtail's two Micro-Fit 43025-1200 plugs on the carrier's vertical headers (D-743): each housing over its
    header with the latch arm on the second row's side and its catch, the twelve wire entries at its back, a 20 AWG
    wire out of each cavity the record wires (PIGTAIL_COLOURS), the wires gathered up through the hood into the boot."""
    out = []
    c = D.boot_c
    hd = P["HOOD"][2]
    wr = P["WIRE_D"] / 2.0
    for i, (hx, hz) in enumerate(P["HEADERS"]):
        key = "BC"[i]
        h0, h1 = P["HEADER_H"] - 2.6, P["HEADER_H"] + P["PLUG_H"]       # it sits 2.6 down over the header's top
        body = blk(to, hx - 5.3, hz - 11.4, hx + 5.3, hz + 11.4, h0, h1)
        # the wire entries: a square well per cavity at the back face, two columns of six at 3.0
        for r in range(2):
            for k in range(6):
                bx, bz = hx - 1.5 + 3.0 * r, hz - 7.5 + 3.0 * k
                body = body.cut(blk(to, bx - 1.05, bz - 1.05, bx + 1.05, bz + 1.05, h1 - 2.0, h1 + 0.1))
        latch = blk(to, hx + 5.3, hz - 2.0, hx + 6.4, hz + 2.0, h0 + 1.0, h1 - 1.0).fuse(
            blk(to, hx + 6.4, hz - 2.0, hx + 7.2, hz + 2.0, h1 - 3.0, h1 - 1.0))        # the arm and its press tab
        out.append(_item("Micro-Fit 43025-1200 plug, the pigtail's leg %s" % key, body, "part", "nylon"))
        out.append(_item("its latch arm", latch, "part", "nylon"))
        cols = P["PIGTAIL_COLOURS"][key]
        for cav, col in enumerate(cols, start=1):
            r, k = (cav - 1) // 6, (cav - 1) % 6
            bx, bz = hx - 1.5 + 3.0 * r, hz - 7.5 + 3.0 * k
            a = to(bx, bz, h1 - 1.5)
            up = to(bx, bz, h1 + 3.0)
            fan = (len(out) % 5 - 2) * 0.9
            # gathered to the bore before the hood's back wall (a 3.2 mm circle round its centre), then down the boot
            ox, oz = fan * 0.6, ((k - 2.5) * 0.9 + (r - 0.5) * 1.8) * 0.55 + (i - 0.5) * 1.6
            bore = V(c.x + ox, D.y_back + hd - 3.5, c.z + oz)
            end = V(c.x + ox, D.y_back + hd + P["BOOT_L"] - 2.0, c.z + oz)
            mid = V((up.x + bore.x) / 2.0, D.y_back + hd * 0.45, (up.z + bore.z) / 2.0)
            out.append(_item("pigtail %s %d (%s)" % (key, cav, col), tube([a, up, mid, bore, end], wr), "cable",
                             WIRE_COLOUR.get(col, "wire")))
    return out


def carrier(P, D, src=None):
    """The carrier at its Y116 outline: the slab, the Teensy 4.1 on its low-profile kit, the XIAO, the two vertical
    Micro-Fit headers and their plugs, the buck, the CAN transceiver, the IMU board, the host header (Y121 lays it out)."""
    out = []
    to = board_world(P, D, P["CARRIER_X"], P["CARRIER_Z"])
    W, H = P["CARRIER_W"], P["CARRIER_H"]
    nw = P["CARRIER_NOTCH"]
    slab = blk(to, 0, 0, W, H, -P["BOARD_T"], 0).cut(blk(to, W - nw, -1.0, W + 1.0, nw, -P["BOARD_T"] - 1.0, 1.0))
    corners = list(P["CARRIER_HOLES"])
    for (hx, hz) in corners:
        c = to(hx, hz)
        slab = slab.cut(cyl_y(c.x, c.z, 1.6, D.yb0 - 0.1, D.yb1 + 0.1))
    step = (src or {}).get("steps", {}).get("du-carrier")
    if step is not None:                                    # the board as laid out (Y121): its parts are its own models
        out.append(_item("DU carrier (P103) rev 1.00", placed(step, step_rows(to(0, 0, 0), W, H, P["BOARD_T"])), "carrier", "board"))
        for (hx, hz) in corners:
            c = to(hx, hz)
            out.append(_item("carrier standoff M3", cyl_y(c.x, c.z, 2.75, D.yt1, D.yb0), "part", "brass"))
        out += mated_plugs(P, D, to)
        return out
    out.append(_item("DU carrier (P103), its Y116 outline %s x %s" % (n(W), n(H)), slab, "board", "board"))
    for (hx, hz) in corners:
        c = to(hx, hz)
        out.append(_item("carrier standoff M3", cyl_y(c.x, c.z, 2.75, D.yt1, D.yb0), "part", "brass"))
    out.append(_item("Teensy 4.1 on its low-profile kit (P277 class)", fuse([blk(to, 2.0, 52.0, 63.0, 70.0, 0.0, 8.9),
                                                                            blk(to, 2.0, 52.0, 63.0, 70.0, 9.0, 10.6)]), "part", "teensy"))
    out.append(_item("XIAO ESP32-C3 on its socket (P116)", blk(to, 63.5, 52.0, 81.3, 73.0, 0.0, 7.0), "part", "teensy"))
    out.append(_item("LMR36015 buck and its inductor", blk(to, 8.0, 8.0, 22.0, 18.0, 0.0, 4.0), "part", "chip"))
    out.append(_item("68 uF 63 V input capacitor", cyl_y(to(30, 12).x, to(30, 12).z, 4.0, D.yb1, D.yb1 + 10.2), "part", "electrolytic"))
    out.append(_item("TCAN1042 CAN transceiver", blk(to, 40.0, 8.0, 45.0, 14.0, 0.0, 1.75), "part", "chip"))
    out.append(_item("LSM6DSOX IMU board (Adafruit 4517)", blk(to, 48.0, 30.0, 73.4, 47.8, 0.0, 4.0), "part", "board"))
    out.append(_item("host header to the ME817EV's CN8 (2 x 8 box header)", blk(to, 6.0, 30.0, 31.4, 39.0, 0.0, 9.0), "part", "header"))
    for (ref, x0, z0, w, h, ht) in P["CARRIER_PLUGS"]:
        what = {"J2": "the kit's 12 V, Micro-Fit 43045-0212", "J6": "the bridge's 5 V, JST XH 2-way",
                "J7": "the kit's dimming and enable, JST XH 3-way"}[ref]
        out.append(_item("%s %s" % (ref, what), blk(to, x0, z0, x0 + w, z0 + h, 0.0, ht), "part", "header"))
    for i, (hx, hz) in enumerate(P["HEADERS"]):
        key = "BC"[i]
        hdr = blk(to, hx - 5.1, hz - 10.95, hx + 5.1, hz + 10.95, 0.0, P["HEADER_H"])
        plug = blk(to, hx - 5.3, hz - 11.4, hx + 5.3, hz + 11.4, P["HEADER_H"], P["HEADER_H"] + P["PLUG_H"])
        out.append(_item("Micro-Fit 43045-1212 vertical header (DP-ICU-%s inside)" % key, hdr, "part", "nylon"))
        out.append(_item("Micro-Fit 43025-1200 plug, the pigtail's leg %s" % key, plug, "part", "nylon"))
    return out


def leads(P, D):
    """Every lead between the boards (D-724): the RGB FFC from the ME817EV's CN1 to the bridge, the HDMI coupler from the
    bridge to the scaler, the LVDS cable from the converter to the panel through the tray's slot (it runs in the
    standoffs' gap), the scaler's 12 V feed from the carrier, the host ribbon from the carrier to CN8, the Teensy's USB
    lead into the hood, the XIAO's antenna on the lid and its coax."""
    out = []
    b = {x[0]: x for x in P["BOARDS"]}

    def at(name, bx, bz, by=0.0):
        r = b[name]
        return board_world(P, D, r[6], r[7])(bx, bz, by)
    car = board_world(P, D, P["CARRIER_X"], P["CARRIER_Z"])
    # the RGB FFC: CN1's mouth (toward the ME817EV's bottom) down, then across over the low parts to the bridge's FH12
    a = at("ME817EV", 80.7, 58.0, 1.2)
    e = at("HDMI bridge", 2.2, 31.0, 1.2)
    y = D.yb1 + 4.5
    out.append(_item("RGB 50-way 0.5 mm FFC, ME817EV CN1 to the bridge (P119)",
                     flat_ribbon([a, V(a.x, y, a.z - 4.0), V(a.x, y, 30.0 + D.dz0 - 0.0), V(e.x - 6.0, y, 30.0 + D.dz0), V(e.x - 6.0, y, e.z),
                                  V(e.x - 2.0, e.y, e.z)], 27.0), "cable", "ffc"))
    # the HDMI coupler: the bridge's receptacle up to the scaler's, mouth to mouth
    lo, hi = at("HDMI bridge", 23.0, 63.0, 3.0), at("scaler", 23.0, -1.0, 3.0)
    out.append(_item("HDMI male-to-male coupler, bridge to scaler (confirm one for the %s mm gap)" % n(hi.z - lo.z),
                     fuse([box(lo.x - 7.0, lo.y - 2.3, lo.z - 9.0, lo.x + 7.0, lo.y + 2.3, hi.z + 9.0),
                           box(lo.x - 10.5, lo.y - 4.2, lo.z + 0.5, lo.x + 10.5, lo.y + 4.2, hi.z - 0.5)]), "part", "hdmi"))
    # the LVDS cable: the converter's FFC, down into the standoffs' gap, along to the panel's connector, through the slot
    c0 = at("LVDS converter", 4.2, 20.0, 1.2)
    gap = (D.yt1 + D.yb0) / 2.0
    lv = V(D.dx0 + P["LVDS_X"], D.yg0 + P["DISP_T_MAX"] + 0.2, D.dz0 + 6.5)
    xg = at("LVDS converter", -3.0, 0.0).x                     # down beside the converter, between it and the scaler
    zr = D.dz0 + 30.0                                           # its run across, clear of the walls (27 wide)
    out.append(_item("LVDS 50-way FFC, the converter to the panel (in the standoffs' gap, through the tray's slot)",
                     Part.makeCompound([flat_ribbon([c0, V(xg, c0.y, c0.z), V(xg, gap, c0.z), V(xg, gap, zr), V(lv.x, gap, zr),
                                                     V(lv.x, gap, D.dz0 + 7.0)], 27.0, vert_across=V(0, 0, 1)),
                                        flat_ribbon([V(lv.x, gap, D.dz0 + 7.0), V(lv.x, lv.y, D.dz0 + 7.0)], 27.0)]),
                     "cable", "ffc"))
    # the scaler's 12 V feed (switched on the carrier, D-268) to its DC jack, and the host ribbon to CN8
    pl = {r[0]: r for r in P["CARRIER_PLUGS"]}

    def plug_top(ref):
        r = pl[ref]
        return car(r[1] + r[3] / 2.0, r[2] + r[4] / 2.0, r[5])
    run = D.yl0 - 2.5                                           # the leads' level, under the lid
    j = at("scaler", 101.75, 9.0, 5.5)
    s0 = plug_top("J2")
    for dxw, col in ((-1.0, "wire"), (1.0, "wire_black")):
        out.append(_item("the kit's 12 V lead (J2 to the scaler's DC jack)", tube(
            [V(s0.x + dxw, s0.y, s0.z), V(s0.x + dxw, run, s0.z), V(j.x + dxw, run, s0.z), V(j.x + dxw, run, j.z - 7.0),
             V(j.x + dxw, j.y + 5.5, j.z - 7.0)], 0.6), "cable", col))
    b5 = at("HDMI bridge", 39.75, 47.9, 7.0)
    s6 = plug_top("J6")
    for dxw, col in ((-0.6, "wire"), (0.6, "wire_black")):
        out.append(_item("the bridge's 5 V lead (J6 to its J3)", tube(
            [V(s6.x + dxw, s6.y, s6.z), V(s6.x + dxw, run - 1.5, s6.z), V(b5.x + dxw, run - 1.5, s6.z),
             V(b5.x + dxw, run - 1.5, b5.z), V(b5.x + dxw, b5.y, b5.z)], 0.45), "cable", col))
    bl = at("scaler", 94.0, 42.5, 6.0)
    s7 = plug_top("J7")
    for k, (dxw, col) in enumerate(((-1.2, "wire_white"), (0.0, "wire_white"), (1.2, "wire_black"))):
        out.append(_item("the kit's dimming lead (J7 to its backlight header)", tube(
            [V(s7.x + dxw, s7.y, s7.z), V(s7.x + dxw, run - 3.0, s7.z), V(s7.x + dxw, run - 3.0, bl.z - 3.0),
             V(bl.x + dxw, run - 3.0, bl.z - 3.0), V(bl.x + dxw, bl.y, bl.z)], 0.4), "cable", col))
    h0 = car(18.7, 34.5, 9.5)
    h1 = at("ME817EV", 105.75, 50.65, 9.0)
    out.append(_item("host ribbon, 16-way 1.27 mm, the carrier to the ME817EV's CN8",
                     flat_ribbon([h0, V(h0.x, D.yb1 + 12.0, h0.z), V(h1.x + 10.0, D.yb1 + 12.0, h1.z), V(h1.x, h1.y + 3.0, h1.z)], 20.3),
                     "cable", "ribbon"))
    # the Teensy's USB lead from its micro-B (the kit's left end) to the hood, beside the plugs (D-724, D-742)
    u0 = car(3.0, 61.0, 9.8)
    hx0, hz0, hx1, hz1, hd = D.hood
    out.append(_item("the Teensy's USB lead inside the case (micro-B to USB-C, D-742)",
                     tube([u0, V(u0.x - 3.0, u0.y, u0.z), V(u0.x - 3.0, D.yl0 - 3.0, u0.z), V(hx0 + 5.5, D.yl0 - 3.0, hz1 - 7.0),
                           V(hx0 + 5.5, D.y_back + 4.0, hz1 - 7.0)], P["USB_LEAD_D"] / 2.0), "cable", "cable"))
    # the antenna on the lid's inside above the carrier, its coax to the XIAO's U.FL
    aw, ah = P["ANTENNA"]
    xw = D.x1 - P["WALL"]                                       # the right wall's inside
    az = D.dz0 + P["ANTENNA_Z"]
    ay = (D.yt1 + D.yl0) / 2.0
    out.append(_item("XIAO ESP32-C3 FPC antenna on the right wall's inside", box(xw - 0.2, ay - ah / 2, az - aw / 2, xw, ay + ah / 2,
                                                                               az + aw / 2), "part", "antenna"))
    xc = car(72.0, 72.0, 7.0)
    out.append(_item("antenna coax (U.FL)", tube([xc, V(xc.x, D.yl0 - 1.5, xc.z), V(xw - 1.5, D.yl0 - 1.5, xc.z + 8.0),
                                                  V(xw - 1.5, ay, az - aw / 2 - 1.0)], 0.55), "cable", "cable"))
    return out


def outside(P, D, src):
    """The pigtail: its trunk out of the hood's boot, two legs each turned to face the harness, TE's DT04-12P at each."""
    out = []
    hx0, hz0, hx1, hz1, hd = D.hood
    c = D.boot_c
    T = c.add(V(0, P["TRUNK_L"], 0))
    out.append(_item("DU pigtail trunk (sleeved: 14 conductors and the USB lead)", tube([V(c.x, D.y_back + 2.0, c.z), T],
                                                                                      P["TRUNK_D"] / 2.0), "cable", "cable"))
    for key, g in D.legs.items():
        out.append(_item("DU pigtail leg %s" % key, tube(g["path"], P["LEG_D"] / 2.0), "cable", "cable"))
        rec = src.get("dt", {}).get(key)
        if rec is not None:
            r = rec.copy()
            bb = r.BoundBox
            # TE's model: its long axis is the mate; put its wire end at the origin along +Y first
            ax = max((bb.XLength, "x"), (bb.YLength, "y"), (bb.ZLength, "z"))[1]
            if ax == "z":
                r.rotate(V(0, 0, 0), V(1, 0, 0), -90)
            elif ax == "x":
                r.rotate(V(0, 0, 0), V(0, 0, 1), 90)
            bb = r.BoundBox
            r.translate(V(-bb.Center.x, -bb.YMin, -bb.Center.z))
            name = "DT04-12P%s receptacle (TE's key A model), DP-ICU-%s" % (key, key)
        else:
            r = box(-12.0, 0, -9.0, 12.0, 36.3, 9.0)
            name = "DT04-12P%s receptacle (a block), DP-ICU-%s" % (key, key)
        r = r.copy()
        r.transformShape(FreeCAD.Placement(g["end"], FreeCAD.Rotation(V(0, 1, 0), g["d"])).toMatrix(), True)
        out.append(_item(name, r, "part", "dt", scene=rec is not None))
    # the USB lead branches out of the trunk's end toward the glovebox, a USB-C plug at the hub (D-742)
    u = T.add(V(60.0, 30.0, 0))
    out.append(_item("Teensy USB lead on toward the glovebox hub", tube([V(T.x, T.y - 6.0, T.z), T.add(V(15.0, 10.0, 0)), u],
                                                                         P["USB_LEAD_D"] / 2.0), "cable", "cable"))
    out.append(_item("Teensy USB lead's plug, USB-C at the hub (D-742)", fuse([box(u.x, u.y - 6.0, u.z - 3.4, u.x + 16.0, u.y + 6.0, u.z + 3.4),
                                                                              box(u.x + 16.0, u.y - 4.2, u.z - 1.3, u.x + 22.6, u.y + 4.2, u.z + 1.3)]),
                     "part", "usb"))
    return out


# ------------------------------------------------------------------------------------------------- the case --
def build_case(P, D):
    FT = D.FT
    W, H = D.face_w, D.face_h
    feats = {}
    # the body: the side walls from the face's back to the lid, the tray across the inside with its slots, the lid's
    # corner columns, the fixing tabs
    body = box(D.x0, FT, D.z0, D.x1, D.yl0, D.z1).cut(
        box(D.x0 + P["WALL"], FT - 0.1, D.z0 + P["WALL"], D.x1 - P["WALL"], D.yl0 + 0.1, D.z1 - P["WALL"]))
    tray = box(D.x0 + P["WALL"] - 0.1, D.yt0, D.z0 + P["WALL"] - 0.1, D.x1 - P["WALL"] + 0.1, D.yt1, D.z1 - P["WALL"] + 0.1)
    # its slots and lightening windows: the LVDS cable down to the panel, and one under each board's middle
    tray = tray.cut(box(D.dx0 + P["LVDS_X"] - 15.0, D.yt0 - 0.1, D.dz0 + 4.0, D.dx0 + P["LVDS_X"] + 15.0, D.yt1 + 0.1, D.dz0 + 10.0))
    for (name, part, w, h, t, ph, x0, z0, holes, colour) in P["BOARDS"]:
        if w > 40 and h > 40:
            tray = tray.cut(box(D.dx0 + x0 + 14, D.yt0 - 0.1, D.dz0 + z0 + 14, D.dx0 + x0 + w - 14, D.yt1 + 0.1, D.dz0 + z0 + h - 14))
    body = body.fuse(tray)
    # the hidden vents (D-720, Y119): three rows of five slots in the top wall and the bottom, behind the tray
    nv, vw, vl = P["VENTS"]
    rows = 3
    cols_n = nv // rows
    gap = (D.CW - 2 * P["WALL"] - 2 * 10.0 - cols_n * vl) / max(cols_n - 1, 1)
    for r in range(rows):
        y0 = D.yt1 + 2.0 + r * (vw + 3.0)
        for c in range(cols_n):
            x0 = D.x0 + P["WALL"] + 10.0 + c * (vl + gap)
            for zw in (D.z0, D.z1 - P["WALL"]):
                body = body.cut(box(x0, y0, zw - 0.1, x0 + vl, y0 + vw, zw + P["WALL"] + 0.1))
    feats["vents"] = (nv, vw, vl)
    # locating ribs round the display on the tray's front
    for (a0, b0, a1, b1) in ((D.dx0 - 1.6, D.dz0 + 20, D.dx0 - P["DISP_CLR"], D.dz0 + P["DISP_H"] - 20),
                             (D.dx0 + P["DISP_W"] + P["DISP_CLR"], D.dz0 + 20, D.dx0 + P["DISP_W"] + 1.6, D.dz0 + P["DISP_H"] - 20)):
        body = body.fuse(box(a0, D.yg0 + 1.0, b0, a1, D.yt0, b1))
    cols = [(D.x0 + P["WALL"] + 3.5, D.z0 + P["WALL"] + 3.5), (D.x1 - P["WALL"] - 3.5, D.z0 + P["WALL"] + 3.5),
            (D.x0 + P["WALL"] + 3.5, D.z1 - P["WALL"] - 3.5), (D.x1 - P["WALL"] - 3.5, D.z1 - P["WALL"] - 3.5)]
    D.lid_pts = cols
    for (x, z) in cols:
        body = body.fuse(cyl_y(x, z, 3.5, D.yt1 - 0.1, D.yl0)).cut(cyl_y(x, z, P["INSERT_D"] / 2.0, D.yl0 - P["INSERT_L"], D.yl0 + 0.1))
    # the boards' standoff holes in the tray, an insert each
    for (name, part, w, h, t, ph, x0, z0, holes, colour) in P["BOARDS"]:
        for (hx, hz) in holes:
            body = body.cut(cyl_y(D.dx0 + x0 + hx, D.dz0 + z0 + hz, 1.6, D.yt0 - 0.1, D.yt1 + 0.1))
    tw = P["TAB_W"]
    sw, sl = P["TAB_SLOT"]
    zc = (D.z0 + D.z1) / 2.0
    for side in (-1, 1):
        xw = D.x0 if side < 0 else D.x1
        xa, xb_ = (xw - 12.0, xw) if side < 0 else (xw, xw + 12.0)
        tab = box(xa, D.yl0 - tw, zc - 3.0, xb_, D.yl0, zc + 3.0)
        xs = xw + side * 6.5                                  # the slot's centre, an M5 screw into the binnacle's frame
        slot = box(xs - sw / 2, D.yl0 - tw / 2 - sl / 2, zc - 4.0, xs + sw / 2, D.yl0 - tw / 2 + sl / 2, zc + 4.0)
        body = body.fuse(tab.cut(slot))
    # the face's lugs: four on its back, inside the walls, a screw through each side wall (hidden in the binnacle)
    # the rear lid with the plugs' opening, its screws countersunk
    hx0, hz0, hx1, hz1, hd = D.hood
    lid = box(D.x0, D.yl0, D.z0, D.x1, D.y_back, D.z1).cut(box(hx0 + 2.0, D.yl0 - 0.1, hz0 + 2.0, hx1 - 2.0, D.y_back + 0.1, hz1 - 2.0))
    for (x, z) in cols:
        lid = lid.cut(cyl_y(x, z, 1.7, D.yl0 - 0.1, D.y_back + 0.1)).cut(cyl_y(x, z, 3.0, D.y_back - 1.5, D.y_back + 0.1))
    # the hood over the opening, tapering into the boot round the trunk
    hood = box(hx0, D.y_back, hz0, hx1, D.y_back + hd, hz1).cut(box(hx0 + 2.0, D.y_back - 0.1, hz0 + 2.0, hx1 - 2.0, D.y_back + hd - 2.0, hz1 - 2.0))
    c = D.boot_c
    cone = Part.makeCone(min(hx1 - hx0, hz1 - hz0) / 2.0 - 1.0, P["TRUNK_D"] / 2.0 + 1.5, P["BOOT_L"], V(c.x, D.y_back + hd, c.z), V(0, 1, 0))
    hood = hood.fuse(cone).cut(cyl_y(c.x, c.z, P["TRUNK_D"] / 2.0, D.y_back + hd - 2.1, c.y + 0.1))
    hood = hood.cut(cyl_y(c.x, c.z, P["TRUNK_D"] / 2.0 + 0.5, D.y_back + hd - 2.5, D.y_back + hd + 0.1))
    # the face: the printed bezel 0.6 under the wrap, its window (the active area plus WINDOW_MARGIN), its lugs
    aw, ah = P["ACTIVE_W"] + 2 * P["WINDOW_MARGIN"], P["ACTIVE_H"] + 2 * P["WINDOW_MARGIN"]
    wx0 = D.dx0 + (P["DISP_W"] - aw) / 2.0
    wz0 = D.dz0 + (P["DISP_H"] - P["ACTIVE_H"]) / 2.0 + P["ACTIVE_DZ"] - P["WINDOW_MARGIN"]
    window = box(wx0, -0.1, wz0, wx0 + aw, FT + 0.1, wz0 + ah)
    wt = P["WRAP_T"]
    face = box(wt, wt, wt, W - wt, FT, H - wt).cut(window)
    wrap = box(0, 0, 0, W, FT, H).cut(box(wt, wt, wt, W - wt, FT + 0.1, H - wt)).cut(window)
    # the face holds on by a skirt round the case's outside (the display leaves no room inside the walls): 1.6 thick,
    # 8 back from the face, two M2 screws up through it into the bottom wall, hidden under the binnacle's lip
    sk = 1.6
    skirt = box(D.x0 - sk, FT - 0.1, D.z0 - sk, D.x1 + sk, FT + 8.0, D.z1 + sk).cut(box(D.x0, FT - 0.2, D.z0, D.x1, FT + 8.1, D.z1))
    face = face.fuse(skirt)
    for x in (D.x0 + 40.0, D.x1 - 40.0):
        face = face.cut(cyl_z(x, FT + 4.0, 1.1, D.z0 - sk - 0.1, D.z0 + 0.1))
        body = body.cut(cyl_z(x, FT + 4.0, 0.8, D.z0 - 0.1, D.z0 + P["WALL"] + 0.1))
    feats["window"] = (n(aw), n(ah))
    return {"body": body, "lid": lid, "face": face, "wrap": wrap, "hood": hood}, feats


def export_boards(D):
    """Where the app's model puts the carrier's own glb: flat behind the display, its component side back. The glb's
    frame is the board's STEP's (x = KiCad's x, y = -KiCad's y, z up from its underside), KiCad's frame the board seen
    from behind: a half turn about z then -90 about x takes (x, y, z) to (-x, z, y), as step_rows does."""
    return {"carrier": {"move": [D.cx0 + D.cw, D.yb1 - 1.6, D.cz0 + D.ch], "turn": 180, "tilt": -90}}


# ------------------------------------------------------------------------------------------------- checks --
def check(P, D, insides, case):
    hits = []
    OUT = ("DU pigtail", "Teensy USB lead on", "Teensy USB lead's", "DT04-12P")
    for it in insides:
        if it["name"].startswith(OUT) or it["colour"] in ("metal", "brass"):
            continue
        for cname, cs in case.items():
            if cname == "hood" and it["name"].startswith(("Micro-Fit", "the Teensy's USB")):
                continue
            try:
                v = it["shape"].common(cs).Volume
            except Exception:  # noqa: BLE001
                continue
            if v > TOL:
                hits.append("%s into the %s: %s mm3" % (it["name"], cname, n(v)))
    solids = [it for it in insides if it["kind"] in ("board", "part") and it["colour"] not in ("metal", "brass")
              and not it["name"].startswith(OUT)]
    for i, a in enumerate(solids):
        for b in solids[i + 1:]:
            if not a["shape"].BoundBox.intersect(b["shape"].BoundBox):
                continue
            if {a["kind"], b["kind"]} == {"board", "part"} and (b["name"].split(":")[0] in a["name"] or a["name"].split(":")[0] in b["name"]
                                                                or "carrier" in a["name"].lower() + b["name"].lower()):
                continue                                    # a part standing on its own board
            if "Micro-Fit" in a["name"] and "Micro-Fit" in b["name"]:
                continue                                    # a plug on its header
            if "HDMI" in a["name"] and "HDMI" in b["name"]:
                continue                                    # the coupler in its receptacles
            try:
                v = a["shape"].common(b["shape"]).Volume
            except Exception:  # noqa: BLE001
                continue
            if v > TOL:
                hits.append("%s into %s: %s mm3" % (a["name"], b["name"], n(v)))
    for cab in [it for it in insides if it["kind"] == "cable" and not it["name"].startswith(OUT)]:
        for b in [it for it in insides if it["kind"] == "board" or it["colour"] in ("glass",)]:
            if not cab["shape"].BoundBox.intersect(b["shape"].BoundBox):
                continue
            try:
                v = cab["shape"].common(b["shape"]).Volume
            except Exception:  # noqa: BLE001
                continue
            if v > TOL:
                hits.append("%s into %s: %s mm3" % (cab["name"], b["name"], n(v)))
    return hits


def run(P, src, U):
    problems, D, _ = validate(P, src, U)
    res = {"rc": 0, "problems": problems, "D": D, "case": None, "insides": [], "checks": [], "notes": list(src["notes"])}
    if problems:
        res["rc"] = 1
        return res
    insides = build_insides(P, D, src)
    case, feats = build_case(P, D)
    hits = check(P, D, insides, case)
    res.update({"insides": insides, "case": case, "checks": hits, "feats": feats})
    res["notes"] += D.notes
    res["rc"] = 1 if hits else 0
    return res


def clear_outputs(outdir):
    gone = []
    for f in OUTPUTS:
        p = os.path.join(outdir, f)
        if os.path.exists(p):
            os.remove(p)
            gone.append(f)
    pd = os.path.join(outdir, "parts")
    if os.path.isdir(pd):
        for f in os.listdir(pd):
            if f.endswith(".step"):
                os.remove(os.path.join(pd, f))
    return gone


def write_model(outdir, insides, case):
    doc = FreeCAD.newDocument("du_assembly")
    shapes = []
    for name, s in case.items():
        o = doc.addObject("Part::Feature", "case_" + name)
        o.Shape = s
        shapes.append(s)
    for it in insides:
        o = doc.addObject("Part::Feature", "inside")
        o.Label = it["name"]
        o.Shape = it["shape"]
        shapes.append(it["shape"])
    files = [os.path.join(outdir, NAME + ".FCStd")]
    doc.saveAs(files[0])
    Part.makeCompound(shapes).exportStep(os.path.join(outdir, NAME + ".step"))
    files.append(os.path.join(outdir, NAME + ".step"))
    for name in CASE_PARTS:
        q = os.path.join(outdir, "%s-%s.step" % (NAME, name))
        case[name].exportStep(q)
        files.append(q)
    # the exploded view: the face forward, the lid and hood back, the boards out of the tray
    ex = []
    for name, s in case.items():
        ex.append(s.translated({"face": V(0, -60, 0), "wrap": V(0, -80, 0), "lid": V(0, 50, 0), "hood": V(0, 80, 0)}.get(name, V(0, 0, 0))))
    for it in insides:
        nm = it["name"]
        d = V(0, 0, 0)
        if nm.startswith(("HannStar", "the panel")):
            d = V(0, -30, 0)
        elif it["kind"] == "board" or ":" in nm or nm.startswith(("Teensy 4.1", "XIAO", "LMR", "68 uF", "TCAN", "LSM", "host header", "Micro-Fit")):
            d = V(0, 25, 0)
        ex.append(it["shape"].translated(d))
    Part.makeCompound(ex).exportStep(os.path.join(outdir, NAME + "-exploded.step"))
    files.append(os.path.join(outdir, NAME + "-exploded.step"))
    pd = os.path.join(outdir, "parts")
    os.makedirs(pd, exist_ok=True)
    for f in os.listdir(pd):
        if f.endswith(".step"):
            os.remove(os.path.join(pd, f))
    seen = {}
    for name, sh in [("case " + k, v) for k, v in case.items()] + [(it["name"], it["shape"]) for it in insides]:
        base = slug(name)[:90]
        seen[base] = seen.get(base, 0) + 1
        sh.exportStep(os.path.join(pd, base + ("" if seen[base] == 1 else "-%d" % seen[base]) + ".step"))
    files.append(pd + os.sep + "(%d parts)" % sum(seen.values()))
    FreeCAD.closeDocument(doc.Name)
    return files


def write_views(P, outdir, drawn, case, D):
    """Five line drawings, as the CU's (cu_assembly.write_views): front, back, side, top and the face at twice full size."""
    import cu_assembly as CU
    drawn = [it for it in drawn if not it["name"].startswith(("DU pigtail", "Teensy USB lead on", "Teensy USB lead's", "DT04-12P"))]
    files = CU.write_views(P, outdir, drawn, case, D)
    out = []
    for f in files:                                    # the CU's writer names them cu-assembly-view-*: these are the DU's
        if f.startswith("(") or not os.path.exists(f):
            out.append(f)
            continue
        g = f.replace("cu-assembly-view-", "du-assembly-view-")
        txt = open(f, encoding="utf-8").read().replace("Control Unit (D-709)", "Display Unit (D-724)").replace(
            "Control Unit -", "Display Unit -").replace("Y103 / Y143, drawn by tools/cu_assembly.py from cu_assembly_params.py",
                                                         "Y116 / Y122, drawn by tools/du_assembly.py from du_assembly_params.py")
        with open(g, "w", encoding="utf-8") as fh:
            fh.write(txt)
        os.remove(f)
        out.append(g)
    return out


def report_json(path, P, U, res, files, views):
    D = res["D"]
    out = {"rc": res["rc"], "problems": res["problems"], "checks": res["checks"], "notes": res["notes"],
           "files": [os.path.relpath(f, ROOT) for f in files if not str(f).startswith("(")],
           "size": None if res["case"] is None else {"W": round(D.face_w, 2), "H": round(D.face_h, 2), "D": round(D.y_back, 2)},
           "insides": [it["name"] for it in res["insides"]]}
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
        f.write("\n")


def print_report(P, U, res, files, views, gone):
    D = res["D"]
    if res["problems"]:
        print("REFUSED - nothing built:")
        for p in res["problems"]:
            print("  " + p)
        return
    print("DU 3D model (Y116 / Y122): face %s x %s, case %s x %s x %s deep (%s with the hood), %d insides" % (
        n(D.face_w), n(D.face_h), n(D.CW), n(D.CH), n(D.y_back), n(D.y_back + P["HOOD"][2] + P["BOOT_L"]), len(res["insides"])))
    for x in res["notes"]:
        print("  note: " + x)
    if res["checks"]:
        print("INTERFERENCES:")
        for h in res["checks"]:
            print("  " + h)
    else:
        print("  every solid clear")
    for f in files:
        print("  wrote " + (os.path.relpath(f, ROOT) if not str(f).startswith("(") else f))


def selftest(U, src):
    bad = 0
    for label, P, want in U.SELFTEST:
        problems, D, _ = validate(P, src, U)
        got = "refused" if problems else "clear"
        ok = got == want
        bad += not ok
        print("%s %-60s %s%s" % ("ok  " if ok else "FAIL", label, got, "" if ok else " (wanted %s)" % want))
    return 1 if bad else 0

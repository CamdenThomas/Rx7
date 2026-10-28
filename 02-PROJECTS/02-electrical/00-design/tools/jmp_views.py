#!/usr/bin/env python3
"""jmp_views.py - the jump box's views sheet, drawn from the record and the makers' figures, never from its CAD (Y187).

    python3 02-PROJECTS/02-electrical/00-design/tools/jmp_views.py

Writes jump-box/diagrams/jump-box-views.svg: the bay face (as seen from the engine bay), the cabin face (as seen from the
passenger footwell), a section through both studs from above, the firewall's cut, and every landing on the four stud ends.
Each view says which way is inboard and which is outboard: from the bay the passenger side is on your LEFT, from the cabin
on your RIGHT - the two faces are mirror images of each other, and the sheet draws them so.

The layout is an ideal from rules, not from jmp_box.py or its parameter table: the two studs on one line, STUD_PITCH apart
(D-824: two clamps never bridge), the box mirror-symmetric about the line between them wherever the parts allow; every
cable leaves downward or sideways, the bay's three straight down through the cap's underside; the cap and the doubler the
smallest rectangle that closes over the parts with MARGIN to spare; the doubler held to the firewall by two pressed-in
studs at its sides, so the firewall takes four holes.

Reads (02-electrical): cables (gauge, colour, run), fuses (ratings), node_conductors box JMP (the landings), parts
(P313 P314 P317 P260 P055 P246 P318); the makers' figures are 00-CAR's, quoted by id below. Owns no fact; nothing measured
(R11): a figure marked est. is a class figure or a judgement - confirm it with the part in hand.
"""
import csv
import html
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DESIGN = os.path.dirname(HERE)
AREA = os.path.abspath(os.path.join(DESIGN, ".."))
OUT = os.path.join(DESIGN, "jump-box", "diagrams", "jump-box-views.svg")

# ---- the makers' figures (00-CAR) and the class figures (est.) the layout is built from - mm
STUD_PITCH = 75.0      # D-824: 70 at least, two jump clamps never bridge
MARGIN = 6.0           # every part from the cap's inside and from its neighbours
CAP_WALL = 3.0         # the printed cap's wall (est.)
PLATE_T = 3.0          # the doubler and the backing plate, 5052 (D-824, P318)
GASKET_T = 2.0         # P318's closed-cell sheet
FIREWALL_T = 0.9       # the FB's body steel (est.)
STUD_HOLE = 21.0       # a JBPT's hole (est. - its print not read, 00-CAR SP-8361)
COLLAR_R, COLLAR_H = 14.0, 10.0     # the JBPT's collar (est.)
LOCKNUT_R, LOCKNUT_H = 15.0, 8.0    # its panel nut (est.); 54.2 N-m (SP-8361)
LID_R = 19.0           # a flip lid's opening over a stud's end: a clamp's jaw (est.)
NUT_H, WASHER_T = 8.0, 2.0          # M10 (3/8) nut and washer
LUG = {"1/0": (9.0, 2.4, 13.5, 20.0), "2": (7.5, 2.0, 10.5, 18.0), "4": (6.5, 2.0, 8.5, 16.0), "6": (5.5, 1.6, 7.0, 14.0),
       "16": (3.5, 0.8, 3.0, 8.0)}  # palm r, palm t, barrel OD, barrel length (class figures)
OD = {"1/0": 12.5, "2": 9.0, "4": 7.5, "6": 6.0, "16": 2.4}
B2151 = dict(base=(20.0, 88.5), bus=2.5, insul=11.0, pitch=56.5, stud=44.5)   # 00-CAR SP-8351
B5191 = dict(base=(20.0, 60.0), back=14.0, pitch=28.25)                        # est. - half a 2151 (P317, read at Y184)
MRBF = dict(w=19.0, l=42.0, t=14.0, reach=27.0)                                 # an MRBF fuse (SP-8351's width; the rest est.)
APD = (90.0, 90.0, 60.0)                                                        # 00-CAR SP-8262
PEM_HOLE = 5.5         # an M5 pressed-in stud's clearance through the firewall and the backing plate
SCREW_IN = 7.0         # the cap's four M5 screws in from its corners

RED, BLACK, GREY, LIGHT, MUTED, TEXT = "#c62828", "#1c1c1c", "#8a8f96", "#e9ebee", "#57606a", "#1f2328"


def table(name):
    with open(os.path.join(AREA, "data", name + ".csv"), newline="", encoding="utf-8") as f:
        rd = csv.DictReader(f)
        return {r[rd.fieldnames[0]]: r for r in rd}


# ================================================================================ the layout ==
def layout():
    """Every part's place in the box's own frame: x outboard (toward the passenger fender), y down the firewall, the
    studs on y = 0. Returns {name: value} - the views draw from it and nothing else."""
    L = {}
    xp, xn = -STUD_PITCH / 2, STUD_PITCH / 2            # the + stud inboard, the - outboard
    L["xp"], L["xn"] = xp, xn
    # the bay: C15 and C17 straight down from their studs; F18's 5191 up from the + stud, the MRBF on it, C07's lug toward
    # the centre line and C07 down the centre line between the studs - three grommets in a row, one on the centre line
    pr, _t, _od, bl = LUG["1/0"]
    L["c15_end"] = pr * 1.6 + bl                        # a 1/0 lug's barrel end below its stud
    fy = -B5191["pitch"]                                # the 5191's fuse stud, above the + stud
    L["f18_stud"] = fy
    L["f18_own"] = fy - MRBF["reach"]
    L["f18_top"] = fy - (MRBF["l"] - 8.0)
    L["b5191"] = (xp - B5191["base"][0] / 2, -(B5191["base"][1] - B5191["back"]), xp + B5191["base"][0] / 2, B5191["back"])
    p6, _t6, _od6, bl6 = LUG["6"]
    L["c07_end"] = xp + p6 * 1.6 + bl6                  # C07's barrel toward the centre line
    top = min(L["f18_top"], L["f18_own"] - p6) - MARGIN
    bottom = L["c15_end"] + 10.0 + MARGIN               # the lug's shrink, then the grommet
    half = max(abs(xp) + LID_R + MARGIN, abs(xp) + OD["1/0"] / 2 + MARGIN)
    L["cap_in"] = (-half, top, half, bottom)
    L["cap"] = (-half - CAP_WALL, top - CAP_WALL, half + CAP_WALL, bottom + CAP_WALL)
    L["doubler"] = L["cap"]                             # the doubler is the cap's own outline: nothing outside it
    x0, y0, x1, y1 = L["cap"]
    L["cap_screws"] = [(sx * (x1 - SCREW_IN), y) for sx in (-1, 1) for y in (y0 + SCREW_IN, y1 - SCREW_IN)]
    L["pem"] = [(sx * (x1 - SCREW_IN), 0.0) for sx in (-1, 1)]       # on the studs' line: the cut one row of four holes
    # the cabin: C04 and C11 sideways off their studs, mirror images, and down outside the plate's edges; the 2151 upright
    # on the + stud, C03 up off its upper fuse, C10 off its lower toward the centre line and up it between the studs; C16 up
    # off the - stud - three cables up, as the bay's three go down; the APD12 centred under the studs between C04's and
    # C11's drops
    L["c04_end"] = xp - (pr * 1.6 + bl)
    L["c11_end"] = xn + (pr * 1.6 + bl)
    own = B2151["pitch"] / 2 + MRBF["reach"]
    L["b2151_own"] = (-own, own)
    p2, _t2, _od2, bl2 = LUG["2"]
    apd_top = own + p2 + MARGIN + 2.0
    L["apd"] = (-APD[0] / 2, apd_top, APD[0] / 2, apd_top + APD[1])
    L["back"] = (x0, y0, x1, L["apd"][3] + MARGIN)
    # the stack through the studs (z: 0 the firewall's bay face, + into the bay)
    z = {"back0": -FIREWALL_T - PLATE_T, "fw0": -FIREWALL_T, "fw1": 0.0, "gk1": GASKET_T, "dbl1": GASKET_T + PLATE_T}
    z["nut1"] = z["dbl1"] + LOCKNUT_H
    z["c15_1"] = z["nut1"] + LUG["1/0"][1]
    z["ins1"] = z["c15_1"] + B2151["insul"]             # the 5191's insulator, as the 2151's
    z["bus1"] = z["ins1"] + B2151["bus"]
    z["bay_nut1"] = z["bus1"] + WASHER_T + NUT_H
    z["bay_end"] = z["bay_nut1"] + 3.0                  # two threads past the nut
    z["fuse1"] = z["bus1"] + MRBF["t"]
    z["c07_1"] = z["fuse1"] + LUG["6"][1] + WASHER_T + NUT_H * 0.81     # an M8 nut
    z["cap_in"] = max(z["bay_end"], z["c07_1"]) + MARGIN
    z["cap1"] = z["cap_in"] + CAP_WALL
    z["collar0"] = z["back0"] - COLLAR_H
    z["c04_0"] = z["collar0"] - LUG["1/0"][1]
    z["ins0"] = z["c04_0"] - B2151["insul"]
    z["bus0"] = z["ins0"] - B2151["bus"]
    z["cab_nut0"] = z["bus0"] - WASHER_T - NUT_H
    z["cab_end"] = z["cab_nut0"] - 3.0
    neg = z["collar0"] - LUG["1/0"][1] - LUG["4"][1] - LUG["16"][1] * 2 - WASHER_T - NUT_H
    z["neg_end"] = neg - 3.0
    L["z"] = z
    return L


# =================================================================================== the SVG ==
class Svg:
    def __init__(self, w, h):
        self.w, self.h, self.out = w, h, []

    def add(self, s):
        self.out.append(s)

    def rect(self, x0, y0, x1, y1, fill="none", stroke=TEXT, sw=1.2, rx=0.0, dash=None, op=None):
        x0, x1 = min(x0, x1), max(x0, x1)
        y0, y1 = min(y0, y1), max(y0, y1)
        d = ' stroke-dasharray="%s"' % dash if dash else ""
        o = ' fill-opacity="%s"' % op if op is not None else ""
        self.add('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" fill="%s"%s stroke="%s" stroke-width="%.2f"%s/>'
                 % (x0, y0, x1 - x0, y1 - y0, rx, fill, o, stroke, sw, d))

    def circle(self, x, y, r, fill="none", stroke=TEXT, sw=1.2, dash=None):
        d = ' stroke-dasharray="%s"' % dash if dash else ""
        self.add('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" stroke="%s" stroke-width="%.2f"%s/>' % (x, y, r, fill, stroke, sw, d))

    def line(self, pts, stroke=TEXT, sw=1.2, dash=None, cap="round"):
        d = ' stroke-dasharray="%s"' % dash if dash else ""
        self.add('<polyline points="%s" fill="none" stroke="%s" stroke-width="%.2f" stroke-linecap="%s" stroke-linejoin="round"%s/>'
                 % (" ".join("%.1f,%.1f" % p for p in pts), stroke, sw, cap, d))

    def text(self, x, y, s, size=11, anchor="start", weight=400, fill=TEXT):
        self.add('<text x="%.1f" y="%.1f" font-size="%s" text-anchor="%s" font-weight="%d" fill="%s">%s</text>'
                 % (x, y, size, anchor, weight, fill, html.escape(s)))

    def arrow(self, a, b, stroke=MUTED, sw=1.0):
        self.add('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%.2f" marker-end="url(#ah)" marker-start="url(#ah)"/>'
                 % (a[0], a[1], b[0], b[1], stroke, sw))

    def write(self, path):
        head = ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-family="Noto Sans, sans-serif">\n'
                '<title>Jump Box (JMP) - views</title>\n<defs><marker id="ah" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="7" '
                'markerHeight="7" orient="auto-start-reverse"><path d="M0,1 L9,5 L0,9 z" fill="%s"/></marker></defs>\n'
                '<rect width="100%%" height="100%%" fill="#fff"/>\n' % (self.w, self.h, self.w, self.h, MUTED))
        with open(path, "w", encoding="utf-8") as f:
            f.write(head + "\n".join(self.out) + "\n</svg>\n")


class View:
    """A view of the box frame on the sheet: (ox, oy) where the box's origin lands, s px per mm, `mirror` True when the
    viewer stands in the bay looking rearward (the box's +x, outboard, then on the left)."""

    def __init__(self, svg, ox, oy, s, mirror):
        self.g, self.ox, self.oy, self.s, self.m = svg, ox, oy, s, mirror

    def P(self, x, y):
        return (self.ox + (-x if self.m else x) * self.s, self.oy + y * self.s)

    def rect(self, x0, y0, x1, y1, **k):
        a, b = self.P(x0, y0), self.P(x1, y1)
        self.g.rect(a[0], a[1], b[0], b[1], **k)

    def circle(self, x, y, r, **k):
        p = self.P(x, y)
        self.g.circle(p[0], p[1], r * self.s, **k)

    def line(self, pts, w_mm=None, **k):
        if w_mm is not None:
            k["sw"] = w_mm * self.s
        self.g.line([self.P(*p) for p in pts], **k)

    def text(self, x, y, s, **k):
        p = self.P(x, y)
        self.g.text(p[0], p[1], s, **k)

    def dim_h(self, x0, x1, y, label, off=0.0):
        a, b = self.P(x0, y), self.P(x1, y)
        self.g.arrow((a[0], a[1] + off), (b[0], b[1] + off))
        for p in (a, b):
            self.g.line([(p[0], p[1] + off - 5), (p[0], p[1] + off + 5)], stroke=MUTED, sw=0.8)
        self.g.text((a[0] + b[0]) / 2, a[1] + off - 5, label, size=10, anchor="middle", fill=MUTED)

    def dim_v(self, x, y0, y1, label, off=0.0):
        a, b = self.P(x, y0), self.P(x, y1)
        self.g.arrow((a[0] + off, a[1]), (b[0] + off, b[1]))
        for p in (a, b):
            self.g.line([(p[0] + off - 5, p[1]), (p[0] + off + 5, p[1])], stroke=MUTED, sw=0.8)
        self.g.text(a[0] + off + (8 if off >= 0 else -8), (a[1] + b[1]) / 2 + 4, label, size=10,
                    anchor="start" if off >= 0 else "end", fill=MUTED)


def lug(v, x, y, gauge, d, colour):
    """A ring lug on a stud at (x, y) of the box frame, its barrel along d, drawn flat in the face's plane."""
    pr, _t, od, bl = LUG[gauge]
    v.circle(x, y, pr, fill="#d9dce0", stroke=GREY, sw=1.0)
    e0 = (x + d[0] * pr * 1.6, y + d[1] * pr * 1.6)
    e1 = (x + d[0] * (pr * 1.6 + bl), y + d[1] * (pr * 1.6 + bl))
    v.line([(x, y), e0], w_mm=pr * 1.2, stroke="#d9dce0")
    v.line([e0, e1], w_mm=od, stroke=colour, cap="butt")
    return e1


def label(v, x, y, s, colour=TEXT, anchor="start", size=10, weight=400):
    v.text(x, y, s, size=size, anchor=anchor, fill=colour, weight=weight)


def compass(g, x, y, left, right):
    g.text(x, y, "← " + left, size=11, weight=700, fill=MUTED)
    g.text(x + 360, y, right + " →", size=11, weight=700, fill=MUTED, anchor="end")


def main():
    cab, fus, parts = table("cables"), table("fuses"), table("parts")
    L = layout()
    z = L["z"]
    xp, xn = L["xp"], L["xn"]
    x0, y0, x1, y1 = L["doubler"]
    g = Svg(2000, 1560)
    g.text(30, 40, "JUMP BOX (JMP) · VIEWS", size=22, weight=700)
    g.text(30, 64, "Drawn from the record and the makers' figures, never from the CAD: the ideal layout by rule (tools/jmp_views.py). "
                   "Every size in mm; est. = a class figure or a judgement - confirm it on the part in hand (R11).", size=12, fill=MUTED)
    rating = lambda f: (fus.get(f, {}).get("rating") or "?").replace(" ", "")   # noqa: E731
    gauge = lambda c: (cab.get(c, {}).get("awg") or "?")                        # noqa: E731
    s = 2.4

    def stud_label(v, x, text, colour, side):
        """A stud's name beside its lid, on the side away from the other stud (side -1 left on the sheet, +1 right)."""
        p = v.P(x, 0.0)
        g.text(p[0] + side * (LID_R + 5) * s, p[1] + 5, text, size=12, weight=700, fill=colour, anchor="start" if side > 0 else "end")

    # ------------------------------------------------------------------------ A. the bay face
    v = View(g, 330, 400, s, mirror=True)
    g.text(30, 104, "A · BAY FACE", size=15, weight=700)
    g.text(30, 124, "standing in the engine bay, looking rearward at the firewall - the cap's front cut away", size=11, fill=MUTED)
    g.text(30, 150, "← OUTBOARD (passenger fender)", size=11, weight=700, fill=MUTED)
    g.text(630, 150, "INBOARD (car centre) →", size=11, weight=700, fill=MUTED, anchor="end")
    v.rect(x0, y0, x1, y1, fill=LIGHT, stroke=GREY, rx=6 * s)
    cx0, cy0, cx1, cy1 = L["cap_in"]
    v.rect(cx0, cy0, cx1, cy1, stroke=TEXT, sw=1.4, rx=3 * s, dash="6 3")
    for (x, y) in L["cap_screws"]:
        v.circle(x, y, 2.7, stroke=GREY)
    for (x, y) in L["pem"]:
        v.circle(x, y, 3.0, fill=GREY, stroke=GREY)
    drop = y1 + 16
    v.line([(xp, L["c15_end"]), (xp, drop)], w_mm=OD["1/0"], stroke=RED, cap="butt")
    v.line([(xn, L["c15_end"]), (xn, drop)], w_mm=OD["1/0"], stroke=BLACK, cap="butt")
    v.line([(L["c07_end"], L["f18_own"]), (0.0, L["f18_own"]), (0.0, drop)], w_mm=OD["6"], stroke=RED)
    for x in (xp, 0.0, xn):
        v.rect(x - 9, cy1, x + 9, y1, fill="#555", stroke="#555")
    lug(v, xp, 0.0, "1/0", (0, 1), RED)
    lug(v, xn, 0.0, "1/0", (0, 1), BLACK)
    bx0, by0, bx1, by1 = L["b5191"]
    v.rect(bx0, by0, bx1, by1, fill="#2b2b2b", stroke=BLACK, rx=2 * s)
    v.rect(xp - MRBF["w"] / 2, L["f18_top"], xp + MRBF["w"] / 2, L["f18_stud"] + 8, fill="#f0a020", stroke="#a86a00", rx=2 * s)
    v.circle(xp, L["f18_stud"], 4.2, fill="#c8a24a", stroke=BLACK, sw=0.8)
    lug(v, xp, L["f18_own"], "6", (1, 0), RED)
    for x, col in ((xp, RED), (xn, BLACK)):
        v.circle(x, 0.0, LOCKNUT_R, fill=col, stroke=BLACK, sw=1.0)
        v.circle(x, 0.0, 6.5, fill="#c8a24a", stroke=BLACK, sw=0.8)
        v.circle(x, 0.0, LID_R, stroke=col, sw=1.4, dash="4 3")
    for x, t_, col in ((xp, "+ JUMP", RED), (xn, "- GROUND", BLACK)):
        p = v.P(x, y0)
        g.text(p[0], p[1] - 10, t_, size=12, weight=700, fill=col, anchor="middle")
    p = v.P(xp, L["f18_stud"])
    lx_ = v.P(x0, 0.0)[0] + 12                         # outside the doubler, on the inboard side of the sheet
    g.line([(p[0] + MRBF["w"] / 2 * s, p[1]), (lx_ - 2, p[1])], stroke=MUTED, sw=0.6)
    g.text(lx_, p[1] + 4, "F18 %s MRBF" % rating("F18"), size=11, weight=700)
    g.text(lx_, p[1] + 19, "on a Blue Sea 5191", size=10, fill=MUTED)
    for x, c, to, col in ((xp, "C15", "to the starter", RED), (0.0, "C07", "from the alternator", RED), (xn, "C17", "to the block", BLACK)):
        p = v.P(x, drop)
        g.text(p[0], p[1] + 18, "%s %s" % (c, gauge(c)), size=11, weight=700, fill=col, anchor="middle")
        g.text(p[0], p[1] + 33, to, size=10, fill=MUTED, anchor="middle")
    v.dim_h(x0, x1, y0, "%.0f" % (x1 - x0), off=-36)
    v.dim_v(x1, y0, y1, "%.0f" % (y1 - y0), off=-18)
    v.dim_v(x1, y0, 0.0, "%.0f" % (-y0), off=-58)
    v.dim_h(xp, xn, drop, "%.0f between the studs" % STUD_PITCH, off=58)
    g.text(30, 760, "○ cap screw, M5 into the doubler    ● pressed-in M5 stud through the firewall    - - - the cap's inside", size=10, fill=MUTED)
    g.text(30, 776, "dashed circles: the flip lids' openings, Ø%.0f, a clamp's jaw on each stud's end    grey bars: the cap's three grommets" % (2 * LID_R), size=10, fill=MUTED)

    # ------------------------------------------------------------------------ B. the cabin face
    v = View(g, 1030, 400, s, mirror=False)
    g.text(730, 104, "B · CABIN FACE", size=15, weight=700)
    g.text(730, 124, "in the passenger footwell, looking forward at the firewall - the boots off", size=11, fill=MUTED)
    g.text(730, 150, "← INBOARD (car centre)", size=11, weight=700, fill=MUTED)
    g.text(1330, 150, "OUTBOARD (passenger door) →", size=11, weight=700, fill=MUTED, anchor="end")
    bx0, by0, bx1, by1 = L["back"]
    v.rect(bx0, by0, bx1, by1, fill=LIGHT, stroke=GREY, rx=6 * s)
    for (x, y) in L["pem"]:
        v.circle(x, y, 4.0, stroke=GREY)
    a0, a1, a2, a3 = L["apd"]
    v.rect(a0, a1, a2, a3, fill="#222", stroke=BLACK, rx=6 * s)
    p = v.P(0.0, (a1 + a3) / 2)
    g.text(p[0], p[1] - 4, "APD12", size=13, weight=700, fill="#fff", anchor="middle")
    g.text(p[0], p[1] + 14, "load-dump clamp 90 x 90 x 60", size=10, fill="#ddd", anchor="middle")
    up = by0 - 16
    e04 = lug(v, xp, 0.0, "1/0", (-1, 0), RED)
    e11 = lug(v, xn, 0.0, "1/0", (1, 0), BLACK)
    down = by1 + 16
    v.line([e04, (e04[0], down)], w_mm=OD["1/0"], stroke=RED)
    v.line([e11, (e11[0], down)], w_mm=OD["1/0"], stroke=BLACK)
    o_up, o_dn = L["b2151_own"]
    e10 = lug(v, xp, o_dn, "2", (1, 0), RED)
    v.line([e10, (0.0, e10[1]), (0.0, up)], w_mm=OD["2"], stroke=RED)
    v.rect(xp - B2151["base"][0] / 2, -B2151["base"][1] / 2, xp + B2151["base"][0] / 2, B2151["base"][1] / 2, fill="#2b2b2b", stroke=BLACK, rx=2 * s)
    for fy, oy in ((-B2151["pitch"] / 2, o_up), (B2151["pitch"] / 2, o_dn)):
        ya, yb = sorted((fy - (8 if oy > 0 else -8), oy + (8 if oy > 0 else -8)))
        v.rect(xp - MRBF["w"] / 2, ya, xp + MRBF["w"] / 2, yb, fill="#f0a020", stroke="#a86a00", rx=2 * s)
        v.circle(xp, fy, 4.2, fill="#c8a24a", stroke=BLACK, sw=0.8)
    lug(v, xp, o_dn, "2", (1, 0), RED)
    e03 = lug(v, xp, o_up, "2", (0, -1), RED)
    v.line([e03, (e03[0], up)], w_mm=OD["2"], stroke=RED)
    v.circle(xp, 0.0, COLLAR_R, stroke=RED, sw=1.4)
    v.circle(xp, 0.0, 6.5, fill="#c8a24a", stroke=BLACK, sw=0.8)
    e16 = lug(v, xn, 0.0, "4", (0, -1), BLACK)
    v.line([e16, (e16[0], up)], w_mm=OD["4"], stroke=BLACK)
    eg = lug(v, xn, 0.0, "16", (0.7, -0.7), BLACK)
    v.line([eg, (eg[0] + 12, eg[1] - 12)], w_mm=2.4, stroke=BLACK)
    v.circle(xn, 0.0, COLLAR_R, stroke=BLACK, sw=1.4)
    v.circle(xn, 0.0, 6.5, fill="#c8a24a", stroke=BLACK, sw=0.8)
    v.line([(xn - 10, a1), (xn - 10, 12.0), (xn - 4, 5.0)], w_mm=1.6, stroke=BLACK)              # the APD12's - lead
    v.line([(a0 + 4, a1), (a0 + 4, a1 - 4), (xp - 15, a1 - 4), (xp - 15, 20.0), (xp - 6, 12.0)], w_mm=1.6, stroke=RED)   # its + lead
    lx_ = v.P(e04[0] - OD["1/0"] / 2 - 4, 0.0)[0]
    for yy, t_ in ((-B2151["pitch"] / 2, "MRBF-FRB %s" % rating("MRBF-FRB")), (B2151["pitch"] / 2, "MRBF-PMU %s" % rating("MRBF-PMU"))):
        p = v.P(xp, yy)
        g.line([(lx_ + 2, p[1]), (p[0] - MRBF["w"] / 2 * s, p[1])], stroke=MUTED, sw=0.6)
        g.text(lx_, p[1] + 4, t_, size=11, weight=700, anchor="end")
    p = v.P(xp, -B2151["base"][1] / 2 + 6)
    g.text(lx_, p[1] + 4, "Blue Sea 2151", size=10, fill=MUTED, anchor="end")
    g.line([(lx_ + 2, p[1]), (p[0] - B2151["base"][0] / 2 * s, p[1])], stroke=MUTED, sw=0.6)
    p = v.P(xp, 0.0)
    g.text(p[0] - (COLLAR_R + 2) * s, p[1] - (COLLAR_R + 2) * s, "+", size=14, weight=700, fill=RED, anchor="end")
    p = v.P(xn, 0.0)
    g.text(p[0] - (COLLAR_R + 2) * s, p[1] - (COLLAR_R + 2) * s, "-", size=14, weight=700, fill=BLACK, anchor="end")
    for x, c, to, col in ((xp, "C03", "to the FRB", RED), (0.0, "C10", "to the PMU-24", RED), (xn, "C16", "from the FRB", BLACK)):
        p = v.P(x, up)
        g.text(p[0], p[1] - 26, "%s %s" % (c, gauge(c)), size=11, weight=700, fill=col, anchor="middle")
        g.text(p[0], p[1] - 12, to, size=10, fill=MUTED, anchor="middle")
    p = v.P(eg[0] + 12, eg[1] - 12)
    g.text(p[0] + 4, p[1] - 4, "EMU Black's grounds, 3 x 16 AWG", size=10, weight=700)
    for e, c, fr, col in ((e04, "C04", "from the Power Box", RED), (e11, "C11", "from the battery's -", BLACK)):
        p = v.P(e[0], down)
        g.text(p[0], p[1] + 30, "%s %s" % (c, gauge(c)), size=11, weight=700, fill=col, anchor="middle")
        g.text(p[0], p[1] + 45, fr, size=10, fill=MUTED, anchor="middle")
    v.dim_h(bx0, bx1, by1, "%.0f" % (bx1 - bx0), off=112)
    v.dim_v(bx1, by0, by1, "%.0f" % (by1 - by0), off=70)

    # ------------------------------------------------------------------------ C. the section through the studs, from above
    ss = 2.6
    ox, oy = 470, 1270
    g.text(30, 1000, "C · SECTION THROUGH BOTH STUDS", size=15, weight=700)
    g.text(30, 1020, "seen from above: the engine bay up, the cabin down", size=11, fill=MUTED)
    g.text(30, 1046, "← INBOARD (car centre)", size=11, weight=700, fill=MUTED)
    g.text(810, 1046, "OUTBOARD (passenger fender) →", size=11, weight=700, fill=MUTED, anchor="end")
    P = lambda x, zz: (ox + x * ss, oy - zz * ss)   # noqa: E731
    W = (x1 - x0) / 2

    def band(z0_, z1_, xa, xb, fill, stroke=GREY):
        a, b = P(xa, z1_), P(xb, z0_)
        g.rect(a[0], a[1], b[0], b[1], fill=fill, stroke=stroke, sw=0.8)

    band(-FIREWALL_T, 0.0, -W - 22, W + 22, "#9aa0a6", "#6b7075")
    band(z["back0"], -FIREWALL_T, -W, W, "#c5cad0")
    band(0.0, GASKET_T, -W, W, "#4a4f55")
    band(GASKET_T, z["dbl1"], -W, W, "#c5cad0")
    a, b = P(-W, z["cap1"]), P(W, z["dbl1"])
    g.rect(a[0], a[1], b[0], b[1], fill="none", stroke=TEXT, sw=1.6, rx=4)
    a, b = P(-W + CAP_WALL, z["cap_in"]), P(W - CAP_WALL, z["dbl1"])
    g.rect(a[0], a[1], b[0], b[1], fill="#fff", stroke=TEXT, sw=0.6, dash="4 2")
    for x, col, end_bay, end_cab in ((xp, RED, z["bay_end"], z["cab_end"]),
                                     (xn, BLACK, z["c15_1"] + WASHER_T + NUT_H + 3.0, z["neg_end"])):
        band(end_cab, end_bay, x - 4.76, x + 4.76, "#c8a24a", "#8a6d20")
        band(z["collar0"], z["back0"], x - COLLAR_R, x + COLLAR_R, col, BLACK)
        band(z["dbl1"], z["nut1"], x - LOCKNUT_R, x + LOCKNUT_R, col, BLACK)
    band(z["nut1"], z["c15_1"], xp - 9, xp + 9, "#d9dce0")
    band(z["c15_1"], z["ins1"], xp - 10, xp + 10, "#2b2b2b", BLACK)
    band(z["ins1"], z["bus1"], xp - 10, xp + 10, "#b87333", "#7a4b20")
    band(z["bus1"], z["bay_nut1"], xp - 8, xp + 8, "#9aa0a6", "#555")
    band(z["nut1"], z["c15_1"], xn - 9, xn + 9, "#d9dce0")
    band(z["c15_1"], z["c15_1"] + WASHER_T + NUT_H, xn - 8, xn + 8, "#9aa0a6", "#555")
    band(z["c04_0"], z["collar0"], xp - 9, xp + 9, "#d9dce0")
    band(z["ins0"], z["c04_0"], xp - 10, xp + 10, "#2b2b2b", BLACK)
    band(z["bus0"], z["ins0"], xp - 10, xp + 10, "#b87333", "#7a4b20")
    band(z["cab_nut0"], z["bus0"], xp - 8, xp + 8, "#9aa0a6", "#555")
    zz = z["collar0"]
    for gg in ("1/0", "4", "16", "16"):
        band(zz - LUG[gg][1], zz, xn - LUG[gg][0], xn + LUG[gg][0], "#d9dce0")
        zz -= LUG[gg][1]
    band(zz - WASHER_T - NUT_H, zz, xn - 8, xn + 8, "#9aa0a6", "#555")
    # what each band is, with leaders, left of it
    lx = P(-W - 26, 0)[0]
    for k, (lab, zz_) in enumerate((("cap, printed ASA", z["cap1"] - 1.5), ("doubler 3 mm on its gasket 2", GASKET_T + 1.5),
                                    ("firewall 0.9", -FIREWALL_T / 2), ("backing plate 3 mm", z["back0"] + 1.5))):
        t = P(-W, zz_)
        ly = t[1] + (k - 1.5) * 18 + (40 if k == 0 else 0)
        g.line([(lx + 4, ly - 4), (t[0] - 2, t[1])], stroke=MUTED, sw=0.6)
        g.text(lx, ly, lab, size=10, fill=MUTED, anchor="end")
    for xs_, lab in ((xp, "+ stud"), (xn, "- stud")):
        t = P(xs_, z["cap1"] + 4)
        g.text(t[0], t[1], lab, size=11, weight=700, anchor="middle", fill=RED if xs_ < 0 else BLACK)
    t = P(xp, z["ins1"] - 4)
    g.text(t[0] + 30, t[1], "C15, the 5191 (F18 above the cut)", size=9, fill=MUTED)
    t = P(xp, z["ins0"] + 4)
    g.text(t[0] + 30, t[1], "C04, the 2151", size=9, fill=MUTED)
    t = P(xn, z["collar0"] - 6)
    g.text(t[0] + 30, t[1], "C11, C16, the ECU's, the APD12's -", size=9, fill=MUTED)
    t = P(xn, z["nut1"] + 4)
    g.text(t[0] + 30, t[1], "C17", size=9, fill=MUTED)
    xr = P(W + 52, 0)[0]
    for (za, zb, lab) in ((z["dbl1"], z["cap1"], "cap %.0f deep" % (z["cap1"] - z["dbl1"])),
                          (z["back0"], z["dbl1"], "the sandwich %.1f" % (z["dbl1"] - z["back0"])),
                          (z["cab_end"], z["back0"], "+ stud's cabin stack %.0f" % (z["back0"] - z["cab_end"]))):
        p0, p1 = P(W + 52, za), P(W + 52, zb)
        g.arrow((xr, p0[1]), (xr, p1[1]))
        g.text(xr + 8, (p0[1] + p1[1]) / 2 + 4, lab, size=10, fill=MUTED)
    t = P(0, z["cab_end"] - 10)
    g.text(t[0], t[1], "the boots over the cabin ends - not drawn", size=9, fill=MUTED, anchor="middle")

    # ------------------------------------------------------------------------ D. the firewall's cut
    v = View(g, 1180, 1290, 2.0, mirror=True)
    g.text(950, 1000, "D · THE FIREWALL'S CUT", size=15, weight=700)
    g.text(950, 1020, "seen from the bay: one row of four holes", size=11, fill=MUTED)
    g.text(950, 1046, "← OUTBOARD", size=11, weight=700, fill=MUTED)
    g.text(1410, 1046, "INBOARD →", size=11, weight=700, fill=MUTED, anchor="end")
    v.rect(x0, y0, x1, y1, stroke=GREY, sw=1.0, dash="5 3", rx=6 * 2.0)
    for x in (xp, xn):
        v.circle(x, 0.0, STUD_HOLE / 2, stroke=TEXT, sw=1.8)
    for (x, y) in L["pem"]:
        v.circle(x, y, PEM_HOLE / 2, stroke=TEXT, sw=1.8)
    v.line([(x0 - 6, 0.0), (x1 + 6, 0.0)], stroke=MUTED, sw=0.6, dash="8 3 2 3")
    v.line([(0.0, y0 - 6), (0.0, y1 + 6)], stroke=MUTED, sw=0.6, dash="8 3 2 3")
    v.dim_h(xp, xn, 0.0, "%.0f" % STUD_PITCH, off=-48)
    v.dim_h(L["pem"][0][0], L["pem"][1][0], 0.0, "%.0f" % (2 * abs(L["pem"][0][0])), off=50)
    v.dim_v(x1, y0, 0.0, "%.0f" % (-y0), off=-22)
    v.dim_v(x1, 0.0, y1, "%.0f" % y1, off=-22)
    g.text(950, 1460, "2 x Ø%.0f for the studs (est. - the JBPT's print not read)" % STUD_HOLE, size=11)
    g.text(950, 1477, "2 x Ø%.1f for the doubler's pressed-in M5 studs" % PEM_HOLE, size=11)
    g.text(950, 1494, "dashed: the doubler's outline, %.0f x %.0f, its gasket under it;" % (x1 - x0, y1 - y0), size=10, fill=MUTED)
    g.text(950, 1509, "the same four holes through the backing plate in the cabin", size=10, fill=MUTED)

    # ------------------------------------------------------------------------ E. what lands on each stud end, the rules, the sizes
    tx, ty = 1500, 104
    g.text(tx, ty, "E · EACH STUD END", size=15, weight=700)
    g.text(tx, ty + 20, "the record: node_conductors JMP, cables, fuses", size=11, fill=MUTED)
    rows = [
        ("+ stud, cabin end", RED, ["C04 %s in from the Power Box" % gauge("C04"),
                                    "the 2151: MRBF-FRB %s -> C03 %s to the FRB" % (rating("MRBF-FRB"), gauge("C03")),
                                    "            MRBF-PMU %s -> C10 %s to the PMU-24" % (rating("MRBF-PMU"), gauge("C10")),
                                    "the APD12's + lead under the post's nut"]),
        ("+ stud, bay end", RED, ["C15 %s to the starter's B+" % gauge("C15"),
                                  "the 5191: F18 %s -> C07 %s from the alternator" % (rating("F18"), gauge("C07")),
                                  "the + jump point, under the red lid"]),
        ("- stud, cabin end", BLACK, ["C11 %s from the battery's - clamp stud" % gauge("C11"),
                                      "C16 %s from the FRB's ground post" % gauge("C16"),
                                      "the EMU Black's three power grounds (N133)",
                                      "the APD12's - lead"]),
        ("- stud, bay end", BLACK, ["C17 %s to the engine block" % gauge("C17"),
                                    "the - jump point, under the black lid"]),
    ]
    y = ty + 52
    for head, col, lines in rows:
        g.text(tx, y, head.upper(), size=12, weight=700, fill=col)
        y += 19
        for ln in lines:
            g.text(tx + 14, y, ln, size=11)
            y += 17
        y += 12
    y += 8
    g.text(tx, y, "THE RULES THIS LAYOUT FOLLOWS", size=12, weight=700, fill=MUTED)
    y += 20
    for ln in ["The two studs on one line, %.0f apart (D-824: 70 at least)." % STUD_PITCH,
               "Mirror-symmetric about the line between them:",
               "  the bay's three cables straight down - C15, C07, C17,",
               "  C07 on the centre line;",
               "  the cabin's three straight up - C03, C10, C16,",
               "  C10 on the centre line;",
               "  C04 and C11 sideways, mirrored, down outside the plate;",
               "  the APD12 centred under the studs.",
               "Only the + stud's fuse blocks break it: F18's 5191 up the",
               "firewall in the bay, the 2151 upright in the cabin (D-803).",
               "The cap the smallest rectangle %.0f mm clear of every" % MARGIN,
               "part; the doubler its own outline.",
               "Two pressed-in M5 studs on the studs' line hold the sandwich:",
               "the firewall takes one row of four holes.",
               "Every bay cable leaves downward: water drains out."]:
        g.text(tx + 14, y, ln, size=11, fill=MUTED)
        y += 16
    y += 14
    g.text(tx, y, "THE SIZES", size=12, weight=700, fill=MUTED)
    y += 20
    for ln in ["doubler = cap outline: %.0f x %.0f; the cap %.0f deep" % (x1 - x0, y1 - y0, z["cap1"] - z["dbl1"]),
               "backing plate: %.0f x %.0f (the APD12 on it)" % (L["back"][2] - L["back"][0], L["back"][3] - L["back"][1]),
               "a stud %.0f past its panel nut in the bay, %.0f past its" % (z["bay_end"] - z["nut1"], z["collar0"] - z["cab_end"]),
               "collar in the cabin (est. - confirm the JBPT's lengths)",
               "the CAD (jmp_box.py) still draws 160 x 140, 78 deep, a",
               "160 x 210 backing plate and four corner screws: it",
               "follows this sheet on your word"]:
        g.text(tx + 14, y, ln, size=11)
        y += 16
    y += 14
    g.text(tx, y, "PARTS (the parts table)", size=12, weight=700, fill=MUTED)
    y += 20
    for pid in ("P314", "P313", "P317", "P055", "P260", "P246", "P318"):
        it = (parts.get(pid, {}).get("item") or "").split(" - ")[0]
        g.text(tx + 14, y, "%s  %s" % (pid, it[:64]), size=11)
        y += 16
    g.write(OUT)
    print("wrote %s: doubler %.0f x %.0f, cap %.0f deep, backing %.0f x %.0f"
          % (os.path.relpath(OUT, os.path.join(AREA, "..", "..")), x1 - x0, y1 - y0, z["cap1"] - z["dbl1"],
             L["back"][2] - L["back"][0], L["back"][3] - L["back"][1]))


if __name__ == "__main__":
    main()

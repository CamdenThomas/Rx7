"""jmp_box.py - the jump box drawn whole: the engine leg's firewall bulkhead (D-795; Y152 drew it from estimates, Y177 redrew
it to the makers' figures and the rulings since - D-801 posts, D-803 the 2151, D-807 the divider, D-808 one DRB pair).

    /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd 02-PROJECTS/02-electrical/00-design/jump-box/cad/jmp_box.py [--out DIR]

One sealed box on the bay face of the passenger-side firewall, over the engine leg's hole, held to and through the firewall
as a brake booster is (D-795). Every figure is ../data/jump_box_params.py's, which says where each came from:
  - the 3 mm aluminium plate on its gasket, four pressed-in M6 studs through the firewall with their nuts in the cabin; an
    aluminium angle along its inboard edge as the inboard wall, a second under the cover's top carrying the jump terminals
    and C07's post; a third sheet across the box as the grounded divider (D-807);
  - the printed satin-black ASA cover (D-794) over it on four M5 screws, open on its inboard side where the angle is,
    slotted under each post so it lifts off over them;
  - the + and - jump terminals (Cole Hersee 46210-02 / -03, SP-8360) up through its top on 33.3 mm holes, each under a
    hinged flip cover in its colour, labelled on the cover;
  - the engine leg's one Deutsch DRB 102-way pair in the inboard wall (D-808): TE's DRBF-1A flange screwed in the wall
    (SP-8315 / SP-8316), the receptacle in it with the cabin harness crimped into its back inside the box, the engine
    harness's plug mated from the bay; the cabin harness enters through the plate's grommet;
  - the booted posts (Littelfuse JBPT class, D-801): the cabin + and - through the plate and the firewall (C04 and, on the
    +, the Blue Sea 2151 dual MRBF block with MRBF-FRB 80 A to C03 and MRBF-PMU 150 A to C10, SP-8351 / SP-8359; C11 and C16
    on the -); C15 (the starter) and C17 (the block) stacked in the inboard wall; C07 (the alternator) in the posts' angle on
    the top;
  - inside, nothing hangs: tinned copper bars - the + from its jump terminal down to the cabin + post, across from C15's
    post to F18's input; F18's output on a link to C07's post; the - from its jump terminal down to the cabin - post and
    across to C17's post; F18 in its MIDI 498 holder (SP-8362) and the APD12 clamp (D-676) on the plate, its two light
    leads to F18's input stud and the cabin - post; the EMU Black's three power grounds (D-681) out of the leg's bundle onto
    the cabin - post; the divider between the bars' end and the DRB's end, bonded to the - bar at the cabin - post;
  - each heavy run drawn on in black braided sleeve with its colour's heat-shrink, as the Power Box's (D-794).

Writes through tools/box_cad.py: jmp_box.step beside this file, ../data/jmp_box-manifest.json and -report.json, and the
app's boxes/JMP.glb with a glb per part (harness_boxes.py's DRAWN); its port DP-JMP's two halves become the scene's
connectors (harness_v3.py). Frame: box_cad's - the plate's centre at the origin, z out of the plate into the bay (its cabin
face on the firewall at z 0), +x outboard, +y down the firewall; the scene turns it onto the firewall (harness_v3.py's
TOP_BOX). Owns no fact; nothing measured (R11).
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DESIGN = os.path.abspath(os.path.join(HERE, "..", ".."))
ROOT = os.path.abspath(os.path.join(DESIGN, "..", "..", ".."))
sys.path.insert(0, os.path.join(DESIGN, "tools"))
sys.path.insert(0, os.path.join(ROOT, "02-PROJECTS", "03-cad", "model"))
import box_cad as B  # noqa: E402
import frame  # noqa: E402
from cad_shapes import (LUG, NUT, WASHER, boot, booted_post, matrix, nut, orient, ring_lug, soften, sweep, text_solid, vendor,  # noqa: E402
                        washer)

import Part  # noqa: E402
from FreeCAD import Vector as V  # noqa: E402

AREA = "02-PROJECTS/02-electrical"
PART_DIR = os.path.join(DESIGN, "jump-box")
LIB = os.path.join(ROOT, "02-PROJECTS", "03-cad", "model", "library", "electrical")
OD = {"1/0": 12.5, "2": 9.0, "4": 7.5, "6": 6.0, "10": 3.6, "16": 2.4}  # the conductors' outsides
THREAD = {"M10": 5.0, "M8": 4.2, "M6": 3.3, "M5": 2.7}


def params():
    spec = importlib.util.spec_from_file_location("jump_box_params", os.path.join(PART_DIR, "data", "jump_box_params.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def record():
    bx = frame.sql(AREA, "select id, name, holds, joins, \"where\" from boxes where id='JMP'")[0]
    fs = frame.sql(AREA, "select id, rating, label from fuses where id='F18'")
    hs = frame.sql(AREA, "select code, box_side, leg_side from housings where code='DP-JMP'")
    return (bx, (fs[0] if fs else {"id": "F18", "rating": "", "label": ""}),
            (hs[0] if hs else {"code": "DP-JMP", "box_side": "DRB12-102PAE-L018", "leg_side": "DRB16-102SAE-L018"}))


def cub(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl(r, at, h, d=(0, 0, 1)):
    return Part.makeCylinder(r, h, V(*at), V(*d))


def rrect_x(x0, x1, yc, zc_, w, h, r):
    """A rounded rectangle w (y) x h (z) about (yc, zc_), run along x from x0 to x1 - a panel cutout."""
    s = cub(x0, x1, yc - w / 2.0 + r, yc + w / 2.0 - r, zc_ - h / 2.0, zc_ + h / 2.0)
    s = s.fuse(cub(x0, x1, yc - w / 2.0, yc + w / 2.0, zc_ - h / 2.0 + r, zc_ + h / 2.0 - r))
    for sy in (-1, 1):
        for sz in (-1, 1):
            s = s.fuse(cyl(r, (x0, yc + sy * (w / 2.0 - r), zc_ + sz * (h / 2.0 - r)), x1 - x0, (1, 0, 0)))
    return s.removeSplitter()


def print_on(text, at, normal, right, h, depth=0.05):
    """Print standing `depth` proud of a face, centred at `at`, reading along `right`."""
    t = text_solid(text, 0.0, 0.0, depth, h, depth + 0.05)
    return orient(t, at, normal, right) if t is not None else None


def seg(a, b, w, t, n):
    """A flat bar from a to b, w wide, t thick along n (n square to a-b), run on w/2 past each end so corners close."""
    d = V(*b) - V(*a)
    L = d.Length
    s = Part.makeBox(L + w, w, t, V(-w / 2.0, -w / 2.0, -t / 2.0))
    return orient(s, a, n, (d.x, d.y, d.z))


def tab(c, axis, w, h, t):
    """A flat tab square to `axis` (a stud's), t thick along it, w x h, centred at c."""
    ax = {"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[axis]
    u = {"x": (0, 1, 0), "y": (1, 0, 0), "z": (1, 0, 0)}[axis]
    s = Part.makeBox(w, h, t, V(-w / 2.0, -h / 2.0, -t / 2.0))
    return orient(s, c, ax, u)


def fasten(at, d, size, side=(1, 0, 0)):
    """A washer and a nut on a stud at `at`, stacked along d."""
    w_ = orient(washer(size), at, d, side)
    o2 = V(*at) + V(*d) * WASHER[size][2]
    n_ = orient(nut(size), (o2.x, o2.y, o2.z), d, side)
    return [w_, n_]


def main():
    m = params()
    P = m.values()
    rows = [(n, v, u, w, c) for n, v, u, w, c in m.TABLE]
    bx, f18, hs = record()
    box = B.Box("JMP", bx["name"], PART_DIR, "jmp_box", P, rows, holds=bx["holds"], joins=bx["joins"], where=bx["where"],
                origin_note="the plate's centre on the firewall; z into the engine bay, +x outboard (the inboard wall at -x, "
                            "toward the car's centre), +y down the firewall (the posts on top, at -y)")
    PW, PH, pt = P["PLATE_W"], P["PLATE_H"], P["PLATE_T"]
    ct, inset = P["COVER_T"], P["COVER_INSET"]
    cx0, cx1, cy0, cy1 = -PW / 2 + inset, PW / 2 - inset, -PH / 2 + inset, PH / 2 - inset    # the cover's outside
    ztop = pt + P["COVER_H"]                          # the cover's front face (the bay side)
    ix0, ix1, iy0, iy1, iz1 = cx0 + ct, cx1 - ct, cy0 + ct, cy1 - ct, ztop - ct            # the inside
    fw = P["FIREWALL_T"] + P["GASKET_T"]              # the firewall and the gasket under the plate
    zc = -fw                                          # the firewall's cabin face
    wx0, wx1 = ix0 - ct, ix0                          # the inboard wall's faces (its outer face is the cover's line)
    bt = P["BRACKET_T"]
    post_x, pz = P["POST_X"], P["POST_Z"]
    hole_r = P["POST_HOLE"] / 2.0
    ax, az = P["ALT_POST"]
    ytop = cy0                                        # the cover's top face (-y is up)
    rating = (f18.get("rating") or "").replace(" ", "")

    # ---- the plate: its holes for the cabin posts, the leg's grommet and the four studs
    plate = soften(cub(-PW / 2, PW / 2, -PH / 2, PH / 2, 0.0, pt), 8.0)
    holes = []
    for (x, y) in P["CABIN_POST"].values():
        holes.append(cyl(10.5, (x, y, -1.0), pt + 2.0))
    lx, ly = P["LEG_PLATE"]
    rl = P["LEG_D"] / 2
    holes.append(cyl(rl + 4.0, (lx, ly, -1.0), pt + 2.0))
    sxy = [(i * (PW / 2 - P["STUD_IN"]), j * (PH / 2 - P["STUD_IN"])) for i in (-1, 1) for j in (-1, 1)]
    for (x, y) in sxy:
        holes.append(cyl(3.2, (x, y, -1.0), pt + 2.0))
    plate = plate.cut(Part.makeCompound(holes))
    box.plate(PW, PH, pt, colour="alu-brushed", name="case:floor")
    box.case[-1] = ("case:floor", plate, "alu-brushed")
    box.size = [PW, PH, ztop + P["CAP_H"]]

    # ---- the cover: a printed shell open on its inboard side (the angle is that wall), slotted under each post on top
    outer = soften(cub(ix0, cx1, cy0, cy1, pt, ztop), P["COVER_R"])          # it meets the inboard wall's inner face
    inner = cub(ix0 - 1.0, ix1, iy0, iy1, pt - 1.0, iz1)
    shell = outer.cut(inner)
    for x, z, r in ((post_x[0], pz, hole_r), (post_x[1], pz, hole_r), (ax, az, 10.5)):
        shell = shell.cut(cub(x - r, x + r, cy0 - 1.0, iy0 + 1.0, pt - 1.0, z).fuse(cyl(r, (x, cy0 - 1.0, z), ct + 2.0, (0, 1, 0))))
    scr = [(i * (cx1 - P["SCREW_IN"]), j * (cy1 - P["SCREW_IN"])) for i in (-1, 1) for j in (-1, 1)]
    bosses = [cyl(6.0, (x, y, pt), P["COVER_H"] - ct).cut(cyl(2.7, (x, y, pt - 1.0), P["COVER_H"])) for (x, y) in scr]
    shell = shell.fuse(Part.makeCompound(bosses)).removeSplitter()
    box.case.append(("case:lid", shell, "asa"))

    # ---- the angles: the inboard wall along the plate's inboard edge (the DRBF-1A's cutout and screws, the two stacked
    #      posts' holes), and the posts' angle under the cover's top (the two jump terminals and C07's post)
    wall = cub(wx0, wx1, cy0, cy1, pt, ztop).fuse(cub(wx0, wx0 + 24.0, cy0, cy1, pt, pt + ct))
    yf, zf = P["DRB_AT"]
    cw, ch, cr = P["CUTOUT"]
    sa, sb, sd = P["FLANGE_SCREWS"]
    wall_holes = [cyl(10.5, (wx0 - 1.0, y, z), ct + 2.0, (1, 0, 0)) for (y, z) in P["WALL_POST"].values()]
    wall_holes.append(rrect_x(wx0 - 1.0, wx1 + 1.0, yf, zf, cw, ch, cr))
    screws_f = [(yf + sy * sa / 2, zf + sz * sb / 2) for sy in (-1, 1) for sz in (-1, 1)]
    for (y, z) in screws_f:
        wall_holes.append(cyl(sd / 2, (wx0 - 1.0, y, z), ct + 2.0, (1, 0, 0)))
    wall = wall.cut(Part.makeCompound(wall_holes))
    bx0, bx1 = post_x[0] - 24.0, ax + 22.0
    brk = cub(bx0, bx1, iy0, iy0 + bt, pz - 22.0, pz + 22.0).fuse(cub(bx0, bx1, iy0, iy0 + 14.0, pt, pt + bt))
    brk = brk.cut(Part.makeCompound([cyl(hole_r, (x, iy0 - 1.0, pz), bt + 2.0, (0, 1, 0)) for x in post_x]
                                    + [cyl(10.5, (ax, iy0 - 1.0, az), bt + 2.0, (0, 1, 0))]))
    box.add("INBOARD-WALL", "the inboard wall: a 3 mm aluminium angle on the plate - the DRBF-1A's cutout and four screw holes low in it, "
            "C15's and C17's posts stacked above (D-795, D-801, D-808)",
            wall, "alu-brushed", what="the wall toward the car's centre: the engine leg's connector and the cranking posts",
            source="a choice - D-795's metal at the firewall; the cutout TE's (SP-8316), the posts' holes estimate", on="plate")
    box.add("POST-ANGLE", "the posts' angle: 4 mm aluminium under the cover's top, screwed to the plate - the two jump terminals and C07's "
            "post stand in it; a clamp's pull goes into it", brk, "alu-brushed",
            what="the jump terminals on 33.3 mm holes (SP-8360), C07's booted post outboard of them; the cover only closes round them",
            source="a choice (BRACKET_T)", on="plate")

    # ---- the jump terminals and their flip covers (D-795; SP-8360's post, hole and stud)
    posts, caps = {}, []
    for sign, x in (("+", post_x[0]), ("-", post_x[1])):
        col = "plug-red" if sign == "+" else "plug-black"
        y_b = iy0 + bt                                # the angle's underside: the stud runs on down from here
        body = cyl(hole_r - 0.3, (x, iy0, pz), iy0 - (ytop - P["POST_FLANGE_H"]), (0, -1, 0))
        flange = cyl(P["POST_FLANGE_R"], (x, ytop - 2.0, pz), P["POST_FLANGE_H"] - 2.0, (0, -1, 0))
        yb = ytop - P["POST_FLANGE_H"]
        brass = cyl(P["POST_R"], (x, yb, pz), P["POST_H"], (0, -1, 0))
        brass = brass.cut(Part.makeTorus(P["POST_R"] + 0.6, 1.2, V(x, yb - P["POST_H"] * 0.55, pz), V(0, 1, 0)))
        stud = cyl(4.76, (x, iy0, pz), bt + P["POST_STUD_L"], (0, 1, 0))
        seal = cyl(hole_r + 2.0, (x, ytop - 1.0, pz), ct + 1.4, (0, 1, 0)).cut(cyl(hole_r - 0.3, (x, ytop - 2.0, pz), ct + 4.0, (0, 1, 0)))
        n1 = orient(nut("M10"), (x, y_b, pz), (0, 1, 0), (1, 0, 0))
        posts[sign] = {"x": x, "y_tab": y_b + NUT["M10"][1], "stud_end": y_b + P["POST_STUD_L"]}
        box.add("POST" + ("-POS" if sign == "+" else "-NEG"),
                "the %s jump terminal - Cole Hersee 46210-0%d, 3/8 stud, 250 A, through the cover's top on a 33.3 mm hole (D-795, P315)"
                % ("red +" if sign == "+" else "black -", 2 if sign == "+" else 3), None, None,
                layers=[(body.fuse(flange), col), (brass, "brass"), (stud, "brass"), (seal, "seal"), (n1, "zinc")],
                what="a clamp goes on the brass post from above; its stud below on the bars",
                source="SP-8360: 13/16 x 1-1/8 in post, 1-5/16 in hole, 3/8-16 studs; its insulator estimate (no maker's drawing)", on="beside")
        cr_, ch_ = P["CAP_R"], P["CAP_H"]
        cap = cyl(cr_, (x, ytop - 1.0, pz), ch_ - 1.0, (0, -1, 0)).cut(cyl(cr_ - 2.5, (x, ytop, pz), ch_ - 3.5, (0, -1, 0)))
        lift = cub(x - 8.0, x + 8.0, ytop - ch_ + 4.0, ytop - ch_ + 10.0, pz + cr_ - 1.0, pz + cr_ + 7.0)
        knuckle = cyl(3.2, (x - 9.0, ytop - 4.5, pz - cr_ - 3.0), 18.0, (1, 0, 0))
        leaf = cub(x - 10.0, x + 10.0, ytop - 3.0, ytop - 0.5, pz - cr_ - 7.0, pz - cr_ + 2.0)
        mark = print_on(sign, (x, ytop - ch_, pz), (0, -1, 0), (-1, 0, 0), 22.0, depth=0.8)
        caps.append(("CAP" + ("-POS" if sign == "+" else "-NEG"), sign, cap.fuse(lift), knuckle.fuse(leaf), mark, col))
    for cid, sign, cap, hinge, mark, col in caps:
        box.add(cid, "the %s post's flip cover - printed ASA in its colour, on its pin hinge, closed (D-795)" % sign, None, None,
                layers=[(cap, col), (hinge, "steel")] + ([(mark, "white")] if mark is not None else []),
                what="flips back toward the firewall to bare the post; snaps shut over it", source="a choice (CAP_R x CAP_H)", on="beside")

    # ---- the booted posts (D-801, P314: Littelfuse JBPT class, drawn to cad_shapes.POST - its print not read, SP-8361)
    # the cabin side (D-797): two posts through the plate and the firewall hole, their inner studs on the bars; on the +
    # C04's lug then the 2151 dual MRBF block (D-803, P313); on the - C11's and C16's lugs
    cab, tips_cab = {}, {}
    wall_c = pt + fw
    bl, bw_ = P["MRBF_BASE"]
    for sign, (x, y) in P["CABIN_POST"].items():
        col = "plug-red" if sign == "+" else "plug-black"
        lugs = [("1/0", (0, -1))] if sign == "+" else [("1/0", (0, -1)), ("4", (0, 1))]      # C04 down; C11 down, C16 up
        pst = booted_post((x, y, zc), (0, 0, -1), (1, 0, 0), lugs, wall_c, P["CABIN_IN"][sign], dims={"out": P["CABIN_OUT"][sign]})
        names = ("C04",) if sign == "+" else ("C11", "C16")
        for cid_, (tip, d) in zip(names, pst["tips"]):
            tips_cab[cid_] = (tip, d, "1/0" if cid_ != "C16" else "4")
        cab[sign] = pst["inner"]
        hw = pst["hardware"]
        boot_s = pst["boot"]
        if sign == "+":
            # the 2151 on the stud past C04's lug: its insulator against the lug, the bus plate beyond, the post's nut on it;
            # the two fuse studs off the bus plate, an MRBF on each, the cable's lug on the fuse's own stud (R11: confirm the form)
            z_lug = zc - 10.0 - LUG["1/0"][1]          # C04's palm face, away from the collar
            z_bus1 = z_lug - P["MRBF_INSUL_H"]
            z_bus0 = z_bus1 - P["MRBF_BUS_T"]
            insul = soften(cub(x - bw_ / 2, x + bw_ / 2, y - bl / 2, y + bl / 2, z_bus1, z_lug), 2.0)
            bus = cub(x - bw_ / 2 + 1.0, x + bw_ / 2 - 1.0, y - bl / 2 + 1.0, y + bl / 2 - 1.0, z_bus0, z_bus1)
            through = cyl(P["MRBF_HOLE"] / 2, (x, y, z_bus0 - 1.0), P["MRBF_INSUL_H"] + P["MRBF_BUS_T"] + 2.0)
            insul, bus = insul.cut(through), bus.cut(through)
            hw = fasten((x, y, z_bus0), (0, 0, -1), "M10")
            studs, fuses, ends, lugs2, shr2, marks = [], [], [], [], [], []
            fl_, fw_, ft_ = P["MRBF_FUSE"]
            for s_, cid_, amps, bdir in ((-1, "C03", "80A", (0, -1, 0)), (1, "C10", "150A", (1, 0, 0))):
                sy = y + s_ * P["MRBF_PITCH"] / 2
                studs.append(cyl(THREAD["M8"], (x, sy, z_bus0 - P["MRBF_STUD_L"]), P["MRBF_STUD_L"]))
                y0_, y1_ = sorted((sy - s_ * 8.0, sy + s_ * (fl_ - 8.0)))
                fb = soften(cub(x - fw_ / 2, x + fw_ / 2, y0_, y1_, z_bus0 - ft_, z_bus0), 2.0)
                fb = fb.cut(cyl(THREAD["M8"] + 0.3, (x, sy, z_bus0 - ft_ - 1.0), ft_ + 2.0))
                fuses.append(fb)
                ends += fasten((x, sy, z_bus0 - ft_), (0, 0, -1), "M8")
                so = sy + s_ * P["MRBF_REACH"]       # the fuse's own terminal stud
                studs.append(cyl(THREAD["M8"], (x, so, z_bus0 - ft_ - 20.0), 20.0))
                g = LUG["2"]
                L_, S_, tip = ring_lug(THREAD["M8"], g[0], g[1], g[2], g[3])
                lugs2.append(orient(L_, (x, so, z_bus0 - ft_), (0, 0, -1), bdir))
                shr2.append(orient(S_, (x, so, z_bus0 - ft_), (0, 0, -1), bdir))
                tips_cab[cid_] = ((x + bdir[0] * tip[0], so + bdir[1] * tip[0], z_bus0 - ft_ - tip[2]), bdir, "2")
                ends += fasten((x, so, z_bus0 - ft_ - g[1]), (0, 0, -1), "M8")
                marks.append(print_on(amps, (x, sy + s_ * 2.0, z_bus0 - ft_), (0, 0, -1), (1, 0, 0), 3.0))
            box.add("MRBF-BLOCK", "the Blue Sea 2151 dual MRBF block on the cabin + post: MRBF-FRB %s to C03 and MRBF-PMU %s to C10, "
                    "each cable's lug on its fuse's stud (D-803, P313)" % ("80 A", "150 A"), None, None,
                    layers=[(insul, "black"), (bus, "tin"), (Part.makeCompound(studs), "brass"), (Part.makeCompound(fuses), "amber-clear"),
                            (Part.makeCompound(ends), "zinc"), (Part.makeCompound(lugs2), "tin"), (Part.makeCompound(shr2), "shrink-red")]
                    + [(t_, "white") for t_ in marks if t_ is not None],
                    what="changed behind the glovebox with the boot off: 8.5 N-m on the fuse studs, 300 A through both at most (SP-8359)",
                    source="SP-8351: base 88.5 x 20, bus 2.5, insulator 11, studs 44.5 long at 56.5, 3/8 hole; the fuses' form estimate",
                    on="CABIN-POS")
            z_low = z_bus0 - ft_ - 32.0
            boot_s = soften(cub(x - 20.0, x + 20.0, y - bl / 2 - 46.0, y + bl / 2 + 20.0, z_low, zc - 0.5), 6.0)
            boot_s = boot_s.cut(soften(cub(x - 18.0, x + 18.0, y - bl / 2 - 44.0, y + bl / 2 + 18.0, z_low + 2.0, zc), 5.0))
        box.add("CABIN-" + ("POS" if sign == "+" else "NEG"),
                "the cabin-side %s post: an insulated 3/8 pass-thru stud through the plate and the firewall, its lug%s outside under %s (P314, D-797, D-801)"
                % (sign, "" if sign == "+" else "s", "the 2151 and a nut" if sign == "+" else "a washer and a nut"), None, None,
                layers=[(pst["insulator"], col), (pst["stud"], "brass"), (Part.makeCompound(pst["lugs"]), "tin"),
                        (Part.makeCompound(pst["shrinks"]), "shrink-red" if sign == "+" else "shrink"), (Part.makeCompound(hw), "zinc")],
                what="C04 on the +, then the 2151 (C03 and C10 through its fuses)" if sign == "+" else "C11's and C16's lugs, the ground star's cabin end (stars JMP)",
                source="Littelfuse JBPT class (SP-8361: 500 A, 54.2 N-m) - its shape estimate (cad_shapes.POST); the stud lengths CABIN_OUT / CABIN_IN confirm",
                on="beside")
        box.add("BOOT-" + ("POS" if sign == "+" else "NEG"), "the %s post's boot - %s (D-797, P314)"
                % (sign, "a printed red boot over the whole 2151 stack" if sign == "+" else "the black rubber boot over the stack"),
                boot_s, col, what="pulled off to reach the nuts and the fuses", source="a choice", on="CABIN-" + ("POS" if sign == "+" else "NEG"))

    # the bay side: C15 and C17 stacked in the inboard wall (C15's lug up the wall, C17's forward); their inner studs on the bars' tabs
    qp = {}
    for cid, col, gauge, what, bdir in (("C15", "red", "1/0", "the starter's lead", (0, -1)), ("C17", "black", "1/0", "the block's lead", (1, 0))):
        y, z = P["WALL_POST"][cid]
        pst = booted_post((wx0, y, z), (-1, 0, 0), (0, 0, 1), [(gauge, bdir)], ct, P["WALL_IN"])
        rc = "plug-red" if col == "red" else "plug-black"
        box.add("POST-" + cid, "the %s post: %s %s AWG - %s (bay side, the inboard wall; P314, D-801)" % (col, cid, gauge, what), None, None,
                layers=[(pst["insulator"], rc), (pst["stud"], "brass"), (Part.makeCompound(pst["lugs"]), "tin"),
                        (Part.makeCompound(pst["shrinks"]), "shrink-red" if col == "red" else "shrink"),
                        (Part.makeCompound(pst["hardware"]), "zinc")],
                what="an insulated 3/8 pass-thru stud, the cable's ring lug outside under a washer and a nut, its inner stud on the bar's tab",
                source="Littelfuse JBPT class (SP-8361) - its shape estimate (cad_shapes.POST)", on="beside")
        box.add("BOOT-" + cid, "the %s post's %s boot (D-801)" % (cid, col), pst["boot"], rc, what="pulled off to reach the nut",
                source="a choice", on="POST-" + cid)
        tip, d = pst["tips"][0]
        qp[cid] = ((wx1 + 8.0, y, z), pst["inner"], tip, d, gauge, col)
    # C07 in the posts' angle on the cover's top, outboard of the - jump terminal; its lug forward, its inner stud down to the link's tab
    pst = booted_post((ax, ytop, az), (0, -1, 0), (0, 0, 1), [("6", (1, 0))], ct + bt, P["ALT_IN"])
    box.add("POST-C07", "the red post: C07 6 AWG - the alternator's charge wire, on to F18 (the cover's top, in the posts' angle; P314, D-801)",
            None, None, layers=[(pst["insulator"], "plug-red"), (pst["stud"], "brass"), (Part.makeCompound(pst["lugs"]), "tin"),
                                (Part.makeCompound(pst["shrinks"]), "shrink-red"), (Part.makeCompound(pst["hardware"]), "zinc")],
            what="an insulated 3/8 pass-thru stud through the cover's top and the angle, its lug outside under a washer and a nut",
            source="Littelfuse JBPT class (SP-8361) - its shape estimate (cad_shapes.POST); on top so the inboard wall stays 48 mm shorter (Y177)",
            on="beside")
    box.add("BOOT-C07", "C07's post's red boot (D-801)", pst["boot"], "plug-red", what="pulled off to reach the nut", source="a choice", on="POST-C07")
    tip, d = pst["tips"][0]
    y_lock = iy0 + bt + NUT["M10"][1]                 # C07's locknut's inner face, under the angle (cad_shapes.POST locknut_h)
    qp["C07"] = ((ax, y_lock + P["BAR_T"] / 2, az), pst["inner"], tip, d, "6", "red")

    # ---- F18 in its MIDI 498 holder on the plate (P317, SP-8362), its studs along x; the APD12 on the plate (P260)
    mx, my = P["MIDI_AT"]
    ml, mw, mh, mch = P["MIDI_L"], P["MIDI_W"], P["MIDI_BASE_H"], P["MIDI_COVER_H"]
    mp = P["MIDI_PITCH"]
    base = soften(cub(mx - ml / 2, mx + ml / 2, my - mw / 2, my + mw / 2, pt, pt + mh), 3.0)
    fz0 = pt + mh
    fuse_b = soften(cub(mx - 14.0, mx + 14.0, my - 6.0, my + 6.0, fz0, fz0 + 8.0), 2.0)
    blades = cub(mx - mp / 2 - 6.0, mx + mp / 2 + 6.0, my - 5.0, my + 5.0, fz0, fz0 + 1.6)
    for s_ in (-1, 1):
        blades = blades.cut(cyl(2.9, (mx + s_ * mp / 2, my, fz0 - 1.0), 4.0))
    m_studs = [cyl(THREAD["M5"], (mx + s_ * mp / 2, my, pt + 2.0), mh + 8.0) for s_ in (-1, 1)]
    mcover = cub(mx - ml / 2, mx + ml / 2, my - mw / 2, my + mw / 2, fz0, fz0 + mch).cut(
        cub(mx - ml / 2 - 1.0, mx + ml / 2 + 1.0, my - mw / 2 + 2.0, my + mw / 2 - 2.0, fz0 - 1.0, fz0 + mch - 2.0))
    tp = print_on(rating, (mx, my - mw / 2 + 1.0, fz0 + mch), (0, 0, 1), (-1, 0, 0), 3.0)
    z_ft = fz0 + 1.6 + P["BAR_T"] / 2                 # the bars' feet on the fuse's blades, inside the cover's open ends
    box.add("F18", "F18 - the alternator's %s MIDI fuse in its Littelfuse 498 holder 04980902ZXT on the plate: M5 fuse studs, the bars' feet "
            "in at its open ends (D-609, D-795, P317)" % (rating or "-"), None, None,
            layers=[(base, "black"), (fuse_b, "amber-clear"), (blades, "tin"), (Part.makeCompound(m_studs), "tin"), (mcover, "clear")]
            + ([(tp, "white")] if tp is not None else []),
            what="the charge wire's fuse; changed with the cover off - 150 A continuous, 200 A at most (SP-8362)",
            source="SP-8362: M5 studs, a tabless base under a cover open at its ends; its outline and mounting not read - MIDI_* estimate", on="plate")
    ax_, ay_ = P["APD_AT"]
    aw, ad, ah = P["APD_W"], P["APD_D"], P["APD_H"]
    apd = soften(cub(ax_ - aw / 2, ax_ + aw / 2, ay_ - ad / 2, ay_ + ad / 2, pt, pt + ah), 6.0, 2.0)
    ribs = Part.makeCompound([cub(ax_ - aw / 2 + 10.0 + 10.0 * k, ax_ - aw / 2 + 13.0 + 10.0 * k, ay_ - ad / 2 + 8.0,
                                  ay_ + ad / 2 - 8.0, pt + ah - 1.0, pt + ah) for k in range(8)])
    apd = apd.cut(ribs)
    ear = Part.makeCompound([cub(ax_ + s_ * 25.0 - 8.0, ax_ + s_ * 25.0 + 8.0, ay_ + e_ * (ad / 2 + 4.0) - 4.0, ay_ + e_ * (ad / 2 + 4.0) + 4.0,
                                 pt, pt + 3.0) for s_, e_ in ((-1, 1), (1, 1), (-1, -1), (1, -1))])
    ap_print = [print_on("STERLING", (ax_, ay_ - 12.0, pt + ah), (0, 0, 1), (-1, 0, 0), 7.0),
                print_on("APD12  ALTERNATOR PROTECTION", (ax_, ay_ + 6.0, pt + ah), (0, 0, 1), (-1, 0, 0), 3.4)]
    box.add("APD12", "the Sterling APD12 load-dump clamp (P260, D-676) on the plate, outboard", None, None,
            layers=[(apd.fuse(ear), "anodised")] + [(t, "white") for t in ap_print if t is not None],
            what="clamps the charge line above about 16.5 V; carries no main current - its light leads to F18's input stud and the cabin - post",
            source="Sterling's listing (00-CAR SP-8262: 90 x 90 x 60); its ears estimate", on="plate")

    # ---- the bars: the + plane under the - plane, apart; each tab drilled for its stud
    bw, btk = P["BAR_W"], P["BAR_T"]
    zp, zn = P["BAR_Z"]["+"], P["BAR_Z"]["-"]
    yb = P["BAR_Y"]
    c04, c11 = P["CABIN_POST"]["+"], P["CABIN_POST"]["-"]
    c15t, c17t, c07t = qp["C15"][0], qp["C17"][0], qp["C07"][0]
    pp, pn = posts["+"], posts["-"]
    yt_p, yt_n = pp["y_tab"] + btk / 2, pn["y_tab"] + btk / 2
    xr = 6.0                                          # the + bar's riser down to F18's input, clear of the holder's end
    plus = [tab((pp["x"], yt_p, pz), "y", bw, 2 * (pz - zp) + bw, btk),
            seg((pp["x"], yt_p, zp + btk / 2), (pp["x"], c04[1], zp + btk / 2), bw, btk, (0, 0, 1)),
            seg((c15t[0] + btk / 2, yb, zp + btk / 2), (xr, yb, zp + btk / 2), bw, btk, (0, 0, 1)),
            tab((c15t[0] + btk / 2, yb, (c15t[2] + zp) / 2), "x", bw, abs(c15t[2] - zp) + 14.0, btk),
            tab((xr, yb, (zp + z_ft) / 2), "x", bw, abs(zp - z_ft) + 14.0, btk),
            seg((xr, yb, z_ft), (mx - mp / 2, yb, z_ft), bw, btk, (0, 0, 1))]
    plus_holes = [cyl(5.2, (pp["x"], yt_p - 10.0, pz), 20.0, (0, 1, 0)), cyl(5.2, (c04[0], c04[1], 0.0), 80.0),
                  cyl(5.2, (c15t[0] - 20.0, c15t[1], c15t[2]), 60.0, (1, 0, 0)), cyl(2.9, (mx - mp / 2, yb, 0.0), 80.0)]
    bar_p = plus[0].fuse(plus[1:]).cut(Part.makeCompound(plus_holes))
    link = [seg((mx + mp / 2, yb, z_ft), (ax, yb, z_ft), 14.0, btk, (0, 0, 1)),
            seg((ax, yb, z_ft), (ax, c07t[1], z_ft), 14.0, btk, (0, 0, 1)),
            tab((ax, c07t[1], (z_ft + az) / 2), "y", 14.0, abs(az - z_ft) + 14.0, btk)]
    link_b = link[0].fuse(link[1:]).cut(Part.makeCompound([cyl(2.9, (mx + mp / 2, yb, 0.0), 80.0),
                                                           cyl(5.2, (ax, c07t[1] - 10.0, az), 20.0, (0, 1, 0))]))
    minus = [tab((pn["x"], yt_n, pz), "y", bw, 2 * abs(zn - pz) + bw, btk),
             seg((pn["x"], yt_n, zn + btk / 2), (pn["x"], c11[1], zn + btk / 2), bw, btk, (0, 0, 1)),
             seg((pn["x"], yb, zn + btk / 2), (c17t[0] + btk / 2, yb, zn + btk / 2), bw, btk, (0, 0, 1)),
             tab((c17t[0] + btk / 2, yb, (c17t[2] + zn) / 2), "x", bw, abs(c17t[2] - zn) + 14.0, btk)]
    bar_n = minus[0].fuse(minus[1:]).cut(Part.makeCompound([cyl(5.2, (pn["x"], yt_n - 10.0, pz), 20.0, (0, 1, 0)),
                                                            cyl(5.2, (c11[0], c11[1], 0.0), 80.0),
                                                            cyl(5.2, (c17t[0] - 20.0, c17t[1], c17t[2]), 60.0, (1, 0, 0))]))
    dt = P["DIVIDER_T"]
    hw = []
    for (at, d, size) in (((pp["x"], yt_p + btk / 2, pz), (0, 1, 0), "M10"), ((pn["x"], yt_n + btk / 2, pz), (0, 1, 0), "M10"),
                          ((c04[0], c04[1], zp + btk), (0, 0, 1), "M10"), ((c11[0], c11[1], zn + btk + dt), (0, 0, 1), "M10"),
                          ((mx - mp / 2, yb, z_ft + btk / 2), (0, 0, 1), "M5"), ((mx + mp / 2, yb, z_ft + btk / 2), (0, 0, 1), "M5"),
                          ((c15t[0] + btk, c15t[1], c15t[2]), (1, 0, 0), "M10"), ((c17t[0] + btk, c17t[1], c17t[2]), (1, 0, 0), "M10"),
                          ((ax, c07t[1] + btk / 2, az), (0, 1, 0), "M10")):
        hw += fasten(at, d, size, (1, 0, 0) if d != (1, 0, 0) else (0, 1, 0))
    box.add("BARS", "the copper bars: + from its jump terminal to the cabin + post, and from C15's post across to F18's input; F18's output on "
            "a link to C07's post; - from its jump terminal to the cabin - post and across to C17's post (D-795, D-797, D-801)",
            None, None, layers=[(bar_p, "copper"), (link_b, "copper"), (bar_n, "copper"), (Part.makeCompound(hw), "zinc")],
            what="20 x 3 tinned copper flat on every stud under a washer and a nut - nothing inside hangs on a cable; the - bar crosses over the +",
            source="a choice (BAR_*); the posts' studs set the planes", on="beside")

    # ---- the grounded divider (D-807, P318): 3 mm aluminium across the box between the bars and the leg's path, on two M5
    #      screws through its foot, bonded to the - bar by a tab under the cabin - post's nut
    yd, xe_d = P["DIVIDER_Y"], P["DIVIDER_END"]
    div = cub(wx1, xe_d, yd - dt / 2, yd + dt / 2, pt, iz1 - 1.0)
    foot = cub(wx1, xe_d, yd + dt / 2, yd + dt / 2 + 8.0, pt, pt + dt)
    strip = seg((pn["x"], yd + dt / 2, zn + btk + dt / 2), (pn["x"], c11[1], zn + btk + dt / 2), bw, dt, (0, 0, 1))
    div_screws = [(-80.0, yd + dt / 2 + 4.0), (-20.0, yd + dt / 2 + 4.0)]
    div = div.fuse(foot).fuse(strip).removeSplitter()
    div = div.cut(Part.makeCompound([cyl(5.2, (c11[0], c11[1], 0.0), 80.0)] + [cyl(2.7, (x, y, pt - 1.0), dt + 2.0) for (x, y) in div_screws]))
    box.add("DIVIDER", "the grounded divider: 3 mm 5052 across the box from the inboard wall, the bars' end above it and the DRB's end below, "
            "bonded to the - bar at the cabin - post (D-807, P318)", div, "alu-brushed",
            what="the engine leg's sensor wires never run beside a 1/0 bar; the light leads pass round its outboard end",
            source="a choice (DIVIDER_*) - D-807's divider", on="plate")

    # ---- the engine leg's connector in the inboard wall (D-808, P316): TE's DRBF-1A flange, the DRB12 receptacle in it with its
    #      back inside the box, the DRB16 plug mated from the bay (TE's models, as the FRB's pair)
    xpf = wx0                                         # the wall's outer face is the flange's panel face
    zp_ = P["DRBF_PANEL_Z"]
    F = [[0, 0, 1, xpf - zp_], [-1, 0, 0, yf], [0, -1, 0, zf]]
    drbf = B.vendor_shape(os.path.join(LIB, "deutsch-drbf-1a-te", "c-drbf-1a-99-3d.stp"))
    fl = drbf if drbf is not None else B.cuboid(0, 0, -P["FLANGE_T"], P["FLANGE_L"], P["FLANGE_W"], P["FLANGE_T"]).cut(
        B.cuboid(0, 0, -P["FLANGE_T"] - 1.0, cw - 6.0, ch - 6.0, P["FLANGE_T"] + 2.0))
    box.add("DRB-FLANGE", "the DRBF-1A flange in the inboard wall - the sleeve the receptacle and the plug mate in, its four 10-14 screws "
            "from inside the box (D-808, P316)", matrix(F, fl), "drb",
            what="148 x 99 on the wall's bay face, its sleeve through the 121 x 71 cutout; the receptacle unbolts with it and stays on the harness",
            source="TE's DRBF-1A model (03-cad deutsch-drbf-1a-te); SP-8315 / SP-8316", on="beside")
    rec = vendor(os.path.join(LIB, "deutsch-drb12-102pae-l018-te", "c-drb12-102pae-l018-99-3d.stp"))
    plug = vendor(os.path.join(LIB, "deutsch-drb16-102sae-l018-te", "c-drb16-102sae-l018-99-3d.stp"))
    if rec is not None:                              # turned half about TE's y, its collar on the sleeve's back end, inside the box
        rec = matrix([[0, 0, -1, xpf - zp_ - P["RECEPT_COLLAR"]], [1, 0, 0, yf], [0, -1, 0, zf]], rec)
    if plug is not None:                             # its front into the sleeve's front end, from the bay
        plug = matrix([[0, 0, 1, xpf - zp_ - P["PLUG_FRONT"]], [-1, 0, 0, yf], [0, -1, 0, zf]], plug)
    rec_back = rec.BoundBox.XMax if rec is not None else xpf + 44.0
    plug_back = plug.BoundBox.XMin if plug is not None else xpf - 72.0
    box.add("DRB-RECEPTACLE", "DP-JMP - the %s receptacle in the flange, the cabin harness crimped into its back (P316, D-808)" % hs["box_side"],
            rec, "drb", what="the box side of the engine leg's one joint; its wires come in through the plate's grommet",
            source="TE's model (03-cad deutsch-drb12-102pae-l018-te)", on="beside")
    box.add("DRB-PLUG", "DP-JMP - the %s plug on the engine harness, mated from the bay on its jackscrew (P316, D-808)" % hs["leg_side"],
            plug, "drb", what="the engine harness's half; 01-engine builds its side onto it", source="TE's model (03-cad deutsch-drb16-102sae-l018-te)",
            on="beside")
    box.port("DP-JMP", "drawn", [(rec.BoundBox.XMin + rec.BoundBox.XMax) / 2 if rec is not None else xpf, yf, zf], "-x",
             housing="DP-JMP", variant=hs["box_side"], plug=hs["leg_side"], parts=("DRB-RECEPTACLE", "DRB-PLUG"))

    # ---- the leg inside: the receptacle's wire boot, the bundle down to the plate's grommet; past the box, the cabin harness on
    #      down behind the dash and the engine harness off the plug (the harness's, not the box's, D-812)
    be = rec_back + 34.0
    rboot = boot((rec_back - 1.0, yf, zf), (1, 0, 0), (0, 1, 0), 118.0, 66.0, 10.0, (be, yf, zf), rl + 1.0)
    inside = [(be - 1.0, yf, zf), (be + 18.0, yf, zf), (lx, ly - 16.0, zf - 22.0), (lx, ly, pt + 6.0), (lx, ly, pt - 2.0)]
    bundle = sweep(inside, rl, bend=14.0)
    grommet = cyl(rl + 7.0, (lx, ly, pt), 4.0).fuse(cyl(rl + 7.0, (lx, ly, zc - 4.0), 4.0)).fuse(cyl(rl + 3.0, (lx, ly, zc - 4.0), fw + pt + 8.0))
    grommet = grommet.fuse(cyl(rl + 3.0, (lx, ly, zc - 18.0), 14.0)).cut(cyl(rl - 0.5, (lx, ly, zc - 30.0), 60.0))
    box.add("LEG", "the engine leg inside the box (L1, D-808): the cabin harness's bundle from the plate's grommet up into the receptacle's "
            "back, its boot over the wire seal", None, None,
            layers=[(bundle, "braid"), (rboot, "shrink"), (grommet, "seal")],
            what="about 90 conductors, crimped into the receptacle - one joint in each engine wire; the EMU Black's grounds peel off here",
            source="LEG_D estimate - L1's count (Y162); the grommet a choice (P318)", on="beside")
    cabin = [(lx, ly, pt - 2.0), (lx, ly, zc - 30.0), (lx, ly + 14.0, zc - 40.0), (lx, ly + P["STUB"], zc - 40.0)]
    pboot = boot((plug_back + 1.0, yf, zf), (-1, 0, 0), (0, 1, 0), 118.0, 66.0, 10.0, (plug_back - 34.0, yf, zf), rl + 1.0)
    bay = [(plug_back - 33.0, yf, zf), (plug_back - 60.0, yf, zf), (plug_back - 80.0, yf + 30.0, zf + 40.0), (plug_back - 90.0, yf + P["STUB"], zf + 60.0)]
    box.add("LEG-OUT", "the harness past the box: the cabin harness down behind the dash from the grommet, the engine harness off the plug's "
            "boot into the bay, each drawn on %d mm (D-812)" % P["STUB"], None, None,
            layers=[(Part.makeCompound([sweep(cabin, rl, bend=16.0), sweep(bay, rl, bend=16.0)]), "braid"), (pboot, "shrink")],
            what="the harness's, not the box's", source="a choice", on="beside", scene=False)

    # ---- the light leads: the APD12's + to F18's input stud and - to the cabin - post; the EMU Black's three power grounds out
    #      of the leg's bundle to the cabin - post (D-676, D-681) - round the divider's outboard end
    z_neg = zn + btk + dt + WASHER["M10"][2] + NUT["M10"][1]       # the cabin - post's nut top
    lr = [(ax_ - aw / 2, ay_ - 20.0, pt + 30.0), (ax_ - aw / 2 - 8.0, ay_ - 34.0, pt + 26.0), (xe_d + 10.0, yb + 8.0, fz0 + 6.0),
          (mx - ml / 2 - 1.0, yb, z_ft + 3.0)]
    lb = [(ax_ - aw / 2, ay_ - 14.0, pt + 44.0), (xe_d + 8.0, ay_ - 34.0, zn + 2.0), (xe_d + 5.0, yd - 2.0, z_neg + 2.0), (c11[0], c11[1], z_neg)]
    leads_r = [sweep(lr, OD["10"] / 2, bend=8.0)]
    leads_b = [sweep(lb, OD["10"] / 2, bend=8.0)]
    for k in range(3):
        g = [(lx + 4.0 * k, ly - 10.0, pt + 10.0 + 2.0 * k), (xe_d + 12.0 + 2.0 * k, 20.0, zn + 20.0),
             (xe_d + 8.0 + 2.0 * k, yd - 6.0, z_neg + 4.0 + 2.0 * k), (c11[0], c11[1], z_neg + 2.0 * k)]
        leads_b.append(sweep(g, OD["16"] / 2, bend=10.0))
    box.add("LEADS", "the APD12's two leads - + to F18's input stud, - to the cabin - post - and the EMU Black's three power grounds out of "
            "the leg's bundle onto the cabin - post (D-676, D-681)", None, None,
            layers=[(Part.makeCompound(leads_r), "wire-red"), (Part.makeCompound(leads_b), "wire-black")],
            what="the only wires inside: light-gauge, laced to the bars, round the divider's end", source="D-676 (two light-gauge leads), D-681 (G43)",
            on="beside")

    # ---- the heavy runs drawn on past their lugs, in black braid with their colour's heat-shrink (D-794)
    stubs, sh_r, sh_b = [], [], []
    for cid, (_t, _i, ex, d, gauge, col) in qp.items():
        od = OD[gauge]
        if cid == "C15":                              # up the wall off its lug, then forward and down into the bay
            run = [ex, (ex[0], ex[1] - 14.0, ex[2] + 4.0), (ex[0] - 10.0, ex[1] - 18.0, ex[2] + 40.0), (ex[0] - 14.0, ex[1] + 30.0, ex[2] + 70.0),
                   (ex[0] - 14.0, ex[1] + P["STUB"], ex[2] + 80.0)]
        elif cid == "C17":                            # forward off its lug, then down
            run = [ex, (ex[0], ex[1], ex[2] + 16.0), (ex[0] - 12.0, ex[1] + 30.0, ex[2] + 40.0), (ex[0] - 14.0, ex[1] + P["STUB"], ex[2] + 50.0)]
        else:                                         # C07: forward off the top, then down the box's front
            run = [ex, (ex[0], ex[1] - 6.0, ex[2] + 30.0), (ex[0] - 4.0, ex[1] + 10.0, ex[2] + 70.0), (ex[0] - 6.0, ex[1] + P["STUB"], ex[2] + 90.0)]
        stubs.append(sweep(run, od / 2 + 0.6, bend=18.0))
        (sh_r if col == "red" else sh_b).append(sweep(run[:2], od / 2 + 1.4, bend=4.0))
    for cid, (tx, ty, tz), bd, gauge in [(c_, t_[0], t_[1], t_[2]) for c_, t_ in tips_cab.items()]:
        od = OD[gauge]                                # the cabin: off the posts' lugs, out of the boots, down or up behind the dash
        run = [(tx, ty, tz), (tx + bd[0] * 30.0, ty + bd[1] * 30.0, tz - 4.0), (tx + bd[0] * P["STUB"], ty + bd[1] * P["STUB"], tz - 14.0)]
        stubs.append(sweep(run, od / 2 + 0.6, bend=18.0))
        (sh_r if cid in ("C04", "C03", "C10") else sh_b).append(sweep(run[:2], od / 2 + 1.4, bend=4.0))
    box.add("RUNS-OUT", "the heavy runs off their lugs, drawn on %d mm: C04 and C11 down, C03 and C16 up, C10 outboard behind the dash; C15 "
            "up the wall then forward, C17 forward, C07 forward off the top, all down into the bay, in black braided sleeve under their "
            "colour's heat-shrink (D-794)" % P["STUB"], None, None,
            layers=[(Part.makeCompound(stubs), "braid"), (Part.makeCompound(sh_r), "shrink-red"), (Part.makeCompound(sh_b), "shrink")],
            what="each run's first 150 mm; the rest is the harness's", source="the Power Box's (D-794)", on="beside",
            scene=False)   # wires past the box are the harness's, not the box's (D-812)

    # ---- holding it: the plate's four pressed-in M6 studs through the gasket and the firewall, their nuts in the cabin; the
    #      cover's four M5 screws into the plate's PEM nuts; the flange's four screws from inside the wall; the divider's two
    fx = []
    for (x, y) in sxy:
        fx.append(cyl(3.0, (x, y, pt), P["STUD_L"] + pt, (0, 0, -1)))
        fx.append(cyl(5.5, (x, y, pt - 0.6), 0.6))
        fx += fasten((x, y, zc), (0, 0, -1), "M6")
    for (x, y) in scr:
        fx.append(cyl(4.3, (x, y, ztop), 3.0))
        fx.append(cyl(2.5, (x, y, pt), ztop - pt))
    for (y, z) in screws_f:
        fx.append(cyl(4.4, (wx1, y, z), 3.0, (1, 0, 0)))
        fx.append(cyl(sd / 2 - 0.6, (wx1 + 1.0, y, z), 16.0, (-1, 0, 0)))
    for (x, y) in div_screws:
        fx.append(cyl(4.3, (x, y, pt + dt), 3.0))
        fx.append(cyl(2.4, (x, y, pt - 2.0), dt + 2.0))
    box.add("FIXINGS", "the plate's four M6 studs through the firewall with their nuts in the cabin, the cover's four M5 screws, the DRBF-1A's "
            "four 10-14 screws from inside the wall (2.26 N-m, SP-8315), the divider's two M5",
            Part.makeCompound(fx), "zinc", what="held to and through the firewall as a brake booster is (D-795)",
            source="a choice (STUD_*, SCREW_IN); the flange's screws TE's", on="beside")
    gk = cub(-PW / 2 + 2.0, PW / 2 - 2.0, -PH / 2 + 2.0, PH / 2 - 2.0, -P["GASKET_T"], 0.0).cut(Part.makeCompound(holes))
    box.add("GASKET", "the closed-cell gasket between the plate and the firewall - the seal the grommet makes", soften(gk, 8.0), "seal",
            what="keeps water and fumes out of the cabin round the hole", source="a choice (GASKET_T)", on="beside")

    # ---- the prints: the posts' labels on the top, the box's name and its legend on its face
    pr = []
    for x, txt, zz in ((post_x[0], "JUMP +", pz + P["CAP_R"] + 12.0), (post_x[1], "GROUND -", pz + P["CAP_R"] + 12.0), (ax, "ALT  C07", az + 30.0)):
        pr.append(print_on(txt, (x, ytop, zz), (0, -1, 0), (-1, 0, 0), 5.0))
    face = [("JUMP BOX  JMP", 0.0, -50.0, 7.0), ("+  C04 IN   C15 STARTER   C07 ALTERNATOR via F18 %s" % (rating or ""), 0.0, -32.0, 3.2),
            ("-  C11 IN   C17 BLOCK   C16 FRB GROUND", 0.0, -24.0, 3.2), ("CABIN POSTS: 2151 - C03 FRB 80A   C10 PMU 150A", 0.0, -16.0, 3.2),
            ("ENGINE LEG: ONE DRB 102 IN THE INBOARD WALL", 0.0, -8.0, 3.2),
            ("SWITCH OFF AT THE POWER BOX BEFORE OPENING", 0.0, 70.0, 3.6)]
    for txt, x, y, h in face:
        pr.append(print_on(txt, (x + 20.0, y, ztop), (0, 0, 1), (-1, 0, 0), h))
    pr_red = [print_on("+", (post_x[0] + 30.0, ytop, pz + P["CAP_R"] + 12.0), (0, -1, 0), (-1, 0, 0), 9.0)]
    box.add("LID-PRINT", "the cover's prints: JUMP +, GROUND - and ALT C07 beside the posts, the box's name and legend on its face",
            None, None, layers=[(Part.makeCompound([t for t in pr if t is not None]), "white"),
                                (Part.makeCompound([t for t in pr_red if t is not None]), "plug-red")],
            what="printed in the cover's top layers", source="the record: cables, fuses F18, MRBF-FRB, MRBF-PMU", on="beside")

    # ---- what may touch
    ids = [p_["id"] for p_ in box.parts]
    for a_ in ("LEADS", "LEG", "LEG-OUT", "LID-PRINT", "RUNS-OUT", "BARS", "FIXINGS", "DIVIDER"):
        for b_ in ids:
            if a_ != b_:
                box.allow_touch(a_, b_)
    for a_, b_ in (("POST-POS", "POST-ANGLE"), ("POST-NEG", "POST-ANGLE"), ("POST-C07", "POST-ANGLE"), ("CAP-POS", "POST-POS"),
                   ("CAP-NEG", "POST-NEG"), ("POST-C15", "INBOARD-WALL"), ("POST-C17", "INBOARD-WALL"), ("GASKET", "CABIN-POS"),
                   ("GASKET", "CABIN-NEG"), ("BOOT-POS", "MRBF-BLOCK"), ("POST-ANGLE", "INBOARD-WALL"), ("DRB-RECEPTACLE", "DRB-PLUG"),
                   ("DRB-FLANGE", "INBOARD-WALL"), ("DRB-RECEPTACLE", "DRB-FLANGE"), ("DRB-PLUG", "DRB-FLANGE"), ("APD12", "F18")):
        box.allow_touch(a_, b_)
    box.ceiling(ztop, cx0, cx1, cy0, cy1, through=("FIXINGS", "LID-PRINT"))
    vol = (cx1 - cx0) * (cy1 - cy0) * P["COVER_H"] / 1e6
    box.note("the cover %.0f x %.0f x %.0f mm off the firewall (%.1f L), the plate %.0f x %.0f; the posts' flip covers %.0f above its top; "
             "the DRBF-1A %.0f x %.0f on the inboard wall, its plug %.0f mm into the bay (D-795, D-808)"
             % (cx1 - cx0, cy1 - cy0, P["COVER_H"], vol, PW, PH, P["CAP_H"], P["FLANGE_L"], P["FLANGE_W"], wx0 - plug_back))
    return B.run(box, B.out_dir_from_argv())


try:                                                  # freecadcmd runs this file as a script, not as __main__
    rc = main()
except SystemExit as e:
    rc = e.code if isinstance(e.code, int) else 1
except Exception:  # noqa: BLE001
    import traceback
    traceback.print_exc()
    rc = 3
sys.stdout.flush()
os._exit(rc)

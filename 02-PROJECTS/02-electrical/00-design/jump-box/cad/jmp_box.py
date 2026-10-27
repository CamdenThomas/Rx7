"""jmp_box.py - the jump box drawn whole: two pass-thru studs through the passenger firewall and a printed cap over their bay
ends (D-824; Y152 drew it from estimates, Y177 redrew it as the engine leg's bulkhead, Y187 cut it to the two studs when the
engine leg's DRB pair went to its own hole - the Engine Bulkhead, engine-bulkhead/cad/bhd_box.py).

    /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd 02-PROJECTS/02-electrical/00-design/jump-box/cad/jmp_box.py [--out DIR]

Every figure is ../data/jump_box_params.py's, which says where each came from:
  - the sandwich: a 3 mm aluminium doubler on the firewall's bay face on its gasket, a 3 mm backing plate on the cabin face,
    four M5 screws through both; the firewall's change is the two studs' holes and the four screws' holes;
  - the two Littelfuse JBPT pass-thru studs (P314), red + inboard and black - outboard, STUD_PITCH apart, each its panel
    nut clamping the sandwich (54.2 N-m, SP-8361) - each stud the junction, no bars;
  - the cabin ends: on the + C04's lug and the Blue Sea 2151 dual MRBF (MRBF-FRB 80 A to C03, MRBF-PMU 150 A to C10, SP-8351 /
    SP-8359) under a printed red boot; on the - C11's and C16's lugs and the EMU Black's three power grounds under a black
    boot; the APD12 load-dump clamp (D-676) on the backing plate below them, its two light leads to the studs;
  - the bay ends: on the + C15's lug, then F18 (100 A MRBF) on a Blue Sea 5191 (P317) with C07's lug on its stud; on the -
    C17's lug; each stud's end the jump point under a flip lid in the cap's front, in its colour;
  - the printed satin-black ASA cap (P246) on four M5 screws into the doubler, a gasket under its rim, the three bay cables out
    through grommets in its underside so water drains;
  - each heavy run drawn on in black braided sleeve with its colour's heat-shrink, as the Power Box's (D-794).

Writes through tools/box_cad.py: jmp_box.step beside this file, ../data/jmp_box-manifest.json and -report.json, and the app's
boxes/JMP.glb with a glb per part (harness_boxes.py's DRAWN). It has no port: its studs are the heavy cables' ends
(harness_v3.py's CABLE_ENDS). Frame: box_cad's - the doubler's centre at the origin, z out of it into the bay (its firewall
face at z 0), +x outboard, +y down the firewall; the scene turns it onto the firewall (harness_v3.py's TOP_BOX). Owns no
fact; nothing measured (R11).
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
from cad_shapes import LUG, NUT, WASHER, booted_post, nut, orient, ring_lug, soften, sweep, text_solid, washer  # noqa: E402

import Part  # noqa: E402
from FreeCAD import Vector as V  # noqa: E402

AREA = "02-PROJECTS/02-electrical"
PART_DIR = os.path.join(DESIGN, "jump-box")
OD = {"1/0": 12.5, "2": 9.0, "4": 7.5, "6": 6.0, "16": 2.4}  # the conductors' outsides
THREAD = {"M10": 5.0, "M8": 4.2, "M6": 3.3, "M5": 2.7}


def params():
    spec = importlib.util.spec_from_file_location("jump_box_params", os.path.join(PART_DIR, "data", "jump_box_params.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def record():
    bx = frame.sql(AREA, "select id, name, holds, joins, \"where\" from boxes where id='JMP'")[0]
    fs = {r["id"]: r for r in frame.sql(AREA, "select id, rating from fuses where box='JMP'")}
    return bx, fs


def cub(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl(r, at, h, d=(0, 0, 1)):
    return Part.makeCylinder(r, h, V(*at), V(*d))


def print_on(text, at, normal, right, h, depth=0.05):
    """Print standing `depth` proud of a face, centred at `at`, reading along `right`."""
    t = text_solid(text, 0.0, 0.0, depth, h, depth + 0.05)
    return orient(t, at, normal, right) if t is not None else None


def fasten(at, d, size, side=(1, 0, 0)):
    """A washer and a nut on a stud at `at`, stacked along d."""
    w_ = orient(washer(size), at, d, side)
    o2 = V(*at) + V(*d) * WASHER[size][2]
    n_ = orient(nut(size), (o2.x, o2.y, o2.z), d, side)
    return [w_, n_]


def lug_at(gauge, at, n, d, hole=5.0):
    """A ring lug of `gauge` on a stud at `at`, its palm square to n, its barrel along d: (lug, shrink, barrel tip)."""
    pr, t, bod, bl = LUG[gauge]
    lug, shrink, tip = ring_lug(hole, pr, t, bod, bl)
    dv = V(*d)
    dv.normalize()
    nv = V(*n)
    e = V(*at) + dv * tip[0] + nv * tip[2]
    return orient(lug, at, n, (dv.x, dv.y, dv.z)), orient(shrink, at, n, (dv.x, dv.y, dv.z)), (e.x, e.y, e.z), t


def main():
    m = params()
    P = m.values()
    rows = [(n, v, u, w, c) for n, v, u, w, c in m.TABLE]
    bx, fs = record()
    rating = lambda f: (fs.get(f, {}).get("rating") or "").replace(" ", "")   # noqa: E731
    box = B.Box("JMP", bx["name"], PART_DIR, "jmp_box", P, rows, holds=bx["holds"], joins=bx["joins"], where=bx["where"],
                origin_note="the doubler's centre on the firewall; z into the engine bay, +x outboard (the + stud inboard, the - "
                            "outboard), +y down the firewall")
    PW, PH, pt = P["PLATE_W"], P["PLATE_H"], P["PLATE_T"]
    gt, ft, bt = P["GASKET_T"], P["FIREWALL_T"], P["BACK_T"]
    zc = -(gt + ft + bt)                              # the backing plate's cabin face
    sand = pt + gt + ft + bt                          # what a stud's panel nut clamps
    xs = {"+": -P["STUD_PITCH"] / 2.0, "-": P["STUD_PITCH"] / 2.0}
    sy = P["STUD_Y"]
    ci = P["CAP_INSET"]
    cx0, cx1, cy0, cy1 = -PW / 2 + ci, PW / 2 - ci, -PH / 2 + ci, PH / 2 - ci        # the cap's outside
    ct = P["CAP_T"]
    ztop = pt + P["CAP_H"]                            # the cap's front face (the bay side)

    # ---- the doubler (the box's plate): the studs' holes, the four sandwich screws', the cap's four PEM nuts
    sw = [(i * (PW / 2 - P["SANDWICH_IN"]), j * (PH / 2 - P["SANDWICH_IN"])) for i in (-1, 1) for j in (-1, 1)]
    scr = [(i * (cx1 - P["CAP_SCREW_IN"]), j * (cy1 - P["CAP_SCREW_IN"])) for i in (-1, 1) for j in (-1, 1)]
    holes = [cyl(P["STUD_HOLE"] / 2.0, (x, sy, -20.0), 40.0) for x in xs.values()]
    holes += [cyl(2.75, (x, y, -20.0), 40.0) for (x, y) in sw]
    plate = soften(cub(-PW / 2, PW / 2, -PH / 2, PH / 2, 0.0, pt), 8.0)
    plate = plate.cut(Part.makeCompound(holes + [cyl(2.7, (x, y, -1.0), pt + 2.0) for (x, y) in scr]))
    box.plate(PW, PH, pt, colour="alu-brushed", name="case:floor")
    box.case[-1] = ("case:floor", plate, "alu-brushed")

    # ---- the gasket under the doubler and the backing plate in the cabin (D-824, P318)
    gk = soften(cub(-PW / 2 + 1.0, PW / 2 - 1.0, -PH / 2 + 1.0, PH / 2 - 1.0, -gt, 0.0), 8.0).cut(Part.makeCompound(holes))
    box.add("GASKET", "the closed-cell gasket between the doubler and the firewall's bay face (D-824, P318)", gk, "seal",
            what="keeps water and fumes out of the cabin round the studs' holes", source="a choice (GASKET_T)", on="beside")
    by0 = P["BACK_Y0"]
    back = soften(cub(-PW / 2, PW / 2, by0, by0 + P["BACK_H"], zc, zc + bt), 8.0).cut(Part.makeCompound(holes))
    box.add("BACKING", "the backing plate on the firewall's cabin face - 3 mm 5052, the studs' nuts and the four screws' nuts bear "
            "on it, the APD12 screwed to it below the studs (D-824, P318)", back, "alu-brushed",
            what="spreads the studs' 54 N-m over the thin steel; carries the APD12", source="a choice (BACK_*)", on="beside")

    # ---- the studs (P314: Littelfuse JBPT class, drawn to cad_shapes.POST - its print not read, SP-8361): each from its
    #      collar on the backing plate's cabin face, its panel nut on the doubler's bay face
    posts = {}
    for sign, x in xs.items():
        col = "plug-red" if sign == "+" else "plug-black"
        lugs = [("1/0", (-1, 0))] if sign == "+" else [("1/0", (1, 0)), ("4", (0, 1))]      # C04 inboard; C11 outboard, C16 up
        pst = booted_post((x, sy, zc), (0, 0, -1), (1, 0, 0), lugs, sand, P["BAY_OUT"], dims={"out": P["CABIN_OUT"][sign]})
        posts[sign] = pst
        box.add("STUD-" + ("POS" if sign == "+" else "NEG"),
                "the %s stud - an insulated 3/8 pass-thru stud through the backing plate, the firewall and the doubler, its panel nut "
                "on the doubler (P314, D-824)" % ("red +" if sign == "+" else "black -"), None, None,
                layers=[(pst["insulator"], col), (pst["stud"], "brass")],
                what="the junction itself: a lug on each end, the current through the stud", on="beside",
                source="Littelfuse JBPT class (SP-8361: 500 A, 54.2 N-m) - its shape estimate (cad_shapes.POST); BAY_OUT / CABIN_OUT confirm")

    # ---- the cabin ends (D-797, D-803): C04 and the 2151 on the +; C11 and C16 on the -
    tips = {}
    bl_, bw_ = P["MRBF_BASE"]
    for sign, x in xs.items():
        pst = posts[sign]
        col = "plug-red" if sign == "+" else "plug-black"
        names = ("C04",) if sign == "+" else ("C11", "C16")
        for cid_, (tip, d) in zip(names, pst["tips"]):
            tips[cid_] = (tip, d, "1/0" if cid_ != "C16" else "4")
        hw, extra, boot_s = pst["hardware"], [], pst["boot"]
        if sign == "+":
            # the 2151 on the stud past C04's lug: its insulator against the lug, the bus plate beyond, the stud's nut on it;
            # the two fuse studs off the bus plate, an MRBF on each, the cable's lug on the fuse's own stud (confirm the form)
            z_lug = zc - 10.0 - LUG["1/0"][1]
            z_bus1 = z_lug - P["MRBF_INSUL_H"]
            z_bus0 = z_bus1 - P["MRBF_BUS_T"]
            insul = soften(cub(x - bw_ / 2, x + bw_ / 2, sy - bl_ / 2, sy + bl_ / 2, z_bus1, z_lug), 2.0)
            bus = cub(x - bw_ / 2 + 1.0, x + bw_ / 2 - 1.0, sy - bl_ / 2 + 1.0, sy + bl_ / 2 - 1.0, z_bus0, z_bus1)
            through = cyl(P["MRBF_HOLE"] / 2, (x, sy, z_bus0 - 1.0), P["MRBF_INSUL_H"] + P["MRBF_BUS_T"] + 2.0)
            insul, bus = insul.cut(through), bus.cut(through)
            hw = fasten((x, sy, z_bus0), (0, 0, -1), "M10")
            studs, fuses, ends, lugs2, shr2 = [], [], [], [], []
            fl_, fw_, ft_ = P["MRBF_FUSE"]
            for s_, cid_, bdir in ((-1, "C03", (0, -1, 0)), (1, "C10", (1, 0, 0))):
                fy = sy + s_ * P["MRBF_PITCH"] / 2
                studs.append(cyl(THREAD["M8"], (x, fy, z_bus0 - P["MRBF_STUD_L"]), P["MRBF_STUD_L"]))
                y0_, y1_ = sorted((fy - s_ * 8.0, fy + s_ * (fl_ - 8.0)))
                fb = soften(cub(x - fw_ / 2, x + fw_ / 2, y0_, y1_, z_bus0 - ft_, z_bus0), 2.0)
                fuses.append(fb.cut(cyl(THREAD["M8"] + 0.3, (x, fy, z_bus0 - ft_ - 1.0), ft_ + 2.0)))
                ends += fasten((x, fy, z_bus0 - ft_), (0, 0, -1), "M8")
                so = fy + s_ * P["MRBF_REACH"]
                studs.append(cyl(THREAD["M8"], (x, so, z_bus0 - ft_ - 20.0), 20.0))
                L_, S_, tip, tk = lug_at("2", (x, so, z_bus0 - ft_), (0, 0, -1), bdir, hole=THREAD["M8"])
                lugs2.append(L_)
                shr2.append(S_)
                tips[cid_] = (tip, bdir, "2")
                ends += fasten((x, so, z_bus0 - ft_ - tk), (0, 0, -1), "M8")
            extra = [(insul, "black"), (bus, "tin"), (Part.makeCompound(studs), "brass"), (Part.makeCompound(fuses), "amber-clear"),
                     (Part.makeCompound(ends), "zinc"), (Part.makeCompound(lugs2), "tin"), (Part.makeCompound(shr2), "shrink-red")]
            z_low = z_bus0 - ft_ - 32.0
            boot_s = soften(cub(x - 20.0, x + 20.0, sy - bl_ / 2 - 46.0, sy + bl_ / 2 + 20.0, z_low, zc - 0.5), 6.0)
            boot_s = boot_s.cut(soften(cub(x - 18.0, x + 18.0, sy - bl_ / 2 - 44.0, sy + bl_ / 2 + 18.0, z_low + 2.0, zc), 5.0))
        sid = "STUD-" + ("POS" if sign == "+" else "NEG")
        box.add("CABIN-" + ("POS" if sign == "+" else "NEG"),
                "the %s stud's cabin end: %s (D-797, D-803, D-824)" % (sign, "C04's 1/0 lug, then the Blue Sea 2151 dual MRBF - MRBF-FRB %s "
                "to C03, MRBF-PMU %s to C10 (P313)" % (rating("MRBF-FRB") or "80A", rating("MRBF-PMU") or "150A") if sign == "+"
                else "C11's 1/0 and C16's 4 AWG lugs, the EMU Black's grounds' ring, a washer and a nut"), None, None,
                layers=[(Part.makeCompound(pst["lugs"]), "tin"), (Part.makeCompound(pst["shrinks"]), "shrink-red" if sign == "+" else "shrink"),
                        (Part.makeCompound(hw), "zinc")] + extra,
                what="behind the glovebox with the boot off: the 2151's fuse studs 8.5 N-m at most (SP-8359)" if sign == "+"
                else "the ground star's cabin end (stars JMP): C11 from the battery, C16 from the FRB, the ECU's grounds",
                source="SP-8351 (the 2151); the lugs class figures (cad_shapes.LUG)", on=sid)
        box.add("BOOT-" + ("POS" if sign == "+" else "NEG"), "the %s stud's cabin boot - %s (D-801, P314)"
                % (sign, "a printed red boot over the whole 2151 stack" if sign == "+" else "the black rubber boot over its lugs"),
                boot_s, col, what="pulled off to reach the nuts and the fuses", source="a choice", on="CABIN-" + ("POS" if sign == "+" else "NEG"))

    # ---- the bay ends (D-824): on the + C15's lug, then F18 on the 5191 with C07's lug; on the - C17's lug; each stud's end the jump point
    zb = pt + 8.0                                     # the stud's panel nut's top (cad_shapes.POST locknut_h)
    xp, xn = xs["+"], xs["-"]
    k1 = LUG["1/0"][1]                                # the bay lugs turned palm-down, their barrels rising off the stack
    L15, S15, t15, _k = lug_at("1/0", (xp, sy, zb + k1), (0, 0, -1), (0.0, 1.0, 0.0))
    k15 = k1
    tips["C15"] = (t15, (0.0, 1.0, 0.0), "1/0")
    z5 = zb + k15                                     # the 5191's foot
    fbl, fbw = P["F18_BASE"]
    fy0 = sy + P["F18_BASE_BACK"] - fbl                # the base runs up the firewall (-y) from the stud
    ins5 = soften(cub(xp - fbw / 2, xp + fbw / 2, fy0, fy0 + fbl, z5, z5 + P["MRBF_INSUL_H"]), 2.0)
    zb5 = z5 + P["MRBF_INSUL_H"]
    bus5 = cub(xp - fbw / 2 + 1.0, xp + fbw / 2 - 1.0, fy0 + 1.0, fy0 + fbl - 1.0, zb5, zb5 + P["MRBF_BUS_T"])
    hole5 = cyl(P["MRBF_HOLE"] / 2, (xp, sy, z5 - 1.0), P["MRBF_INSUL_H"] + P["MRBF_BUS_T"] + 2.0)
    ins5, bus5 = ins5.cut(hole5), bus5.cut(hole5)
    zt5 = zb5 + P["MRBF_BUS_T"]
    fy = sy - P["F18_PITCH"]                          # the 5191's fuse stud, up the firewall from the stud
    fl_, fw_, ft_ = P["MRBF_FUSE"]
    st5 = [cyl(THREAD["M8"], (xp, fy, zt5), 34.0)]
    fuse5 = soften(cub(xp - fw_ / 2, xp + fw_ / 2, fy - fl_ + 8.0, fy + 8.0, zt5, zt5 + ft_), 2.0).cut(cyl(THREAD["M8"] + 0.3, (xp, fy, zt5 - 1.0), ft_ + 2.0))
    so5 = fy - P["MRBF_REACH"]
    st5.append(cyl(THREAD["M8"], (xp, so5, zt5 + ft_), 20.0))
    hw5 = fasten((xp, fy, zt5 + ft_), (0, 0, 1), "M8")
    L07, S07, t07, k07 = lug_at("6", (xp, so5, zt5 + ft_), (0, 0, 1), (-0.6, 0.8, 0.0), hole=THREAD["M8"])
    tips["C07"] = (t07, (-0.6, 0.8, 0.0), "6")
    hw5 += fasten((xp, so5, zt5 + ft_ + k07), (0, 0, 1), "M8")
    hwp = fasten((xp, sy, zt5), (0, 0, 1), "M10")
    mark = print_on(rating("F18") or "100A", (xp, fy - 6.0, zt5 + ft_), (0, 0, 1), (-1, 0, 0), 3.0)
    box.add("BAY-POS", "the + stud's bay end: C15's 1/0 lug to the starter, under the 5191 and its nut (D-824)", None, None,
            layers=[(L15, "tin"), (S15, "shrink-red"), (Part.makeCompound(hwp), "zinc")],
            what="the cranking current's path: C04 through the stud to C15; a jump clamp on the stud's top nut",
            source="the lugs class figures (cad_shapes.LUG)", on="STUD-POS")
    box.add("F18", "F18 - the alternator's %s MRBF on a Blue Sea 5191 on the + stud's bay end, C07's 6 AWG lug on its stud (D-824, P317, P055)"
            % (rating("F18") or "100 A"), None, None,
            layers=[(ins5, "black"), (bus5, "tin"), (Part.makeCompound(st5), "brass"), (fuse5, "amber-clear"), (L07, "tin"), (S07, "shrink-red"),
                    (Part.makeCompound(hw5), "zinc")] + ([(mark, "white")] if mark is not None else []),
            what="the charge wire's fuse at the junction's end of C07; changed with the cap off - 8.5 N-m on its studs; the swap's 200-250 A fits it",
            source="Blue Sea 5191 - drawn from the 2151's figures (SP-8351) until its own drawing is read (Y184)", on="BAY-POS")
    L17, S17, t17, _k = lug_at("1/0", (xn, sy, zb + k1), (0, 0, -1), (0.0, 1.0, 0.0))
    k17 = k1
    tips["C17"] = (t17, (0.0, 1.0, 0.0), "1/0")
    box.add("BAY-NEG", "the - stud's bay end: C17's 1/0 lug to the engine block, a washer and a nut (D-824)", None, None,
            layers=[(L17, "tin"), (S17, "shrink"), (Part.makeCompound(fasten((xn, sy, zb + k17), (0, 0, 1), "M10")), "zinc")],
            what="the cranking return through the stud: C11 to C17; a jump clamp on the stud's top nut",
            source="the lugs class figures (cad_shapes.LUG)", on="STUD-NEG")

    # ---- the cap (P246): a printed shell over the bay ends, a gasket under its rim, a flip lid over each stud's end, three
    #      grommets in its underside (+y), four bosses to the doubler's PEM nuts
    outer = soften(cub(cx0, cx1, cy0, cy1, pt, ztop), P["CAP_R"])
    shell = outer.cut(cub(cx0 + ct, cx1 - ct, cy0 + ct, cy1 - ct, pt - 1.0, ztop - ct))
    lr = P["LID_R"]
    gr = P["GROMMET_R"]
    exits = {"C15": (t15[0], max(t15[2], pt + gr[0] + 1.0), gr[0]), "C17": (t17[0], max(t17[2], pt + gr[0] + 1.0), gr[0]),
             "C07": (cx0 + ct + gr[1] + 3.0, t07[2], gr[1])}          # C07 down the cap's inboard side to its grommet
    cuts = [cyl(lr, (x, sy, ztop - ct - 1.0), ct + 2.0) for x in xs.values()]
    cuts += [cyl(r, (x, cy1 - ct - 1.0, z), ct + 2.0, (0, 1, 0)) for (x, z, r) in exits.values()]
    shell = shell.cut(Part.makeCompound(cuts))
    bosses = [cyl(5.5, (x, y, pt), P["CAP_H"] - ct).cut(cyl(2.7, (x, y, pt - 1.0), P["CAP_H"])) for (x, y) in scr]
    shell = shell.fuse(Part.makeCompound(bosses)).removeSplitter()
    box.case.append(("case:lid", shell, "asa"))
    rim = soften(cub(cx0, cx1, cy0, cy1, pt, pt + 1.0), P["CAP_R"]).cut(cub(cx0 + ct, cx1 - ct, cy0 + ct, cy1 - ct, pt - 1.0, pt + 2.0))
    lids, hinges, grom = [], [], []
    for sign, x in xs.items():
        lid = cyl(lr + 3.0, (x, sy, ztop), 2.5)
        lift = cub(x - 7.0, x + 7.0, sy + lr + 1.0, sy + lr + 7.0, ztop, ztop + 2.5)
        knuckle = cyl(2.8, (x - 9.0, sy - lr - 6.0, ztop + 1.4), 18.0, (1, 0, 0))
        lids.append((lid.fuse(lift), "plug-red" if sign == "+" else "plug-black"))
        hinges.append(knuckle)
    for (x, z, r) in exits.values():
        grom.append(cyl(r + 2.5, (x, cy1 - ct - 1.5, z), ct + 3.0, (0, 1, 0)).cut(cyl(r - 0.5, (x, cy1 - ct - 3.0, z), ct + 6.0, (0, 1, 0))))
    box.add("CAP-SEALS", "the cap's rim gasket on the doubler and its three underside grommets - C15, C07 and C17 out, water down (D-824)",
            None, None, layers=[(rim, "seal"), (Part.makeCompound(grom), "seal")], what="the bay side's seal; the cables drain downward",
            source="a choice (GROMMET_R)", on="beside")
    box.add("LIDS", "the two flip lids in the cap's front over the studs' ends - red over the +, black over the -, on pin hinges, closed (D-824)",
            None, None, layers=lids + [(Part.makeCompound(hinges), "steel")],
            what="flipped up to bare a stud's end for a jump clamp", source="a choice (LID_R)", on="beside")

    # ---- the APD12 (P260) on the backing plate in the cabin, below the studs, its two light leads to the studs' cabin ends
    aw, ad, ah = P["APD_W"], P["APD_D"], P["APD_H"]
    ax, ay = P["APD_X"], P["APD_Y"]
    apd = soften(cub(ax - aw / 2, ax + aw / 2, ay - ad / 2, ay + ad / 2, zc - ah, zc), 6.0)
    ear = Part.makeCompound([cub(ax + s_ * 25.0 - 8.0, ax + s_ * 25.0 + 8.0, ay + e_ * (ad / 2 + 4.0) - 4.0, ay + e_ * (ad / 2 + 4.0) + 4.0, zc - 3.0, zc)
                             for s_, e_ in ((-1, 1), (1, 1), (-1, -1), (1, -1))])
    ap_print = [print_on("STERLING", (ax, ay - 12.0, zc - ah), (0, 0, -1), (1, 0, 0), 7.0),
                print_on("APD12  ALTERNATOR PROTECTION", (ax, ay + 6.0, zc - ah), (0, 0, -1), (1, 0, 0), 3.4)]
    box.add("APD12", "the Sterling APD12 load-dump clamp (P260, D-676) on the backing plate in the cabin, outboard below the - stud (D-824)", None, None,
            layers=[(apd.fuse(ear), "anodised")] + [(t, "white") for t in ap_print if t is not None],
            what="clamps the charge line above about 16.5 V; carries no main current - dry, and away from the exhaust's side",
            source="Sterling's listing (00-CAR SP-8262: 90 x 90 x 60); its ears estimate", on="beside")
    zn = zc - 10.0 - LUG["1/0"][1] - LUG["4"][1] - WASHER["M10"][2] - NUT["M10"][1]   # the - stud's cabin nut's face
    lead_p = [(ax - aw / 2 + 6.0, ay - ad / 2 + 10.0, zc - ah + 10.0), (-8.0, sy + 30.0, zc - 64.0), (xp + 12.0, sy + 2.0, zc - 60.0)]
    lead_n = [(ax + 10.0, ay - ad / 2 + 4.0, zc - ah + 10.0), (xn + 6.0, sy + 30.0, zn - 6.0), (xn, sy + 8.0, zn - 2.0)]
    ecu = [sweep([(xn + 40.0 + 3.0 * k, sy + 120.0, zn - 8.0 - 2.0 * k), (xn + 22.0, sy + 30.0, zn - 6.0 - 2.0 * k),
                  (xn + 4.0, sy + 6.0, zn - 1.0 - 2.0 * k)], OD["16"] / 2, bend=8.0) for k in range(3)]
    box.add("LEADS", "the APD12's two leads - + to the + stud's cabin end, - to the - stud's - and the EMU Black's three power grounds "
            "onto the - stud's cabin end (D-676, D-681, N133)", None, None,
            layers=[(sweep(lead_p, OD["16"] / 2, bend=8.0), "wire-red"), (Part.makeCompound([sweep(lead_n, OD["16"] / 2, bend=8.0)] + ecu), "wire-black")],
            what="the only light wires: no current until a load dump; the ECU's coil and injector returns", source="D-676, D-681 (G43)",
            on="beside")

    # ---- the heavy runs drawn on past their lugs, in black braid with their colour's heat-shrink (D-794)
    stubs, sh_r, sh_b = [], [], []
    st = P["STUB"]
    for cid, (tip, d, gauge) in tips.items():
        od = OD[gauge]
        tx, ty, tz = tip
        if cid in exits:                              # the bay: down to its grommet, out of the cap's underside, down into the bay
            gx, gz, _r = exits[cid]
            run = [(tx, ty, tz), (gx, ty + 12.0, gz), (gx, cy1 + 10.0, gz), (gx, cy1 + st, gz + 30.0)]
        else:                                         # the cabin: off the lug, out of its boot, on behind the dash
            run = [(tx, ty, tz), (tx + d[0] * 30.0, ty + d[1] * 30.0, tz - 4.0), (tx + d[0] * st, ty + d[1] * st, tz - 14.0)]
        stubs.append(sweep(run, od / 2 + 0.6, bend=12.0))
        (sh_r if cid in ("C04", "C03", "C10", "C15", "C07") else sh_b).append(sweep(run[:2], od / 2 + 1.4, bend=4.0))
    box.add("RUNS-OUT", "the heavy runs off their lugs, drawn on %d mm: C04, C11, C16, C03 and C10 behind the dash; C15, C07 and C17 out of "
            "the cap's underside into the bay, in black braided sleeve under their colour's heat-shrink (D-794)" % st, None, None,
            layers=[(Part.makeCompound(stubs), "braid"), (Part.makeCompound(sh_r), "shrink-red"), (Part.makeCompound(sh_b), "shrink")],
            what="each run's first 150 mm; the rest is the harness's", source="the Power Box's (D-794)", on="beside", scene=False)

    # ---- holding it: the four M5 sandwich screws (heads on the doubler, nuts on the backing plate); the cap's four M5 screws
    fx = []
    for (x, y) in sw:
        fx.append(cyl(4.3, (x, y, pt), 3.0))
        fx.append(cyl(2.4, (x, y, zc - 6.0), pt - zc + 6.0))
        fx += fasten((x, y, zc), (0, 0, -1), "M5")
    for (x, y) in scr:
        fx.append(cyl(4.3, (x, y, ztop), 3.0))
        fx.append(cyl(2.4, (x, y, pt), ztop - pt))
    box.add("FIXINGS", "the four M5 sandwich screws through the doubler, the firewall and the backing plate, nuts in the cabin; the cap's "
            "four M5 screws into the doubler's PEM nuts (D-824)", Part.makeCompound(fx), "zinc",
            what="the studs' panel nuts clamp the sandwich; these hold it square and press the gasket", source="a choice (SANDWICH_IN, CAP_SCREW_IN)",
            on="beside")

    # ---- the prints on the cap's front
    pr = [print_on("JUMP +", (xp, sy - P["LID_R"] - 14.0, ztop), (0, 0, 1), (1, 0, 0), 5.0),
          print_on("GROUND -", (xn, sy - P["LID_R"] - 14.0, ztop), (0, 0, 1), (1, 0, 0), 5.0),
          print_on("JUMP BOX  JMP", (0.0, sy + 30.0, ztop), (0, 0, 1), (1, 0, 0), 5.5),
          print_on("F18 %s ALTERNATOR UNDER THE CAP" % (rating("F18") or "100A"), (0.0, sy + 40.0, ztop), (0, 0, 1), (1, 0, 0), 2.8),
          print_on("SWITCH OFF AT THE POWER BOX BEFORE OPENING", (0.0, sy + 48.0, ztop), (0, 0, 1), (1, 0, 0), 2.8)]
    box.add("LID-PRINT", "the cap's prints: JUMP + and GROUND - by the lids, the box's name, F18 and the warning", None, None,
            layers=[(Part.makeCompound([t for t in pr if t is not None]), "white")], what="printed in the cap's top layers",
            source="the record: fuses F18", on="beside")

    # ---- what may touch
    ids = [p_["id"] for p_ in box.parts]
    for a_ in ("LEADS", "RUNS-OUT", "FIXINGS", "LID-PRINT", "CAP-SEALS", "GASKET", "BACKING"):
        for b_ in ids:
            if a_ != b_:
                box.allow_touch(a_, b_)
    for a_, b_ in (("BAY-POS", "F18"), ("CABIN-POS", "BOOT-POS"), ("CABIN-NEG", "BOOT-NEG"), ("STUD-POS", "BOOT-POS"),
                   ("STUD-NEG", "BOOT-NEG"), ("STUD-POS", "F18"), ("LIDS", "STUD-POS"), ("LIDS", "STUD-NEG")):
        box.allow_touch(a_, b_)
    box.ceiling(ztop, cx0, cx1, cy0, cy1, through=("FIXINGS", "LID-PRINT", "LIDS", "RUNS-OUT"))
    box.note("the doubler %.0f x %.0f on the firewall's bay face, the two studs %.0f apart; the cap %.0f x %.0f x %.0f off it; the "
             "backing plate %.0f x %.0f in the cabin with the APD12 (D-824)"
             % (PW, PH, P["STUD_PITCH"], cx1 - cx0, cy1 - cy0, P["CAP_H"], PW, P["BACK_H"]))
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

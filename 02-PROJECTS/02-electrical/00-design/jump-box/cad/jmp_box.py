"""jmp_box.py - the jump box drawn whole: the engine leg's firewall bulkhead (JMP plan 2 of 6, Y152; D-795).

    /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd 02-PROJECTS/02-electrical/00-design/jump-box/cad/jmp_box.py [--out DIR]

One small sealed box on the bay face of the passenger-side firewall, over the engine leg's hole, held to and through the
firewall as a brake booster is (D-795). Every figure is ../data/jump_box_params.py's, which says where each came from:
  - the 3 mm aluminium plate on its gasket, four pressed-in M6 studs through the firewall with their nuts in the cabin;
    an aluminium angle along its inboard edge as the inboard wall (the quick plugs and the leg's gland in it), a second
    under the cover's top carrying the jump terminals;
  - the printed satin-black ASA cover (D-794) over it on four M5 screws, open on its inboard side where the angle is,
    notched under each post so it lifts off over them; the posts' boots close the notches;
  - the + and - jump terminals (Cole Hersee 46210-02 / -03 class) up through its top, each under a hinged flip cover in
    its colour, labelled on the cover;
  - inside, nothing hangs: tinned copper bars from the posts' studs to the quick plugs' studs - the + bar on C04 (in from
    the cabin), C15 (out to the starter) and F18's input; F18's output on a short bar to C07 (in from the alternator);
    the - bar on C11 (in from the cabin) and C17 (out to the block); the APD12 clamp (D-676) on the plate, its leads to
    C04's and C11's studs; the EMU Black's three power grounds (D-681) out of the leg's bundle onto the - post;
  - the cabin side: C04 and C11's receptacles through the plate and the firewall, their right-angle plugs mated, and the
    leg's cabin pigtail through its grommet to its DRB pair; the bay side: C15, C17 and C07's receptacles in the inboard
    wall with their plugs mated, and the leg's bay pigtail through its gland to its DRB pair (TE's models);
  - each heavy run drawn on in black braided sleeve with its colour's heat-shrink, as the Power Box's (D-794).

Writes through tools/box_cad.py: jmp_box.step beside this file, ../data/jmp_box-manifest.json and -report.json, and the
app's boxes/JMP.glb with a glb per part (harness_boxes.py's DRAWN). Frame: box_cad's - the plate's centre at the origin,
z out of the plate into the bay (its cabin face on the firewall at z 0), +x outboard, +y down the firewall; the scene
turns it onto the firewall (harness_v3.py's TOP_BOX). Owns no fact; nothing measured (R11).
"""
import importlib.util
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DESIGN = os.path.abspath(os.path.join(HERE, "..", ".."))
ROOT = os.path.abspath(os.path.join(DESIGN, "..", "..", ".."))
sys.path.insert(0, os.path.join(DESIGN, "tools"))
sys.path.insert(0, os.path.join(ROOT, "02-PROJECTS", "03-cad", "model"))
import box_cad as B  # noqa: E402
import frame  # noqa: E402
from cad_shapes import (NUT, WASHER, bolt, matrix, nut, orient, ring_lug, soften, sweep, text_solid, vendor, washer)  # noqa: E402

import Part  # noqa: E402
from FreeCAD import Vector as V  # noqa: E402

PART_DIR = os.path.join(DESIGN, "jump-box")
LIB = os.path.join(ROOT, "02-PROJECTS", "03-cad", "model", "library", "electrical")
RECEPT_COLLAR, PLUG_FRONT = 33.7, 37.1             # the DRB pair's mate in TE's frames (frb_box_params.py's)
OD = {"1/0": 12.5, "2": 9.0, "4": 7.5, "6": 6.0, "10": 3.6, "16": 2.4}  # the conductors' outsides
THREAD = {"M10": 5.0, "M8": 4.2, "M6": 3.3}


def params():
    spec = importlib.util.spec_from_file_location("jump_box_params", os.path.join(PART_DIR, "data", "jump_box_params.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def record():
    bx = frame.sql("02-PROJECTS/02-electrical", "select id, name, holds, joins, \"where\" from boxes where id='JMP'")[0]
    fs = frame.sql("02-PROJECTS/02-electrical", "select id, rating, label from fuses where id='F18'")
    return bx, (fs[0] if fs else {"id": "F18", "rating": "", "label": ""})


def cub(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl(r, at, h, d=(0, 0, 1)):
    return Part.makeCylinder(r, h, V(*at), V(*d))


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


def main():
    m = params()
    P = m.values()
    rows = [(n, v, u, w, c) for n, v, u, w, c in m.TABLE]
    bx, f18 = record()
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

    # ---- the plate: its holes for the cabin receptacles, the leg's grommet and the four studs
    plate = soften(cub(-PW / 2, PW / 2, -PH / 2, PH / 2, 0.0, pt), 8.0)
    holes = []
    for (x, y) in P["CABIN_POST"].values():
        holes.append(cyl(10.0, (x, y, -1.0), pt + 2.0))
    lx, ly = P["LEG_PLATE"]
    holes.append(cyl(P["LEG_D"] / 2 + 4.0, (lx, ly, -1.0), pt + 2.0))
    sxy = [(i * (PW / 2 - P["STUD_IN"]), j * (PH / 2 - P["STUD_IN"])) for i in (-1, 1) for j in (-1, 1)]
    for (x, y) in sxy:
        holes.append(cyl(3.2, (x, y, -1.0), pt + 2.0))
    plate = plate.cut(Part.makeCompound(holes))
    box.plate(PW, PH, pt, colour="alu-brushed", name="case:floor")
    box.case[-1] = ("case:floor", plate, "alu-brushed")
    box.size = [PW, PH, ztop + P["CAP_H"]]

    # ---- the cover: a printed shell open on its inboard side (the angle is that wall), notched under each post
    outer = soften(cub(ix0, cx1, cy0, cy1, pt, ztop), P["COVER_R"])          # it meets the inboard wall's inner face
    inner = cub(ix0 - 1.0, ix1, iy0, iy1, pt - 1.0, iz1)
    shell = outer.cut(inner)
    post_x = P["POST_X"]
    pz = P["POST_Z"]
    boot_r = P["POST_FLANGE_R"] - 4.0
    for x in post_x:                                  # a slot from the rim up to round the post's body
        shell = shell.cut(cub(x - boot_r, x + boot_r, cy0 - 1.0, iy0 + 1.0, pt - 1.0, pz).fuse(
            cyl(boot_r, (x, cy0 - 1.0, pz), ct + 2.0, (0, 1, 0))))
    scr = [(i * (cx1 - P["SCREW_IN"]), j * (cy1 - P["SCREW_IN"])) for i in (-1, 1) for j in (-1, 1)]
    bosses = [cyl(6.0, (x, y, pt), P["COVER_H"] - ct).cut(cyl(2.7, (x, y, pt - 1.0), P["COVER_H"])) for (x, y) in scr if x > 0]
    bosses += [cyl(6.0, (x, y, pt), P["COVER_H"] - ct).cut(cyl(2.7, (x, y, pt - 1.0), P["COVER_H"])) for (x, y) in scr if x < 0]
    shell = shell.fuse(Part.makeCompound(bosses)).removeSplitter()
    box.case.append(("case:lid", shell, "asa"))

    # ---- the angles: the inboard wall along the plate's inboard edge, and the posts' angle under the cover's top
    wx0, wx1 = ix0 - ct, ix0                          # the inboard wall's faces (its outer face is the cover's line)
    wall = cub(wx0, wx1, cy0, cy1, pt, ztop).fuse(cub(wx0, wx0 + 24.0, cy0, cy1, pt, pt + ct))
    wall_holes = []
    for cid, (y, z) in P["QP_WALL"].items():
        sz = "5.7" if cid == "C07" else "10.3"
        wall_holes.append(cyl(P["QP_BODY_D"][sz] / 2 + 0.6, (wx0 - 1.0, y, z), ct + 2.0, (1, 0, 0)))
    gy, gz = P["LEG_WALL"]
    wall_holes.append(cyl(P["LEG_D"] / 2 + 4.0, (wx0 - 1.0, gy, gz), ct + 2.0, (1, 0, 0)))
    wall = wall.cut(Part.makeCompound(wall_holes))
    bt = P["BRACKET_T"]
    bx0, bx1 = post_x[0] - 24.0, post_x[1] + 22.0
    brk = cub(bx0, bx1, iy0, iy0 + bt, pz - 22.0, pz + 22.0).fuse(cub(bx0, bx1, iy0, iy0 + 26.0, pt, pt + bt))
    brk = brk.cut(Part.makeCompound([cyl(5.0, (x, iy0 - 1.0, pz), bt + 2.0, (0, 1, 0)) for x in post_x]))
    box.add("INBOARD-WALL", "the inboard wall: a 3 mm aluminium angle on the plate, the bay's quick plugs and the leg's gland in it (D-795)",
            wall, "alu-brushed", what="the wall toward the car's centre: C15, C17 and C07's receptacles and the leg's gland",
            source="a choice - D-795's metal at the firewall; its holes to the parts", on="plate")
    box.add("POST-ANGLE", "the posts' angle: 4 mm aluminium under the cover's top, screwed to the plate - a clamp's pull goes into it",
            brk, "alu-brushed", what="the two jump terminals stand on it; the cover only closes round them",
            source="a choice (BRACKET_T)", on="plate")

    # ---- the jump terminals and their flip covers (D-795)
    posts, caps = {}, []
    ytop = cy0                                        # the cover's top face (-y is up)
    for k, (sign, x) in enumerate((("+", post_x[0]), ("-", post_x[1]))):
        col = "plug-red" if sign == "+" else "plug-black"
        y_b = iy0 + bt                                # the angle's underside: the stud runs on down from here
        body = cyl(P["POST_FLANGE_R"] - 5.0, (x, iy0, pz), iy0 - (ytop - P["POST_FLANGE_H"]), (0, -1, 0))
        flange = cyl(P["POST_FLANGE_R"], (x, ytop - 2.0, pz), P["POST_FLANGE_H"] - 2.0, (0, -1, 0))
        yb = ytop - P["POST_FLANGE_H"]
        brass = cyl(P["POST_R"], (x, yb, pz), P["POST_H"], (0, -1, 0))
        brass = brass.cut(Part.makeTorus(P["POST_R"] + 0.6, 1.2, V(x, yb - P["POST_H"] * 0.55, pz), V(0, 1, 0)))
        stud = cyl(4.76, (x, iy0, pz), bt + P["POST_STUD_L"], (0, 1, 0))
        boot = cyl(boot_r + 2.0, (x, ytop - 1.0, pz), ct + 1.4, (0, 1, 0)).cut(cyl(P["POST_FLANGE_R"] - 5.0, (x, ytop - 2.0, pz), ct + 4.0, (0, 1, 0)))
        n1 = nut("M10")
        n1 = orient(n1, (x, y_b, pz), (0, 1, 0), (1, 0, 0))
        posts[sign] = {"x": x, "y_tab": y_b + NUT["M10"][1], "stud_end": y_b + P["POST_STUD_L"]}
        box.add("POST" + ("-POS" if sign == "+" else "-NEG"),
                "the %s jump terminal - Cole Hersee 46210-0%d class, 3/8 stud, 250 A, through the cover's top (D-795)"
                % ("red +" if sign == "+" else "black -", 2 if sign == "+" else 3), None, None,
                layers=[(body.fuse(flange), col), (brass, "brass"), (stud, "brass"), (boot, "seal"), (n1, "zinc")],
                what="a clamp goes on the brass post from above; its stud below on the bars", source=
                "the Cole Hersee 46210 listings: 13/16 x 1-1/8 in post, 3/8 stud, 250 A; its insulator estimate", on="beside")
        # the flip cover: hinged at its firewall side, so it lifts toward whoever stands at the fender
        cr, ch = P["CAP_R"], P["CAP_H"]
        cap = soften(cyl(cr, (x, ytop - 1.0, pz), ch - 1.0, (0, -1, 0)), 0.0) .cut(cyl(cr - 2.5, (x, ytop, pz), ch - 3.5, (0, -1, 0)))
        lift = cub(x - 8.0, x + 8.0, ytop - ch + 4.0, ytop - ch + 10.0, pz + cr - 1.0, pz + cr + 7.0)
        knuckle = cyl(3.2, (x - 9.0, ytop - 4.5, pz - cr - 3.0), 18.0, (1, 0, 0))
        leaf = cub(x - 10.0, x + 10.0, ytop - 3.0, ytop - 0.5, pz - cr - 7.0, pz - cr + 2.0)
        mark = print_on(sign if sign == "+" else "-", (x, ytop - ch, pz), (0, -1, 0), (-1, 0, 0), 22.0, depth=0.8)
        caps.append(("CAP" + ("-POS" if sign == "+" else "-NEG"), sign, cap.fuse(lift), knuckle.fuse(leaf), mark, col))
    for cid, sign, cap, hinge, mark, col in caps:
        box.add(cid, "the %s post's flip cover - printed ASA in its colour, on its pin hinge, closed (D-795)"
                % ("+" if sign == "+" else "-"), None, None,
                layers=[(cap, col), (hinge, "steel")] + ([(mark, "white")] if mark is not None else []),
                what="flips back toward the firewall to bare the post; snaps shut over it",
                source="a choice (CAP_R x CAP_H)", on="beside")

    # ---- the quick plugs (SurLok Plus, D-793): the cabin's two through the firewall, the bay's three in the inboard wall
    def quick_plug(qid, colour, cid, gauge, what, face, nrm, elbow, size, inside, stud_len, stud_size):
        """A panel receptacle with its face at `face`, looking out along `nrm`, its body `inside` behind the face and its
        termination stud on from there; its keyed right-angle plug mated, its elbow turned to `elbow`. Returns the stud's
        base and end (in the box) and the plug's cable exit and direction."""
        f, bdia = P["QP_FLANGE"][size], P["QP_BODY_D"][size]
        sa, sl, sh_, sd = P["QP_RA"][size]
        rec = soften(Part.makeBox(f, f, 3.0, V(-f / 2, -f / 2, 0.0)), 3.0)
        rec = rec.fuse(Part.makeCylinder(bdia / 2, inside, V(0, 0, -inside)))
        shoulder = Part.makeCylinder(bdia / 2 + 1.5, 6.0, V(0, 0, -inside - 6.0))
        stud = Part.makeCylinder(float(stud_size[1:]) / 2, stud_len, V(0, 0, -inside - 6.0 - stud_len))
        ring = Part.makeCylinder(bdia / 2 + 2.5, 5.0, V(0, 0, 3.0)).cut(Part.makeCylinder(bdia / 2 - 2.0, 7.0, V(0, 0, 2.0)))
        z_e = 6.0 + sl - sa / 2 - sd / 2 - 3.0
        sleeve = Part.makeCylinder(sa / 2, sl - sa / 2, V(0, 0, 6.0))
        elb = Part.makeCylinder(sd / 2 + 3.0, sh_, V(0, 0, z_e), V(1, 0, 0))
        rc = "plug-red" if colour == "red" else "plug-black"
        o = lambda s: orient(s, face, nrm, elbow)    # noqa: E731
        box.add(qid, "Quick plug, %s: %s %s AWG - %s (Amphenol SurLok Plus %s mm, threaded stud, D-793, D-795)"
                % (colour, cid, gauge, what, size), None, None,
                layers=[(o(rec), "black"), (o(shoulder), "black"), (o(stud), "tin"), (o(ring), rc), (o(sleeve.fuse(elb)), rc)],
                what="the panel receptacle on its threaded stud to the bars inside; its keyed right-angle plug mated outside",
                source="Amphenol SurLok Plus catalogue IC-10 (00-CAR S-697, SP-8353): the %s mm's flange %s, body %s, plug %s long; "
                       "the threaded receptacle's depth estimate" % (size, f, bdia, sl), on="beside")
        n_, e_ = V(*nrm), V(*elbow)
        base = V(*face) - n_ * (inside + 6.0)
        end = V(*face) - n_ * (inside + 6.0 + stud_len)
        exit_ = V(*face) + n_ * z_e + e_ * sh_
        return (base.x, base.y, base.z), (end.x, end.y, end.z), (exit_.x, exit_.y, exit_.z)
    qp = {}
    # ---- the cabin side (D-797): two insulated posts through the plate and the firewall hole, their bay ends on the bars;
    #      on the + C04's lug, the FRB's 150 A MRBF (its block's stud beside, C03's lug on it); on the - C11's and C16's lugs
    cab = {}
    fp, fwid, ft_ = P["FEED_PITCH"], P["FEED_W"], P["FEED_T"]
    for sign, (x, y) in P["CABIN_POST"].items():
        col = "plug-red" if sign == "+" else "plug-black"
        reach = P["BAR_Z"]["+" if sign == "+" else "-"] + 12.0
        bush = cyl(11.0, (x, y, pt), 8.0)
        flange = cyl(P["CABIN_FLANGE_R"], (x, y, zc), P["CABIN_FLANGE_H"], (0, 0, -1))
        z0 = zc - P["CABIN_FLANGE_H"]                 # the flange's outer face: the stack starts here
        stud = cyl(4.76, (x, y, z0 - P["CABIN_STUD_L"]), reach - (z0 - P["CABIN_STUD_L"]))
        lugs, shr, hwc, tips = [], [], [], {}

        def lug(cid, gauge, zt, bdir, o=(x, y)):
            g = {"1/0": (9.0, 2.4, 13.5, 20.0), "2": (7.5, 2.0, 10.5, 18.0), "4": (6.5, 2.0, 8.5, 16.0)}[gauge]
            L_, S_, tip = ring_lug(THREAD["M10"], g[0], g[1], g[2], g[3])
            org = (o[0], o[1], zt)
            lugs.append(orient(L_, org, (0, 0, -1), bdir))
            shr.append(orient(S_, org, (0, 0, -1), bdir))
            tips[cid] = (org[0] + bdir[0] * tip[0], org[1] + bdir[1] * tip[0], org[2] - tip[2], bdir, gauge)
            return zt - g[1]

        def fasten(o, zt, size="M10"):
            hwc.append(orient(washer(size), (o[0], o[1], zt), (0, 0, -1), (1, 0, 0)))
            hwc.append(orient(nut(size), (o[0], o[1], zt - WASHER[size][2]), (0, 0, -1), (1, 0, 0)))
        layers = []
        if sign == "+":
            z = lug("C04", "1/0", z0, (0, 1, 0))
            bx_ = x - fp                              # the MRBF block's stud, inboard of the post (clear of the - post's boot)
            blk = soften(cub(bx_ - 10.0, bx_ + 10.0, y - 11.0, y + 11.0, z, zc), 2.0)
            bstud = cyl(4.76, (bx_, y, z - 22.0), 22.0)
            ends = cub(bx_ - 9.0, x + 9.0, y - fwid / 2 + 2.0, y + fwid / 2 - 2.0, z - 1.6, z)
            ends = ends.cut(Part.makeCompound([cyl(5.0, (q_, y, z - 3.0), 5.0) for q_ in (x, bx_)]))
            body = soften(cub(bx_ + 8.0, x - 8.0, y - fwid / 2, y + fwid / 2, z - ft_, z), 1.5)
            mark = print_on("150A", ((x + bx_) / 2, y, z - ft_), (0, 0, -1), (1, 0, 0), 3.0)
            fasten((x, y), z - 1.6)
            z2 = lug("C03", "2", z - 1.6, (0, -1, 0), o=(bx_, y))
            z2 = lug("C10", "2", z2, (-0.6, -0.8, 0), o=(bx_, y))     # the PMU-24's feed beside it (D-798)
            fasten((bx_, y), z2)
            layers = [(blk, "black"), (bstud, "brass"), (ends, "tin"), (body, "amber-clear")] + ([(mark, "white")] if mark is not None else [])
            boot = soften(cub(bx_ - 13.0, x + 18.0, y - 20.0, y + 20.0, zc - 40.0, zc - 0.5), 6.0)
            boot = boot.cut(soften(cub(bx_ - 11.0, x + 16.0, y - 18.0, y + 18.0, zc - 38.0, zc), 5.0))
        else:
            z = lug("C11", "1/0", z0, (0, 1, 0))
            z = lug("C16", "4", z, (0, -1, 0))
            fasten((x, y), z)
            boot = cyl(19.0, (x, y, zc - 0.5), 39.5, (0, 0, -1)).cut(cyl(17.0, (x, y, zc), 38.0, (0, 0, -1)))
        cab[sign] = ((x, y, pt + 8.0), tips)
        box.add("CABIN-" + ("POS" if sign == "+" else "NEG"),
                "the cabin-side %s post: an insulated 3/8 stud through the plate and the firewall (P314)%s (D-797)"
                % (sign, " with the FRB's 150 A MRBF on it (P313)" if sign == "+" else ""), None, None,
                layers=[(bush.fuse(flange), col), (stud, "brass"), (Part.makeCompound(lugs), "tin"),
                        (Part.makeCompound(shr), "shrink-red" if sign == "+" else "shrink"), (Part.makeCompound(hwc), "zinc")] + layers,
                what="C04 on the +, C03 and C10 (through the fuse) on its block's stud - each lug under a washer and a nut (D-798)"
                     if sign == "+" else "C11's and C16's lugs, the ground star's cabin end",
                source="estimate (CABIN_*, FEED_*) - the picks' drawings at Y153", on="beside")
        box.add("BOOT-" + ("POS" if sign == "+" else "NEG"), "the %s post's boot - %s rubber over the whole stack (D-797)"
                % (sign, "red" if sign == "+" else "black"), boot, col, what="pulled off to reach the nuts and the fuse",
                source="a choice (BOOT_T)", on="beside")
    for cid, col, gauge, what in (("C15", "red", "1/0", "the starter's lead"), ("C17", "black", "1/0", "the block's lead"),
                                   ("C07", "red", "6", "the alternator's charge wire, through F18")):
        y, z = P["QP_WALL"][cid]
        size = "5.7" if cid == "C07" else "10.3"
        stud_size, sl_ = P["QP_STUD"][size]
        qp[cid] = quick_plug("QP-" + cid, col, cid, gauge, what + " (bay side, the inboard wall)", (wx0, y, z), (-1, 0, 0), (0, 0, 1),
                             size, ct + P["QP_INSIDE"][size], sl_, stud_size) + (gauge, col)

    # ---- F18 on its insulated base, the APD12 on the plate
    mx, my = P["MIDI_AT"]
    ml, mw, mh = P["MIDI_L"], P["MIDI_W"], P["MIDI_BASE_H"]
    mp = P["MIDI_PITCH"]
    base = soften(cub(mx - ml / 2 - 6.0, mx + ml / 2 + 6.0, my - mw / 2 - 3.0, my + mw / 2 + 3.0, pt, pt + mh), 3.0)
    fz0 = pt + mh
    fuse_b = soften(cub(mx - ml / 2 + 8.0, mx + ml / 2 - 8.0, my - mw / 2, my + mw / 2, fz0, fz0 + 10.0), 2.0)
    blades = cub(mx - mp / 2 - 7.0, mx + mp / 2 + 7.0, my - 6.0, my + 6.0, fz0, fz0 + 1.6)
    for s_ in (-1, 1):
        blades = blades.cut(cyl(3.3, (mx + s_ * mp / 2, my, fz0 - 1.0), 4.0))
    m_studs = [cyl(3.0, (mx - mp / 2, my, pt), P["BAR_Z"]["+"] + 8.0 - pt), cyl(3.0, (mx + mp / 2, my, pt), P["BAR_Z"]["+"] + 18.0 - pt)]
    win = cub(mx - 8.0, mx + 8.0, my - 4.0, my + 4.0, fz0 + 9.9, fz0 + 10.2)
    rating = (f18.get("rating") or "").replace(" ", "")
    tp = print_on(rating, (mx, my, fz0 + 10.0), (0, 0, 1), (-1, 0, 0), 4.0)
    box.add("F18", "F18 - the alternator's %s MIDI fuse on its insulated base, between C07 and the + bar (D-609, D-795)" % (rating or "-"),
            None, None, layers=[(base, "black"), (fuse_b, "amber-clear"), (blades, "tin"), (Part.makeCompound(m_studs), "tin"),
                                (win, "tin")] + ([(tp, "white")] if tp is not None else []),
            what="the charge wire's fuse, bolted down; changed with the cover off", source="estimate (MIDI_*) - the pick's drawing at Y153",
            on="plate")
    ax_, ay_ = P["APD_AT"]
    aw, ad, ah = P["APD_W"], P["APD_D"], P["APD_H"]
    apd = soften(cub(ax_ - aw / 2, ax_ + aw / 2, ay_ - ad / 2, ay_ + ad / 2, pt, pt + ah), 6.0, 2.0)
    ribs = Part.makeCompound([cub(ax_ - aw / 2 + 10.0 + 10.0 * k, ax_ - aw / 2 + 13.0 + 10.0 * k, ay_ - ad / 2 + 8.0,
                                  ay_ + ad / 2 - 8.0, pt + ah - 1.0, pt + ah) for k in range(8)])
    apd = apd.cut(ribs)
    ear = Part.makeCompound([cub(ax_ + s_ * 25.0 - 8.0, ax_ + s_ * 25.0 + 8.0, ay_ + e_ * (ad / 2 + 4.0) - 4.0, ay_ + e_ * (ad / 2 + 4.0) + 4.0,
                                 pt, pt + 3.0) for s_, e_ in ((-1, 1), (1, 1), (1, -1))])   # three ears, clear of C03's receptacle
    ap_print = [print_on("STERLING", (ax_, ay_ - 12.0, pt + ah), (0, 0, 1), (-1, 0, 0), 7.0),
                print_on("APD12  ALTERNATOR PROTECTION", (ax_, ay_ + 6.0, pt + ah), (0, 0, 1), (-1, 0, 0), 3.4)]
    box.add("APD12", "the Sterling APD12 load-dump clamp (P260, D-676) on the plate", None, None,
            layers=[(apd.fuse(ear), "anodised")] + [(t, "white") for t in ap_print if t is not None],
            what="clamps the charge line above about 16.5 V; carries no main current",
            source="Sterling's listing (00-CAR SP-8262: 90 x 90 x 60)", on="plate")

    # ---- the bars: the + plane over the - plane's studs, apart; each tab drilled for its stud
    bw, btk = P["BAR_W"], P["BAR_T"]
    zp, zn = P["BAR_Z"]["+"], P["BAR_Z"]["-"]
    c04b, c11b = cab["+"][0], cab["-"][0]
    c15b, c15e = qp["C15"][0], qp["C15"][1]
    c17b, c17e = qp["C17"][0], qp["C17"][1]
    c07b, c07e = qp["C07"][0], qp["C07"][1]
    pp, pn = posts["+"], posts["-"]
    yt_p = pp["y_tab"] + btk / 2
    y_end = my + bw / 2
    plus = [tab((pp["x"], yt_p, pz), "y", bw, 2 * (pz - zp) + bw, btk),
            seg((pp["x"], yt_p, zp + btk / 2), (pp["x"], my, zp + btk / 2), bw, btk, (0, 0, 1)),
            seg((c15b[0] + 10.0 + btk / 2, c15b[1], zp + btk / 2), (pp["x"], c15b[1], zp + btk / 2), bw, btk, (0, 0, 1)),
            tab((c15b[0] + 8.0, c15b[1], (c15b[2] + zp) / 2), "x", bw, abs(c15b[2] - zp) + 14.0, btk)]
    plus_holes = [cyl(5.2, (pp["x"], yt_p - 10.0, pz), 20.0, (0, 1, 0)), cyl(4.4, (c04b[0], c04b[1], 0.0), 80.0),
                  cyl(3.4, (mx - mp / 2, my, 0.0), 80.0), cyl(4.4, (c15b[0] - 20.0, c15b[1], c15b[2]), 60.0, (1, 0, 0))]
    bar_p = plus[0].fuse(plus[1:])
    bar_p = bar_p.cut(Part.makeCompound(plus_holes))
    zl = zp + 10.0                                    # F18's output to C07, over the + bar
    link = [seg((mx + mp / 2, my, zl), (mx + mp / 2, c07b[1], zl), 14.0, btk, (0, 0, 1)),
            seg((mx + mp / 2, c07b[1], zl), (c07b[0] + 8.0, c07b[1], zl), 14.0, btk, (0, 0, 1)),
            tab((c07b[0] + 8.0, c07b[1], (c07b[2] + zl) / 2), "x", 14.0, abs(zl - c07b[2]) + 12.0, btk)]
    link_b = link[0].fuse(link[1:]).cut(Part.makeCompound([cyl(3.4, (mx + mp / 2, my, 0.0), 80.0),
                                                           cyl(3.4, (c07b[0] - 20.0, c07b[1], c07b[2]), 60.0, (1, 0, 0))]))
    yt_n = pn["y_tab"] + btk / 2
    minus = [tab((pn["x"], yt_n, pz), "y", bw, 2 * abs(zn - pz) + bw, btk),
             seg((pn["x"], yt_n, zn + btk / 2), (pn["x"], c17b[1], zn + btk / 2), bw, btk, (0, 0, 1)),
             seg((pn["x"], c17b[1], zn + btk / 2), (c17b[0] + 10.0, c17b[1], zn + btk / 2), bw, btk, (0, 0, 1)),
             tab((c17b[0] + 8.0, c17b[1], (c17b[2] + zn) / 2), "x", bw, abs(c17b[2] - zn) + 14.0, btk)]
    bar_n = minus[0].fuse(minus[1:]).cut(Part.makeCompound([cyl(5.2, (pn["x"], yt_n - 10.0, pz), 20.0, (0, 1, 0)),
                                                            cyl(4.4, (c11b[0], c11b[1], 0.0), 80.0),
                                                            cyl(4.4, (c17b[0] - 20.0, c17b[1], c17b[2]), 60.0, (1, 0, 0))]))
    hw = []
    for (at, d, size) in (((pp["x"], yt_p + btk / 2, pz), (0, 1, 0), "M10"), ((pn["x"], yt_n + btk / 2, pz), (0, 1, 0), "M10"),
                          ((c04b[0], c04b[1], zp + btk), (0, 0, 1), "M8"), ((c11b[0], c11b[1], zn + btk), (0, 0, 1), "M8"),
                          ((mx - mp / 2, my, zp + btk), (0, 0, 1), "M6"), ((mx + mp / 2, my, zl + btk / 2), (0, 0, 1), "M6"),
                          ((c15b[0] + 8.0 + btk / 2, c15b[1], c15b[2]), (1, 0, 0), "M8"),
                          ((c17b[0] + 8.0 + btk / 2, c17b[1], c17b[2]), (1, 0, 0), "M8"),
                          ((c07b[0] + 8.0 + btk / 2, c07b[1], c07b[2]), (1, 0, 0), "M6")):
        w_ = orient(washer(size), at, d, (1, 0, 0) if d != (1, 0, 0) else (0, 1, 0))
        o2 = V(*at) + V(*d) * WASHER[size][2]
        n_ = orient(nut(size), (o2.x, o2.y, o2.z), d, (1, 0, 0) if d != (1, 0, 0) else (0, 1, 0))
        hw += [w_, n_]
    box.add("BARS", "the copper bars: + from the jump post to the cabin + post, C15 and F18; F18's output to C07; - from the jump post "
            "to the cabin - post and C17 (D-795, D-797)",
            None, None, layers=[(bar_p, "copper"), (link_b, "copper"), (bar_n, "copper"), (Part.makeCompound(hw), "zinc")],
            what="tinned copper flat on every stud under a washer and a nut - nothing inside hangs on a cable",
            source="a choice (BAR_*); the planes apart so the - bar crosses over the + bar", on="beside")

    # ---- the APD12's leads, and the EMU Black's three power grounds from the leg onto the - post (D-681)
    leads_r, leads_b = [], []
    lr = [(ax_ - aw / 2, ay_ - 20.0, pt + 30.0), (ax_ - aw / 2 - 14.0, ay_ - 20.0, pt + 30.0), (c04b[0] + 14.0, c04b[1] + 12.0, zp - 6.0),
          (c04b[0] + 6.0, c04b[1] + 2.0, zp - 2.0)]
    lb = [(ax_ - aw / 2, ay_ - 30.0, pt + 44.0), (ax_ - aw / 2 - 14.0, ay_ - 30.0, pt + 44.0), (c11b[0] + 14.0, c11b[1] + 10.0, zn - 4.0),
          (c11b[0] + 6.0, c11b[1] + 2.0, zn - 1.0)]
    leads_r.append(sweep(lr, OD["10"] / 2, bend=8.0))
    leads_b.append(sweep(lb, OD["10"] / 2, bend=8.0))
    gy0 = P["LEG_PLATE"][1]
    for k in range(3):
        g = [(lx + 4.0 * k, gy0 - 8.0, gz - 6.0), (lx + 20.0, gy0 - 30.0, gz - 2.0 + 2.0 * k),
             (pn["x"] - 12.0 + 2.0 * k, yt_n + 40.0, zn + 10.0), (pn["x"] - 6.0 + 3.0 * k, yt_n + 14.0, pz + 6.0)]
        leads_b.append(sweep(g, OD["16"] / 2, bend=10.0))
    box.add("LEADS", "the APD12's two leads to C04's and C11's studs, and the EMU Black's three power grounds onto the - post (D-676, D-681)",
            None, None, layers=[(Part.makeCompound(leads_r), "wire-red"), (Part.makeCompound(leads_b), "wire-black")],
            what="the only wires inside: light-gauge, laced to the bars", source="D-676 (two light-gauge leads), D-681 (G43)", on="beside")

    # ---- the engine leg straight through: the cabin pigtail through the plate's grommet, the bay pigtail out of the gland,
    #      a DRB pair on each (TE's models, as the FRB's, D-768)
    rl = P["LEG_D"] / 2
    pg = P["PIGTAIL"]
    inside = [(lx, ly, pt), (lx, ly, gz - 12.0), (lx - 12.0, ly - 2.0, gz), (wx1 + 12.0, gy, gz), (wx0, gy, gz)]
    cabin = [(lx, ly, pt), (lx, ly, zc - 30.0), (lx, ly + 14.0, zc - 40.0), (lx, ly + pg, zc - 40.0)]
    bay = [(wx0, gy, gz), (wx0 - pg, gy, gz)]
    bundle = sweep(inside, rl, bend=14.0)
    tails = [sweep(cabin, rl, bend=16.0), sweep(bay, rl, bend=10.0)]
    grommet = cyl(rl + 7.0, (lx, ly, pt), 4.0).fuse(cyl(rl + 7.0, (lx, ly, zc - 4.0), 4.0)).fuse(cyl(rl + 3.0, (lx, ly, zc - 4.0), fw + pt + 8.0))
    grommet = grommet.fuse(cyl(rl + 3.0, (lx, ly, zc - 18.0), 14.0)).cut(cyl(rl - 0.5, (lx, ly, zc - 30.0), 60.0))
    gland = cyl(rl + 7.0, (wx0, gy, gz), 8.0, (-1, 0, 0)).fuse(cyl(rl + 5.0, (wx0 - 8.0, gy, gz), 14.0, (-1, 0, 0)))
    gland = gland.fuse(Part.makeCylinder(rl + 6.0, 4.0, V(wx1, gy, gz), V(1, 0, 0))).cut(cyl(rl - 0.5, (wx0 + 20.0, gy, gz), 60.0, (-1, 0, 0)))
    box.add("LEG", "the engine leg straight through (L1, D-795): its bundle clamped inside, its cabin pigtail through the plate's grommet, "
            "its bay pigtail out of the inboard wall's gland", None, None,
            layers=[(bundle, "braid"), (Part.makeCompound(tails), "braid"), (grommet, "seal"), (gland, "black")],
            what="about 90 conductors from pigtail to pigtail, never broken inside the box",
            source="LEG_D from L1-E1 to E3's 91 cavities - its count set by plan 4 (Y154)", on="beside")
    rec = vendor(os.path.join(LIB, "deutsch-drb12-102pae-l018-te", "c-drb12-102pae-l018-99-3d.stp"))
    plug = vendor(os.path.join(LIB, "deutsch-drb16-102sae-l018-te", "c-drb16-102sae-l018-99-3d.stp"))
    sleeve = B.vendor_shape(os.path.join(LIB, "deutsch-drbf-1a-te", "c-drbf-1a-99-3d.stp"))
    for side, end, along, across in (("CABIN", cabin[-1], (0, 1, 0), (1, 0, 0)), ("BAY", bay[-1], (-1, 0, 0), (0, 0, 1))):
        if rec is None or plug is None:
            break
        r_ = matrix([[1, 0, 0, 0], [0, -1, 0, 0], [0, 0, -1, -RECEPT_COLLAR]], rec)
        p_ = matrix([[-1, 0, 0, 0], [0, -1, 0, 0], [0, 0, 1, -PLUG_FRONT]], plug)      # as the FRB's pair: the plug and the
        f_ = matrix([[-1, 0, 0, 0], [0, -1, 0, 0], [0, 0, 1, 0]], sleeve) if sleeve is not None else None   # flange rolled half
        rz = (r_.BoundBox.ZMin + r_.BoundBox.ZMax) / 2
        pzc = (p_.BoundBox.ZMin + p_.BoundBox.ZMax) / 2
        flip = 1.0 if rz < pzc else -1.0              # the receptacle's end toward the pigtail
        top = r_.BoundBox.ZMin if flip > 0 else r_.BoundBox.ZMax
        d = V(*along)
        o = V(*end) - d * (flip * top) * 1.0
        zd = d * flip
        box.add("DRB-%s-REC" % side, "the engine leg's %s DRB12-102 receptacle on its pigtail's end (D-795)" % side.lower(),
                orient(r_, (o.x, o.y, o.z), (zd.x, zd.y, zd.z), across), "drb",
                what="the pigtail's receptacle; the %s harness's plug mates on it" % ("main" if side == "CABIN" else "engine"),
                source="TE's model (03-cad deutsch-drb12-102pae-l018-te) - its size set by plan 4 (Y154)", on="beside")
        box.add("DRB-%s-PLUG" % side, "the engine leg's %s DRB16-102 plug, mated (D-795)" % side.lower(),
                orient(p_, (o.x, o.y, o.z), (zd.x, zd.y, zd.z), across), "drb",
                what="the harness's plug on its jackscrew", source="TE's model (03-cad deutsch-drb16-102sae-l018-te)", on="beside")
        if f_ is not None:
            box.add("DRB-%s-FLANGE" % side, "the %s pair's DRBF-1A flange - the sleeve the two halves mate in (D-795)" % side.lower(),
                    orient(f_, (o.x, o.y, o.z), (zd.x, zd.y, zd.z), across), "drb",
                    what="the coupling sleeve and its ears, free on the pigtail or screwed to the body beside",
                    source="TE's model (03-cad deutsch-drbf-1a-te)", on="beside")

    # ---- the heavy runs drawn on past their plugs, in black braid with their colour's heat-shrink (D-794)
    stubs, sh_r, sh_b = [], [], []
    for cid, (_b, _e, ex, gauge, col) in qp.items():
        od = OD[gauge]
        if True:                                      # the bay: forward off the wall, then down
            run = [ex, (ex[0], ex[1], ex[2] + 24.0), (ex[0] - 6.0, ex[1] + 30.0, ex[2] + 36.0), (ex[0] - 6.0, ex[1] + P["STUB"], ex[2] + 40.0)]
        stubs.append(sweep(run, od / 2 + 0.6, bend=18.0))
        (sh_r if col == "red" else sh_b).append(sweep(run[:2], od / 2 + 1.4, bend=4.0))
    for sign in ("+", "-"):                           # the cabin: off the posts' lugs, out of the boots, down or up behind the dash
        for cid, (tx, ty, tz, bd, gauge) in cab[sign][1].items():
            od = OD[gauge]
            run = [(tx, ty, tz), (tx + bd[0] * 30.0, ty + bd[1] * 30.0, tz - 4.0), (tx + bd[0] * P["STUB"], ty + bd[1] * P["STUB"], tz - 14.0)]
            stubs.append(sweep(run, od / 2 + 0.6, bend=18.0))
            (sh_r if cid in ("C04", "C03", "C10") else sh_b).append(sweep(run[:2], od / 2 + 1.4, bend=4.0))
    box.add("RUNS-OUT", "the heavy runs off their lugs and plugs, drawn on %d mm: C04 and C11 down, C03 and C16 up behind the dash, C15, C17 and C07 forward "
            "and down in the bay, in black braided sleeve under their colour's heat-shrink (D-794)" % P["STUB"], None, None,
            layers=[(Part.makeCompound(stubs), "braid"), (Part.makeCompound(sh_r), "shrink-red"), (Part.makeCompound(sh_b), "shrink")],
            what="each run's first 150 mm; the rest is the harness's", source="the Power Box's (D-794)", on="beside")

    # ---- holding it: the plate's four pressed-in M6 studs through the gasket and the firewall, their nuts in the cabin;
    #      the cover's four M5 screws into the plate's PEM nuts; the gasket
    fx = []
    for (x, y) in sxy:
        fx.append(cyl(3.0, (x, y, pt), P["STUD_L"] + pt, (0, 0, -1)))
        fx.append(cyl(5.5, (x, y, pt - 0.6), 0.6))
        w_ = orient(washer("M6"), (x, y, zc), (0, 0, -1), (1, 0, 0))
        n_ = orient(nut("M6"), (x, y, zc - WASHER["M6"][2]), (0, 0, -1), (1, 0, 0))
        fx += [w_, n_]
    for (x, y) in scr:
        fx.append(cyl(4.3, (x, y, ztop), 3.0))
        fx.append(cyl(2.5, (x, y, pt), ztop - pt))
    box.add("FIXINGS", "the plate's four M6 studs through the firewall with their nuts in the cabin, and the cover's four M5 screws",
            Part.makeCompound(fx), "zinc", what="held to and through the firewall as a brake booster is (D-795)",
            source="a choice (STUD_*, SCREW_IN)", on="beside")
    gk = cub(-PW / 2 + 2.0, PW / 2 - 2.0, -PH / 2 + 2.0, PH / 2 - 2.0, -P["GASKET_T"], 0.0).cut(Part.makeCompound(holes))
    box.add("GASKET", "the closed-cell gasket between the plate and the firewall - the seal the grommet makes", soften(gk, 8.0), "seal",
            what="keeps water and fumes out of the cabin round the hole", source="a choice (GASKET_T)", on="beside")

    # ---- the prints: the posts' labels on the top, the box's name and its legend on its face
    pr = []
    for sign, x, txt in (("+", post_x[0], "JUMP +"), ("-", post_x[1], "GROUND -")):
        pr.append(print_on(txt, (x, ytop, pz + P["CAP_R"] + 12.0), (0, -1, 0), (-1, 0, 0), 5.0))
    face = [("JUMP BOX  JMP", 0.0, -40.0, 7.0), ("+  C04 IN   C15 STARTER   C07 ALTERNATOR via F18 %s" % (rating or ""), 0.0, -22.0, 3.2),
            ("-  C11 IN   C17 BLOCK   C16 FRB GROUND", 0.0, -14.0, 3.2), ("CABIN POSTS: C03 FRB + C10 PMU via MRBF 150A", 0.0, 2.0, 3.2),
            ("ENGINE LEG THROUGH  -  DRB EACH SIDE", 0.0, -6.0, 3.2),
            ("SWITCH OFF AT THE POWER BOX BEFORE OPENING", 0.0, 60.0, 3.6)]
    for txt, x, y, h in face:
        pr.append(print_on(txt, (x + 20.0, y, ztop), (0, 0, 1), (-1, 0, 0), h))
    pr_red = [print_on("+", (post_x[0] + 30.0, ytop, pz + P["CAP_R"] + 12.0), (0, -1, 0), (-1, 0, 0), 9.0)]
    box.add("LID-PRINT", "the cover's prints: JUMP + and GROUND - beside the posts, the box's name and legend on its face",
            None, None, layers=[(Part.makeCompound([t for t in pr if t is not None]), "white"),
                                (Part.makeCompound([t for t in pr_red if t is not None]), "plug-red")],
            what="printed in the cover's top layers", source="the record: cables, fuses F18", on="beside")

    # ---- what may touch
    ids = [p_["id"] for p_ in box.parts]
    for a_ in ("LEADS", "LEG", "LID-PRINT", "RUNS-OUT", "BARS", "FIXINGS"):
        for b_ in ids:
            if a_ != b_:
                box.allow_touch(a_, b_)
    for a_, b_ in (("POST-POS", "POST-ANGLE"), ("POST-NEG", "POST-ANGLE"), ("CAP-POS", "POST-POS"), ("CAP-NEG", "POST-NEG"),
                   ("QP-C15", "INBOARD-WALL"), ("QP-C17", "INBOARD-WALL"), ("QP-C07", "INBOARD-WALL"), ("GASKET", "CABIN-POS"),
                   ("GASKET", "CABIN-NEG"), ("BOOT-POS", "CABIN-POS"), ("BOOT-NEG", "CABIN-NEG"), ("POST-ANGLE", "INBOARD-WALL"), ("DRB-CABIN-REC", "DRB-CABIN-PLUG"),
                   ("DRB-BAY-REC", "DRB-BAY-PLUG"), ("DRB-CABIN-REC", "DRB-CABIN-FLANGE"), ("DRB-CABIN-PLUG", "DRB-CABIN-FLANGE"),
                   ("DRB-BAY-REC", "DRB-BAY-FLANGE"), ("DRB-BAY-PLUG", "DRB-BAY-FLANGE")):
        box.allow_touch(a_, b_)
    box.ceiling(ztop, cx0, cx1, cy0, cy1, through=("FIXINGS", "LID-PRINT"))
    vol = (cx1 - cx0) * (cy1 - cy0) * P["COVER_H"] / 1e6
    box.note("the cover %.0f x %.0f x %.0f mm off the firewall (%.1f L), the plate %.0f x %.0f; the posts' flip covers %.0f above its top "
             "(D-795)" % (cx1 - cx0, cy1 - cy0, P["COVER_H"], vol, PW, PH, P["CAP_H"]))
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

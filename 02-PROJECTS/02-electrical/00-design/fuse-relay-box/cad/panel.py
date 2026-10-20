"""panel.py - the distribution panel drawn (work row Y69; D-689, D-674, D-677; 03-cad cad_plan CX17). Superseded by
D-727's Fuse & Relay Box (the box FRB, plan Y124-Y131): it draws the old plate under the FRB's name only until plan 8
(Y131) redraws the box; the PMU-24 and the EMU Black now sit behind the glovebox (D-727). The plate as Y69 drew it:
one mounting plate - the front zone with the two Bussmann RTMR blocks and the three single relay
sockets under a removable cover facing the footwell; the back zone with the feed stud, the big-fuse
bank, the ground bar and the small board; the plug wall with the five HDP20 receptacles and the
glands of the hard-wired bundles; the PMU-24 (its vendor STEP) and the EMU Black (its vendor size)
beside the plate on their own brackets.

    /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd 02-PROJECTS/02-electrical/00-design/fuse-relay-box/cad/panel.py [--out DIR]

Reads: the parameter table ../data/panel_params.py (every number); through rx7.py sql, 02-electrical
boxes FRB (its words), housings where box = FRB (the receptacles and the hard-wired bundles),
fuses and relays where box = FRB (what each block holds); the PMU-24 STEP in ../vendor. Writes
(tools/box_cad.py): panel.step beside this file, ../data/panel-manifest.json and panel-report.json,
and the app's boxes/FRB.glb with one glb per part. Owns no fact: every size is the table's and
says there what it is and why; the tails' lengths it prints are K5's (01-engine) to take, straight
lines times TAIL_SLACK, confirm until the panel is in the car.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DESIGN = os.path.abspath(os.path.join(HERE, "..", ".."))
ROOT = os.path.abspath(os.path.join(DESIGN, "..", "..", ".."))
sys.path.insert(0, os.path.join(DESIGN, "tools"))
sys.path.insert(0, os.path.join(ROOT, "02-PROJECTS", "03-cad", "model"))
import box_cad as B  # noqa: E402
import frame  # noqa: E402

PART_DIR = os.path.join(DESIGN, "fuse-relay-box")
PMU_STEP = os.path.join(PART_DIR, "vendor", "PMU CAD info", "PMU-24.STEP")


def record():
    bx = frame.sql("02-PROJECTS/02-electrical", "select id, name, holds, joins, \"where\" from boxes where id='FRB'")
    hs = frame.sql("02-PROJECTS/02-electrical", "select code, box_side, leg_side, class from housings where box='FRB'")
    fs = frame.sql("02-PROJECTS/02-electrical", "select id, rating, label, location from fuses where box='FRB'")
    rs = frame.sql("02-PROJECTS/02-electrical", "select id, label, location from relays where box='FRB'")
    if not bx:
        raise SystemExit("02-electrical boxes has no row FRB")
    return bx[0], hs, fs, rs


def in_block(rows, word):
    return sorted((r["id"] for r in rows if word in r.get("location", "")), key=lambda i: int("".join(c for c in i if c.isdigit()) or 0))


def main():
    P, rows, _ = B.load_params(os.path.join(PART_DIR, "data", "panel_params.py"))
    bx, housings, fuses, relays = record()
    box = B.Box("FRB", bx["name"], PART_DIR, "panel", P, rows, holds=bx["holds"], joins=bx["joins"], where=bx["where"])
    W, D, T, M = P["PLATE_W"], P["PLATE_D"], P["PLATE_T"], P["MARGIN"]
    box.plate(W, D, T)
    hx, hy = W / 2.0, D / 2.0

    # ---- the front zone: block A, block B, the three sockets, the cover -----------------------
    y_front = -hy + M
    cy_blk = y_front + P["RTMR_D"] / 2.0
    cx_a = -hx + M + P["RTMR_W"] / 2.0
    cx_b = cx_a + P["RTMR_W"] + P["RTMR_GAP"]
    for cx, bid, variant, bus in ((cx_a, "BLOCK-A", "15305-5-6-4", "fuse bus fed by F30 from the stud"),
                                  (cx_b, "BLOCK-B", "15305-4-0-4", "no bus - each fuse fed on its own cavity")):
        word = "block A" if bid == "BLOCK-A" else "block B"
        held = "fuses %s; relays %s" % (", ".join(in_block(fuses, word)), ", ".join(in_block(relays, word)))
        box.add(bid, "Bussmann RTMR %s, deep cover - %s (%s)" % (variant, held, bus),
                B.rounded_box(cx, cy_blk, T, P["RTMR_W"], P["RTMR_D"], P["RTMR_H"], 6.0), "black",
                what="a sealed relay-and-fuse block: 5 micro 280 relays and 10 mini fuses, Metri-Pack 280 rear terminals (P262)",
                source="00-CAR SP-8258 to SP-8261 (Eaton's RTMR sheet, S-639); the size SP-8260, secondary - confirm",
                why="boxes.holds: the front zone's two RTMR blocks (D-689)", ref="parts P262")
    x = cx_b + P["RTMR_W"] / 2.0 + P["RTMR_GAP"] + P["SOCKET_W"] / 2.0
    cy_sock = y_front + P["SOCKET_D"] / 2.0
    for k, rid in enumerate(("K11", "K13", "K16")):
        cx = x + k * (P["SOCKET_W"] + P["SOCKET_GAP"])
        sid = rid + "-SOCKET"
        box.add(sid, "%s's panel-mount micro relay socket (P006)" % rid,
                B.cuboid(cx, cy_sock, T, P["SOCKET_W"], P["SOCKET_D"], P["SOCKET_H"]), "grey",
                what="a panel-mount ISO micro 280 socket with its terminals", source="harness_devices.py's stand-in size; TE's drawing not read - confirm",
                why="boxes.holds: three single sockets (P006) - K11, K13, K16", ref="parts P006")
        lab = next((r["label"] for r in relays if r["id"] == rid), rid)
        box.add(rid, "%s %s - ISO micro 280 relay (P003) in its socket" % (rid, lab),
                B.rounded_box(cx, cy_sock, T + P["SOCKET_H"] - 4.0, P["RELAY_W"], P["RELAY_D"], P["RELAY_H"], 1.5), "black",
                what="Song Chuan 871 micro relay", source="harness_devices.py's stand-in from the ISO 280 outline - confirm",
                why="02-electrical relays %s (box FRB, single socket)" % rid, ref="relays %s" % rid, on=sid)
    span_x0 = cx_a - P["RTMR_W"] / 2.0
    span_x1 = x + 2 * (P["SOCKET_W"] + P["SOCKET_GAP"]) + P["SOCKET_W"] / 2.0
    cov_w = span_x1 - span_x0 + 2 * P["COVER_CLEAR"]
    cov_d = P["RTMR_D"] + 2 * P["COVER_CLEAR"]
    box.cover((span_x0 + span_x1) / 2.0, cy_blk, cov_w, cov_d, T, P["RTMR_H"] + P["COVER_CLEAR"], P["COVER_T"])
    y_cover_back = cy_blk + cov_d / 2.0

    # ---- the back zone, row 1: the feed stud, the big-fuse bank, the ground bar --------------
    row_depth = max(P["FEED_BASE_D"], P["BIG_HOLDER_D"], P["GND_BAR_D"])
    y1 = y_cover_back + P["ROW_GAP"] + row_depth / 2.0
    cx = -hx + M + P["FEED_BASE_W"] / 2.0
    base, st = B.stud(cx, y1, T, P["FEED_BASE_W"], P["FEED_BASE_D"], P["FEED_BASE_H"], P["FEED_STUD_R"], P["FEED_STUD_H"])
    box.add("FEED-STUD", "The feed stud: C03 (2 AWG from the bin box) in, C10 (2 AWG) to the PMU's stud, the big-fuse bank's leads",
            base.fuse(st), "red", what="an insulated bolt-down stud base with a 3/8 in stud", source="estimate (panel_params FEED_*); no part picked",
            why="boxes.holds: the feed stud (C03 in, C10 to the PMU's stud)", ref="cables C03, C10")
    x = cx + P["FEED_BASE_W"] / 2.0 + P["BIG_GAP"] + P["BIG_HOLDER_W"] / 2.0
    for k, fid in enumerate(("F30", "F39", "F40", "F41")):
        f = next((r for r in fuses if r["id"] == fid), {"rating": "", "label": fid})
        cxk = x + k * (P["BIG_HOLDER_W"] + P["BIG_GAP"])
        holder = B.cuboid(cxk, y1, T, P["BIG_HOLDER_W"], P["BIG_HOLDER_D"], P["BIG_HOLDER_H"] - 10.0)
        blade = B.cuboid(cxk, y1, T + P["BIG_HOLDER_H"] - 10.0, 29.2, 8.5, 10.0)
        box.add(fid, "%s %s %s - a bolt-mount MIDI / MAXI holder of the big-fuse bank (P241)" % (fid, f["rating"], f["label"]),
                holder.fuse(blade), "amber" if fid == "F30" else "grey",
                what="a bolt-mount holder with its MAXI fuse", source="estimate (panel_params BIG_*); the holder is Y69's part to pick",
                why="02-electrical fuses %s (the big-fuse bank at the feed stud, D-689)" % fid, ref="fuses %s" % fid)
    cxg = x + 3 * (P["BIG_HOLDER_W"] + P["BIG_GAP"]) + P["BIG_HOLDER_W"] / 2.0 + P["BIG_GAP"] + P["GND_BAR_W"] / 2.0
    bar = B.cuboid(cxg, y1, T, P["GND_BAR_W"], P["GND_BAR_D"], P["GND_BAR_H"])
    for dx in (-P["GND_BAR_W"] / 2.0 + 15.0, P["GND_BAR_W"] / 2.0 - 15.0):
        bar = bar.fuse(B.cylinder(cxg + dx, y1, T + P["GND_BAR_H"], P["GND_STUD_R"], P["GND_STUD_H"]))
    box.add("GND-BAR", "The ground bar: every return screw, the 4 AWG lead to the chassis ground point (N58), the PMU's pin 25 lead (N57)",
            bar, "copper", what="a copper bar on insulators with two 3/8 studs", source="estimate (panel_params GND_*)",
            why="boxes.holds: the ground bar (N57, N58 out on 4 AWG, D-677)", ref="node_conductors N57, N58")

    # ---- row 2: the small board with the TVS ------------------------------------------------
    y2 = y1 + row_depth / 2.0 + P["ROW_GAP"] + P["BOARD_D"] / 2.0
    cxb = -hx + M + P["BOARD_W"] / 2.0
    pcb = B.cuboid(cxb, y2, T + P["BOARD_STANDOFF"], P["BOARD_W"], P["BOARD_D"], P["BOARD_T"])
    for dx, dy in ((-P["BOARD_W"] / 2.0 + 5, -P["BOARD_D"] / 2.0 + 5), (P["BOARD_W"] / 2.0 - 5, -P["BOARD_D"] / 2.0 + 5),
                   (-P["BOARD_W"] / 2.0 + 5, P["BOARD_D"] / 2.0 - 5), (P["BOARD_W"] / 2.0 - 5, P["BOARD_D"] / 2.0 - 5)):
        pcb = pcb.fuse(B.cylinder(cxb + dx, y2 + dy, T, 3.0, P["BOARD_STANDOFF"]))
    box.add("BOARD", "The small board (P244): the A8 wake stage, the wake-strip diodes and bleed, the A15 / A16 bias resistors, the ladders' series resistors, the pop-up diodes",
            pcb, "pcb", what="one through-hole board on four standoffs", source="estimate (panel_params BOARD_*); drawn at Y69 from its rows",
            why="boxes.holds: one small board (P244)", ref="parts P244")
    tvs = B.cylinder(cxb, y2, T + P["BOARD_STANDOFF"] + P["BOARD_T"], P["TVS_R"], P["TVS_L"])
    tvs.rotate(B.L.V(cxb, y2, T + P["BOARD_STANDOFF"] + P["BOARD_T"]), B.L.V(0, 1, 0), 90)
    tvs.translate(B.L.V(-P["TVS_L"] / 2.0, 0, P["TVS_R"]))
    box.add("TVS", "The main-feed TVS (P136), on the board across the feed stud and the ground bar", tvs, "blue",
            what="an axial 5 kW load-dump TVS", source="estimate (panel_params TVS_*); the part is not chosen",
            why="boxes.holds: the main-feed TVS (P136)", ref="parts P136", on="BOARD")

    # ---- the plug wall: the five receptacles and the glands ---------------------------------
    y_wall = hy - M - P["WALL_T"]
    box.case.append(("case:plug-wall", B.cuboid(0.0, y_wall + P["WALL_T"] / 2.0, T, W - 2 * M, P["WALL_T"], P["WALL_H"]), "wall"))
    box.size[2] = max(box.size[2], T + P["WALL_H"])
    recs = [h for h in housings if h["box_side"] != "hard-wired"]
    recs.sort(key=lambda h: h["code"])
    bundles = [h for h in housings if h["box_side"] == "hard-wired"]
    zc = T + P["HDP_ZC"]
    x = -hx + M + P["HDP_FLANGE"] / 2.0
    for h in recs:
        shape = B.standin_hdp_receptacle(x, y_wall, zc, P["WALL_T"], P["HDP_FLANGE"], P["HDP_R"], P["HDP_DEPTH"], P["HDP_FLANGE_T"])
        box.add(h["code"], "%s - %s receptacle (its plug %s)" % (h["code"], h["box_side"], h["leg_side"]), shape, "grey",
                what="an HDP24 24-shell threaded (jam-nut) receptacle through a D hole in the plug wall, its 50.8 flange outside", source="TE's drawing HDP24-24-XXP/SX (00-CAR SP-8270); the hole's size and the panel thickness are in TE's 0425-021-0000, not read - confirm",
                why="boxes.joins: plug %s" % h["code"], ref="housings %s" % h["code"], on="wall", kind="port")
        box.port(h["code"], "receptacle", [x, hy, zc], "+y", housing=h["code"], variant=h["box_side"], plug=h["leg_side"],
                 glb="connectors/%s.glb" % h["box_side"])
        x += P["HDP_PITCH"]
    x += -P["HDP_PITCH"] + P["HDP_FLANGE"] / 2.0 + P["GLAND_PITCH"] / 2.0 + 4.0
    zg = T + P["GLAND_ZC"]
    glands = [(h["code"], "the %s bundle (hard-wired, a plug only at its far end)" % h["code"]) for h in bundles]
    glands.append(("FRB-DROPS", "the links to DP-ICU, DP-DCU, DP-DCU-P, DP-CUR, L3-SD, L3-SP, D1, D2, DP-DIAG, L3-BLW, L3-MOD (boxes.joins)"))
    for code, carries in glands:
        shape = B.standin_gland(x, y_wall - 4.0, zg, P["GLAND_R"], P["GLAND_H"] + P["WALL_T"] + 4.0, axis="y")
        box.add(code + "-GLAND", "%s gland - %s" % (code, carries), shape, "black", what="an M20-class cable gland through the plug wall",
                source="estimate (panel_params GLAND_*)", why="boxes.joins: " + carries, ref="housings %s" % code if code != "FRB-DROPS" else "", on="wall", kind="port")
        box.port(code, "gland", [x, hy, zg], "+y", housing=code if code != "FRB-DROPS" else "", carries=carries, glb="boxes/parts/gland.glb")
        x += P["GLAND_PITCH"]
    # the PMU's and the ECU's leads come in from the sides, through the wiring room's edge
    for code, cx_side, face, carries in (("PMU-LEAD", hx - M, "+x", "the PMU-24's 39-way lead (D-674)"),
                                          ("ECU-LEAD", -hx + M, "-x", "the EMU Black's two leads, black 39-way and grey 24-way (D-674)")):
        yl = y_wall - P["HDP_DEPTH"] - P["GLAND_R"] - 8.0       # clear of the receptacles' rears, at the wiring room's edge
        shape = B.standin_gland(cx_side - P["GLAND_H"] / 2.0, yl, zg, P["GLAND_R"], P["GLAND_H"], axis="x")
        box.add(code + "-GLAND", "%s gland - %s" % (code, carries), shape, "black", what="an M20-class gland at the plate's edge, the lead strain-relieved",
                source="estimate (panel_params GLAND_*)", why="boxes.joins: " + carries, on="plate", kind="port")
        box.port(code, "gland", [cx_side, yl, zg], face, carries=carries, glb="boxes/parts/gland.glb")

    # ---- the EMU Black on its bracket at -x (by the engine receptacles), the PMU-24 on its at +x (D-674)
    pmu = B.vendor_shape(PMU_STEP)
    if pmu is not None:
        lo, hi = B.bbox(pmu)
        pw, pd = hi[0] - lo[0], hi[1] - lo[1]
        bw, bd = pw + 2 * P["PMU_BRACKET_MARGIN"], pd + 2 * P["PMU_BRACKET_MARGIN"]
        cxp = hx + P["PMU_GAP"] + bw / 2.0
        box.add("PMU-BRACKET", "The PMU-24's own bracket plate, beside the panel", B.cuboid(cxp, 0.0, 0.0, bw, bd, P["PMU_BRACKET_T"]), "plate",
                what="a plate the PMU bolts to, beside the panel", source="estimate (panel_params PMU_*)", why="D-674: the PMU-24 beside the panel on its own lead", on="beside")
        shape = B.placed(pmu, cxp - (lo[0] + hi[0]) / 2.0, -(lo[1] + hi[1]) / 2.0, P["PMU_BRACKET_T"] - lo[2])
        box.add("PMU", "ECUMaster PMU-24 DL, its 39-way toward the panel", shape, "black",
                what="the PMU-24, its vendor STEP (66 bodies)", source="ECUMaster's PMU-24 STEP (00-CAR cad ecumaster-pmu24-cad-ecumaster)",
                why="boxes.where: the PMU-24 beside the panel on its own lead (D-674)", ref="modules PMU", on="PMU-BRACKET", scene=False)
        box.note("the PMU's STEP is %.1f x %.1f x %.1f mm with its connector; the app's scene draws it from pmu.glb at its own place" % (pw, pd, hi[2] - lo[2]))
    else:
        box.note("the PMU-24 STEP was not read: no PMU in this build")
    ew, ed = P["ECU_W"] + 2 * P["PMU_BRACKET_MARGIN"], P["ECU_D"] + 2 * P["PMU_BRACKET_MARGIN"]
    cxe = -hx - P["ECU_GAP"] - ew / 2.0
    box.add("ECU-BRACKET", "The EMU Black's own bracket plate, beside the panel", B.cuboid(cxe, 0.0, 0.0, ew, ed, P["PMU_BRACKET_T"]), "plate",
            what="a plate the ECU bolts to, beside the panel", source="estimate (panel_params ECU_GAP, PMU_BRACKET_*)", why="D-674: the EMU Black beside the panel on its own leads", on="beside")
    box.add("ECU", "ECUMaster EMU Black, its two connectors toward the panel", B.rounded_box(cxe, 0.0, P["PMU_BRACKET_T"], P["ECU_W"], P["ECU_D"], P["ECU_H"], 3.0), "black",
            what="the EMU Black as a block of its vendor size (its IGES holds surfaces, no solid)", source="00-CAR cad ecumaster-emu-black-cad-ecumaster (91 x 150 x 32)",
            why="boxes.where: the EMU Black beside the panel on its own leads (D-674)", ref="modules ECU", on="ECU-BRACKET", scene=False)

    # ---- the tails (K5): straight lines from each module's connector to each receptacle's rear
    tails = []
    for h in recs:
        px = [p for p in box.ports if p["code"] == h["code"]][0]["place"]
        rear = (px[0], y_wall - P["HDP_DEPTH"], zc)
        for mod, src in (("PMU", (hx + P["PMU_GAP"], 0.0, P["PMU_BRACKET_T"] + 20.0)), ("ECU", (-hx - P["ECU_GAP"], 0.0, P["PMU_BRACKET_T"] + 16.0))):
            if mod == "ECU" and not h["code"].startswith("L1-"):
                continue
            d = ((rear[0] - src[0]) ** 2 + (rear[1] - src[1]) ** 2 + (rear[2] - src[2]) ** 2) ** 0.5
            cut = int((d * P["TAIL_SLACK"] + 9) // 10 * 10)
            tails.append((mod, h["code"], round(d), cut))
    for mod, code, d, cut in tails:
        box.note("tail %s -> %s: %d mm straight, cut %d mm (x TAIL_SLACK, rounded up) - K5's figure, confirm in the car" % (mod, code, d, cut))
    return B.run(box, B.out_dir_from_argv())


try:
    rc = main()
except SystemExit as e:
    rc = e.code if isinstance(e.code, int) else 3
    if rc not in (0, 1):
        print(e)
        rc = 3
except Exception:  # noqa: BLE001
    import traceback
    traceback.print_exc()
    rc = 3
sys.stdout.flush()
os._exit(rc)

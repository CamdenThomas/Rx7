"""frb_board_layout.py - where every part, lap pad and hole of the FRB board stands (Y130; D-767 to D-776). Owns no fact
of the record: the face's parts stand where frb_box_params.face_layout() puts them, the parts and nets are
frb_board_parts.py's (the record's), and the rest is placement said here.

The board's frame: x from its inboard edge, y from its forward edge, both in mm, F.Cu the face side. It is the box's frame
less EDGE (the wall and 0.5 of clearance): board (x, y) = box (x - EDGE, y - EDGE).

The pigtail's wires (D-768, D-776) land on lap pads on the board's underside, J1 / J2 / J3 by contact size, pad n = DP-FRB
cavity n (D-764). Each pad sits in one of three bands under the board that no through-hole pin crosses, beside the part it
serves:
  A  between the minis' row and the first relay row: the mini fuses' outputs and the PMU feeds into the minis
  B  between the relay rows: the first relay row's terminals and the lines to the board's electronics
  C  behind the second relay row: its terminals and the returns to GND
The wires then run under the board to the grommet in the forward wall. Read by tools/frb_board_sch.py (the lap pads'
footprints) and tools/frb_board_pcb.py (the placement).
"""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, name + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


BOX = _load("frb_box_params")
P, D = BOX.P, BOX.derive()
FACE = BOX.face_layout()
EDGE = P["WALL"] + 0.5
W, H = D["board_x"], D["board_y"]

# the KiCad footprints' turns that set each holder and socket as the face has it, and their pads' centre in the footprint
# (KiCad's 3568 and 3555-2 have their origin on pad 1; the 3557-2 and the DZ82 drawn here are centred)
TURN = {"mini": 270, "ato": 90, "maxi": 90, "relay": 0, "usb": 90}   # minis' pin 2 toward band A; F30's pin 2 up to the bus
CENTRE = {"mini": (4.96, 1.7), "maxi": (14.75, 0.0), "ato": (0.0, 0.0), "relay": (0.0, 0.0), "usb": (0.0, 0.0)}
PIN_SPAN = {"mini": 4.96 + 1.39, "relay": 4.5 + 1.7}     # a part's pins from its centre along y, pad included

# the lap pads by contact size: (pad width along x, length along y, pitch) - each takes its size's largest wire
LAP = {"16": (2.0, 5.5, 3.0), "12": (3.0, 6.5, 4.2), "8": (4.5, 8.0, 6.0)}
BAND_CLEAR = 0.4                                          # a band's pads from the through-hole pads either side

HOLE_D = 3.2                                               # the board's M3 fixings onto the shell's posts
POST_KEEP = 4.0                                            # the post's radius under the board, and the head's on top


def board(x, y):
    return x - EDGE, y - EDGE


def placement():
    """[(ref, kind, x, y, turn)] - every face part's centre on the board and its turn in KiCad."""
    out = []
    for ref, (kind, x, y, _rot) in FACE.items():
        bx, by = board(x, y)
        out.append((ref, kind, bx, by, TURN.get(kind, 0)))
    return out


def bands():
    """{band: (y0, y1, x0, x1)} - the clear strips under the board, from the face's rows and the parts' pins."""
    ym = board(0, sum(D["rows"]["minis"]) / 2)[1]
    y1 = board(0, sum(D["rows"]["relays1"]) / 2)[1]
    y2 = board(0, sum(D["rows"]["relays2"]) / 2)[1]
    x0 = board(D["rows_x0"], 0)[0] + 1.0
    x1 = board(D["rows_x0"] + max(D["len_relays"], D["len_minis"]), 0)[0] - 1.0
    return {"A": (ym + PIN_SPAN["mini"] + BAND_CLEAR, y1 - PIN_SPAN["relay"] - BAND_CLEAR, x0, x1),
            "B": (y1 + PIN_SPAN["relay"] + BAND_CLEAR, y2 - PIN_SPAN["relay"] - BAND_CLEAR, x0, x1),
            "C": (y2 + PIN_SPAN["relay"] + BAND_CLEAR, H - 0.5, x0, x1)}


def holes():
    """[(x, y, drill)] - the board's fixings: one in the service block's free corner, the rest in the label strips
    (nothing on top there but the face's labels, nothing under them but the bands)."""
    b = bands()
    ya, yc = (b["A"][0] + b["A"][1]) / 2, (b["C"][0] + b["C"][1]) / 2
    yb = (b["B"][0] + b["B"][1]) / 2
    xl, xr = b["A"][2] + POST_KEEP - 1.0, b["A"][3] - POST_KEEP + 1.0
    sx, sy = board(P["WALL"] + P["GAP"] + POST_KEEP - 0.5, FACE["J7"][2] - P["DIAG_HOLE"] / 2 - POST_KEEP - 0.5)
    return [(sx, sy, HOLE_D), (xl, ya, HOLE_D), (xr, ya, HOLE_D), (xl, yc, HOLE_D), (xr, yc, HOLE_D),
            ((xl + xr) / 2, yb, HOLE_D)]


def cutouts():
    """[(x, y, r)] - none since D-777: DP-DIAG left the face, and the USB-C in its place stands on the board."""
    return []


def terminals():
    """{ref: (x, y)} - J4 / J5, the REDCUBE terminals under the board (D-775)."""
    return {ref: board(FACE[ref][1], FACE[ref][2]) for ref in ("J4", "J5")}


def _band_of(cav, net, parts):
    """The band a cavity's pad goes in and the x it would sit at (its part's)."""
    on = [(ref, FACE[ref]) for ref, p in parts.items() if ref in FACE and net in p["nets"].values()]
    minis = [x for ref, (k, x, y, r) in on if k == "mini"]
    row1 = [x for ref, (k, x, y, r) in on if k == "relay" and ref in BOX.RELAY_ROWS[0]]
    row2 = [x for ref, (k, x, y, r) in on if k == "relay" and ref in BOX.RELAY_ROWS[1]]
    if net is None:
        return "spare", None
    if net == "GND":
        return "C", None
    if minis:
        return "A", board(min(minis), 0)[0]
    if row1:
        return "B", board(min(row1), 0)[0]
    if row2:
        return "C", board(min(row2), 0)[0]
    return "B", None                                      # the electronics' lines: from the service block's end of band B


def _pack(items, x0, x1, reserved):
    """Set each (key, width, pitch, want) in a band left to right, as near its wanted x as the others and the reserved
    spans allow; returns {key: x}."""
    items = sorted(items, key=lambda it: (it[3] if it[3] is not None else x0, it[0]))
    pos, cur, prev_gap = {}, x0, 0.0                       # a pair of pads keeps the larger of their two gaps
    for key, w, pitch, want in items:
        x = max(cur + max(prev_gap, pitch - w) + w / 2 if pos else x0 + w / 2, want if want is not None else x0)
        moved = True
        while moved:                                        # step over the fixings' posts
            moved = False
            for (r0, r1) in reserved:
                if x + w / 2 > r0 + 1e-6 and x - w / 2 < r1 - 1e-6:
                    x, moved = r1 + w / 2, True
        pos[key] = x
        cur, prev_gap = x + w / 2, pitch - w
    # then back from the band's end, so the last ones slide left into the room the first ones left
    limit, next_gap = x1, None
    for key, w, pitch, _want in reversed(items):
        x = min(pos[key], limit - (max(next_gap, pitch - w) if next_gap is not None else 0.0) - w / 2)
        moved = True
        while moved:
            moved = False
            for (r0, r1) in reserved:
                if x + w / 2 > r0 + 1e-6 and x - w / 2 < r1 - 1e-6:
                    x, moved = r0 - w / 2, True
        pos[key] = x
        limit, next_gap = x - w / 2, pitch - w
    first = min((pos[k] - w / 2 for k, w, _p, _x in items), default=x0)
    if first < x0 - 1e-6:
        raise ValueError("the band's pads need %.1f mm more than it has (x %.1f..%.1f, %d pads): move pads to another band"
                         % (x0 - first, x0, x1, len(items)))
    return pos


def lap_pads(parts=None, plug=None, cav=None):
    """{cavity: (x, y, w, l, size, band)} - every DP-FRB cavity's lap pad under the board (size 4 is plugged, D-765)."""
    if parts is None:
        bp = _load("frb_board_parts")
        parts, plug, cav = bp.PARTS, bp.PLUG, bp.CAV
    b = bands()
    reserved = {k: [] for k in b}
    for (hx, hy, _d) in holes():
        for k, (y0, y1, _x0, _x1) in b.items():
            if y0 - POST_KEEP < hy < y1 + POST_KEEP:
                reserved[k].append((hx - POST_KEEP, hx + POST_KEEP))
    want = {k: [] for k in b}
    spares = []
    for c, r in sorted(cav.items()):
        size = (r.get("contact") or "").strip()
        if size not in LAP:
            continue
        w, l, pitch = LAP[size]
        net = plug[c][0] if c in plug else None
        band, x = _band_of(c, net, parts)
        if band == "spare":
            spares.append((c, w, pitch, None, size))
        else:
            want[band].append((c, w, pitch, x, size))
    # the plugged spares' pads (empty, D-764) at the far end of the band with the most room
    room = {k: (b[k][3] - b[k][2]) - sum(it[2] for it in want[k]) - sum(r1 - r0 for r0, r1 in reserved[k]) for k in b}
    k_sp = max(room, key=room.get)
    want[k_sp] += [(c, w, p, b[k_sp][3], s) for c, w, p, _x, s in spares]
    out = {}
    for k, items in want.items():
        y0, y1, x0, x1 = b[k]
        pos = _pack([(c, w, p, x) for c, w, p, x, _s in items], x0, x1, reserved[k])
        for c, w, p, x, s in items:
            out[c] = (pos[c], (y0 + y1) / 2, w, LAP[s][1], s, k)
    for c, (x, y, w, l, s, k) in out.items():
        y0, y1 = b[k][0], b[k][1]
        if l > y1 - y0:
            raise ValueError("DP-FRB %d's %s pad (%.1f long) is longer than band %s (%.1f)" % (c, s, l, k, y1 - y0))
    return out


if __name__ == "__main__":
    print("board %.1f x %.1f, EDGE %.1f" % (W, H, EDGE))
    for k, v in bands().items():
        print("band %s y %.2f..%.2f (%.2f) x %.1f..%.1f" % (k, v[0], v[1], v[1] - v[0], v[2], v[3]))
    print("holes", [(round(x, 1), round(y, 1)) for x, y, _d in holes()])
    print("cutouts", cutouts(), "terminals", terminals())
    pads = lap_pads()
    from collections import Counter
    print("lap pads", len(pads), Counter(v[5] for v in pads.values()))
    for k in "ABC":
        row = sorted((v[0], c) for c, v in pads.items() if v[5] == k)
        print(k, " ".join("%d@%.0f" % (c, x) for x, c in row))

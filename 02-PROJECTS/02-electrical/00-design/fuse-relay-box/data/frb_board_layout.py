"""frb_board_layout.py - where every part, lap pad and fixing of the FRB board stands (Y130; D-767 to D-779). Owns no fact
of the record: the face's parts stand where frb_box_params.face_layout() puts them, the parts and nets are
frb_board_parts.py's (the record's), and the rest is placement said here.

The board's frame: x from its inboard edge, y from its forward edge, both in mm, F.Cu the face side. It is the box's frame
less EDGE (the wall and 0.5 of clearance): board (x, y) = box (x - EDGE, y - EDGE).

The pigtail's wires (D-768, D-776) land on lap pads on the board's underside, J1 / J2 / J3 by contact size, pad n = DP-FRB
cavity n (D-764). Each pad sits in a band under the board that no through-hole pin crosses, the band nearest the pin it
serves (D-778's face):
  M1 M2 M3   under each row of minis, so a fuse's output pad sits right under the fuse; MB under F30 and the USB-C
  RT         over the first relay row; RM1 RM2 between the relay rows; RL under the second row, beside J4 / J5
  AU         under the blade fuses: the feed's strip, no wire's pad
The wires then run under the board to the grommet in the forward wall (D-776).

Three soldered links under the board carry what the board's copper cannot (D-782): the always-hot bus from F30's output
up to the minis' bus between their first two rows, and the feed from J4 to F30's input and to the blade fuses' strip.
Each is an insulated wire lap-soldered to pads like the pigtail's, the feed's two on J4's stud at their other end
(links()). The heavy power between the second relay row, the blade fuses and the minis is drawn, not routed
(power_plan(), D-783). Read by tools/frb_board_sch.py (the lap
pads' footprints) and tools/frb_board_pcb.py (the placement).
"""
import importlib.util
import math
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

# the KiCad footprints' turns that set each part as the face has it (KiCad turns counter-clockwise, y down), and their
# pads' centre in the footprint (KiCad's 3568 and 3555-2 have their origin on pad 1; the parts drawn here are centred)
TURN = {"mini": 270,       # pin 1 (the input) up toward the minis' feed strip, pin 2 (the output) down onto its lap pad
        "ato": 180,        # pin 2 (the output) at the inboard end, toward the relays it feeds; pin 1 on the feed (D-781)
        "maxi": 180,       # pin 2 (the bus) at the inboard end, up the block's edge to the minis; pin 1 toward J4
        "relay": 90,       # the turned relay (D-778): 30 at the seat's side, 87a / 85 / 86 forward
        "usb": 0}
CENTRE = {"mini": (4.96, 1.7), "maxi": (14.75, 0.0), "ato": (0.0, 0.0), "relay": (0.0, 0.0), "usb": (0.0, 0.0)}
# each part's pins from its centre on the board, as turned (x, y): where a net's lap pad wants to be
PINS = {"mini": {"1": (0.0, -4.96), "2": (0.0, 4.96)},
        "ato": {"1": (-6.75, 0.0), "2": (6.75, 0.0)},
        "maxi": {"1": (10.55, 0.0), "2": (-10.55, 0.0)},
        # a turned relay's pins by the side a wide track reaches them from: 87a, 85 and 86 stand across its forward end
        # and box 87 in from that side, so 87 and 30 are reached from the seat's side, the others from forward
        "relay": {"30": (0.0, 9.0), "87": (0.0, 9.0), "87a": (0.0, -9.0), "85": (-4.5, -9.0), "86": (4.5, -9.0)}}
PIN_REACH = {"mini": 4.96 + 1.39, "relay": 7.0 + 1.8, "ato": 1.7 + 1.3, "maxi": 3.0}   # pins' reach along y, pad in

# the lap pads by contact size: (width, length, pitch along the band) - each takes its size's largest wire. The wires
# are lapped onto the underside (D-764): plated holes were weighed and do not fit, the holders and sockets standing over
# every clear strip on the top (D-783)
LAP = {"16": (2.0, 4.5, 3.0), "12": (3.0, 5.4, 4.2), "8": (4.5, 6.5, 6.0)}
CLEAR = 0.4                                                 # a band's pads from the through-hole pads either side
ELECTRONICS = (95.0, 40.0)                                  # where the board's electronics gather, under it between the
                                                            # relay rows (frb_board_pcb's placement aims there)
SLIP = 7.0                                                  # how far a pad may sit from its pin along its band (mm)

# the links' lap pads (D-782): (width across, length along the wire), a little over the conductors - one 10 AWG, or two
# side by side (the feed's 60 A link, two of P018's 10 AWG for 10.6 mm2)
LINK = {"10": (3.8, 6.5), "10x2": (6.0, 6.5)}

HOLE_D = 3.2                                                # the board's M3 fixings onto the shell's posts
POST_KEEP = 3.5                                             # a post's radius under the board (a 7 mm boss)


def board(x, y):
    return x - EDGE, y - EDGE


def placement():
    """[(ref, kind, x, y, turn)] - every face part's centre on the board and its turn in KiCad."""
    out = []
    for ref, (kind, x, y, _rot) in FACE.items():
        bx, by = board(x, y)
        out.append((ref, kind, bx, by, TURN.get(kind, 0)))
    return out


def _rows(kind):
    return sorted(set(round(board(0, y)[1], 3) for (k, x, y, r) in FACE.values() if k == kind))


def bands():
    """{band: (y0, y1, x0, x1, orientation)} - the clear strips under the board, from the face's parts and their pins; a
    band whose orientation is "x" lays its pads crosswise."""
    mr = _rows("mini")
    rr = _rows("relay")
    mx = max(board(D["mb_x0"], 0)[0], 0.5), board(D["mb_x0"] + P["MINI_COLS"] * P["MINI_PITCH"], 0)[0]
    rx = board(D["rb_x0"], 0)[0] + 1.0, board(D["rb_x1"], 0)[0] - 1.0
    y4 = board(0, FACE["F30"][2])[1]                         # the MAXI and USB-C row
    ya = board(0, FACE["F39"][2])[1]                         # the blade fuses' row (F17 left with D-815)
    ax0 = min(board(FACE[f][1], 0)[0] for f in BOX.ATOS) - P["ATO_LEN"] / 2
    jk = P["REDCUBE_PINS"] / 2 + P["REDCUBE_HOLE"] / 2 + 1.0
    j5x = board(FACE["J5"][1], 0)[0]
    rm = (rr[0] + PIN_REACH["relay"] + CLEAR, rr[1] - PIN_REACH["relay"] - CLEAR)
    mid = (rm[0] + rm[1]) / 2
    return {
        "M1": (mr[0] + PIN_REACH["mini"] + CLEAR, mr[1] - PIN_REACH["mini"] - CLEAR, mx[0] + 0.5, mx[1] - 0.5, "x"),
        "M2": (mr[1] + PIN_REACH["mini"] + CLEAR, mr[2] - PIN_REACH["mini"] - CLEAR, mx[0] + 0.5, mx[1] - 0.5, "x"),
        "M3": (mr[2] + PIN_REACH["mini"] + CLEAR, y4 - PIN_REACH["maxi"] - CLEAR, mx[0] + 0.5, mx[1] - 0.5, "y"),
        "MB": (y4 + PIN_REACH["maxi"] + CLEAR, H - 0.6, mx[0] + 0.5, mx[1] - 0.5, "y"),
        "RT": (0.6, rr[0] - PIN_REACH["relay"] - CLEAR, rx[0], rx[1], "y"),
        "RM1": (rm[0], mid - 0.2, rx[0], rx[1], "y"),
        "RM2": (mid + 0.2, rm[1], rx[0], rx[1], "y"),
        "RL": (rr[1] + PIN_REACH["relay"] + CLEAR, ya - PIN_REACH["ato"] - CLEAR, j5x + jk + 0.5, rx[1], "y"),
        "AU": (ya + PIN_REACH["ato"] + CLEAR, H - 0.6, ax0, rx[1], "y"),
    }


def holes():
    """[(x, y, drill)] - the board's M3 fixings onto the face plate's standoffs, screwed from below, where nothing stands on
    the board's top: the strip between the relay rows' sockets, and the second row's empty first slot (Y188; before, the plain
    patch beside J5)."""
    rr = _rows("relay")
    b = bands()
    rx0, rx1 = b["RM1"][2], b["RM1"][3]
    ym = (rr[0] + rr[1]) / 2
    ya = (b["AU"][0] + b["AU"][1]) / 2
    # and one in the plain patch over J4 / J5, past J5's 3 mm and short of the first blade fuse's holder
    jk = P["REDCUBE_PINS"] / 2 + P["REDCUBE_HOLE"] / 2 + P["REDCUBE_CLEAR"]
    j5x, j5y = board(FACE["J5"][1], FACE["J5"][2])
    xs = sorted(board(FACE[k][1], 0)[0] for k in BOX.RELAY_ROWS[0])
    fourth = ((j5x + jk + b["AU"][2]) / 2, j5y)
    if BOX.ROW_START[1]:                                    # Y188: the second row's empty first slot, nothing on the top
        d = BOX.derive()
        fourth = board(d["rb_x0"] + (BOX.ROW_START[1] - 0.5) * P["RELAY_PITCH"], d["relay_y"][1])
    return [(rx0 + POST_KEEP, ym, HOLE_D), ((xs[3] + xs[4]) / 2, ym, HOLE_D), (rx1 - POST_KEEP, ym, HOLE_D),
            (fourth[0], fourth[1], HOLE_D)]


R78E = (12.2, 9.09)                                         # the R-78E's courtyard (KiCad's footprint), pins along its length


def service_spot():
    """(x, y) - where U2 (the R-78E, through-hole) stands: its pins in the strip between the relay rows, where nothing
    stands on the board's top, between the third and fourth relay columns (power_plan() takes the first two gaps and
    the fifth, the middle fixing the fourth); its body under the board, clear of the relays' pins, its span kept free
    of wire holes."""
    rr = _rows("relay")
    xs = sorted(board(FACE[k][1], 0)[0] for k in BOX.RELAY_ROWS[0])
    return ((xs[2] + xs[3]) / 2, (rr[0] + rr[1]) / 2)


def posts():
    """[(x, y)] - the cover's plain posts under the minis' block, where no fixing reaches: under F30 between its middle
    pins, and in the band under F30 and the USB-C at either end (the bands under the minis' rows hold every column's
    output pad)."""
    b = bands()
    fx, fy = board(FACE["F30"][1], FACE["F30"][2])
    ym = (b["MB"][0] + b["MB"][1]) / 2
    return [(fx, fy), (b["MB"][2] + POST_KEEP + 1.0, ym), (b["MB"][3] - POST_KEEP - 1.0, ym)]


def cutouts():
    """[(x, y, r)] - none since D-777."""
    return []


def terminals():
    """{ref: (x, y)} - J4 / J5, the REDCUBE terminals under the board (D-775)."""
    return {ref: board(FACE[ref][1], FACE[ref][2]) for ref in ("J4", "J5")}


# ---- the power's plan (D-783): the heavy paths between the second relay row, the blade fuses and the minis drawn
# from the parts' own pins, not left to the router. A relay as turned: 30 at its centre + RELAY_30 toward the seat, 87
# at RELAY_87, the coil row (85, 87a, 86) at RELAY_COIL with 85 and 86 RELAY_COIL_X either side (DZ82, SP-8319).
RELAY_30, RELAY_87, RELAY_COIL, RELAY_COIL_X = 7.0, -1.0, -7.0, 4.5
RELAY_PAD, COIL_PAD, MINI_PAD, ATO_PAD, REDCUBE_PAD = 3.6, 3.4, 3.0, 2.6, 2.2      # the pins' pads (frb_board_sch)
MINI_LEG = 2.0                                              # a mini's two legs either side of its centre
PLAN_CLEAR = 0.3                                            # the plan's copper from another net's pad


def ipc_amps(width, oz, outer, rise=20.0):
    """IPC-2221: the current (A) a copper width (mm) of a weight (oz) carries at the rise (the same as
    frb_board_route.ipc_amps, which owns the rest of the copper's sizing)."""
    area = width / 0.0254 * 1.37 * oz
    return (0.048 if outer else 0.024) * rise ** 0.44 * area ** 0.725


# the links freerouting never closes on this board however it is run (Y188): each drawn locked under the board before
# the signals route, its corridor kept clear of the power pass - (net, (ref, pad), (ref, pad), path, width). The path
# is a number: a U below both pads, its bottom that far below the lower one; or ("lane", (ref, pad), (ref, pad)): an
# L up the lane between those two pads' facing edges, from the first pad's row to the second's. Each width carries its
# net's current alone on 2 oz (ipc_amps; frb_board_route.capacity checks it).
# The wake stage's Q4 sits on the minis' row-3 input line with F37's pin between it and the rest of its net; O1's own
# last link, F37's pin to its lap pad a millimetre away, runs up the 1.07 mm lane between J1's lap pad 41 and Q4 -
# too narrow for O1's 1.6 mm class width, so the router leaves it every time (route 12).
HAND_LINKS = [("WAKE_SUP", ("Q4", "3"), ("R8", "1"), 1.7, 0.6),
              ("O1", ("F37", "1"), ("J2", "101"), ("lane", ("J1", "41"), ("Q4", "2")), 1.0)]


def single_width(amps):
    """The width a 2 oz outer track alone needs for `amps` at a 20 C rise - a plan track with no pour under it."""
    lo, hi = 0.2, 12.0
    for _ in range(40):
        w = (lo + hi) / 2
        lo, hi = (lo, w) if ipc_amps(w, 2.0, True) >= amps else (w, hi)
    return hi


def pair_width(amps):
    """The width (mm) a track on F (2 oz) with its pour on In1 under it (1 oz) needs for `amps` (D-775, D-782)."""
    lo, hi = 0.05, 40.0
    for _ in range(60):
        w = (lo + hi) / 2
        lo, hi = (lo, w) if ipc_amps(w, 2.0, True) + ipc_amps(w, 1.0, False) >= amps else (w, hi)
    return hi


def power_plan(parts=None):
    """The power's plan (D-783): {"tracks": [(net, [(x, y), ...], width, layers)], "pads": {net: (x, band)},
    "reserve": {band: [(x0, x1)]}} - a pad's place (x, its band) or (x, None, y) inside a row. On the top (F, with its pour on In1 under it): each blade fuse's output (turned
    inboard, TURN) to what it feeds - straight up into a single relay's 30 over it, or along the strip over J4 / J5 to
    one further in; up between a window pair's 30s to a bar along their 87 row; a single relay's 87 that feeds minis
    by a bar along their inputs; O12's minis by a bar along theirs. On the underside (B, its pour on In2): a single
    relay's other heavy contact round its 30 to its wire's pad beside it in RL. Widths are pair_width() of the
    protecting fuse's rating, less where the pins either side leave less. The relays' other contacts reach their wires'
    pads, right under them, by the router: the wires' pads are all on the underside, so the plan's top crosses none."""
    if parts is None:
        parts = _load("frb_board_parts")
    m = parts
    rating = {f: float("".join(ch for ch in (m.FUSE[f]["rating"] or "0") if ch.isdigit() or ch == ".") or 0)
              for f in m.FUSES}
    b = bands()
    tracks, pads, reserve = [], {}, {k: [] for k in b}
    c = lambda ref: board(FACE[ref][1], FACE[ref][2])
    row2 = BOX.RELAY_ROWS[1]
    ry = c(row2[0])[1]
    y30_top = ry + RELAY_30 - RELAY_PAD / 2 - PLAN_CLEAR        # what a path between a 30 and an 87 must clear
    y30_bot = ry + RELAY_30 + RELAY_PAD / 2 + PLAN_CLEAR
    coil_bot = ry + RELAY_COIL + COIL_PAD / 2 + PLAN_CLEAR
    ato_y = c(BOX.ATOS[0])[1] - 1.7                         # a blade fuse's upper pin: its corridors start there
    ato_top = ato_y - ATO_PAD / 2 - PLAN_CLEAR
    jy = terminals()["J4"][1] - 1.5 * 2.54 - REDCUBE_PAD / 2 - PLAN_CLEAR
    xs = {k: c(k)[0] for k in row2}
    pitch = xs[row2[1]] - xs[row2[0]]
    rlc = (b["RL"][0] + b["RL"][1]) / 2
    for f in BOX.ATOS:
        out = m.FUSES[f][1]
        amps = rating[f]
        ax = c(f)[0] - PINS["ato"]["2"][0]                  # the output pin 2, turned (180) inboard
        at30 = [k for k in row2 if m.RELAYS[k][0] == out]
        at87 = [k for k in row2 if m.RELAYS[k][3] == out]
        w = pair_width(amps)
        if len(at30) == 1:
            k = at30[0]
            kx = xs[k]
            if abs(kx - ax) < pitch / 2:                     # straight up into the relay over it
                ym = (ry + RELAY_30 + ato_y) / 2
                tracks.append((out, [(ax, ato_y), (ax, ym), (kx, ym), (kx, ry + RELAY_30)], w, "F"))
            else:                                            # along the strip over J4 / J5
                ws = min(w, jy - y30_bot)
                ys = (jy + y30_bot) / 2
                tracks.append((out, [(ax, ato_y), (ax, ys), (kx, ys), (kx, ry + RELAY_30)], ws, "F"))
            other = m.RELAYS[k][3]                           # its 87
            minis = [g for g in BOX.MINIS if m.FUSES[g][0] == other]
            if minis:                                        # a bar along the minis' inputs it feeds
                mx = sorted(c(g)[0] for g in minis)
                my = c(minis[0])[1] - 4.96
                left = max(c(g)[0] + MINI_LEG for g in BOX.MINIS if abs(c(g)[1] - c(minis[0])[1]) < 1
                           and c(g)[0] < mx[0] and m.FUSES[g][0] != other)
                wb = min(pair_width(amps), (min(y30_top, my + 9.92 - MINI_PAD / 2 - PLAN_CLEAR) - coil_bot))
                yb = coil_bot + wb / 2
                x0 = left + MINI_PAD / 2 + PLAN_CLEAR + wb / 2
                tracks.append((other, [(x0, yb), (kx, yb), (kx, ry + RELAY_87)], wb, "F"))
            else:                                            # under the board, round its 30 to its pad beside it
                xp = kx + pitch / 2
                tracks.append((other, [(kx, ry + RELAY_87), (kx, ry), (xp, ry), (xp, rlc)], w, "B"))
                pads[other] = (xp, "RL")
                reserve["RL"].append((xp - w / 2 - PLAN_CLEAR, xp + w / 2 + PLAN_CLEAR))
        elif len(at87) == 2:
            k1, k2 = sorted(at87, key=lambda k: xs[k])
            xm = (xs[k1] + xs[k2]) / 2
            if abs(ax - xm) < 1.0:
                pts = [(ax, ato_y), (ax, ry)]
            else:                                            # a jog under the 30s, then up between them
                yj = (y30_bot + w / 2 + ato_top - w / 2) / 2
                pts = [(ax, ato_y), (ax, yj), (xm, yj), (xm, ry)]
            tracks.append((out, pts, w, "F"))
            tracks.append((out, [(xs[k1], ry), (xs[k2], ry)], w, "F"))
    # a first-row relay whose 30 is a mini's output (K17 on F45, K11 on F1 since Y188's re-pack): on the top, where the
    # one free lane is the row's 87-30 gap under the sockets' bodies (under the board that lane holds the 87s' wire pads).
    # One 10 A track fits the lane, so the two share it end to end: the nearest relay's feed leaves the lane just past the
    # minis' block and runs along the 30s' line into its 30; the next relay's runs along the minis' output line past that
    # drop, enters the lane past the first relay's drop and runs along it into its own 30. One relay on the net only (a
    # pair on one mini, K1 / K2 on F37, the router manages). The router left both open.
    row1 = BOX.RELAY_ROWS[0]
    ry1 = c(row1[0])[1]
    ygap = ry1 + (RELAY_87 + RELAY_30) / 2
    y30 = ry1 + RELAY_30
    fed = []
    for k in row1:
        net30 = m.RELAYS[k][0]
        feeders = [g for g in BOX.MINIS if m.FUSES[g][1] == net30]
        if not feeders or any(t[0] == net30 for t in tracks) or sum(1 for k2 in row1 if m.RELAYS[k2][0] == net30) > 1:
            continue
        fed.append((c(k)[0], k, net30, feeders[0]))
    fed.sort()
    assert len(fed) <= 2, "more first-row relays fed by minis than the lane holds: %s" % [f_[1] for f_ in fed]
    mini_edge = max(c(g)[0] for g in BOX.MINIS) + MINI_LEG + MINI_PAD / 2 + PLAN_CLEAR   # past the minis' last leg pad
    for j, (kx, k, net30, g) in enumerate(fed):
        fx, fy = c(g)[0], c(g)[1] + 4.96                       # the mini's output pin
        w = single_width(rating[g] * 1.05)                    # a twentieth over: the capacity check's own figure runs a little under
        if j == 0:                                             # the nearest relay: the lane, then down and along the 30s' line
            xh = mini_edge + w / 2
            tracks.append((net30, [(fx, fy), (fx, ygap), (xh, ygap), (xh, y30), (kx, y30)], w, "F"))
            if m.RELAYS[k][2] == net30:                        # its coil's 86 on the same net (K17): a thin branch under the
                xb = kx + RELAY_COIL_X - 0.3                   # board, past its 87's wire pad, up to the coil row; wide enough that
                tracks.append((net30, [(kx, y30), (xb, y30), (xb, ry1 + RELAY_COIL), (kx + RELAY_COIL_X, ry1 + RELAY_COIL)], 1.6, "B"))   # the net's capacity check, which sums every path, still reads 10 A
        else:                                                  # the next: along the output line, into the lane past the drop
            xk = mini_edge + w / 2 + w + PLAN_CLEAR
            assert xk + w / 2 + PLAN_CLEAR <= fed[0][0] - RELAY_PAD / 2, "no room for %s's drop before %s's 87" % (k, fed[0][1])
            tracks.append((net30, [(fx, fy), (xk, fy), (xk, ygap), (kx, ygap), (kx, y30)], w, "F"))
    o12 = [g for g in BOX.MINIS if m.FUSES[g][0] == "O12"]   # O12's minis: a bar along their inputs
    if o12:
        mx = sorted(c(g)[0] for g in o12)
        my = c(o12[0])[1] - 4.96
        top = b["M2"][1] + PLAN_CLEAR
        bot = my + 9.92 - MINI_PAD / 2 - PLAN_CLEAR
        amps = sum(rating[g] for g in o12)
        wb = min(pair_width(amps), bot - top)
        yb = (top + bot) / 2
        right = min(c(g)[0] - MINI_LEG for g in BOX.MINIS if abs(c(g)[1] - c(o12[0])[1]) < 1
                    and c(g)[0] > mx[-1] and m.FUSES[g][0] != "O12")
        x0 = max(mx[0] - MINI_LEG, 0.45 + PLAN_CLEAR + wb / 2)
        x1 = right - MINI_PAD / 2 - PLAN_CLEAR - wb / 2
        tracks.append(("O12", [(x0, yb), (x1, yb)], wb, "F"))
        legs = sorted(x + d for x in mx for d in (-MINI_LEG, MINI_LEG))     # its wire's pad inside the row, between
        lx = min(legs, key=lambda x: abs(x - sum(mx) / len(mx)))            # its input and output legs, on the leg's
        ym = c(o12[0])[1]                                                   # line nearest their middle, joined
        tracks.append(("O12", [(lx, ym), (lx, my)], LAP["12"][0], "B"))     # under the board to that leg
        pads["O12"] = (lx, None, ym)
    # a relay's 87 that goes out on a wire: its pad right under it, between it and its own 30, where nothing stands
    # under the board - its link a stub (a pad round the 30 to a band would cross every gap's other users)
    wired = {pl[0] for pl in m.PLUG.values() if pl and pl[0]}
    sizes = {pl[0]: (m.CAV[c_].get("contact") or "").strip() for c_, pl in m.PLUG.items() if pl and pl[0]}
    for row in BOX.RELAY_ROWS:
        for k in row:
            net = m.RELAYS[k][3]
            if net not in wired or net in pads or any(t[0] == net for t in tracks):
                continue
            kx, ky = c(k)
            yp = ky + (RELAY_87 + RELAY_30) / 2
            pads[net] = (kx, None, yp)
            tracks.append((net, [(kx, ky + RELAY_87), (kx, yp)], min(pair_width(15.0), LAP[sizes[net]][0]), "B"))
    return {"tracks": tracks, "pads": pads, "reserve": reserve}


def links():
    """{end: (x, y, w, l, net, band)} - the soldered links' board ends under the board (D-782), J8's pads, numbered by
    net - 1 the always-hot bus, 2 the feed - so the wires between them read as joined (KiCad's duplicate pad numbers as
    jumpers). The bus: F30's output (in MB, past the post under its end; a pair, two wires) to the second row's bus
    inputs and to the first row's, each pad inside its row between its input and output pins, under its first fuse. The feed: J4's stud (a lug stacked under the pigtail's) to F30's input (in M3 under it) and
    to the blade fuses' strip (AU, between the last two blade fuses' feed pins, a pair: J4's own copper feeds the
    rest from the other end). w along x, l along y."""
    b = bands()
    fx, fy = board(FACE["F30"][1], FACE["F30"][2])
    w10, l10 = LINK["10"]
    w2, l2 = LINK["10x2"]
    post = posts()[1]
    feeds = sorted(board(FACE[f][1], FACE[f][2])[0] - PINS["ato"]["1"][0] for f in BOX.ATOS)   # the pins 1, turned
    r1, r2 = sorted(set(board(0, v[2])[1] for v in FACE.values() if v[0] == "mini"))[:2]      # the first rows' centres
    return {
        "bus_f30": (max(fx + PINS["maxi"]["2"][0], post[0] + POST_KEEP + 0.3 + w2 / 2), (b["MB"][0] + b["MB"][1]) / 2,
                    w2, l2, "BUS_AH", "MB"),
        "bus_row2": (b["M1"][2] + l10 / 2, r2, l10, w10, "BUS_AH", None),
        "bus_row1": (b["M1"][2] + l10 / 2, r1, l10, w10, "BUS_AH", None),
        "feed_f30": (fx + PINS["maxi"]["1"][0], (b["MB"][0] + b["MB"][1]) / 2, w10, l10, "FEED", "MB"),
        "feed_strip": ((feeds[-2] + feeds[-1]) / 2, (b["AU"][0] + b["AU"][1]) / 2, w2, min(l2, b["AU"][1] - b["AU"][0] - 0.2),   # between the last two blade fuses, however many (two since D-815)
                       "FEED", "AU"),
    }


def _anchor(net, parts):
    """Where a net's lap pad wants to be: among the face parts' pins it reaches, the best ranked - a mini's output, then
    a relay's contact, then a fuse's input, a relay's coil last - and the middle of those when several rank alike;
    None when it reaches none."""
    best, at = None, []
    for ref, p in parts.items():
        if ref not in FACE:
            continue
        kind, x, y, _r = FACE[ref]
        for pin, n in p["nets"].items():
            if n != net or kind not in PINS or pin not in PINS[kind]:
                continue
            dx, dy = PINS[kind][pin]
            bx, by = board(x + dx, y + dy)
            rank = (0 if (kind == "mini" and pin == "2") else 3 if (kind == "relay" and pin in ("85", "86"))
                    else 1 if kind == "relay" else 2)
            if best is None or rank < best:
                best, at = rank, []
            if rank == best:
                at.append((bx, by))
    if not at:
        return None
    return (sum(x for x, _y in at) / len(at), sum(y for _x, y in at) / len(at))


def _pack(items, x0, x1, reserved):
    """Set each (key, width, pitch, want) in a band left to right, as near its wanted x as the others and the reserved
    spans allow, then back from the end so the last slide into the room the first left; returns {key: x}."""
    items = sorted(items, key=lambda it: (it[3] if it[3] is not None else x0, it[0]))
    pos, cur, prev_gap = {}, x0, 0.0
    for key, w, pitch, want in items:
        x = max(cur + max(prev_gap, pitch - w) + w / 2 if pos else x0 + w / 2, want if want is not None else x0)
        moved = True
        while moved:
            moved = False
            for (r0, r1) in reserved:
                if x + w / 2 > r0 + 1e-6 and x - w / 2 < r1 - 1e-6:
                    x, moved = r1 + w / 2, True
        pos[key] = x
        cur, prev_gap = x + w / 2, pitch - w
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
        raise OverflowError
    return pos


def lap_pads(parts=None, plug=None, cav=None):
    """{cavity: (x, y, w, l, size, band)} - every DP-FRB cavity's lap pad under the board (size 4 is plugged, D-765); w is
    its size along x, l along y. A band running crosswise ("x") lays its pads with their length along x."""
    if parts is None:
        bp = _load("frb_board_parts")
        parts, plug, cav = bp.PARTS, bp.PLUG, bp.CAV
    b = {k: v for k, v in bands().items() if k != "AU"}        # AU is the feed's strip (D-782)
    reserved = {k: [] for k in b}
    for (x, y, w, l, _n, k) in links().values():            # the links' pads hold their spans
        if k in reserved:
            along = w if b[k][4] == "y" else w
            reserved[k].append((x - along / 2 - CLEAR, x + along / 2 + CLEAR))
    keep = [(x, y, POST_KEEP + 0.3) for (x, y, _d) in holes()] + [(x, y, POST_KEEP + 0.3) for (x, y) in posts()]
    for (x, y, r) in keep:                                  # the chord each fixing's keep cuts from a band
        for k, (y0, y1, _x0, _x1, _o) in b.items():
            if y0 - r < y < y1 + r:
                dy = 0.0 if y0 <= y <= y1 else min(abs(y - y0), abs(y - y1))
                half = math.sqrt(max(r * r - dy * dy, 0.0))
                reserved[k].append((x - half, x + half))
    jx, jy = board(FACE["J7"][1], FACE["J7"][2])           # J7's escape vias, either side of it (frb_board_route.J7_ESC)
    for k, (y0, y1, _x0, _x1, _o) in b.items():            # where a hole centred in the band would meet them
        yc = (y0 + y1) / 2
        if any(abs(yc - (jy + dy)) < 2.8 + 0.2 + 0.3 for dy in (-3.2, 3.2)):
            reserved[k].append((jx - 2.5, jx + 2.5))
    ux, uy = service_spot()                                 # U2's body under the board, its pins' row through the strip
    for k, (y0, y1, _x0, _x1, _o) in b.items():
        if y0 < uy + R78E[1] and y1 > uy - R78E[1]:
            reserved[k].append((ux - R78E[0] / 2 - 0.5, ux + R78E[0] / 2 + 0.5))
    plan = power_plan()
    fixed = {}
    for k, spans in plan["reserve"].items():               # the power's copper and the holes the plan places
        if k in reserved:
            reserved[k].extend(spans)
    want = []
    for c, r in sorted(cav.items()):
        size = (r.get("contact") or "").strip()
        if size not in LAP or r.get("state") == "PLUG":     # a plugged spare carries no wire: no pad (D-783)
            continue
        net = plug[c][0] if c in plug else None
        a = _anchor(net, parts) if net and net != "GND" else None
        if net in plan["pads"]:                            # a pad the plan places itself, its span kept from the rest
            at = plan["pads"][net]
            hx, hb = at[0], at[1]
            if hb is None:                                 # inside a row of minis, lying along it
                fixed[c] = (hx, at[2], size, None)
                continue
            fixed[c] = (hx, (b[hb][0] + b[hb][1]) / 2, size, hb)
            along = LAP[size][1] if b[hb][4] == "x" else LAP[size][0]
            reserved[hb].append((hx - along / 2 - CLEAR, hx + along / 2 + CLEAR))
            continue
        want.append((c, size, a, net))

    anchors = {c: a for c, s, a, n in want}

    def dims(s, o, c=None):                                # (along the band, across it, pitch along it)
        w, l, p = LAP[s]
        return (l, w, l + 0.6) if o == "x" else (w, l, p)

    def cost(k, a):
        y0, y1, x0, x1, _o = b[k]
        ax, ay = a
        dy = 0.0 if y0 <= ay <= y1 else min(abs(ay - y0), abs(ay - y1))
        dx = 0.0 if x0 <= ax <= x1 else min(abs(ax - x0), abs(ax - x1))
        return dy + dx

    def slip(k, items):
        """How far the band's packing sets its anchored pads from their pins at most (mm), None if they overflow it."""
        y0, y1, x0, x1, o = b[k]
        if any(dims(s, o, _c)[1] > y1 - y0 + 1e-6 for (_c, s) in items):
            return None
        try:                                               # packed as it finally will be: each by its pin, the rest
            pos = _pack([(c, dims(s, o, c)[0], dims(s, o, c)[2], anchors[c][0] if anchors[c] else x1) for (c, s) in items],
                        x0, x1, reserved[k])               # from the far end
        except OverflowError:
            return None
        return max([abs(pos[c] - min(max(anchors[c][0], x0 + dims(s, o, c)[0] / 2), x1 - dims(s, o, c)[0] / 2))
                    for (c, s) in items if anchors[c]] + [0.0])     # from the nearest the band lets it be

    def fits(k, items):
        """The band holds them, and a pad joining it sets no anchored pad further from its pin than SLIP or than
        the band already did."""
        after = slip(k, items)
        return after is not None and after <= max(SLIP, slip(k, items[:-1]) or 0.0) + 1e-6

    placed = {k: [] for k in b}
    # the anchored first, each band packed by its pins (a fuse's or a relay's own pad by its pin, none further than SLIP
    # where the band allows)
    for c, size, a, net in sorted((t for t in want if t[2] is not None), key=lambda t: t[0]):
        for k in sorted(b, key=lambda k: cost(k, a)):
            if fits(k, placed[k] + [(c, size)]):
                placed[k].append((c, size))
                break
        else:                                              # none within SLIP: the band it moves the others least in
            room = sorted(r for r in ((slip(k, placed[k] + [(c, size)]), cost(k, a), k) for k in b) if r[0] is not None)
            if not room:
                raise ValueError("DP-FRB %d's pad finds no band with room" % c)
            placed[room[0][2]].append((c, size))
    out, taken = {}, {}
    for c, (x, y, size, hb) in fixed.items():              # the plan's own pads, where its copper meets them
        along, across, _p = dims(size, b[hb][4] if hb else "x")
        out[c] = (x, y, along, across, size, hb)
    for k, items in placed.items():
        y0, y1, x0, x1, o = b[k]
        pos = _pack([(c, dims(s, o, c)[0], dims(s, o, c)[2], anchors[c][0]) for (c, s) in items], x0, x1, reserved[k])
        taken[k] = list(reserved[k])
        for c, s in items:
            along, across, p = dims(s, o, c)
            out[c] = (pos[c], (y0 + y1) / 2, along, across, s, k)
            taken[k].append((pos[c] - along / 2 - (p - along), pos[c] + along / 2 + (p - along)))
    # then the electronics' lines, GND and the spares into the gaps the anchored left, never moving one: the band nearest
    # the electronics (ELECTRONICS) first, the bands among the minis last
    home = ELECTRONICS                                     # nearest the electronics first; among the minis last
    for c, size, _a, net in sorted((t for t in want if t[2] is None), key=lambda t: (t[3] is None, t[0])):
        for k in sorted(b, key=lambda k: (k in ("M1", "M2", "M3", "MB"), cost(k, home))):
            y0, y1, x0, x1, o = b[k]
            along, across, p = dims(size, o, c)
            if across > y1 - y0 + 1e-6:
                continue
            spans = sorted(taken[k])
            free, at = [], x0
            for (r0, r1) in spans + [(x1, x1)]:             # a span past the band's end (a hole's chord) ends it
                r0 = min(r0, x1)
                if r0 - at >= along - 1e-6:
                    free.append((at, r0))
                at = max(at, r1)
                if at >= x1:
                    break
            if free:
                g0, g1 = free[-1]
                x = g1 - along / 2
                out[c] = (x, (y0 + y1) / 2, along, across, size, k)
                taken[k].append((x - along / 2 - (p - along), x + along / 2 + (p - along)))
                break
        else:
            raise ValueError("DP-FRB %d's pad finds no gap" % c)
    return out


if __name__ == "__main__":
    print("board %.1f x %.1f, EDGE %.1f" % (W, H, EDGE))
    for k, v in bands().items():
        print("band %-3s y %.2f..%.2f (%.2f) x %.1f..%.1f %s" % (k, v[0], v[1], v[1] - v[0], v[2], v[3], v[4]))
    print("holes", [(round(x, 1), round(y, 1)) for x, y, _d in holes()])
    print("posts", [(round(x, 1), round(y, 1)) for x, y in posts()])
    print("terminals", {k: (round(x, 1), round(y, 1)) for k, (x, y) in terminals().items()})
    pads = lap_pads()
    from collections import Counter
    print("lap pads", len(pads), dict(Counter(v[5] for v in pads.values())))
    for k in bands():
        row = sorted((v[0], c) for c, v in pads.items() if v[5] == k)
        print(k, " ".join("%d@%.0f" % (c, x) for x, c in row))

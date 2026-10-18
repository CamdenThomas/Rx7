"""lines/params.py - the brake pipes and hoses, the parking brake lever and cables, the 12A's fuel line (03-cad B01).

Pure python: read by the build (FreeCAD) and by export_scene. Every end is another assembly's point, read
from its params (one home): the master cylinder (bay), the calipers and drums (corner, through chassis'
hard points), the axle (chassis), the seats (cabin), the tank and pump (fuel), the carburettor
(powertrain). The routes between them are guesses - along the firewall, the inner sills and the axle
tube - until the strip shows them. NOTHING is measured on the car (R11). CAR_FRAME.

Record: 00-CAR parts PT568 (proportioning valve), PT569 (front hoses), PT570 (rear hose), PT571-PT577
(pipes), PT578 (parking brake lever), PT584-PT586 (cables), PT176 / PT177 (the 12A's steel fuel main and
return pipes); specs SP-954 / SP-955 (the 12A car's feed 8 mm, return 6 mm).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from partlib import Dim, Params, part  # noqa: E402
from bay.params import params as bay_params  # noqa: E402
from chassis.params import params as chassis_params  # noqa: E402
from cabin.params import params as cabin_params  # noqa: E402
from fuel.params import params as fuel_params, tank_box  # noqa: E402
from powertrain.params import params as pt_params, stack  # noqa: E402


def params(dt):
    P = Params()
    Bay, C, Cab, F, PT = bay_params(dt), chassis_params(dt), cabin_params(dt), fuel_params(dt), pt_params(dt)

    def take(key, src, sname, skey, parts, label, delta=0.0):
        b = src[skey]
        P[key] = Dim(round(b.value + delta, 2), b.how if not delta else "derived", "%s %s (%s)" % (sname, skey, b.source), b.note, parts, label)

    def d(key, value, how, source, note, parts, label):
        P[key] = Dim(round(value, 2), how, source, note, parts, label)

    take("firewall_y", Bay, "bay", "firewall_y", ["PT571", "PT572", "PT573"], "firewall, lengthwise")
    take("booster_l", Bay, "bay", "booster_l", ["PT571"], "brake booster length")
    take("booster_z", Bay, "bay", "booster_z", ["PT571"], "brake booster axis height")
    take("strut_half", Bay, "bay", "strut_half", ["PT571"], "strut tower centre, across")
    take("track_f_half", C, "chassis", "track_f_half", ["PT569", "PT572", "PT573"], "front wheel centre, across")
    take("track_r_half", C, "chassis", "track_r_half", ["PT576", "PT577"], "rear wheel centre, across")
    take("axle_y", C, "chassis", "axle_y", ["PT570", "PT576", "PT577", "PT585", "PT586"], "rear axle, lengthwise")
    take("wheel_z", C, "chassis", "wheel_z", ["PT569", "PT576"], "wheel centre height")
    take("h_point_y", Cab, "cabin", "h_point_y", ["PT578"], "hip point, lengthwise")
    take("floor_z", Cab, "cabin", "floor_z", ["PT578", "PT584"], "front floor top")
    take("tunnel_h", Cab, "cabin", "tunnel_h", ["PT578"], "tunnel height")
    take("capacity", F, "fuel", "capacity", ["PT176"], "fuel tank capacity (L)")
    take("shaft_z", PT, "powertrain", "shaft_z", ["PT176", "PT177"], "eccentric shaft height")
    d("pipe_d", 4.76, "catalogue", "3/16 in brake pipe (the trade size for this era; confirm on the car)", "", ["PT571", "PT572", "PT573", "PT574", "PT575", "PT576", "PT577"], "brake pipe diameter")
    d("hose_d", 10.0, "guess", "", "", ["PT569", "PT570"], "brake hose diameter")
    d("cable_d", 6.0, "guess", "", "the parking brake cables' outer", ["PT584", "PT585", "PT586"], "parking brake cable diameter")
    d("fuel_d", 8.0, "factory", "SP-954 (feed line 8 mm, the 12A car)", "", ["PT176"], "fuel feed line diameter")
    d("return_d", 6.0, "factory", "SP-955 (return line 6 mm, the 12A car)", "", ["PT177"], "fuel return line diameter")
    d("under_z", 175.0, "guess", "", "the underbody runs' height (under the floor, in its channels)", ["PT574", "PT575", "PT584", "PT176", "PT177"], "underbody line height")
    d("sill_run_x", 560.0, "guess", "", "the rear brake pipe and the fuel line along the inner sills", ["PT574", "PT176", "PT177"], "underbody run, across")
    P._F, P._PT = F, PT
    return P


def parts(P):
    conf = "every route: the ends are other assemblies' points, the paths guesses (R11)"
    out = []

    def add(pid, record, name, origin, dims, system="brakes", mate=None, colour="steel", zone="underbody", side=None, note=""):
        out.append(part(pid, record, name=name, kind="part", origin=origin, made_from="guess", source="lines/params.py",
                        place_from="the car's frame (lines/params.py)", dims=dims, mate=mate, colour=colour, zone=zone, side=side,
                        system=system, origin_note="the line's first point in the car's frame; its glb is built there",
                        confirm_text=conf, note=note))

    def m(to, apart, kind="clipped"):
        return {"to": to, "kind": kind, "fasteners": [], "apart": tuple(apart), "offset": ""}

    pts = routes(P)
    for pid, rec, nm, sys_, zone, side, col in (
            ("PT568", "PT568", "Brake pipe valve (proportioning valve)", "brakes", "engine_bay", None, "hub"),
            ("PT571", "PT571", "Brake pipe, master cylinder to the valve", "brakes", "engine_bay", None, "steel"),
            ("PT573", "PT573", "Brake pipe, front left", "brakes", "engine_bay", "L", "steel"),
            ("PT572", "PT572", "Brake pipe, front right", "brakes", "engine_bay", "R", "steel"),
            ("PT569-L", "PT569", "Front flexible brake hose, left", "brakes", "corners", "L", "tyre"),
            ("PT569-R", "PT569", "Front flexible brake hose, right", "brakes", "corners", "R", "tyre"),
            ("PT574", "PT574", "Brake pipe, rear (along the floor)", "brakes", "underbody", None, "steel"),
            ("PT570", "PT570", "Rear flexible brake hose", "brakes", "underbody", None, "tyre"),
            ("PT576", "PT576", "Brake pipe, rear axle left", "brakes", "underbody", "L", "steel"),
            ("PT577", "PT577", "Brake pipe, rear axle right", "brakes", "underbody", "R", "steel"),
            ("PT578", "PT578", "Parking brake lever", "brakes", "dash", None, "tyre"),
            ("PT584", "PT584", "Parking brake front cable", "brakes", "underbody", None, "rail"),
            ("PT585", "PT585", "Parking brake rear cable, right", "brakes", "underbody", "R", "rail"),
            ("PT586", "PT586", "Parking brake rear cable, left", "brakes", "underbody", "L", "rail"),
            ("PT176", "PT176", "Fuel main pipe (steel, tank to engine)", "fuel", "underbody", None, "nut"),
            ("PT177", "PT177", "Fuel return pipe (steel)", "fuel", "underbody", None, "nut"),
            ("PT178", "PT178", "Evaporation pipe (steel, tank to the canister)", "fuel", "underbody", None, "nut")):
        add(pid, rec, nm, pts[pid][0], [k for k in P if k in ("pipe_d", "hose_d", "cable_d", "fuel_d", "return_d", "under_z", "sill_run_x", "firewall_y",
                                                              "axle_y", "track_f_half", "track_r_half", "h_point_y")],
            system=sys_, mate=m("PT704", (0, 0, -60)), colour=col, zone=zone, side=side)
    return out


def routes(P):
    """{part id: [points]} - every line's path in the car's frame."""
    fw, mcz = P.v("firewall_y"), P.v("booster_z")
    bx = -(P.v("strut_half") - 60)
    mc = (bx, fw + P.v("booster_l") + 60, mcz)
    valve = (bx - 70, fw + 60, mcz - 120)
    tf = P.v("track_f_half")
    cal = lambda s: (s * (tf - 130), -80.0, P.v("wheel_z") + 40)         # the caliper's inlet, behind the hub
    hose_top = lambda s: (s * (tf - 240), -60.0, P.v("wheel_z") + 260)   # where the pipe meets the hose, on the strut tower
    uz, sx, ay = P.v("under_z"), P.v("sill_run_x"), P.v("axle_y")
    rear_hose_top = (0.0, ay + 260, P.v("wheel_z") + 150)
    tee = (0.0, ay + 40, P.v("wheel_z") + 45)
    tr = P.v("track_r_half")
    hy, fz = P.v("h_point_y"), P.v("floor_z")
    lever = (0.0, hy + 160, fz + P.v("tunnel_h") + 40)
    equal = (0.0, hy - 300, uz - 10)
    F, PT = P._F, P._PT
    yf, yr, zb, zt = tank_box(F)
    st, _ = stack(PT)
    yb = {nm: (a, b) for nm, a, b in st}
    carb = (-40.0, (yb["intermediate housing"][0] + yb["intermediate housing"][1]) / 2, P.v("shaft_z") + 160)
    pump = (520.0, yf + 180, zb + 30)
    return {
        "PT568": [valve, (valve[0], valve[1] + 40, valve[2])],
        "PT571": [mc, (mc[0], valve[1] + 40, mc[2]), valve],
        "PT573": [valve, (-(P.v("strut_half") - 20), fw + 80, mcz - 60), hose_top(-1)],
        "PT572": [valve, (valve[0], fw + 20, mcz - 160), (P.v("strut_half") - 20, fw + 20, mcz - 160), hose_top(1)],
        "PT569-L": [hose_top(-1), (-(tf - 200), -70.0, P.v("wheel_z") + 150), cal(-1)],
        "PT569-R": [hose_top(1), ((tf - 200), -70.0, P.v("wheel_z") + 150), cal(1)],
        "PT574": [valve, (bx - 60, fw - 60, uz + 40), (-sx, fw - 200, uz), (-sx, ay + 500, uz), (-150.0, ay + 300, uz + 40), rear_hose_top],
        "PT570": [rear_hose_top, (0.0, ay + 150, P.v("wheel_z") + 110), tee],
        "PT576": [tee, (-tr + 120, ay + 40, P.v("wheel_z") + 45), (-tr + 80, ay + 20, P.v("wheel_z") + 60)],
        "PT577": [tee, (tr - 120, ay + 40, P.v("wheel_z") + 45), (tr - 80, ay + 20, P.v("wheel_z") + 60)],
        "PT578": [lever, (0.0, lever[1] - 260, lever[2] + 70)],
        "PT584": [lever, (0.0, lever[1] - 60, uz + 20), equal],
        "PT585": [equal, (300.0, ay + 300, uz + 30), (tr - 100, ay - 40, P.v("wheel_z") - 60)],
        "PT586": [equal, (-300.0, ay + 300, uz + 30), (-tr + 100, ay - 40, P.v("wheel_z") - 60)],
        "PT176": [pump, (sx, yf + 400, uz), (sx, fw - 200, uz), (sx - 60, fw + 100, uz + 150), (200.0, carb[1], carb[2] - 40), carb],
        "PT178": [(0.0, yf + 20, zt - 10), (sx + 20, yf + 380, uz), (sx + 20, fw - 200, uz), (-520.0, 300.0, 330.0)],
        "PT177": [(carb[0] + 30, carb[1] - 40, carb[2]), (230.0, carb[1] - 40, carb[2] - 40), (sx - 80, fw + 100, uz + 150),
                  (sx - 20, fw - 200, uz), (sx - 20, yf + 400, uz), (pump[0] - 40, yf + 60, zt - 20)],
    }

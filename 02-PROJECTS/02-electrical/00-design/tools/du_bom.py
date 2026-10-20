#!/usr/bin/env python3
"""du_bom.py - the DU carrier's fab BOM at revision B (Y121; D-743, D-744, D-745): display-unit/data/du-carrier-revB-bom.csv.

Owns no fact. The fitted parts come from display-unit/data/du_carrier_parts.py (what the sheet is drawn from), grouped
by value and footprint. A group's maker part number is, in order: the revision A BOM's for the same value and
footprint (the bench order's parts, Y37 / D-549); the one this file names for a part the DU plan chose (MPN below); a
standard passive (cu_bom.passive); else a `class:` line for the cart to fill. The modules and the sockets they sit in,
which the sheet draws as one footprint, are listed after (MODULES). `record_part` is the parts row the group buys for.

    python3 du_bom.py            writes the BOM and prints its lines and the classes still unnamed
"""
import csv
import importlib.util
import os
import sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS)
from cu_bom import passive  # noqa: E402

DESIGN = os.path.dirname(TOOLS)
DATA = os.path.join(DESIGN, "display-unit", "data")
BOARD, REV, BOARD_PART = "du-carrier", "B", "P103"

# the parts the DU plan chose (Y115-Y121), by value as the part list writes it
MPN = {
    "DP-ICU-B inside - Micro-Fit 3.0 43045-1212 vertical": ("0430451212", "P283"),
    "DP-ICU-C inside - Micro-Fit 3.0 43045-1212 vertical": ("0430451212", "P283"),
    "the kit's 12 V - Micro-Fit 3.0 43045-0212 vertical": ("0430450212", "P283"),
    "5 V to the HDMI bridge's J3 - JST XH B2B-XH-A": ("B2B-XH-A(LF)(SN)", "P103"),
    "to the kit's backlight driver - ADJ, EN, GND (JST XH B3B-XH-A)": ("B3B-XH-A(LF)(SN)", "P103"),
    "to the ME817EV's CN8 - 2x8 box header, a 16-way ribbon (JP1 2-3 on the ME817EV: 5 V from here)": ("302-S161", "P176"),
    "SQD50P06 class, >= 60 V - reverse protection": ("SQD50P06-15L_GE3", "P107"),
    "DMG3415U class P-FET, SOT-23 - confirm": ("DMG3415U-7", "P169"),
    # the jumpers' two-pin headers, cut from one 40-way strip (revision A's line)
    "J3  FITTED": ("PRPC040SAAN-RC (cut to 2)", "P169"), "J7  NOT FITTED": ("PRPC040SAAN-RC (cut to 2)", "P169"),
    "J8A  open collector": ("PRPC040SAAN-RC (cut to 2)", "P169"), "J8B  push-pull": ("PRPC040SAAN-RC (cut to 2)", "P169"),
    # the module footprints: the module and its sockets are MODULES' lines
    "Teensy 4.1 socket - 2 x 24 female headers (D-259)": ("no part here: the module and its sockets below", "P142"),
    "XIAO ESP32C3 2x7 socket (Seeed, S-490)": ("no part here: the module and its sockets below", "P116"),
    "Adafruit 4517 LSM6DSOX+LIS3MDL (LSM6DSO class, P109 - confirm the board bought)": ("no part here: the module and its sockets below", "P109"),
}
# what the sheet draws as one footprint: the modules and the sockets they plug into (revision A's lines, kept)
MODULES = [
    ("J5 (module)", 1, "Teensy 4.1", "", "Teensy 4.1 with pins", "P142"),
    ("J5 (sockets)", 1, "Teensy 4.1 low-profile socket kit (short male headers, 3.5 mm female sockets; D-746)", "",
     "Protosupplies Teensy 4.1 low-profile kit", "P110"),
    ("U8 (module)", 1, "XIAO ESP32C3", "", "113991054", "P116"),
    ("U8 (sockets)", 2, "1x7 low-profile female strips, 3.5 mm (D-746)", "", "class: low-profile 0.1 in female strip 1x7, 3.5 mm - confirm", "P176"),
    ("U7 (module)", 1, "Adafruit 4517 LSM6DSOX+LIS3MDL", "", "4517", "P109"),
    ("U7 (sockets)", 1, "1x6 + 1x5 low-profile female strips, 3.5 mm (D-746)", "", "class: low-profile 0.1 in female strips 1x6 + 1x5, 3.5 mm - confirm", "P176"),
    ("JP2, JP8A1 | JP8B1", 2, "jumper shunts (JP2 fitted; one of J8A / J8B as the sensor needs, never both)", "", "QPC02SXGN-RC", "P169"),
]


def load():
    spec = importlib.util.spec_from_file_location("p", os.path.join(DATA, "du_carrier_parts.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.PARTS


def rev_a():
    out = {}
    for r in csv.DictReader(open(os.path.join(DATA, BOARD + "-revA-bom.csv"), newline="", encoding="utf-8")):
        for v in r["value"].split(" / "):
            if r["mpn"] and r["mpn"] != "-":
                out[(v.strip(), r["footprint"])] = (r["mpn"], r["supplier"], r["record_part"].split(" ")[0])
    return out


def main():
    old = rev_a()
    groups = {}
    for ref, p in load().items():
        if p.get("dnp"):
            continue
        groups.setdefault((p["value"], p["fp"]), []).append(ref)
    rows, unnamed = [], []
    for (value, fp), refs in sorted(groups.items(), key=lambda kv: (kv[1][0].rstrip("0123456789"), kv[0][0])):
        refs.sort(key=lambda r: (r.rstrip("0123456789"), int("".join(c for c in r if c.isdigit()) or 0)))
        mpn, supplier, part = "", "Digi-Key", BOARD_PART
        if value in MPN:
            mpn, part = MPN[value]
        elif (value.split("  ")[0].strip(), fp) in old:
            mpn, supplier, part = old[(value.split("  ")[0].strip(), fp)]
        if not mpn:
            mpn = passive(value, fp)
        if not mpn:
            mpn = "class: %s, %s" % (value, fp.split(":")[-1])
            unnamed.append(mpn)
        rows.append({"refs": ",".join(refs), "qty": len(refs), "value": value, "footprint": fp, "mpn": mpn,
                     "supplier": supplier, "supplier_pn": "", "record_part": part, "status": "confirm"})
    for refs, qty, value, fp, mpn, part in MODULES:
        rows.append({"refs": refs, "qty": qty, "value": value, "footprint": fp, "mpn": mpn, "supplier": "Digi-Key",
                     "supplier_pn": "", "record_part": part, "status": "confirm"})
    out = os.path.join(DATA, "%s-rev%s-bom.csv" % (BOARD, REV))
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print("%s: %d lines, %d parts; %d still a class: %s" % (os.path.relpath(out, DESIGN), len(rows), sum(r["qty"] for r in rows),
                                                           len(unnamed), "; ".join(unnamed)))
    return 0


if __name__ == "__main__":
    sys.exit(main())

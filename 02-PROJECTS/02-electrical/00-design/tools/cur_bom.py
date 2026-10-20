#!/usr/bin/env python3
"""cur_bom.py - the CUR board's fab BOM (Y112): control-unit-remote/data/cur-board-revB-bom.csv, the cart's lines.

Owns no fact. The fitted parts come from control-unit-remote/data/cur_board_parts.py (what the sheet is drawn from),
grouped by the maker's part each one is: the switches, the encoder, the chips and the LEDs by the CUR's parts rounds
(D-722, D-752, D-754, D-759; 00-CAR SP-8273, SP-8284 to SP-8293), the passives as the CU's BOMs buy them (cu_bom.py).
`record_part` is the parts row the line buys for; `status` is confirm where the maker's full number is not settled.

    python3 cur_bom.py          writes the BOM and prints its lines
"""
import csv
import importlib.util
import os
import sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
DESIGN = os.path.dirname(TOOLS)
DATA = os.path.join(DESIGN, "control-unit", "control-unit-remote", "data")
OUT = os.path.join(DATA, "cur-board-revB-bom.csv")

# ref prefix or ref -> (maker part number, supplier, record part, status)
BY_REF = {
    "SW3": ("TL2230OAF140", "Digi-Key", "P204", "chosen"), "SW4": ("TL2230OAF140", "Digi-Key", "P204", "chosen"),
    "SW5": ("TL2230EEF140", "Digi-Key", "P226", "chosen"),
    "SW1": ("TLL62AW (packing letter confirm)", "Digi-Key", "P199", "confirm"),
    "SW2": ("TLL62AW (packing letter confirm)", "Digi-Key", "P199", "confirm"),
    "SW6": ("SKRHABE010", "Digi-Key", "P156", "chosen"),
    "ENC1": ("EC09E1524417", "Mouser", "P219", "chosen"),
    "U1": ("IS31FL3218-QFLS2-TR", "Digi-Key", "P199", "chosen"),
    "U2": ("PCA9555PW,118", "Digi-Key", "P250", "chosen"),
    "U3": ("AP2112K-3.3TRG1", "Digi-Key", "P250", "chosen"),
    "U4": ("TPD2E2U06DCKR", "Digi-Key", "P199", "chosen"), "U5": ("TPD2E2U06DCKR", "Digi-Key", "P199", "chosen"),
}
BY_VALUE = {                       # the passives: the CU's own lines (cu_bom.py, cu-face-board-revC-bom.csv)
    ("1uF", "Capacitor_SMD:C_0603_1608Metric"): "CL10A105KB8NNNC",
    ("100nF", "Capacitor_SMD:C_0603_1608Metric"): "CL10B104KB8NNNC",
    ("10uF 16V X7R", "Capacitor_SMD:C_0805_2012Metric"): "CL21B106KOQNNNE",
    ("10k", "Resistor_SMD:R_0603_1608Metric"): "RC0603FR-0710KL",
    ("100k", "Resistor_SMD:R_0603_1608Metric"): "RC0603FR-07100KL",
    ("18k", "Resistor_SMD:R_0603_1608Metric"): "RC0603FR-0718KL",
    ("33k", "Resistor_SMD:R_0603_1608Metric"): "RC0603FR-0733KL",
    ("4.7k", "Resistor_SMD:R_0603_1608Metric"): "RC0603FR-074K7L",
    ("47k", "Resistor_SMD:R_0603_1608Metric"): "RC0603FR-0747KL",
}


def main():
    spec = importlib.util.spec_from_file_location("cur_board_parts", os.path.join(DATA, "cur_board_parts.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    groups = {}
    for ref, p in sorted(m.PARTS.items()):
        if ref == "J1":                               # the pigtail's pads: no part, the wires are P200
            continue
        if ref in BY_REF:
            mpn, sup, rec, st = BY_REF[ref]
        elif ref.startswith("LED"):
            mpn = "APT1608SURCK" if "SURCK" in p["value"] else "APT1608LZGCK"
            sup, rec, st = "Digi-Key", "P274", "chosen"
        else:
            mpn = BY_VALUE.get((p["value"], p["fp"]))
            if mpn is None:
                print("no maker part for %s (%s, %s)" % (ref, p["value"], p["fp"]))
                return 1
            sup, rec, st = "Digi-Key", "P199", "chosen"
        g = groups.setdefault((mpn, p["fp"]), dict(refs=[], value=p["value"], sup=sup, rec=rec, st=st))
        g["refs"].append(ref)
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["refs", "qty", "value", "footprint", "mpn", "supplier", "supplier_pn", "record_part", "status"])
        for (mpn, fp), g in sorted(groups.items(), key=lambda kv: kv[1]["refs"][0]):
            w.writerow([",".join(g["refs"]), len(g["refs"]), g["value"], fp, mpn, g["sup"], "", g["rec"], g["st"]])
            print("%-22s %2d  %s" % (",".join(g["refs"]), len(g["refs"]), mpn))
    print("wrote", os.path.relpath(OUT, DESIGN))
    return 0


if __name__ == "__main__":
    sys.exit(main())

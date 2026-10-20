#!/usr/bin/env python3
"""cu_bom.py - the CU's three fab BOMs (Y102, Y143): control-unit/data/<board>-rev<REV>-bom.csv, the carrier at B, the
face board and the pocket strip at C.

Owns no fact. Each board's fitted parts come from its part list (control-unit/data/cu_*_parts.py - what its sheet is
drawn from), grouped by value and footprint. A group's maker part number is, in order: the revision A BOM's for the
same value and footprint (the bench order's parts, Y42 / D-549); the one this file names for a part the CU plan chose
(MPN below - each from its parts row or its 00-CAR spec); else a `class:` line for the cart to fill, status confirm.
`record_part` is the parts row the group buys for.

    python3 cu_bom.py            writes the three BOMs, prints each one's lines and the classes still unnamed
"""
import csv
import importlib.util
import os
import sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
DESIGN = os.path.dirname(TOOLS)
DATA = os.path.join(DESIGN, "control-unit", "data")

# The parts the CU plan chose (Y97-Y102), by value as the part lists write it
MPN = {
    "BTS7008-2EPA": ("BTS70082EPAXUMA1", "P278"),
    "P82B715": ("P82B715TD,118", "P170"),
    "TPD2E2U06DCKR": ("TPD2E2U06DCKR", "P279"),
    "SMAJ24A": ("SMAJ24A", "P279"),
    "USB-C front - GCT USB4120-03-C": ("USB4120-03-C", "P279"),
    "USB-C back - GCT USB4105-GF-A": ("USB4105-GF-A", "P279"),
    "face ribbon 26-way 0.5 mm FFC - Hirose FH12-26S-0.5SH": ("FH12-26S-0.5SH(55)", "P157"),
    "ER-TFT1.47A1-1 flex, 8-pin 0.5 mm ZIF": ("FH12-8S-0.5SH(55)", "P201"),
    "DP-DCU-A  Micro-Fit 43045-2400": ("0430452400", "P276"),
    "DP-DCU-B  Micro-Fit 43045-2400": ("0430452400", "P276"),
    "comfort feeds  Mini-Fit Jr 5569-04A1": ("0039301040", "P276"),
    "Teensy 4.1 low-profile socket kit (P277)": ("Protosupplies Teensy 4.1 low-profile kit", "P277"),
    "IS31FL3236A-TQLS4": ("IS31FL3236A-TQLS4-TR", "P192"),
    "1N4148W": ("1N4148W-7-F", "P155"),
    "SQ2361ES": ("SQ2361ES-T1_GE3", "P201"),
    "encoder - centre": ("PEC11R-4225F-S0024", "P271"),
    "encoder - driver seat": ("PEL12S-4225G-N2024", "P270"),
    "encoder - passenger seat": ("PEL12S-4225G-N2024", "P270"),
    "charger lead": ("B2B-XH-A(LF)(SN)", "P268"),
    # the bench order's parts for these values (tools/fab_bom.py MPN, revision A, by the same refs)
    "1u 25V  confirm": ("CL21B105KAFNNNE", "P170"), "4.7n  confirm": ("CL21B472KBANNNC", "P170"),
    "47p  confirm": ("CL21C470JBANNNC", "P170"), "B560C 60V 5A - confirm": ("B560C-13-F", "P170"),
    "B560C 60V 5A catch": ("B560C-13-F", "P170"), "SMAJ40A  confirm": ("SMAJ40A", "P170"),
    "PTC 0.5A hold 1206 - confirm": ("1206L050YR", "P170"), "6.8u  Isat >= 7 A - confirm": ("XAL7030-682MEC", "P170"),
    "glow lead from the face board": ("no part on this board: two 28 AWG wires to a JST SH plug, SHR-02V-S-B with SSH-003T-P0.2 contacts - confirm", "P279"),
    # the pockets' wire pads (D-738, D-740): copper on the board, no part; what is soldered to them is its own row
    "driver pocket strip - six wires": ("no part: six pads; six 28 AWG wires, about 15 mm, from the strip (P279)", "P279"),
    "passenger pocket strip - six wires": ("no part: six pads; six 28 AWG wires, about 15 mm, from the strip (P279)", "P279"),
    "driver pocket lead - soldered": ("no part: six pads; the stereo's USB-C cable soldered on (P267)", "P267"),
    "passenger pocket lead - soldered": ("no part: six pads; the PD charger's lead soldered on (P268)", "P268"),
    "six wires to the face board's end": ("no part: six pads; six 28 AWG wires to the face board (P279)", "P279"),
}
REV = {"cu-carrier": "B", "cu-face-board": "C", "cu-pocket-board": "C"}      # the boards' current fab revisions
PREFIX_PART = {"key - ": ("APEM TLL62 white-LED version - confirm (D-751)", "P272"), "APT1608CGCK": ("APT1608CGCK", "P192"),
               "driver USB-C pocket glow lead": ("SM02B-SRSS-TB(LF)(SN)", "P192"),
               "passenger USB-C pocket glow lead": ("SM02B-SRSS-TB(LF)(SN)", "P192")}
BOARD_PART = {"cu-carrier": "P170", "cu-face-board": "P192", "cu-pocket-board": "P279"}


# Passives the record does not name a maker for: Yageo RC thick-film 1 % and Samsung / Murata MLCCs in the footprint's
# size (a standard choice the cart may change; each is a value, not a design choice)
CAPS = {("100n", "0603"): "CL10B104KB8NNNC", ("100nF", "0603"): "CL10B104KB8NNNC", ("1u", "0603"): "CL10A105KB8NNNC",
        ("1uF", "0603"): "CL10A105KB8NNNC", ("100nF 50V", "0603"): "CL10B104KB8NNNC", ("10uF 16V X7R", "0805"): "CL21B106KOQNNNE",
        ("100n", "0805"): "CL21B104KBCNNNC", ("100n 100V", "0805"): "C0805C104K1RACTU", ("10n 100V", "0805"): "C0805C103K1RACTU",
        ("4.7n 50V C0G", "0805"): "CL21C472JBANNNC", ("68u 63V", "CP_Elec_8x10"): "EEE-FK1J680UP",
        ("4.7u 100V X7R", "1210"): "CGA6M3X7S2A475K200AB", ("100n 100V", "0805"): "C0805C104K1RACTU"}


def passive(value, fp):
    import re
    size = re.search(r"_(\d{4})_\d{4}Metric|(CP_Elec_8x10)", fp)
    size = (size.group(1) or size.group(2)) if size else ""
    if fp.startswith("Capacitor"):
        return CAPS.get((value.split("  ")[0].strip(), size), "")
    if fp.startswith("Resistor"):
        m = re.match(r"([\d.]+)([kKmMR]?)", value)
        if not m:
            return ""
        num, unit = m.group(1), m.group(2).upper()
        unit = {"K": "K", "M": "M", "R": "R", "": "R"}[unit]
        code = num.replace(".", unit) if "." in num else num + unit
        if code.endswith("R") and code[:-1].isdigit() and float(num) == 0:
            code = "0R"
        return "RC%sFR-07%sL" % (size, code) if size in ("0603", "0805", "1206") else ""
    return ""


def load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(DATA, name + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.PARTS


def rev_a(board):
    p = os.path.join(DATA, board + "-revA-bom.csv")
    out = {}
    if os.path.exists(p):
        for r in csv.DictReader(open(p, newline="", encoding="utf-8")):
            if "mpn" not in r:                  # the face board's revision A BOM named no part numbers
                continue
            for v in r["value"].split(" / "):
                out[(v.strip(), r["footprint"])] = (r["mpn"], r["supplier"], r["record_part"])
    return out


def bom(board, parts):
    old = rev_a(board)
    groups = {}
    for ref, p in parts.items():
        if p.get("dnp"):
            continue
        groups.setdefault((p["value"], p["fp"]), []).append(ref)
    rows, unnamed = [], []
    for (value, fp), refs in sorted(groups.items(), key=lambda kv: (kv[1][0][:1], kv[0][0])):
        refs.sort(key=lambda r: (r.rstrip("0123456789"), int("".join(c for c in r if c.isdigit()) or 0)))
        mpn, supplier, part, status = "", "Digi-Key", BOARD_PART[board], "confirm"
        base = value.split("  ")[0].strip()
        if (base, fp) in old and old[(base, fp)][0] and not old[(base, fp)][0].startswith("class:"):
            mpn, supplier, part = old[(base, fp)]
        elif value in MPN:
            mpn, part = MPN[value]
        else:
            for pre, (m, prt) in PREFIX_PART.items():
                if value.startswith(pre):
                    mpn, part = m, prt
        if not mpn:
            mpn = passive(value, fp)
        if not mpn:
            mpn = "class: %s, %s" % (value, fp.split(":")[-1])
            unnamed.append(mpn)
        rows.append({"refs": ",".join(refs), "qty": len(refs), "value": value, "footprint": fp, "mpn": mpn,
                     "supplier": supplier, "supplier_pn": "", "record_part": part, "status": status})
    out = os.path.join(DATA, "%s-rev%s-bom.csv" % (board, REV[board]))
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return out, rows, unnamed


def main():
    total_unnamed = 0
    for board, mod in (("cu-carrier", "cu_carrier_parts"), ("cu-face-board", "cu_face_board_parts"),
                       ("cu-pocket-board", "cu_pocket_board_parts")):
        out, rows, unnamed = bom(board, load(mod))
        total_unnamed += len(unnamed)
        print("%s: %d lines, %d parts; %d still a class: %s" % (os.path.relpath(out, DESIGN), len(rows),
              sum(r["qty"] for r in rows), len(unnamed), "; ".join(unnamed[:8]) + (" ..." if len(unnamed) > 8 else "")))
    return 0


if __name__ == "__main__":
    sys.exit(main())

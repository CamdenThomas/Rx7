#!/usr/bin/env python3
"""sheet_gen.py - writes a KiCad schematic from a part list (work row Y99; the CU plan, D-709 to D-731).

Owns no fact. A board's circuit lives in its part list (control-unit/data/cu_*_parts.py): every part, its
value, footprint and the net on each pin. This draws that list as a sheet KiCad reads, ERCs and exports -
each part in its block, a short stub and a net label (or a power symbol) on every pin, so the sheet is the
list and nothing else: two pins are joined only by carrying the same net name. The generators that call it
(cu_carrier_sch.py, cu_face_board_sch.py, cu_pocket_sch.py) say which list, which symbol library and which
title block; check.py then holds the drawn sheet to the record.

Layout: the blocks (each part's `group`) are drawn in order, a bold title over each, the parts flowing left
to right in rows across the paper; a part's cell is its symbol plus room for the longest label on each side.
"""
import os
import re
import sys
import uuid as uuidlib

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS)
from cur_board_sch import block, pins_of, fmt  # noqa: E402

GROUND_STYLE = {"GND", "PGND", "GNDA", "GND_USB"}
PAPER_W = {"A0": 1189.0, "A1": 841.0, "A2": 594.0, "A3": 420.0, "A4": 297.0}
GRID = 2.54


def snap(v):
    return round(v / GRID) * GRID


def lib_from_file(path):
    """name -> symbol text (unprefixed) for every top-level symbol of a .kicad_sym."""
    text = open(path, encoding="utf-8").read()
    out = {}
    for m in re.finditer(r'\n\t\(symbol "([^"]+)"', text):
        out[m.group(1)] = block(text, m.start() + 2)
    return out


def body_box(symtext):
    """The symbol's drawn rectangle(s) and pins, library coordinates: (x0, y0, x1, y1)."""
    xs, ys = [], []
    for m in re.finditer(r'\(rectangle \(start ([-\d.]+) ([-\d.]+)\) \(end ([-\d.]+) ([-\d.]+)\)', symtext):
        xs += [float(m.group(1)), float(m.group(3))]
        ys += [float(m.group(2)), float(m.group(4))]
    for _n, _nm, x, y, _a in pins_of(symtext):
        xs.append(x)
        ys.append(y)
    if not xs:
        return (-2.54, -2.54, 2.54, 2.54)
    return (min(xs), min(ys), max(xs), max(ys))


class Sheet:
    def __init__(self, name, root_uuid, paper, title, rev, date, comments, symbols, power, seed):
        self.name, self.root, self.paper = name, root_uuid, paper
        self.title, self.rev, self.date, self.comments = title, rev, date, comments
        self.syms = symbols                      # name -> text, every symbol the sheet uses, power symbols too
        self.power = set(power)                  # nets drawn as power symbols (each must be in syms)
        self.seed = seed
        self.o = []
        self.n_pwr = 0
        self.n_flg = 0
        self.taken = {}

    def uid(self, s):
        return str(uuidlib.uuid5(uuidlib.NAMESPACE_URL, "rx7/%s/%s" % (self.seed, s)))

    # ------------------------------------------------------------------ primitives
    def wire(self, x1, y1, x2, y2):
        self.o.append('\t(wire (pts (xy %s %s) (xy %s %s)) (stroke (width 0) (type default)) (uuid "%s"))' % (
            fmt(x1), fmt(y1), fmt(x2), fmt(y2), self.uid("w%s,%s,%s,%s" % (x1, y1, x2, y2))))

    def label(self, net, x, y, d):
        ang, just = {(-1, 0): (180, "right bottom"), (1, 0): (0, "left bottom"),
                     (0, -1): (90, "left bottom"), (0, 1): (270, "right bottom")}[d]
        self.o.append('\t(label "%s" (at %s %s %d) (effects (font (size 1.27 1.27)) (justify %s)) (uuid "%s"))' % (
            net, fmt(x), fmt(y), ang, just, self.uid("l%s%s%s" % (net, x, y))))

    def power_sym(self, kind, x, y, d=(0, 1)):
        if kind == "PWR_FLAG":
            self.n_flg += 1
            ref, rot, vx, vy = "#FLG%02d" % self.n_flg, 0, x, y - 4.5
        else:
            self.n_pwr += 1
            ref = "#PWR%03d" % self.n_pwr
            if kind in GROUND_STYLE:
                rot = {(0, 1): 0, (1, 0): 90, (0, -1): 180, (-1, 0): 270}[d]
            else:
                rot = {(0, -1): 0, (-1, 0): 90, (0, 1): 180, (1, 0): 270}[d]
            vx, vy = x + d[0] * 6.0, y + d[1] * 4.5 + (0.6 if d[1] == 0 else 0)
        self.o.append(
            ('\t(symbol (lib_id "%s:%s") (at %s %s %d) (unit 1) (body_style 1)\n'
             '\t\t(exclude_from_sim no) (in_bom no) (on_board yes) (in_pos_files yes) (dnp no)\n'
             '\t\t(uuid "%s")\n'
             '\t\t(property "Reference" "%s" (at %s %s 0) (effects (font (size 1.1 1.1)) (hide yes)))\n'
             '\t\t(property "Value" "%s" (at %s %s 0) (effects (font (size 1.1 1.1))))\n'
             '\t\t(property "Footprint" "" (at %s %s 0) (effects (font (size 1.1 1.1)) (hide yes)))\n'
             '\t\t(property "Datasheet" "" (at %s %s 0) (effects (font (size 1.1 1.1)) (hide yes)))\n'
             '\t\t(pin "1" (uuid "%s"))\n'
             '\t\t(instances (project "%s" (path "/%s" (reference "%s") (unit 1))))\n\t)') % (
                self.name, kind, fmt(x), fmt(y), rot, self.uid(ref), ref, fmt(x), fmt(y), kind, fmt(vx), fmt(vy),
                fmt(x), fmt(y), fmt(x), fmt(y), self.uid(ref + "p1"), self.name, self.root, ref))

    def text(self, x, y, size, bold, t):
        t = t.replace('"', "'")
        self.o.append('\t(text "%s" (exclude_from_sim no) (at %s %s 0) (effects (font (size %s %s)%s) (justify left top)) (uuid "%s"))' % (
            t, fmt(x), fmt(y), size, size, " (bold yes)" if bold else "", self.uid("t%s%s%s" % (x, y, t[:30]))))

    def claim(self, x, y, net, who):
        k = (round(x, 3), round(y, 3))
        if k in self.taken and self.taken[k][0] != net:
            raise ValueError("%s (%s) touches %s (%s) at %s" % (who, net, self.taken[k][1], self.taken[k][0], k))
        self.taken.setdefault(k, (net, who))

    # ------------------------------------------------------------------ a part
    def part(self, ref, sym, value, fp, X, Y, nets, note="", dnp=False, ds="", bom=True):
        if sym not in self.syms:
            raise KeyError("%s: no symbol %s" % (ref, sym))
        plist = pins_of(self.syms[sym])
        x0, y0, x1, y1 = body_box(self.syms[sym])
        q = lambda v: v.replace('"', "'")
        self.o.append('\t(symbol (lib_id "%s:%s") (at %s %s 0) (unit 1) (body_style 1)' % (self.name, sym, fmt(X), fmt(Y)))
        self.o.append('\t\t(exclude_from_sim no) (in_bom %s) (on_board yes) (in_pos_files %s) (dnp %s)' % (
            "yes" if bom else "no", "yes" if bom else "no", "yes" if dnp else "no"))   # bom: no for pads alone
        self.o.append('\t\t(uuid "%s")' % self.uid("sym" + ref))
        self.o.append('\t\t(property "Reference" "%s" (at %s %s 0) (effects (font (size 1.27 1.27))))' % (ref, fmt(X), fmt(Y - y1 - 2.0)))
        self.o.append('\t\t(property "Value" "%s" (at %s %s 0) (effects (font (size 1.1 1.1))))' % (q(value), fmt(X), fmt(Y - y0 + 2.6)))
        self.o.append('\t\t(property "Footprint" "%s" (at %s %s 0) (effects (font (size 1.1 1.1)) (hide yes)))' % (fp, fmt(X), fmt(Y)))
        self.o.append('\t\t(property "Datasheet" "%s" (at %s %s 0) (effects (font (size 1.1 1.1)) (hide yes)))' % (ds, fmt(X), fmt(Y)))
        self.o.append('\t\t(property "Note" "%s" (at %s %s 0) (effects (font (size 1.1 1.1)) (hide yes)))' % (q(note), fmt(X), fmt(Y)))
        seen = set()
        for num, _n, _x, _y, _a in plist:
            if num in seen:
                continue
            seen.add(num)
            self.o.append('\t\t(pin "%s" (uuid "%s"))' % (num, self.uid("pin%s.%s" % (ref, num))))
        self.o.append('\t\t(instances (project "%s" (path "/%s" (reference "%s") (unit 1))))\n\t)' % (self.name, self.root, ref))
        done = set()
        for num, _name, px, py, ang in plist:
            sx, sy = X + px, Y - py
            if (round(sx, 3), round(sy, 3)) in done:
                continue
            done.add((round(sx, 3), round(sy, 3)))
            if num not in nets:
                raise KeyError("%s pin %s has no net in the part list" % (ref, num))
            net = nets[num]
            if net is None:
                self.o.append('\t(no_connect (at %s %s) (uuid "%s"))' % (fmt(sx), fmt(sy), self.uid("nc%s.%s" % (ref, num))))
                continue
            body = {0: (1, 0), 90: (0, -1), 180: (-1, 0), 270: (0, 1)}[ang]
            d = (-body[0], -body[1])
            ex, ey = sx + d[0] * 2.54, sy + d[1] * 2.54
            for k in range(3):
                self.claim(sx + d[0] * 1.27 * k, sy + d[1] * 1.27 * k, net, "%s pin %s" % (ref, num))
            self.wire(sx, sy, ex, ey)
            if net in self.power:
                self.power_sym(net, ex, ey, d)
            else:
                self.label(net, ex, ey, d)

    # ------------------------------------------------------------------ the whole sheet
    def _cells(self, parts, refs):
        """Each part's cell: (ref, w, h, dx, dy) - dx / dy the symbol origin inside the cell. Room for the longest
        label on each side, for a rail's name over a power symbol, and for the value printed under the body."""
        out = []
        for r in refs:
            p = parts[r]
            st = self.syms[p["sym"]]
            bx0, by0, bx1, by1 = body_box(st)
            lab = {"L": 0, "R": 0, "U": 0, "D": 0}
            text_w = 1.0 * len(p["value"]) + 2.0
            for num, _nm, px, py, ang in pins_of(st):
                net = p["nets"].get(num)
                side = {0: "L", 180: "R", 90: "D", 270: "U"}[ang]
                if net is None:
                    w = 3.0
                elif net in self.power:
                    w = (7.0 + 1.1 * len(net)) if side in "LR" else 9.0
                    if side in "UD":
                        text_w = max(text_w, 1.1 * len(net) + 2.0)
                else:
                    w = 3.5 + 1.05 * len(net)
                lab[side] = max(lab[side], w)
            core = (bx1 - bx0) + lab["L"] + lab["R"]
            cw = max(core, text_w) + 7.62
            ch = (by1 - by0) + max(lab["U"], 5.0) + max(lab["D"], 7.0) + 6.0
            out.append((r, cw, ch, (cw - core) / 2.0 + lab["L"] - bx0, max(lab["U"], 5.0) + 2.54 + by1))
        return out

    def _block(self, parts, refs, maxw, head_h):
        """Rows of cells inside one block no wider than maxw: [(ref, x, y, dx, dy)], w, h."""
        cells = self._cells(parts, refs)
        # the narrowest width that keeps the block under about a third of the paper's height
        total = sum(c[1] for c in cells)
        target = min(maxw, max(max(c[1] for c in cells), total / max(1, round(total / maxw + 0.49))))
        target = max(target, min(maxw, total ** 0.5 * 14.0))
        pos, x, y, row_h, w = [], 0.0, head_h, 0.0, 0.0
        for r, cw, ch, dx, dy in cells:
            if x + cw > target + 0.01 and x > 0:
                x, y, row_h = 0.0, y + row_h, 0.0
            pos.append((r, x, y, dx, dy))
            x += cw
            w = max(w, x)
            row_h = max(row_h, ch)
        return pos, w, y + row_h

    def layout(self, parts, groups, flags, notes=()):
        """parts: ref -> dict(sym, value, fp, nets, note, dnp, ds, group); groups: their order and titles
        [(group, title, [lines])]; flags: nets given a PWR_FLAG (driven only through connector pins).
        Each block is laid out on its own, then the blocks are packed onto shelves across the paper."""
        width = PAPER_W[self.paper] - 50.0
        x_left, top = 25.4, 30.48
        blocks = []
        for gname, title, lines in groups:
            refs = sorted([r for r in parts if parts[r]["group"] == gname], key=_refkey)
            if not refs:
                continue
            head_h = 6.0 + 2.6 * len(lines) + 5.0
            text_w = max([len(title) * 1.9] + [len(ln) * 1.05 for ln in lines])
            pos, w, h = self._block(parts, refs, width, head_h)
            blocks.append((title, lines, pos, max(w, min(text_w, width)), h))
        x, y, shelf_h = x_left, top, 0.0
        for title, lines, pos, w, h in blocks:
            if x + w > x_left + width and x > x_left:
                x, y, shelf_h = x_left, y + shelf_h + 10.16, 0.0
            self.text(x, y, 2.2, True, title.upper())
            for i, ln in enumerate(lines):
                self.text(x, y + 4.0 + 2.6 * i, 1.4, False, ln)
            for r, cx, cy, dx, dy in pos:
                p = parts[r]
                self.part(r, p["sym"], p["value"], p["fp"], snap(x + cx + dx), snap(y + cy + dy), p["nets"],
                          p.get("note", ""), p.get("dnp", False), p.get("ds", ""), p.get("bom", True))
            x += w + 12.7
            shelf_h = max(shelf_h, h)
        y = snap(y + shelf_h + 15.24)
        x = x_left
        self.text(x_left, y - 6.0, 2.2, True, "POWER FLAGS - THE NETS THAT ENTER THE BOARD THROUGH A CONNECTOR")
        for net in flags:
            X = snap(x)
            self.wire(X, y, X, y + 5.08)
            self.power_sym("PWR_FLAG", X, y)
            if net in self.power:
                self.power_sym(net, X, y + 5.08, (0, 1))
            else:
                self.label(net, X, y + 5.08, (0, 1))
            x += 20.32
        for nx, ny, sz, bold, t in notes:
            self.text(nx, ny, sz, bold, t)
        if y > {"A0": 841, "A1": 594, "A2": 420, "A3": 297, "A4": 210}[self.paper] - 20:
            raise ValueError("the sheet runs past the paper's foot (y %.0f) - a larger paper" % y)

    def text_out(self):
        head = ['(kicad_sch\n\t(version 20260306)\n\t(generator "eeschema")\n\t(generator_version "10.0")',
                '\t(uuid "%s")\n\t(paper "%s")' % (self.root, self.paper),
                '\t(title_block\n\t\t(title "%s")\n\t\t(date "%s")\n\t\t(rev "%s")\n\t\t(company "RX-7 FB electrical build")' % (
                    self.title, self.date, self.rev)]
        for i, c in enumerate(self.comments[:9]):
            head.append('\t\t(comment %d "%s")' % (i + 1, c.replace('"', "'")))
        head.append("\t)")
        head.append("\t(lib_symbols")
        used = set(re.findall(r'\(lib_id "%s:([^"]+)"\)' % re.escape(self.name), "\n".join(self.o)))
        for n in sorted(used):
            t = self.syms[n].replace('(symbol "%s"' % n, '(symbol "%s:%s"' % (self.name, n), 1)
            head.append("\t\t" + t)
        head.append("\t)")
        return "\n".join(head + self.o) + '\n\t(sheet_instances\n\t\t(path "/"\n\t\t\t(page "1")\n\t\t)\n\t)\n\t(embedded_fonts no)\n)\n'


def _refkey(r):
    m = re.match(r"([A-Za-z#]+)(\d+)", r)
    return (m.group(1), int(m.group(2))) if m else (r, 0)


def sym_lib_text(syms):
    body = "\n".join("\t" + t for t in syms.values())
    return '(kicad_symbol_lib\n\t(version 20241209)\n\t(generator "kicad_symbol_editor")\n\t(generator_version "10.0")\n%s\n)\n' % body

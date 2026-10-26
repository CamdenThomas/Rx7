"""collide.py - the clash scan: every interpenetrating pair, open mesh and floating part in the car's
scene, by class (03-cad D01, 2026-10-25). Reads 02-APP/app/public/design/00-CAR/scene.json and every glb it
names (float positions, 16-bit indices, KHR_mesh_quantization normals ignored), places each part by
its world transform (three.js Euler XYZ, degrees), finds the pairs whose boxes overlap by more than
TOL in every axis, and tests each with Mesh.section (surfaces cross) and a ray-parity containment
test (one solid wholly inside another). Owns no fact about the car; writes nothing to the record.

    /Applications/FreeCAD.app/Contents/Resources/bin/python 02-PROJECTS/03-cad/model/collide.py OUT.json [--skip ID ...] [--tol MM]
    RX7_DESIGN=<project> reads that project's scene instead of the car's.

Classes: unrelated (neither is the other's parent, ancestor or mate) - a real clash; mated - the
two are mated and still cross; parent-child - a child crosses its parent; placeholder - one is the
details assembly's stand-in, inside its parent by design until an assembly draws it (D-517).
Exit 0 written; 3 a crash. E12 wires it into build.py --selftest as a refusal once the unrelated
count is zero (R7). The report: {"cands", "pairs": [...], "parts": [...]} with, per pair, the
overlap box, whether the surfaces cross, the crossing's length and any containment; per part, its
box, triangles, whether it is closed, how many parts it touches within 5 mm and its mate.
"""
import sys, os, json, struct, math, time, collections
sys.path.append('/Applications/FreeCAD.app/Contents/Resources/lib')
import numpy as np
import FreeCAD, Mesh

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
DIR = os.path.join(ROOT, '02-APP', 'app', 'public', 'design', os.environ.get('RX7_DESIGN', '00-CAR'))
BIG = 60000        # decimate meshes above this many facets before the section tests
TOUCH = 5.0        # mm: a part touching nothing within this is reported as floating


def read_glb(path):
    """(positions (n, 3), triangles (m, 3)) in the file's frame, node transforms applied."""
    data = open(path, 'rb').read()
    jlen = struct.unpack('<I', data[12:16])[0]
    j = json.loads(data[20:20 + jlen])
    boff = 20 + jlen
    blen = struct.unpack('<I', data[boff:boff + 4])[0]
    bin_ = data[boff + 8:boff + 8 + blen]
    CT = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32, 5120: np.int8, 5122: np.int16}
    NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}

    def acc(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]
        dt = CT[a['componentType']]; n = NC[a['type']]
        start = v.get('byteOffset', 0) + a.get('byteOffset', 0)
        cnt = a['count']; size = np.dtype(dt).itemsize * n
        stride = v.get('byteStride', size)
        if stride == size:
            return np.frombuffer(bin_, dtype=dt, count=cnt * n, offset=start).reshape(cnt, n)
        raw = np.frombuffer(bin_, dtype=np.uint8, count=stride * cnt - (stride - size), offset=start)
        arr = np.lib.stride_tricks.as_strided(raw.view(dt), shape=(cnt, n), strides=(stride, np.dtype(dt).itemsize))
        return np.array(arr)

    def mat(node):
        if 'matrix' in node:
            return np.array(node['matrix'], dtype=float).reshape(4, 4).T
        t = node.get('translation', [0, 0, 0]); r = node.get('rotation', [0, 0, 0, 1]); s = node.get('scale', [1, 1, 1])
        x, y, z, w = r
        R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                      [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                      [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
        M = np.eye(4); M[:3, :3] = R * np.array(s)[None, :]; M[:3, 3] = t
        return M
    P, T = [], []
    off = 0

    def walk(ni, parent):
        nonlocal off
        node = j['nodes'][ni]; M = parent @ mat(node)
        if 'mesh' in node:
            for prim in j['meshes'][node['mesh']]['primitives']:
                pos = acc(prim['attributes']['POSITION']).astype(float) @ M[:3, :3].T + M[:3, 3]
                idx = acc(prim['indices']).reshape(-1).astype(np.int64) if 'indices' in prim else np.arange(len(pos))
                P.append(pos); T.append(idx.reshape(-1, 3) + off); off += len(pos)
        for c in node.get('children', []):
            walk(c, M)
    for n in j['scenes'][j.get('scene', 0)]['nodes']:
        walk(n, np.eye(4))
    if not P:
        return np.zeros((0, 3)), np.zeros((0, 3), dtype=np.int64)
    return np.vstack(P), np.vstack(T)


def euler_xyz(rx, ry, rz):
    a, b, c = (math.radians(v) for v in (rx, ry, rz))
    Rx = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Ry = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Rz = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return Rx @ Ry @ Rz


def main(argv):
    if len(argv) < 2 or argv[1] in ('-h', '--help'):
        print(__doc__); return 3
    out = argv[1]
    skip, tol = set(), 1.0
    i = 2
    while i < len(argv):
        if argv[i] == '--skip':
            i += 1
            while i < len(argv) and not argv[i].startswith('--'):
                skip.add(argv[i]); i += 1
        elif argv[i] == '--tol':
            tol = float(argv[i + 1]); i += 2
        else:
            print('unknown argument %s' % argv[i], file=sys.stderr); return 3
    t0 = time.time()
    scene = json.load(open(os.path.join(DIR, 'scene.json')))
    parts = {p['id']: p for p in scene['parts']}
    meshes, stats = {}, {}
    for p in scene['parts']:
        if not p.get('glb') or p['id'] in skip:
            continue
        pos, tri = read_glb(os.path.join(DIR, p['glb']))
        w = p['world']
        pos = pos @ euler_xyz(w['rx'], w['ry'], w['rz']).T + np.array([w['x'], w['y'], w['z']])
        meshes[p['id']] = (pos, tri)
        stats[p['id']] = {'lo': pos.min(0), 'hi': pos.max(0), 'tris': len(tri)}
    print('read %d meshes in %.1fs' % (len(meshes), time.time() - t0), flush=True)
    ids = list(meshes)
    LO = np.array([stats[i]['lo'] for i in ids]); HI = np.array([stats[i]['hi'] for i in ids])

    def chain(i):
        seen = []
        while parts.get(i) and parts[i].get('parent'):
            i = parts[i]['parent']; seen.append(i)
        return seen
    anc = {i: set(chain(i)) for i in ids}
    mate_to = {i: (parts[i].get('mate') or {}).get('to') for i in ids}
    cands, touch = [], collections.Counter()
    for a in range(len(ids)):
        ov = np.minimum(HI[a], HI[a + 1:]) - np.maximum(LO[a], LO[a + 1:])
        for h in np.where((ov > tol).all(axis=1))[0]:
            cands.append((a, a + 1 + h, ov[h]))
        for h in np.where((ov > -TOUCH).all(axis=1))[0]:
            touch[ids[a]] += 1; touch[ids[a + 1 + h]] += 1
    print('box-overlapping pairs: %d' % len(cands), flush=True)
    fcm = {}

    def fc_mesh(i):
        if i not in fcm:
            pos, tri = meshes[i]
            m = Mesh.Mesh(([FreeCAD.Vector(*v) for v in pos], [tuple(int(k) for k in t) for t in tri]))
            m.removeDuplicatedPoints()      # the writer splits vertices per face normal; closedness needs them shared
            if m.CountFacets > BIG:
                m.decimate(0.5, int(m.CountFacets * 0.1))
            fcm[i] = m
        return fcm[i]

    def inside(m, pt):
        return len(m.foraminate(FreeCAD.Vector(*pt), FreeCAD.Vector(0.3777, 0.5113, 0.7731))) % 2 == 1
    rows = []
    for a, b, ov in cands:
        ia, ib = ids[a], ids[b]
        pa, pb = parts[ia], parts[ib]
        rel = ('placeholder' if 'details' in (pa.get('assembly'), pb.get('assembly')) else
               'parent-child' if (ib in anc[ia] or ia in anc[ib]) else
               'mated' if (mate_to[ia] == ib or mate_to[ib] == ia) else 'unrelated')
        ma, mb = fc_mesh(ia), fc_mesh(ib)
        try:
            sec = ma.section(mb)
        except Exception:
            sec = None
        crossing = bool(sec)
        seglen = sum(sum((s[q] - s[q + 1]).Length for q in range(len(s) - 1)) for s in sec) if sec else 0.0
        contained = ''
        if not crossing:
            va = (stats[ia]['hi'] - stats[ia]['lo']).prod(); vb = (stats[ib]['hi'] - stats[ib]['lo']).prod()
            small, big = (ia, ib) if va < vb else (ib, ia)
            if (stats[small]['lo'] >= stats[big]['lo'] - tol).all() and (stats[small]['hi'] <= stats[big]['hi'] + tol).all():
                mbig = fc_mesh(big)
                if mbig.isSolid() and inside(mbig, meshes[small][0].mean(0)):
                    contained = small + ' in ' + big
        if crossing or contained:
            rows.append({'a': ia, 'b': ib, 'rel': rel, 'asm_a': pa.get('assembly'), 'asm_b': pb.get('assembly'),
                         'ov_x': round(float(ov[0]), 1), 'ov_y': round(float(ov[1]), 1), 'ov_z': round(float(ov[2]), 1),
                         'crossing': crossing, 'seg_mm': round(seglen, 1), 'contained': contained,
                         'name_a': pa['name'][:60], 'name_b': pb['name'][:60]})
    per = []
    for i in ids:
        m = fc_mesh(i) if stats[i]['tris'] < 200000 else None
        per.append({'id': i, 'assembly': parts[i].get('assembly'), 'tris': stats[i]['tris'],
                    'solid': (m.isSolid() if m is not None else None),
                    'lo': [round(float(v), 1) for v in stats[i]['lo']], 'hi': [round(float(v), 1) for v in stats[i]['hi']],
                    'touch5': touch[i], 'mate_to': mate_to[i], 'made_from': parts[i].get('made_from'), 'name': parts[i]['name'][:60]})
    json.dump({'cands': len(cands), 'pairs': rows, 'parts': per}, open(out, 'w'), indent=0, default=str)
    by = collections.Counter(r['rel'] for r in rows)
    # the breakdown a session works from (E12): which assemblies cross, which parts cross most, the deepest overlaps
    unrelated = [r for r in rows if r['rel'] == 'unrelated']
    pairs_by_asm = collections.Counter(tuple(sorted((r['asm_a'] or '', r['asm_b'] or ''))) for r in unrelated)
    print('unrelated crossings by assembly pair:')
    for k, v in pairs_by_asm.most_common(15):
        print('  %-26s %d' % ('/'.join(k), v))
    per_part = collections.Counter()
    for r in unrelated:
        per_part[r['a']] += 1; per_part[r['b']] += 1
    print('parts in the most unrelated crossings:')
    for k, v in per_part.most_common(15):
        print('  %-16s %3d  %-10s %s' % (k, v, parts[k].get('assembly'), parts[k]['name'][:50]))
    print('deepest unrelated overlaps (box, mm):')
    for r in sorted(unrelated, key=lambda r: -min(r['ov_x'], r['ov_y'], r['ov_z']))[:15]:
        print('  %-14s %-14s %5.0f %5.0f %5.0f  %s | %s' % (r['a'], r['b'], r['ov_x'], r['ov_y'], r['ov_z'], r['name_a'][:30], r['name_b'][:30]))
    print('open meshes by assembly:', dict(collections.Counter(q['assembly'] for q in per if q['solid'] is False)))
    print('crossing pairs %d of %d candidates: %s; open meshes %d; floating %d; %.0fs' % (
        len(rows), len(cands), dict(by), sum(1 for q in per if q['solid'] is False), sum(1 for q in per if q['touch5'] == 0), time.time() - t0))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))

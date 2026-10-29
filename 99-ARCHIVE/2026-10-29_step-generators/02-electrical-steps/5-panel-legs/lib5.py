"""Helpers for the phase-5 writer (D-697): the distribution panel, the legs to the circulars and the
install rows. Reads the record's CSVs; every list a step carries is built from the tables' own rows.
Nothing here writes under data/."""
import csv, os, re

D = os.path.dirname(os.path.abspath(__file__)).split('/02-PROJECTS/')[0] + '/02-PROJECTS/'
E = D + '02-electrical/data/'
OUT = os.path.dirname(os.path.abspath(__file__)) + '/'


def T(name, area=E):
    return list(csv.DictReader(open(area + name + '.csv', encoding='utf-8')))


CAV = T('cavities'); HOU = {r['code']: r for r in T('housings')}; PINS = T('pins')
ROUTES = {r['id']: r for r in T('routes')}; DEV = {r['id']: r for r in T('devices')}; GND = T('grounds')
NC = T('node_conductors'); NCI = {r['id']: r for r in NC}; REL = T('relays'); RELI = {r['id']: r for r in REL}
FUS = T('fuses'); FUSI = {r['id']: r for r in FUS}; WS = T('wake_stages'); LAD = T('ladders')
PARTS = {r['id']: r for r in T('parts')}; BOXES = {r['id']: r for r in T('boxes')}; CAB = {r['id']: r for r in T('cables')}
ECU = T('ecu_pins', D + '01-engine/data/')
MIG = sorted(T('migration'), key=lambda r: (int(r['seq']), r['id']))

B = {}
S = {}


def brief(i, **kw):
    for k in ('tools', 'before', 'know'):
        if isinstance(kw.get(k), (list, tuple)):
            kw[k] = '\n'.join(kw[k])
    B[i] = kw


def step(i, do, how='', expect='', caution=''):
    if isinstance(how, (list, tuple)):
        how = '\n'.join(how)
    S.setdefault(i, []).append((do, how, expect, caution))


def short(s, n=170):
    s = (s or '').replace('<br>', '; ').strip()
    if len(s) <= n:
        return s
    cut = s[:n]
    return cut[:cut.rfind(' ')] + ' …'


def cavs(h):
    return sorted([r for r in CAV if r['housing'] == h], key=lambda r: int(r['cav']))


def mark(r):
    """What is moulded at the cavity: the letter of a lettered insert with the record's ordinal in
    brackets (the HDP20 24-21, D-704), else the number."""
    m = (r.get('mark') or '').strip()
    return '%s (%s)' % (m, r['cav']) if m and m != r['cav'] else r['cav']


def mk(h, n):
    """'L2-F1 R (15)': the housing and the moulded mark of the record's cavity n."""
    for r in CAV:
        if r['housing'] == h and int(r['cav']) == int(n):
            return '%s %s' % (h, mark(r))
    return '%s %s' % (h, n)


def wire(r):
    if r['colour'] == 'shielded':
        return 'shielded cable, 16 AWG core (P074)'
    if r['colour'] == 'speaker':
        return 'speaker pair, %s AWG (P168)' % r['awg']
    return '%s %s AWG' % (r['colour'], r['awg'])


def contact_part(size, side):
    """The Deutsch solid contact for a cavity: HD / DT size by the record's parts."""
    if size == '12':
        return 'size-12 %s (P234)' % side
    if size == '20':
        return 'size-20 %s (P236)' % side
    return 'size-16 %s (P235)' % side


def plug_of(h):
    """The leg-side plug of a circular or DT housing, by its housings row."""
    r = HOU[h]
    return r['leg_side'], r['box_side']


def fuses_in(loc_key):
    return sorted([f for f in FUS if f.get('box') == 'DIST' and loc_key in f['location']], key=lambda f: int(re.sub(r'\D', '', f['id']) or 0))


def relays_in(loc_key):
    return sorted([r for r in REL if r.get('box') == 'DIST' and loc_key in r['location']], key=lambda r: int(re.sub(r'\D', '', r['id']) or 0))


def fuse_line(f):
    rating = f['rating'] or 'no fuse this build'
    return '%s · %s · %s - %s' % (f['id'], f['label'] or '-', rating, short(f['feeds'], 150))


def relay_line(r):
    return '%s · %s - %s' % (r['id'], r['label'] or '-', short(r['function'], 120))


def relay_terms(r):
    out = []
    for t in ('86', '85', '30', '87', '87a'):
        v = r.get('c' + t, '').strip()
        if v and v != '-' and v != '—':
            out.append('  %s %s: %s' % (r['id'], t, short(v, 140)))
    return out


def nc_lines(pred):
    return ['%s · %s → %s · %s %s%s' % (n['id'], short(n['src'], 110), short(n['dst'], 110), n['awg'], n['colour'],
                                         (' - ' + short(n['note'], 90)) if n['note'] else '') for n in NC if pred(n)]


def box_cavs(h, states=('LIVE', 'CAPPED', 'RESERVED')):
    """One line per cavity of a circular, box side: number, contact size, circuit, src, where the harness side goes."""
    out = []
    for r in cavs(h):
        if r['state'] not in states:
            continue
        out.append('%s %s · #%s %s · %s%s → %s' % (h, mark(r), r['contact'] or '16', contact_part(r['contact'] or '16', 'pin').split(' ')[0] and '', short(r['circuit'], 70),
                                                   (' · from ' + r['src']) if r['src'] else '', short(r['lands_on'], 90)))
    return [re.sub(r'\s+', ' ', o) for o in out]


def plugs_of(h):
    return [r for r in cavs(h) if r['state'] == 'PLUG']


def ladder_lines(inp):
    return ['%s: %s' % (r['state'], r['r']) for r in LAD if r['input'] == inp]


def ws_lines():
    return ['%s · %s %s · from %s · to %s - %s' % (w['id'], w['part'], w['value'], short(w['from'], 60), short(w['to'], 60), short(w['role'], 90)) for w in WS]

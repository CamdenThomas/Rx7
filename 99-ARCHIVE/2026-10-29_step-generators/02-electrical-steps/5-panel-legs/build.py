"""Phase-5 writer (D-697): briefs and steps for the distribution panel, the bench prep, the backbone, the legs and the install rows, from the record's tables."""
import csv, re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib5 import B, S, OUT, PARTS, T
import rows_panel  # noqa: F401
try:
    import rows_rest  # noqa: F401
except ImportError:
    pass

IDS = [i for i in ['E6', 'E7', 'E50', 'E51', 'E52', 'E53', 'E54', 'E55', 'E9', 'E10', 'E11', 'E12', 'E20', 'E21', 'E22', 'E24', 'E25', 'E26', 'E27', 'E28', 'E29', 'E36', 'E41'] if i in B]
BH = ['id', 'goal', 'where', 'time', 'tools', 'parts', 'before', 'know', 'done_when', 'if_not', 'record']
SH = ['id', 'work', 'n', 'do', 'how', 'expect', 'caution']
with open(OUT + 'briefs.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f, lineterminator='\n'); w.writerow(BH)
    for i in IDS:
        b = B[i]; w.writerow([i] + [b.get(k, '') for k in BH[1:]])
with open(OUT + 'steps.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f, lineterminator='\n'); w.writerow(SH)
    for i in IDS:
        for n, (do, how, expect, caution) in enumerate(S[i], 1):
            w.writerow(['%s.%02d' % (i, n), i, n, do, how, expect, caution])
bad = []
br = list(csv.DictReader(open(OUT + 'briefs.csv', encoding='utf-8')))
RETIRED = [r['term'] for r in T('retired')]
for r in br:
    for k in ('goal', 'done_when'):
        if not r[k].strip(): bad.append('%s: empty %s' % (r['id'], k))
    for p in r['parts'].split():
        if p not in PARTS: bad.append('%s: part %s does not exist' % (r['id'], p))
    for ln in r['know'].split('\n'):
        if not re.search(r'\[[^\]]+\]$', ln.strip()): bad.append('%s: know line without a source: %s' % (r['id'], ln[:60]))
for i in IDS:
    if not S.get(i): bad.append('%s: no steps' % i)
for t in RETIRED:
    for r in br:
        for k, v in r.items():
            if re.search(r'(?<![\w-])' + re.escape(t) + r'(?![\w-])', v): bad.append('%s: retired term %s in %s' % (r['id'], t, k))
print('rows', len(IDS), 'steps', sum(len(S[i]) for i in IDS), '| problems', len(bad))
for b in bad: print(' ', b)
sys.exit(1 if bad else 0)

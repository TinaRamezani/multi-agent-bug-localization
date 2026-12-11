# === Cell 48: the last numbers of the text that depend on MA-debate (NO model calls, NO cost, ~2-5 min) ===
# Needs only Cell 1. Writes ONE new file results_L2/analysis/advisor_last_numbers_cell48.md (never overwrites).
# Every value is computed for the ORIGINAL debate (must equal the thesis = check) and for the FIXED round 2:
#  D1  Table 4.16 / Figs. 4.2, 4.7 row "Critic proposed a correct method" with the definition of Cell 37 (any
#      correct alternative of the Critic in any round), for the four teams.
#  D2  Section 4.4: bugs localized (Top-5) in at least one of the three runs; correct methods at rank 4 or 5.
#  D3  Section 4.4: per-run sensitivity - lowest exact McNemar p over the Table 4.6 comparisons, run by run.
#  D4  Section 4.6: non-existing methods in the final rankings (method name not declared anywhere in the project).
#  D5  Fig. 4.3 data: share of bugs kept and share correct when at least k runs agree on the first method.
#  D6  Section 4.12 hybrid: MA-debate list filled up to five with Ochiai's top methods (Cell 23 method).
#  D7  The raw answers behind the matching cases still open: gpt-oss SA (51) on Closure-10 / Time-22 (list as
#      returned) and the inner-class answers of SA-sameFiles on Closure-89 / Closure-137 (100 new bugs).
import csv, gzip, json, re, statistics
from collections import defaultdict, Counter, OrderedDict
from math import comb

AN = OUT_DIR / 'analysis'
AN.mkdir(exist_ok=True)
OUT = AN / 'advisor_last_numbers_cell48.md'
assert not OUT.exists(), f'{OUT} exists - rename it first (this cell never overwrites)'
L = []


def out(s=''):
    print(s)
    L.append(s)


def nf15(f):
    return str(f).strip().rsplit('/', 1)[-1].replace('.java', '').split('$')[0]


def nf34(f):
    name = str(f).strip().rsplit('/', 1)[-1].replace('.java', '')
    return name if name.startswith('$') else name.split('$')[0]


def nm(m):
    return str(m).strip().split('(')[0].rsplit('.', 1)[-1].strip()


def as_list(x):
    return [i for i in x if isinstance(i, dict)] if isinstance(x, list) else []


def tolerant_json(text):
    t = re.sub(r'^```(?:json)?\s*|\s*```$', '', str(text).strip())
    try:
        return json.loads(t)
    except Exception:
        m = re.search(r'\{.*\}', t, re.S)
        try:
            return json.loads(m.group(0)) if m else {}
        except Exception:
            return {}


def mcnemar(x, y):
    m = x + y
    return 1.0 if m == 0 else min(1.0, 2 * sum(comb(m, i) for i in range(min(x, y) + 1)) / 2 ** m)


def read_bugs(path):
    with open(path) as f:
        return [(r['project'], int(r['bug_id'])) for r in csv.DictReader(f)]


def read_truth(path, nf):
    t = defaultdict(set)
    with open(path) as f:
        for r in csv.DictReader(f):
            if r['method']:
                t[(r['project'], int(r['bug_id']))].add((nf(r['file']), nm(r['method'])))
    return t


M = read_bugs(BASE / 'hard_bugs.csv')
T15, T34 = read_truth(BASE / 'ground_truth_all.csv', nf15), read_truth(BASE / 'ground_truth_all.csv', nf34)
EXT = BASE / 'hard_bugs_gptoss_ext_sample100.csv'
X = read_bugs(EXT) if EXT.exists() else []
X34 = read_truth(BASE / 'ground_truth_all_ext.csv', nf34) if X else {}


def states(run, bugs, fixed):
    d = OUT_DIR / (f'MA_states_{run}_fixr2' if fixed else f'MA_states_{run}')
    res = {}
    for b in bugs:
        p = d / f'{b[0]}_{b[1]}.json'
        if p.exists():
            res[b] = json.loads(p.read_text())
    return res if len(res) == len(bugs) else None


def sa(run):
    res = {}
    with open(OUT_DIR / f'SA_results_{run}.csv') as f:
        for r in csv.DictReader(f):
            if r['status'] == 'ok':
                res[(r['project'], int(r['bug_id']))] = as_list(json.loads(r['methods'] or '[]'))
    return res


def rank15(lst, tr):
    for i, it in enumerate(lst, 1):
        if (nf15(it.get('file', '')), nm(it.get('method', ''))) in tr:
            return i
    return None


GEM = ['ma_run', 'ma_run2', 'ma_run3']
TEAMS = [('Gemini team (3 runs)', GEM, M, T34), ('gpt-oss team (51)', ['gptoss_ma_run1'], M, T34),
         ('mixed team', ['mixed_ma_run1'], M, T34)]
if X:
    TEAMS.append(('gpt-oss team (100 new bugs)', ['ext_gptoss_ma_run1', 'ext_gptoss_ma_run2', 'ext_gptoss_ma_run3'],
                  X, X34))
out('# Last numbers that depend on MA-debate (Cell 48)')
out('No model calls. "original" must equal the thesis; "fixed" = debate round 2 re-run in Cell 45.')

# ---------------------------------------------------------------------------------------------- D1
out('\n## D1. Table 4.16 / Figs. 4.2, 4.7: Critic proposed a correct method (Cell 37 definition: any correct '
    'alternative of the Critic, any round; thesis: Gemini 5.3, gpt-oss 51: 14, mixed 15, 100 new bugs 24.3)')
for name, runs, bugs, tr in TEAMS:
    for fixed in (False, True):
        vals = []
        for run in runs:
            st = states(run, bugs, fixed)
            if st is None:
                vals = None
                break
            vals.append(sum(any((nf34(x.get('file', '')), nm(x.get('method', ''))) in tr[b]
                                for c in st[b]['calls'] if c['agent'].startswith('critic')
                                for x in as_list(tolerant_json(c['answer']).get('alternatives')))
                            for b in bugs))
        out(f'- {name}, {"fixed" if fixed else "original"}: ' +
            ('runs incomplete' if vals is None else f'{statistics.mean(vals):.1f} (per run {vals})'))

# ---------------------------------------------------------------------------------------------- D2 / D3 / D5
SA = [sa(r) for r in ('hard_run1', 'hard_run2', 'hard_run3')]
bud = {}
for b in M:
    score, best, first = defaultdict(float), {}, {}
    for ri, d in enumerate(SA):
        for r, it in enumerate(d[b][:5], 1):
            k = (nf15(it.get('file', '')), nm(it.get('method', '')))
            score[k] += 1 / r
            best[k] = min(best.get(k, 99), r)
            first.setdefault(k, ri)
    bud[b] = [{'file': k[0] + '.java', 'method': k[1]} for k in sorted(score, key=lambda k: (-score[k], best[k],
                                                                                             first[k]))[:5]]
ORIG = [states(r, M, False) for r in GEM]
FIX = [states(r, M, True) for r in GEM]
VERS = [('original', ORIG)] + ([('fixed', FIX)] if all(FIX) else [])

out('\n## D2. Section 4.4 (thesis: localized at Top-5 in at least one run: MA-coop 38, MA-debate 39, MA-hyp 41, '
    'SA-budget 38; no correct method at rank 4 or 5 in any run)')
for tag, runs in VERS:
    ever = sum(any((r := rank15(as_list(st[b].get('ranking_debate')), T15[b])) is not None and r <= 5 for st in runs)
               for b in M)
    r45 = sum(1 for st in runs for b in M if rank15(as_list(st[b].get('ranking_debate')), T15[b]) in (4, 5))
    out(f'- MA-debate {tag}: localized in at least one run {ever}; correct method at rank 4 or 5: {r45} bug-runs')

out('\n## D3. Section 4.4 per-run sensitivity (thesis: lowest p 0.092, MA-debate vs SA-budget, run 1, Top-5, 3 vs 10)')
for tag, runs in VERS:
    best = (2, '')
    for i, st in enumerate(runs):
        deb = {b: rank15(as_list(st[b].get('ranking_debate')), T15[b]) for b in M}
        coop = {b: rank15(as_list(st[b].get('ranking_coop')), T15[b]) for b in M}
        others = {'SA': {b: rank15(SA[i][b], T15[b]) for b in M}, 'SA-budget': {b: rank15(bud[b], T15[b]) for b in M},
                  'MA-coop': coop}
        for oname, o in others.items():
            for k in (1, 5):
                a = {b: deb[b] is not None and deb[b] <= k for b in M}
                c = {b: o[b] is not None and o[b] <= k for b in M}
                x, y = sum(a[b] and not c[b] for b in M), sum(c[b] and not a[b] for b in M)
                p = mcnemar(x, y)
                if p < best[0]:
                    best = (p, f'run {i + 1}, MA-debate vs {oname}, Top-{k}, {x} vs {y}')
    out(f'- {tag}: lowest p = {best[0]:.3f} ({best[1]}) [MA-debate comparisons only]')

out('\n## D5. Fig. 4.3 data (most frequent first method; k = minimum number of agreeing runs; kept = bugs that keep '
    'an answer, correct = of those, how many are a faulty method)')


def first_key(lst):
    for it in lst:
        k = (nf15(it.get('file', '')), nm(it.get('method', '')))
        if k[1]:
            return k
    return None


for tag, runs in VERS:
    for lname, lists in (('MA-debate (3 runs)', lambda b: [as_list(st[b].get('ranking_debate')) for st in runs]),
                         ('SA + MA-debate (6 runs)', lambda b: [d[b] for d in SA] +
                          [as_list(st[b].get('ranking_debate')) for st in runs])):
        agree = []
        for b in M:
            keys = [first_key(x) for x in lists(b)]
            cnt = Counter(k for k in keys if k)
            if cnt:
                k, c = max(cnt.items(), key=lambda kv: (kv[1], -keys.index(kv[0])))
                agree.append((c, k in T15[b]))
        n = len(lists(M[0]))
        pts = []
        for k in range(n, 0, -1):
            kept = [x for x in agree if x[0] >= k]
            pts.append(f'k={k}: kept {len(kept)}/{len(M)}, correct {sum(c for _, c in kept)}')
        out(f'- {lname}, {tag}: ' + '; '.join(pts))

# ---------------------------------------------------------------------------------------------- D4
out('\n## D4. Section 4.6: methods in the final rankings that do not exist in the project (thesis, MA-debate: 3 of '
    '115, 1 of 114, 4 of 118)')
DECL = {}


def declared(b):
    """Names of all methods / constructors declared anywhere in the buggy source (regex on declarations)."""
    if b not in DECL:
        with gzip.open(SNAP_DIR / f'{b[0]}_{b[1]}.json.gz', 'rt', encoding='utf-8') as fh:
            files = json.load(fh)['files']
        names = set()
        pat = re.compile(r'(?:[\w\]>]\s+|^\s*|\s)(\w+)\s*\([^;{}()]*(?:\([^)]*\)[^;{}()]*)*\)\s*(?:throws[\w\s,.]+)?\{',
                         re.M)
        for src in files.values():
            names.update(m.group(1) for m in pat.finditer(src))
        DECL[b] = names - {'if', 'for', 'while', 'switch', 'catch', 'synchronized', 'return', 'new'}
    return DECL[b]


for tag, runs in VERS:
    parts = []
    for st in runs:
        items = [(b, it) for b in M for it in as_list(st[b].get('ranking_debate'))]
        bad = sum(1 for b, it in items if nm(it.get('method', '')) and nm(it.get('method', '')) not in declared(b))
        parts.append(f'{bad} of {len(items)}')
    out(f'- MA-debate {tag}: ' + ', '.join(parts))

# ---------------------------------------------------------------------------------------------- D6
out('\n## D6. Section 4.12 hybrid: MA-debate filled up to five with Ochiai\'s top methods (Cell 23 method; thesis: '
    'team Top-5 54.3% -> hybrid 69.1%, Top-1 49.4%)')
sb_path = OUT_DIR / 'SBFL_ochiai_v2.csv'
if sb_path.exists():
    sbfl = {}
    with open(sb_path) as f:
        for r in csv.DictReader(f):
            if r['status'] == 'ok' and r.get('top5'):
                lst = []
                for x in json.loads(r['top5']):
                    fl, _, me = x.split('=')[0].rpartition('.')
                    lst.append({'file': fl, 'method': me})
                sbfl[(r['project'], int(r['bug_id']))] = lst

    def dd(items):
        seen, res = set(), []
        for it in items:
            k = (nf34(it.get('file', '')), nm(it.get('method', '')))
            if k[1] and k not in seen:
                seen.add(k)
                res.append(it)
        return res

    hb = [b for b in M if b in sbfl]
    for tag, runs in VERS:
        res = defaultdict(list)
        for st in runs:
            for b in hb:
                team = dd(as_list(st[b].get('ranking_debate')))[:5]
                for lst, name in ((team, 'team'), (dd(team + sbfl[b])[:5], 'hybrid')):
                    ks = [(nf34(x.get('file', '')), nm(x.get('method', ''))) for x in lst[:5]]
                    res[(name, 1)].append(bool(ks) and ks[0] in T34[b])
                    res[(name, 5)].append(any(k in T34[b] for k in ks))
        out(f'- {tag} ({len(hb)} bugs): team Top-1 {100 * statistics.mean(res[("team", 1)]):.1f}%, Top-5 '
            f'{100 * statistics.mean(res[("team", 5)]):.1f}%; hybrid Top-1 {100 * statistics.mean(res[("hybrid", 1)]):.1f}%, '
            f'Top-5 {100 * statistics.mean(res[("hybrid", 5)]):.1f}%')
else:
    out('- SBFL_ochiai_v2.csv not found')

# ---------------------------------------------------------------------------------------------- D7
out('\n## D7. Raw answers behind the remaining matching cases')
G1 = sa('gptoss_sa_run1') if (OUT_DIR / 'SA_results_gptoss_sa_run1.csv').exists() else {}
for b, meth in ((('Closure', 10), 'mayBeString'), (('Time', 22), 'BasePeriod')):
    if b in G1:
        out(f'- gpt-oss SA (51), {b[0]}-{b[1]}, full list as returned: ' +
            '; '.join(f'#{i} {it.get("file", "")} / {it.get("method", "")}' for i, it in enumerate(G1[b], 1)))
for run in ('same_ext_gptoss_run1', 'same_ext_gptoss_run2', 'same_ext_gptoss_run3'):
    p = OUT_DIR / f'SAsame_results_{run}.csv'
    if not p.exists():
        continue
    with open(p) as f:
        rows = {(r['project'], int(r['bug_id'])): r for r in csv.DictReader(f) if r['status'] == 'ok'}
    for b, meth in ((('Closure', 89), 'canCollapseUnannotatedChildNames'), (('Closure', 137), 'visit')):
        if b in rows:
            lst = as_list(json.loads(rows[b]['methods'] or '[]'))
            hits = [f'#{i} {it.get("file", "")} / {it.get("method", "")}' for i, it in enumerate(lst, 1)
                    if nm(it.get('method', '')) == meth]
            out(f'- SA-sameFiles {run}, {b[0]}-{b[1]}: files read {json.loads(rows[b].get("files") or "[]")}; '
                f'answers naming {meth}: {"; ".join(hits) or "none"}')

OUT.write_text('\n'.join(L), encoding='utf-8')
print(f'\nSaved: {OUT}')

# === Cell 41: INDEPENDENT recomputation of the paper's numbers from the raw files (no model calls, no cost) ===
# Needs only Cell 1 (BASE, OUT_DIR). Reads raw model outputs + answer keys; writes ONE new file:
#   results_L2/analysis/verify_cell41.md   (never overwrites)
# Written from scratch: it does NOT import or reuse the analysis code of Cells 15, 18, 23, 34, 35, 37.
# Matching rule (as stated in the paper): a ranked item is correct if (file basename without ".java" and without
# inner-class suffix, method name without parameters/qualifier) is in the answer key of that bug; duplicate items
# are dropped; only the first 5 distinct items count. Missing / failed answers count as "not found" here
# (the thesis repeated failed calls, so every final file should be complete - the cell reports any gap).
# Unit of analysis = bug; 3 runs -> majority (found in >= 2 of 3 runs). Exact McNemar = two-sided binomial test.
import csv, json, re, random, statistics
from collections import defaultdict
from pathlib import Path

try:
    from scipy.stats import binomtest
    def mcnemar_p(a, b):
        return binomtest(a, a + b, 0.5).pvalue if a + b else 1.0
except Exception:                                   # exact fallback without scipy
    from math import comb
    def mcnemar_p(a, b):
        n, k = a + b, min(a, b)
        return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n) if n else 1.0

AN = OUT_DIR / 'analysis'
AN.mkdir(exist_ok=True)
OUT = AN / 'verify_cell41.md'
assert not OUT.exists(), f'{OUT} exists - rename it first (this cell never overwrites)'
L = []


def say(s=''):
    print(s)
    L.append(s)


def nf(f):
    return re.split(r'[$.]', str(f).strip().replace('\\', '/').rsplit('/', 1)[-1].removesuffix('.java'))[0]


def nm(m):
    return str(m).strip().split('(')[0].split('.')[-1].strip()


def key(it):
    return (nf(it.get('file', '')), nm(it.get('method', ''))) if isinstance(it, dict) else ('', '')


def read_key(path):
    t = defaultdict(set)
    with open(path) as f:
        for r in csv.DictReader(f):
            if r.get('method'):
                t[(r['project'], int(r['bug_id']))].add((nf(r['file']), nm(r['method'])))
    return t


def read_bugs(path):
    with open(path) as f:
        return [(r['project'], int(r['bug_id'])) for r in csv.DictReader(f)]


def rank(items, truth):
    seen, k = set(), 0
    for it in items if isinstance(items, list) else []:
        kk = key(it)
        if not kk[1] or kk in seen:
            continue
        seen.add(kk)
        k += 1
        if k > 5:
            break
        if kk in truth:
            return k
    return None


def loose_json(s):
    s = re.sub(r'^```(?:json)?\s*|\s*```$', '', str(s).strip())
    for cand in (s, (re.search(r'\{.*\}', s, re.S) or [None])[0]):
        try:
            return json.loads(cand) if cand else {}
        except Exception:
            pass
    return {}


def load_sa(run, bugs, truth):
    p = OUT_DIR / f'SA_results_{run}.csv'
    if not p.exists():
        return None
    got = {}
    with open(p) as f:
        for r in csv.DictReader(f):
            if r.get('status') == 'ok':
                b = (r['project'], int(r['bug_id']))
                got[b] = rank(json.loads(r.get('methods') or '[]'), truth[b])
    return {b: got.get(b) for b in bugs}, sum(b not in got for b in bugs)


def load_ma(run, bugs, truth, field):
    d = OUT_DIR / f'MA_states_{run}'
    if not d.exists():
        return None
    res, miss = {}, 0
    for b in bugs:
        p = d / f'{b[0]}_{b[1]}.json'
        if not p.exists():
            res[b], miss = None, miss + 1
            continue
        st = json.loads(p.read_text())
        if field == 'hyp':
            items = [x for c in st.get('calls', []) if c.get('agent') == 'hypothesis'
                     for x in (loose_json(c.get('answer', '')).get('hypotheses') or [])]
        else:
            items = st.get(field) or []
        res[b] = rank(items, truth[b])
    return res, miss


def config(kind, runs, bugs, truth, field=None):
    out = []
    for run in runs:
        r = load_sa(run, bugs, truth) if kind == 'SA' else load_ma(run, bugs, truth, field)
        if r is None:
            say(f'  ! missing run {run} (skipped)')
            continue
        if r[1]:
            say(f'  ! {run}: {r[1]} bugs without a final answer (counted as not found)')
        out.append(r[0])
    return out


def summary(name, runs, n):
    if not runs:
        return
    t1 = [100 * sum(r[b] == 1 for b in r) / n for r in runs]
    t5 = [100 * sum(r[b] is not None for b in r) / n for r in runs]
    mrr = [sum(1 / r[b] for b in r if r[b]) / n for r in runs]
    say(f'| {name} | {statistics.mean(t1):.1f} ({"/".join(f"{x:.0f}" for x in t1)}) | {statistics.mean(t5):.1f} | '
        f'{statistics.mean(mrr):.3f} | {len(runs)} |')
    return statistics.mean(t1)


def majority(runs, bugs, top=1):
    ok = (lambda v: v == 1) if top == 1 else (lambda v: v is not None)
    need = len(runs) // 2 + 1
    return {b: sum(ok(r[b]) for r in runs) >= need for b in bugs}


def compare(label, A, B, bugs, top=1, expect=None):
    if not A or not B:
        return
    ma, mb = majority(A, bugs, top), majority(B, bugs, top)
    a = sum(ma[b] and not mb[b] for b in bugs)
    b_ = sum(mb[b] and not ma[b] for b in bugs)
    p = mcnemar_p(a, b_)
    # bootstrap over bugs: (i) majority difference, (ii) mean-over-runs difference
    ok = (lambda v: v == 1) if top == 1 else (lambda v: v is not None)
    da = {x: statistics.mean(ok(r[x]) for r in A) - statistics.mean(ok(r[x]) for r in B) for x in bugs}
    dm = {x: ma[x] - mb[x] for x in bugs}
    rnd = random.Random(20261205)
    bs_m, bs_a = [], []
    for _ in range(5000):
        s = [rnd.choice(bugs) for _ in bugs]
        bs_m.append(100 * statistics.mean(dm[x] for x in s))
        bs_a.append(100 * statistics.mean(da[x] for x in s))
    ci = lambda v: f'[{sorted(v)[124]:+.1f}, {sorted(v)[4874]:+.1f}]'
    e = f'  | paper: {expect}' if expect else ''
    say(f'- {label} (Top-{top}): {a} vs {b_}, exact McNemar p = {p:.3f}; bootstrap 95% CI majority diff {ci(bs_m)}, '
        f'mean-of-runs diff {100 * statistics.mean(da.values()):+.1f} pts {ci(bs_a)}{e}')
    return da


def leave_one_project_out(label, da, bugs):
    projs = sorted({b[0] for b in bugs})
    vals = []
    for pr in projs:
        rest = [b for b in bugs if b[0] != pr]
        vals.append(100 * statistics.mean(da[b] for b in rest))
    say(f'- {label}: leave-one-project-out mean-of-runs diff {min(vals):+.1f} to {max(vals):+.1f} pts')


# ================================================================ 1. main study (Gemini, 51 hard bugs)
say('# Independent check of the paper numbers (Cell 41)')
TR = read_key(BASE / 'ground_truth_all.csv')
H = read_bugs(BASE / 'hard_bugs.csv')
n = len(H)
say(f'\n## 1. Gemini, {n} hard bugs (paper: SA 52.9 / 60.8 / 0.565; coop 56.9 / 62.1 / 0.593; '
    f'debate 55.6 / 64.1 / 0.592; SA-sameFiles 56.2)')
say('| configuration | Top-1 % (runs) | Top-5 % | MRR | runs |')
say('|---|---|---|---|---|')
G_SA = config('SA', ['hard_run1', 'hard_run2', 'hard_run3'], H, TR)
MA_RUNS = ['ma_run', 'ma_run2', 'ma_run3']
G_HYP = config('MA', MA_RUNS, H, TR, 'hyp')
G_COOP = config('MA', MA_RUNS, H, TR, 'ranking_coop')
G_DEB = config('MA', MA_RUNS, H, TR, 'ranking_debate')
same_runs = sorted(p.stem.removeprefix('SA_results_') for p in OUT_DIR.glob('SA_results_same*.csv')
                   if 'ext' not in p.stem)
say(f'(SA-sameFiles runs found: {same_runs})')
G_SAME = config('SA', same_runs, H, TR)
for nme, rr in (('SA', G_SA), ('MA-hyp', G_HYP), ('MA-coop', G_COOP), ('MA-debate', G_DEB), ('SA-sameFiles', G_SAME)):
    summary(nme, rr, n)
if G_SA:
    union = sum(any(r[b] is not None for r in G_SA) for b in H)
    say(f'SA found in >= 1 of 3 runs (Top-5): {union}/{n} = {100 * union / n:.1f}% (paper SA-budget Top-5: 74.5%, 38/51)')
say('')
da = compare('MA-coop vs SA', G_COOP, G_SA, H, 1, '5 vs 1, p = 0.219, CI 0 to +17.6')
compare('MA-debate vs SA', G_DEB, G_SA, H, 1)
compare('MA-coop vs MA-hyp (verification)', G_COOP, G_HYP, H, 1, '2 vs 0, p = 0.50')
compare('MA-debate vs MA-coop (debate)', G_DEB, G_COOP, H, 1)
compare('SA-sameFiles vs SA', G_SAME, G_SA, H, 1)
if da:
    leave_one_project_out('MA-coop vs SA', da, H)
    pilot = {('Chart', 15), ('Cli', 14), ('Closure', 12), ('Jsoup', 2), ('Lang', 9)}
    rest = [b for b in H if b not in pilot]
    say(f'- without the 5 pilot bugs: mean-of-runs diff {100 * statistics.mean(da[b] for b in rest):+.1f} pts '
        f'(paper: 3.9 -> 1.4)')
for nme, rr in (('SA', G_SA), ('MA-coop', G_COOP)):
    if len(rr) == 3:
        same = sum(len({rr[0][b] is not None, rr[1][b] is not None, rr[2][b] is not None}) == 1 for b in H)
        say(f'- consistency {nme}: same Top-5 outcome in all 3 runs for {same}/{n} bugs (paper: team 38, SA 37)')

# ================================================================ 2. gpt-oss on the 51 bugs
say('\n## 2. gpt-oss-120b on the same 51 bugs, 1 run (paper: SA 37.3, coop 33.3, debate 31.4)')
say('| configuration | Top-1 % (runs) | Top-5 % | MRR | runs |')
say('|---|---|---|---|---|')
O_SA = config('SA', ['gptoss_sa_run1'], H, TR)
O_COOP = config('MA', ['gptoss_ma_run1'], H, TR, 'ranking_coop')
O_DEB = config('MA', ['gptoss_ma_run1'], H, TR, 'ranking_debate')
for nme, rr in (('SA', O_SA), ('MA-coop', O_COOP), ('MA-debate', O_DEB)):
    summary(nme, rr, n)
compare('gpt-oss MA-coop vs SA', O_COOP, O_SA, H, 1, '3 vs 5, p = 0.727')
compare('Gemini team (debate, majority) vs gpt-oss team (debate)', G_DEB, O_DEB, H, 1, '16 vs 2, p = 0.001')

# ================================================================ 3. replication: gpt-oss, 100 new bugs
say('\n## 3. Replication, gpt-oss-120b, 100 pre-registered bugs (paper: SA 39.0 (41/37/39), coop 43.0, debate 43.0, '
    'SA-sameFiles 41.7)')
TRX = read_key(BASE / 'ground_truth_all_ext.csv')
S = read_bugs(BASE / 'hard_bugs_gptoss_ext_sample100.csv')
m = len(S)
say('| configuration | Top-1 % (runs) | Top-5 % | MRR | runs |')
say('|---|---|---|---|---|')
R_SA = config('SA', [f'ext_gptoss_sa_run{i}' for i in (1, 2, 3)], S, TRX)
R_COOP = config('MA', [f'ext_gptoss_ma_run{i}' for i in (1, 2, 3)], S, TRX, 'ranking_coop')
R_DEB = config('MA', [f'ext_gptoss_ma_run{i}' for i in (1, 2, 3)], S, TRX, 'ranking_debate')
R_SAME = config('SA', [f'same_ext_gptoss_run{i}' for i in (1, 2, 3)], S, TRX)
for nme, rr in (('SA', R_SA), ('MA-coop', R_COOP), ('MA-debate', R_DEB), ('SA-sameFiles', R_SAME)):
    summary(nme, rr, m)
dr = compare('MA-coop vs SA', R_COOP, R_SA, S, 1, '6 vs 3, p = 0.508, CI -1.0 to +9.0')
compare('MA-debate vs SA', R_DEB, R_SA, S, 1, '11 vs 6, p = 0.332')
compare('SA-sameFiles vs SA', R_SAME, R_SA, S, 1)
if dr:
    leave_one_project_out('MA-coop vs SA', dr, S)
if G_COOP and G_SA and R_COOP and R_SA:
    a = sum(majority(G_COOP, H)[b] and not majority(G_SA, H)[b] for b in H) + \
        sum(majority(R_COOP, S)[b] and not majority(R_SA, S)[b] for b in S)
    c = sum(majority(G_SA, H)[b] and not majority(G_COOP, H)[b] for b in H) + \
        sum(majority(R_SA, S)[b] and not majority(R_COOP, S)[b] for b in S)
    say(f'- pooled (exploratory): {a} vs {c}, exact p = {mcnemar_p(a, c):.3f} (paper: 11 vs 4, p = 0.12)')


# ================================================================ 4. design sensitivity (Monte Carlo, exact McNemar)
def power(nb, diff, disc, sims=1000, rnd=random.Random(7)):
    p10, p01 = (disc + diff) / 2, (disc - diff) / 2
    hits = 0
    for _ in range(sims):
        a = b = 0
        for _ in range(nb):
            u = rnd.random()
            a += u < p10
            b += p10 <= u < p10 + p01
        hits += mcnemar_p(a, b) < 0.05
    return hits / sims


say('\n## 4. Design sensitivity (exact McNemar, alpha 0.05; discordance = observed rate)')
for nb, disc in ((51, 6 / 51), (100, 9 / 100)):
    for disc_x in (disc, 0.2):
        md = next((d for d in [x / 100 for x in range(2, 41)] if d < disc_x and power(nb, d, disc_x) >= 0.8), None)
        say(f'- {nb} bugs, discordant share {disc_x:.2f}: smallest difference with 80% power = '
            f'{f"{100 * md:.0f} pts" if md else "> discordance (not reachable)"}')
say('(paper: about 8-16 points with 51/100 bugs; 4 points needs about 400-800 bugs)')

OUT.write_text('\n'.join(L), encoding='utf-8')
print(f'\nSaved: {OUT}')

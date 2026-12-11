# === Cell 42: per-bug CONDITIONAL analysis of file selection (no model calls, no cost) ===
# Needs only Cell 1 (BASE, OUT_DIR). Standalone: own helpers, reads only stored answers and answer keys.
# Question (ChatGPT review of the paper PDF): the paper's "Top-1 / faulty file read" is a ratio of MEANS.
# Here we use each bug-run: was a faulty file read in that run? was a faulty method ranked first?
#   P(Top-1 | faulty file read) and P(Top-1 | not read) per configuration,
#   and the team-minus-SA difference of P(Top-1 | read) with a bootstrap CI over bugs (cluster = bug).
# File read: SA = its own picked files; team = the union of files chosen by both agents ('files' in the state);
# SA-sameFiles = the files of the paired team run (it received exactly those files).
# Writes ONE new file: results_L2/analysis/conditional_cell42.md (never overwrites).
import csv, json, re, random, statistics
from collections import defaultdict

AN = OUT_DIR / 'analysis'
AN.mkdir(exist_ok=True)
OUT = AN / 'conditional_cell42.md'
assert not OUT.exists(), f'{OUT} exists - rename it first (this cell never overwrites)'
L = []


def say(s=''):
    print(s)
    L.append(s)


def nf(f):
    """File key: basename without .java and without inner-class suffix."""
    return re.split(r'[$.]', str(f).strip().replace('\\', '/').rsplit('/', 1)[-1].removesuffix('.java'))[0]


def nm(m):
    return str(m).strip().split('(')[0].split('.')[-1].strip()


def key(it):
    return (nf(it.get('file', '')), nm(it.get('method', ''))) if isinstance(it, dict) else ('', '')


def read_truth(path):
    meth, files = defaultdict(set), defaultdict(set)
    with open(path) as f:
        for r in csv.DictReader(f):
            b = (r['project'], int(r['bug_id']))
            files[b].add(nf(r['file']))
            if r.get('method'):
                meth[b].add((nf(r['file']), nm(r['method'])))
    return meth, files


def read_bugs(path):
    with open(path) as f:
        return [(r['project'], int(r['bug_id'])) for r in csv.DictReader(f)]


def top1(items, truth):
    """True if the first distinct, named item is a faulty method (same matching rule as Cell 41)."""
    for it in items if isinstance(items, list) else []:
        k = key(it)
        if k[1]:
            return k in truth
    return False


def state(run, b):
    p = OUT_DIR / f'MA_states_{run}' / f'{b[0]}_{b[1]}.json'
    return json.loads(p.read_text()) if p.exists() else None


def sa_rows(path):
    out = {}
    if not path.exists():
        return None
    with open(path) as f:
        for r in csv.DictReader(f):
            if r.get('status') == 'ok':
                out[(r['project'], int(r['bug_id']))] = r
    return out


def collect(kind, runs, bugs, TRM, TRF, field=None, team_runs=None):
    """Per bug: list of (read, top1) over runs. Missing answers are skipped and reported."""
    per = defaultdict(list)
    missing = 0
    for i, run in enumerate(runs):
        if kind in ('SA', 'SAME'):
            rows = sa_rows(OUT_DIR / (f'SA_results_{run}.csv' if kind == 'SA' else f'SAsame_results_{run}.csv'))
            if rows is None:
                say(f'  ! file for run {run} not found (skipped)')
                continue
        for b in bugs:
            if kind == 'MA':
                st = state(run, b)
                if st is None:
                    missing += 1
                    continue
                read = any(nf(x) in TRF[b] for x in st.get('files', []))
                per[b].append((read, top1(st.get(field) or [], TRM[b])))
            else:
                r = rows.get(b)
                if r is None:
                    missing += 1
                    continue
                if kind == 'SA':
                    picked = json.loads(r.get('picked_files') or '[]')
                else:
                    st = state(team_runs[i], b)
                    picked = st.get('files', []) if st else []
                read = any(nf(x) in TRF[b] for x in picked)
                per[b].append((read, top1(json.loads(r.get('methods') or '[]'), TRM[b])))
    if missing:
        say(f'  ! {missing} bug-runs without an answer were skipped')
    return per


def rates(per, bugs):
    rd = [x for b in bugs for x in per.get(b, []) if x[0]]
    nr = [x for b in bugs for x in per.get(b, []) if not x[0]]
    n_all = sum(len(per.get(b, [])) for b in bugs)
    f = lambda v: (sum(t for _, t in v), len(v))
    return f(rd), f(nr), n_all


def cond(per, bugs):
    a = sum(t for b in bugs for r, t in per.get(b, []) if r)
    n = sum(1 for b in bugs for r, _ in per.get(b, []) if r)
    return a / n if n else float('nan')


def report(title, configs, bugs, ref='SA', team=('MA-coop', 'MA-debate')):
    say(f'\n## {title}')
    say('| configuration | bug-runs | faulty file read | Top-1 if read | Top-1 if NOT read | Top-1 overall |')
    say('|---|---|---|---|---|---|')
    for name, per in configs.items():
        (a, n), (c, m), tot = rates(per, bugs)
        pc = lambda x, y: f'{x}/{y} = {100 * x / y:.1f}%' if y else '-'
        say(f'| {name} | {tot} | {n} ({100 * n / tot:.1f}%) | {pc(a, n)} | {pc(c, m)} | {pc(a + c, tot)} |')
    rnd = random.Random(20261205)
    for t in team:
        if t not in configs or ref not in configs:
            continue
        d0 = cond(configs[t], bugs) - cond(configs[ref], bugs)
        bs = []
        for _ in range(5000):
            s = [rnd.choice(bugs) for _ in bugs]
            bs.append(cond(configs[t], s) - cond(configs[ref], s))
        bs = sorted(x for x in bs if x == x)
        lo, hi = bs[int(0.025 * len(bs))], bs[int(0.975 * len(bs)) - 1]
        say(f'- {t} minus {ref}, Top-1 if faulty file read: {100 * d0:+.1f} pts, bootstrap 95% CI over bugs '
            f'[{100 * lo:+.1f}, {100 * hi:+.1f}]')
    say('Reading: if the team minus SA difference "if read" is near 0 while the team reads the faulty file more often, '
        'the team\'s lead is associated with file selection, not with better ranking once the file is read.')


say('# Conditional file-selection analysis (Cell 42)')
TRM, TRF = read_truth(BASE / 'ground_truth_all.csv')
H = read_bugs(BASE / 'hard_bugs.csv')
MA = ['ma_run', 'ma_run2', 'ma_run3']
G = {'SA': collect('SA', ['hard_run1', 'hard_run2', 'hard_run3'], H, TRM, TRF),
     'SA-sameFiles': collect('SAME', [f'same_ma_run{i}' for i in (1, 2, 3)], H, TRM, TRF, team_runs=MA),
     'MA-coop': collect('MA', MA, H, TRM, TRF, 'ranking_coop'),
     'MA-debate': collect('MA', MA, H, TRM, TRF, 'ranking_debate')}
report(f'gemini-3.5-flash, {len(H)} hard bugs, 3 runs each (paper ratio of means: SA 69%, SA-sameFiles 70%, '
       'MA-coop 71%, MA-debate 69%)', G, H)

XM, XF = read_truth(BASE / 'ground_truth_all_ext.csv')
S = read_bugs(BASE / 'hard_bugs_gptoss_ext_sample100.csv')
XMA = [f'ext_gptoss_ma_run{i}' for i in (1, 2, 3)]
R = {'SA': collect('SA', [f'ext_gptoss_sa_run{i}' for i in (1, 2, 3)], S, XM, XF),
     'SA-sameFiles': collect('SAME', [f'same_ext_gptoss_run{i}' for i in (1, 2, 3)], S, XM, XF, team_runs=XMA),
     'MA-coop': collect('MA', XMA, S, XM, XF, 'ranking_coop'),
     'MA-debate': collect('MA', XMA, S, XM, XF, 'ranking_debate')}
report(f'gpt-oss-120b replication, {len(S)} bugs, 3 runs each (paper ratio of means: SA 58%, team 59%)', R, S)

OUT.write_text('\n'.join(L), encoding='utf-8')
print(f'\nSaved: {OUT}')

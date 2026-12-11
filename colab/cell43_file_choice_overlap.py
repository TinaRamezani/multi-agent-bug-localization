# === Cell 43: file count, file overlap and "both read the faulty file" analysis (no model calls, no cost) ===
# Needs only Cell 1 (BASE, OUT_DIR). Standalone: own helpers, reads only stored answers and answer keys.
# Questions (ChatGPT review of the 20-page PDF):
#   A) The single agent picks at most 3 files; the team's two file choosers can give up to 6 (their union).
#      How many files did each configuration really read, and how much did the two team choices overlap?
#   B) Cell 42 compared "Top-1 if the faulty file was read" over DIFFERENT sets of bug-runs.
#      Here: pair SA run i with team run i, keep only the bug-runs where BOTH read a faulty file,
#      and compare Top-1 on exactly that set (paired, discordant counts, bootstrap CI over bugs).
# Pairing of runs: Gemini hard_run1<->ma_run, hard_run2<->ma_run2, hard_run3<->ma_run3;
#                  gpt-oss ext_gptoss_sa_runI <-> ext_gptoss_ma_runI (I = 1, 2, 3; the runs were interleaved).
# Writes ONE new file: results_L2/analysis/files_overlap_cell43.md (never overwrites).
import csv, json, re, random, statistics
from collections import defaultdict

AN = OUT_DIR / 'analysis'
AN.mkdir(exist_ok=True)
OUT = AN / 'files_overlap_cell43.md'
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
    """True if the first named item is a faulty method (same matching rule as Cells 41 and 42)."""
    for it in items if isinstance(items, list) else []:
        k = key(it)
        if k[1]:
            return k in truth
    return False


def fset(lst):
    """Distinct file keys of a list of paths."""
    return {nf(x) for x in (lst or []) if str(x).strip()}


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


def mean(v):
    return statistics.mean(v) if v else float('nan')


def study(title, pairs, bugs, TRM, TRF):
    """pairs: list of (SA run id, team run id)."""
    say(f'\n## {title}')
    # ---------------- A) file counts and overlap
    n_sa, n_ti, n_in, n_un, n_ov, jac = [], [], [], [], [], []
    only_ti = only_in = both = 0
    rec = []          # per bug-run records for part B: (bug, sa_read, team_read, sa_top1, coop_top1, debate_top1)
    no_split = 0
    for sa_run, ma_run in pairs:
        rows = sa_rows(OUT_DIR / f'SA_results_{sa_run}.csv')
        if rows is None:
            say(f'  ! SA_results_{sa_run}.csv not found (pair skipped)')
            continue
        for b in bugs:
            r, st = rows.get(b), state(ma_run, b)
            if r is None or st is None:
                continue
            sa_files = fset(json.loads(r.get('picked_files') or '[]'))
            un = fset(st.get('files'))
            n_sa.append(len(sa_files))
            n_un.append(len(un))
            if 'files_ti' in st and 'files_inspector' in st:
                ti, ins = fset(st['files_ti']), fset(st['files_inspector'])
                n_ti.append(len(ti))
                n_in.append(len(ins))
                n_ov.append(len(ti & ins))
                jac.append(len(ti & ins) / len(ti | ins) if ti | ins else 1.0)
                hit_ti, hit_in = bool(ti & TRF[b]), bool(ins & TRF[b])
                only_ti += hit_ti and not hit_in
                only_in += hit_in and not hit_ti
                both += hit_ti and hit_in
            else:
                no_split += 1
            sa_read, team_read = bool(sa_files & TRF[b]), bool(un & TRF[b])
            rec.append((b, sa_read, team_read,
                        top1(json.loads(r.get('methods') or '[]'), TRM[b]),
                        top1(st.get('ranking_coop') or [], TRM[b]),
                        top1(st.get('ranking_debate') or [], TRM[b])))
    n = len(rec)
    if not n:
        say('  ! no paired bug-runs found')
        return
    say(f'Paired bug-runs: {n}' + (f' ({no_split} team states without separate file lists)' if no_split else ''))
    say('\n### A) How many files were read')
    say('| | mean files per bug-run | median | max |')
    say('|---|---|---|---|')
    for name, v in [('SA (own choice)', n_sa), ('Trace Interpreter choice', n_ti), ('Inspector choice', n_in),
                    ('Team union (read by the team)', n_un)]:
        if v:
            say(f'| {name} | {mean(v):.2f} | {statistics.median(v):g} | {max(v)} |')
    if n_ov:
        say(f'- Files chosen by BOTH team agents: mean {mean(n_ov):.2f} per bug-run; '
            f'mean overlap (Jaccard) {mean(jac):.2f}; identical choices in '
            f'{sum(1 for j in jac if j == 1.0)} of {len(jac)} bug-runs')
        say(f'- Faulty file found by: both agents {both}, only Trace Interpreter {only_ti}, only Inspector {only_in} '
            f'(bug-runs)')
    sa_r = sum(x[1] for x in rec)
    tm_r = sum(x[2] for x in rec)
    say(f'- Faulty file read: SA {sa_r}/{n}, team {tm_r}/{n}; '
        f'team only {sum(1 for x in rec if x[2] and not x[1])}, SA only {sum(1 for x in rec if x[1] and not x[2])}')
    # does the team simply read more files when it finds the faulty file and SA does not?
    extra = [len_u for (len_u, x) in zip(n_un, rec) if x[2] and not x[1]]
    if extra:
        say(f'- In bug-runs where only the team read a faulty file, the team read {mean(extra):.2f} files on average '
            f'(all bug-runs: {mean(n_un):.2f}; SA: {mean(n_sa):.2f})')

    # ---------------- B) Top-1 on bug-runs where BOTH read a faulty file
    say('\n### B) Top-1 on the bug-runs where BOTH SA and the team read a faulty file (same set, paired)')
    both_set = [x for x in rec if x[1] and x[2]]
    m = len(both_set)
    say(f'Bug-runs where both read a faulty file: {m} of {n} '
        f'({len({x[0] for x in both_set})} distinct bugs)')
    if not m:
        return
    sa_t = sum(x[3] for x in both_set)
    say('| configuration | Top-1 |')
    say('|---|---|')
    say(f'| SA | {sa_t}/{m} = {100 * sa_t / m:.1f}% |')
    rnd = random.Random(20261205)
    by_bug = defaultdict(list)
    for x in both_set:
        by_bug[x[0]].append(x)
    ids = list(by_bug)
    notes = []
    for j, name in [(4, 'MA-coop'), (5, 'MA-debate')]:
        t = sum(x[j] for x in both_set)
        gain = sum(1 for x in both_set if x[j] and not x[3])
        loss = sum(1 for x in both_set if x[3] and not x[j])
        say(f'| {name} | {t}/{m} = {100 * t / m:.1f}% |')
        d0 = (t - sa_t) / m
        bs = []
        for _ in range(5000):
            s = [x for b in (rnd.choice(ids) for _ in ids) for x in by_bug[b]]
            bs.append(sum(x[j] - x[3] for x in s) / len(s))
        bs.sort()
        notes.append(f'- {name} minus SA: {100 * d0:+.1f} pts; discordant bug-runs: team right only {gain}, SA right only '
            f'{loss}; bootstrap 95% CI over bugs [{100 * bs[124]:+.1f}, {100 * bs[4874]:+.1f}]')
    for x in notes:
        say(x)
    say('Reading: a difference near 0 here means that, on the same bug-runs with the faulty file in view, '
        'the team does not rank better than the single agent.')


say('# File count, overlap and paired "both read" analysis (Cell 43)')
TRM, TRF = read_truth(BASE / 'ground_truth_all.csv')
H = read_bugs(BASE / 'hard_bugs.csv')
study(f'gemini-3.5-flash, {len(H)} hard bugs',
      [('hard_run1', 'ma_run'), ('hard_run2', 'ma_run2'), ('hard_run3', 'ma_run3')], H, TRM, TRF)

XM, XF = read_truth(BASE / 'ground_truth_all_ext.csv')
S = read_bugs(BASE / 'hard_bugs_gptoss_ext_sample100.csv')
study(f'gpt-oss-120b replication, {len(S)} bugs',
      [(f'ext_gptoss_sa_run{i}', f'ext_gptoss_ma_run{i}') for i in (1, 2, 3)], S, XM, XF)

OUT.write_text('\n'.join(L), encoding='utf-8')
print(f'\nSaved: {OUT}')

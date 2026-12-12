# === Cell 52: sensitivity of the results to the 18 flagged round-2 labels (NO model calls, NO cost, ~1 min) ===
# Reads only the corrected states MA_states_<run>_fixr2 (data/raw_outputs_fixr2.zip) and the answer keys
# ground_truth_all.csv / ground_truth_all_ext.csv. Writes ONE new file
# results_L2/analysis/flagged_labels_sensitivity_cell52.md (never overwrites anything).
# Question: Cell 51 flagged 18 potentially inconsistent round-2 labels in 17 bug-runs. Could they change the results?
# Check 1: in each flagged bug-run, compare the rank of the first faulty method before the debate (cooperative
#          ranking) and after the corrected debate.
# Check 2 (sensitivity): replace the debate ranking of every flagged bug-run by its cooperative ranking, i.e. assume
#          the debate had no effect there, and recompute Top-1 / Top-5 of MA-debate for every affected configuration.
# Matching rule = Cells 34/35 (Tables 4.14 and 4.16): split file names at '$' (a leading '$' is kept), method name
# without class prefix and parameters, duplicate methods removed, first five items.
import csv, glob, json, re
from collections import Counter, defaultdict

AN = OUT_DIR / 'analysis'
AN.mkdir(exist_ok=True)
OUT = AN / 'flagged_labels_sensitivity_cell52.md'
assert not OUT.exists(), f'{OUT} exists - rename it first (this cell never overwrites)'
L = []


def out(s=''):
    print(s, flush=True)
    L.append(s)


def norm_file(f):
    name = str(f).strip().rsplit('/', 1)[-1].replace('.java', '')
    return name if name.startswith('$') else name.split('$')[0]


def norm_method(m):
    return str(m).strip().split('(')[0].rsplit('.', 1)[-1].strip()


def key_of(it):
    return (norm_file(it.get('file', '')), norm_method(it.get('method', '')))


def dedup(items):
    seen, res = set(), []
    for it in items or []:
        if not isinstance(it, dict):
            continue
        k = key_of(it)
        if k[1] and k not in seen:
            seen.add(k)
            res.append(it)
    return res


def load_truth(path):
    t = defaultdict(set)
    with open(path) as f:
        for r in csv.DictReader(f):
            if r['method']:
                t[(r['project'], int(r['bug_id']))].add((norm_file(r['file']), norm_method(r['method'])))
    return t


TRUTH = {'main': load_truth(BASE / 'ground_truth_all.csv'), 'ext': load_truth(BASE / 'ground_truth_all_ext.csv')}


def rank(items, truth, b):
    for i, it in enumerate(dedup(items)[:5], 1):
        if key_of(it) in truth[b]:
            return i
    return None


# same keyword search as Cell 51 (reason seems to agree with the Critic although the decision is 'reject')
AGREE = re.compile(r"critic is (correct|right)|critic('s| is)? (objection|point|argument)s? (is|are) (valid|correct|right)"
                   r"|i agree|we agree|agree(s)? with the critic|valid (objection|point|concern)|the critic correctly"
                   r"|critic rightly|is not the (root cause|source|origin)|not the (root cause|source)", re.I)

# configuration name in the thesis -> runs (the three replication runs use the extended answer key)
CONFIGS = {'Gemini team, 51 hard bugs (3 runs)': ['ma_run', 'ma_run2', 'ma_run3'],
           'gpt-oss-120b team, 51 hard bugs (1 run)': ['gptoss_ma_run1'],
           'Mixed team, 51 hard bugs (1 run)': ['mixed_ma_run1'],
           'Critic replay (gpt-oss Critic), 51 hard bugs (1 run)': ['critic_replay_gpt_oss_120b'],
           'gpt-oss-120b team, 100 new bugs (3 runs)': ['ext_gptoss_ma_run1', 'ext_gptoss_ma_run2', 'ext_gptoss_ma_run3']}

states, flagged, n_flags = {}, set(), 0
for run in sum(CONFIGS.values(), []):
    d = OUT_DIR / f'MA_states_{run}_fixr2'
    for p in sorted(glob.glob(str(d / '*.json'))):
        st = json.load(open(p))
        proj, bid = p.rsplit('/', 1)[1][:-5].rsplit('_', 1)
        states[(run, (proj, int(bid)))] = st
        for v in st.get('fix_r2', {}).get('verdicts_given_to_critic_r2', []):
            if (v.get('round') == 'debate round 1' and str(v.get('reply_to', '')).startswith('an objection')
                    and str(v.get('decision', '')).strip().lower() == 'reject' and AGREE.search(v.get('reason', ''))):
                flagged.add((run, (proj, int(bid))))
                n_flags += 1


def truth_for(run):
    return TRUTH['ext'] if run.startswith('ext_') else TRUTH['main']


out('# Sensitivity of the results to the flagged round-2 labels (Cell 52)')
out('Flagged labels: the potentially inconsistent round-2 labels of Cell 51 (keyword heuristic). Matching rule of '
    'Tables 4.14 / 4.16 (Cells 34 / 35). No model calls.')
out(f'\n- flagged labels: {n_flags} in {len(flagged)} bug-runs')

out('\n## Check 1: rank of the first faulty method before (cooperative) and after the corrected debate')
out('| Run | Bug | Before debate | After debate | Effect |')
out('|---|---|---|---|---|')
changed = Counter()
for run, b in sorted(flagged):
    st, t = states[(run, b)], truth_for(run)
    rc, rd = rank(st.get('ranking_coop'), t, b), rank(st.get('ranking_debate'), t, b)
    eff = 'none' if rc == rd else ('Top-1 changed' if (rc == 1) != (rd == 1) else
                                   ('Top-5 changed' if (rc is None) != (rd is None) else 'rank within Top-5 changed'))
    changed[eff] += 1
    out(f'| {run} | {b[0]}-{b[1]} | {rc or "-"} | {rd or "-"} | {eff} |')
out(f'\nSummary: {dict(changed)}')

out('\n## Check 2: MA-debate with the cooperative ranking in the flagged bug-runs (mean over runs, %)')
out('| Configuration | Flagged bug-runs | Top-1 reported | Top-1 sensitivity | Top-5 reported | Top-5 sensitivity |')
out('|---|---|---|---|---|---|')
for name, runs in CONFIGS.items():
    top1 = [0, 0]; top5 = [0, 0]; n = 0; nf = 0
    for run in runs:
        t = truth_for(run)
        for (r, b), st in states.items():
            if r != run:
                continue
            n += 1
            rd = rank(st.get('ranking_debate'), t, b)
            rs = rank(st.get('ranking_coop'), t, b) if (r, b) in flagged else rd
            nf += (r, b) in flagged
            top1[0] += rd == 1; top1[1] += rs == 1
            top5[0] += rd is not None; top5[1] += rs is not None
    out(f'| {name} | {nf} | {100 * top1[0] / n:.1f} | {100 * top1[1] / n:.1f} | {100 * top5[0] / n:.1f} | '
        f'{100 * top5[1] / n:.1f} |')
# Check 3: paired tests of the Gemini team (51 hard bugs) by majority outcome (Top-1 in at least 2 of 3 runs),
# as in Table 4.6 and Section 4.7. Single agent: rank column of SA_per_bug_hard_run{1,2,3}.csv (Cell 13).
from math import comb


def mcnemar_p(b, c):
    n, k = b + c, min(b, c)
    return 1.0 if n == 0 else min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n)


GEM = ['ma_run', 'ma_run2', 'ma_run3']
sa_top1 = defaultdict(int)
for i in (1, 2, 3):
    with open(OUT_DIR / f'SA_per_bug_hard_run{i}.csv') as f:
        for r in csv.DictReader(f):
            sa_top1[(r['project'], int(r['bug_id']))] += str(r['rank']).strip() == '1'
bugs = sorted({b for (r, b) in states if r in GEM})
maj = {'SA': {b: sa_top1[b] >= 2 for b in bugs}}
for label, use_coop_if_flagged in (('MA-debate reported', False), ('MA-debate sensitivity', True)):
    m = {}
    for b in bugs:
        hits = 0
        for r in GEM:
            st = states[(r, b)]
            items = st.get('ranking_coop') if (use_coop_if_flagged and (r, b) in flagged) else st.get('ranking_debate')
            hits += rank(items, TRUTH['main'], b) == 1
        m[b] = hits >= 2
    maj[label] = m
maj['MA-coop'] = {b: sum(rank(states[(r, b)].get('ranking_coop'), TRUTH['main'], b) == 1 for r in GEM) >= 2
                  for b in bugs}
out('\n## Check 3: Gemini team, paired Top-1 tests by majority outcome (exact McNemar)')
out('| Comparison | Reported: discordant bugs, p | Sensitivity: discordant bugs, p |')
out('|---|---|---|')
for other in ('SA', 'MA-coop'):
    cells = []
    for label in ('MA-debate reported', 'MA-debate sensitivity'):
        b_ = sum(maj[label][x] and not maj[other][x] for x in bugs)
        c_ = sum(maj[other][x] and not maj[label][x] for x in bugs)
        cells.append(f'{b_} against {c_}, p = {mcnemar_p(b_, c_):.3f}')
    out(f'| MA-debate vs {other} | {cells[0]} | {cells[1]} |')
out('\nReading: the sensitivity values assume that the debate had no effect in the flagged bug-runs. They show how '
    'much the results move under that assumption; they do not show what a re-run with corrected labels would '
    'return.')
OUT.write_text('\n'.join(L), encoding='utf-8')
print(f'\nSaved: {OUT}')

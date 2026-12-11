# === Cell 41c: independent check of the SECONDARY paper numbers (run right after Cell 41 / 41b; no cost) ===
# Uses the evaluator of Cell 41 (rank, key, nf, nm, loose_json, majority, compare, summary, H, TR, S, TRX, G_SA, ...).
# Checks: critic/verifier counts, team funnel, run-agreement trust signal, mixed team, critic replay, strict hard set,
# Ochiai (if a coverage-result file is found). Own definitions are stated next to each number; small differences to
# the paper can come from definitions, large ones must be explained before submission. Writes a NEW file only.
assert 'compare' in globals() and 'G_SA' in globals(), 'Run Cell 41 first in this session'
import csv, json, re, statistics
from collections import Counter, defaultdict
OUT_C = OUT_DIR / 'analysis' / 'verify_cell41c_secondary.md'
assert not OUT_C.exists(), f'{OUT_C} exists - rename it first'
L.clear()


def items_of(x):
    return [i for i in x if isinstance(i, dict)] if isinstance(x, list) else []


def calls_of(st):
    d = defaultdict(list)
    for c in st.get('calls', []):
        d[c.get('agent', '')].append(loose_json(c.get('answer', '')))
    return d


def truth_files(path):
    t = defaultdict(set)
    with open(path) as f:
        for r in csv.DictReader(f):
            t[(r['project'], int(r['bug_id']))].add(nf(r['file']))
    return t


TF, TFX = truth_files(BASE / 'ground_truth_all.csv'), truth_files(BASE / 'ground_truth_all_ext.csv')


def states(run, bugs):
    d = OUT_DIR / f'MA_states_{run}'
    out = {}
    for b in bugs:
        p = d / f'{b[0]}_{b[1]}.json'
        if p.exists():
            out[b] = json.loads(p.read_text())
    return out


# ---------------------------------------------------------------- 1. critic and verifier
def critic_stats(runs, bugs, truth):
    c = Counter()
    for run in runs:
        for b, st in states(run, bugs).items():
            cl = calls_of(st)
            before = items_of(st.get('ranking_coop'))[:5]
            rounds = sorted({int(m.group(1)) for a in cl for m in [re.match(r'critic_r(\d+)', a)] if m})
            for r in rounds:
                ver = cl.get(f'verifier_r{r}', [{}])
                after = items_of(ver[-1].get('ranking'))[:5] if ver else []
                after = after or before
                bk, ak = [key(x) for x in before], [key(x) for x in after]
                for alt in items_of(cl[f'critic_r{r}'][-1].get('alternatives'))[:3]:
                    k = key(alt)
                    if k[1] and k not in bk:
                        ok = k in truth[b]
                        c['alt'] += 1
                        c['alt_ok'] += ok
                        c['taken_ok'] += ok and k in ak
                        c['taken_bad'] += (not ok) and k in ak
                if bk:
                    if bk[0] in truth[b]:
                        c['top_ok'] += 1
                        c['kept_ok'] += bool(ak) and ak[0] == bk[0]
                    else:
                        c['top_bad'] += 1
                        c['dropped_bad'] += bool(ak) and ak[0] != bk[0]
                before = after
    pc = lambda a, b: f'{a}/{b} ({100 * a / b:.0f}%)' if b else '-'
    say(f'| {", ".join(runs)} | {pc(c["alt_ok"], c["alt"])} | {pc(c["taken_ok"], c["alt_ok"])} | '
        f'{pc(c["taken_bad"], c["alt"] - c["alt_ok"])} | {pc(c["kept_ok"], c["top_ok"])} | {pc(c["dropped_bad"], c["top_bad"])} |')


say('# Secondary numbers, independent check (Cell 41c)')
say('\n## 1. Critic and Verifier (own definition: up to 3 NEW alternatives per Critic round; top-1 kept/dropped per round)')
say('Paper: Gemini 12/323 correct (4%), taken 58% vs 42%, correct top-1 kept 74/79 (94%), wrong dropped 27/73 (37%); '
    'gpt-oss 51 bugs 8/222; replication 38/1323 (3%).')
say('| runs | alternatives correct | correct taken | wrong taken | correct top-1 kept | wrong top-1 dropped |')
say('|---|---|---|---|---|---|')
critic_stats(['ma_run', 'ma_run2', 'ma_run3'], H, TR)
critic_stats(['gptoss_ma_run1'], H, TR)
critic_stats(['mixed_ma_run1'], H, TR)
critic_stats([f'ext_gptoss_ma_run{i}' for i in (1, 2, 3)], S, TRX)
for d in sorted(OUT_DIR.glob('MA_states_*replay*')):
    critic_stats([d.name.removeprefix('MA_states_')], H, TR)

# ---------------------------------------------------------------- 2. team funnel (Gemini, mean over 3 runs)
say('\n## 2. Team funnel, Gemini, 51 bugs, mean over 3 runs (paper: file 41.0, named by any agent 36.7, '
    'hypotheses 33.0, after verification 31.7, after debate 32.7, rank 1 28.3)')
stages = defaultdict(list)
for run in ['ma_run', 'ma_run2', 'ma_run3']:
    c = Counter()
    for b, st in states(run, H).items():
        cl, tb = calls_of(st), TR[b]
        ti = [x for a in cl['trace_interpreter'] for x in items_of(a.get('methods_on_path'))]
        ins = [x for a in cl['inspector_code'] for x in items_of(a.get('suspicious'))]
        hyp = [x for a in cl['hypothesis'] for x in items_of(a.get('hypotheses'))]
        crit = [x for a, ans in cl.items() if a.startswith('critic') for v in ans for x in items_of(v.get('alternatives'))]
        coop, deb = items_of(st.get('ranking_coop')), items_of(st.get('ranking_debate'))
        c['file'] += any(nf(f) in TF[b] for f in st.get('files', []))
        c['named (TI or Inspector)'] += any(key(x) in tb for x in ti + ins)
        c['named (any agent incl. critic)'] += any(key(x) in tb for x in ti + ins + hyp + crit + coop + deb)
        c['hypotheses top 5'] += rank(hyp, tb) is not None
        c['after verification top 5'] += rank(coop, tb) is not None
        c['after debate top 5'] += rank(deb, tb) is not None
        c['rank 1'] += rank(deb, tb) == 1
    for k, v in c.items():
        stages[k].append(v)
for k, v in stages.items():
    say(f'- {k}: {statistics.mean(v):.1f} ({"/".join(map(str, v))})')

# ---------------------------------------------------------------- 3. agreement between runs (trust signal)
say('\n## 3. Agreement between independent runs (paper: >= 5 of 6 agree on 32 bugs, 75% correct; otherwise 19 bugs, '
    '16% correct; 3 SA runs: 67% vs 28%)')


def top1_keys_sa(run):
    p = OUT_DIR / f'SA_results_{run}.csv'
    out = {}
    with open(p) as f:
        for r in csv.DictReader(f):
            if r.get('status') == 'ok':
                its = [x for x in items_of(json.loads(r.get('methods') or '[]')) if key(x)[1]]
                out[(r['project'], int(r['bug_id']))] = key(its[0]) if its else None
    return out


def top1_keys_ma(run):
    return {b: (key(items_of(st.get('ranking_debate'))[0]) if items_of(st.get('ranking_debate')) else None)
            for b, st in states(run, H).items()}


SA_K = [top1_keys_sa(r) for r in ('hard_run1', 'hard_run2', 'hard_run3')]
MA_K = [top1_keys_ma(r) for r in ('ma_run', 'ma_run2', 'ma_run3')]


def agreement(runsets, need, label):
    agree, other = [], []
    for b in H:
        ks = [rs.get(b) for rs in runsets]
        cnt = Counter(k for k in ks if k)
        top, num = cnt.most_common(1)[0] if cnt else (None, 0)
        (agree if num >= need else other).append(top in TR[b] if top else False)
    f = lambda v: f'{len(v)} bugs, {100 * sum(v) / len(v):.0f}% correct' if v else '0 bugs'
    say(f'- {label}: agree -> {f(agree)}; otherwise -> {f(other)} (most frequent top-1 judged)')


agreement(SA_K + MA_K, 5, 'SA x3 + team x3, >= 5 of 6')
agreement(SA_K, 3, 'SA x3, all 3 agree')
agreement(SA_K, 2, 'SA x3, >= 2 of 3 agree')

# ---------------------------------------------------------------- 4. mixed team
say('\n## 4. Mixed team, 51 bugs, 1 run (paper: coop 45.1 / 62.7 / 0.525; debate 47.1 / 68.6 / 0.559)')
say('| configuration | Top-1 % (runs) | Top-5 % | MRR | runs |')
say('|---|---|---|---|---|')
summary('mixed MA-coop', config('MA', ['mixed_ma_run1'], H, TR, 'ranking_coop'), n)
summary('mixed MA-debate', config('MA', ['mixed_ma_run1'], H, TR, 'ranking_debate'), n)
for d in sorted(OUT_DIR.glob('MA_states_*replay*')):
    summary(f'{d.name} (paper replay: 54.9 / 62.7 / 0.588)', config('MA', [d.name.removeprefix('MA_states_')], H, TR,
                                                                         'ranking_debate'), n)

# ---------------------------------------------------------------- 5. strict hard set (never found without code)
say('\n## 5. Strict hard set (paper: 37 bugs; accuracies 4.2-8.8 points lower; no comparison significant)')
ctrl_files = sorted(p for p in OUT_DIR.glob('control_results_*.csv') if 'gpt' not in p.name)
say(f'Gemini control files found: {[p.name for p in ctrl_files]}')
found_ever = set()
for p in ctrl_files:
    with open(p) as f:
        for r in csv.DictReader(f):
            b = (r['project'], int(r['bug_id']))
            if r.get('status') == 'ok' and b in TR and rank(json.loads(r.get('methods') or '[]'), TR[b]) is not None:
                found_ever.add(b)
STRICT = [b for b in H if b not in found_ever]
say(f'Hard bugs never localized in any Gemini control file: {len(STRICT)}')
if STRICT and len(STRICT) < n:
    sub = lambda runs: [{b: r[b] for b in STRICT} for r in runs]
    say('| configuration | Top-1 % (runs) | Top-5 % | MRR | runs |')
    say('|---|---|---|---|---|')
    for nme, rr in (('SA', G_SA), ('MA-coop', G_COOP), ('MA-debate', G_DEB)):
        summary(nme, sub(rr), len(STRICT))
    compare('strict set: MA-coop vs SA', sub(G_COOP), sub(G_SA), STRICT, 1)

# ---------------------------------------------------------------- 6. Ochiai (only if a result file exists)
say('\n## 6. Ochiai on 27 bugs (paper: Top-1 25.9%, Top-5 40.7%)')
cands = [p for p in list(OUT_DIR.rglob('*')) + list(BASE.glob('*')) if p.is_file() and p.suffix == '.csv'
         and re.search(r'ochiai|sbfl', p.name, re.I)]
say(f'Candidate files: {[str(p.relative_to(BASE)) for p in cands]}')
for p in cands:
    with open(p) as f:
        rows = list(csv.DictReader(f))
    cols = list(rows[0].keys()) if rows else []
    say(f'- {p.name}: {len(rows)} rows, columns {cols[:12]}')
    rcol = next((c for c in cols if re.fullmatch(r'(ochiai_)?rank|best_rank|first_rank', c, re.I)), None)
    if rcol and 'project' in cols and 'bug_id' in cols:
        rk = {(r['project'], int(r['bug_id'])): (int(float(r[rcol])) if r[rcol] not in ('', 'None', 'nan') else None)
              for r in rows}
        k = len(rk)
        say(f'  Top-1 {sum(v == 1 for v in rk.values())}/{k}, Top-5 {sum(v is not None and v <= 5 for v in rk.values())}/{k}'
            f' (rank column: {rcol})')
    else:
        say('  no per-bug rank column recognised - send this line to the code chat')

OUT_C.write_text('\n'.join(L), encoding='utf-8')
print(f'\nSaved: {OUT_C}')

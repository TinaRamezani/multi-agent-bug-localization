# === Cell 50: '$' file names in the Section 4.6 counts (NO model calls, NO cost, ~1 min) ===
# Needs only Cell 1 (BASE, OUT_DIR, SNAP_DIR). Writes ONE new file results_L2/analysis/dollar_files_cell50.md
# (never overwrites anything).
# Why: Cell 49 showed that the Cell 15 existence rule cuts '$Gson$Types.java' to '' and therefore counts EVERY method
# named in a '$' file as non-existing (fixed final rankings: 2/111, 1/111, 4/114 with the Cell 15 rule, 0/0/0 with
# '$' handled correctly). The same rule produced the other Section 4.6 counts (single agent 3/84, 4/89, 4/97;
# hypotheses 3/107, 4/100, 4/90). Only items whose file name starts with '$' can change between the two rules, so
# this cell lists exactly those items and says whether the method really exists in that file. Corrected count =
# Cell 15 count minus the '$' items that exist.
# It also replaces the "NOT FOUND" line of Cell 49: the team states store the answers, not the prompts, so that line
# was always 0. Here: how often an agent NAMED a method of a '$' file (the method-body tool then answered NOT FOUND).
import csv, gzip, json, re, subprocess, sys
from collections import defaultdict
try:
    import javalang
except ImportError:                       # fresh Colab runtime: install the Java parser first
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'javalang'], check=True)
    import javalang

AN = OUT_DIR / 'analysis'
AN.mkdir(exist_ok=True)
OUT = AN / 'dollar_files_cell50.md'
assert not OUT.exists(), f'{OUT} exists - rename it first (this cell never overwrites)'
L = []


def out(s=''):
    print(s, flush=True)
    L.append(s)


def base(f):
    # file name without directory and extension, '$' kept
    return str(f).strip().rsplit('/', 1)[-1].replace('.java', '')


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


def read_bugs(path):
    with open(path) as f:
        return [(r['project'], int(r['bug_id'])) for r in csv.DictReader(f)]


NAMES = {}


def exists_in_dollar_file(b, item):
    """For an item whose file starts with '$': True / False / None (cannot check), '$' kept in the name."""
    f, m = base(item.get('file', '')), nm(item.get('method', ''))
    if (b, f) not in NAMES:
        with gzip.open(SNAP_DIR / f'{b[0]}_{b[1]}.json.gz', 'rt', encoding='utf-8') as fh:
            files = json.load(fh)['files']
        names, ok = set(), False
        for p, src in files.items():
            if p.rsplit('/', 1)[-1] == f + '.java':
                try:
                    tree = javalang.parse.parse(src)
                    ok = True
                    for kind in (javalang.tree.MethodDeclaration, javalang.tree.ConstructorDeclaration):
                        for _, node in tree.filter(kind):
                            names.add(node.name)
                except Exception:
                    pass
        NAMES[(b, f)] = names if ok else None
    names = NAMES[(b, f)]
    return None if names is None else (m in names)


def states(run, bugs, fixed):
    d = OUT_DIR / (f'MA_states_{run}_fixr2' if fixed else f'MA_states_{run}')
    res = {}
    for b in bugs:
        p = d / f'{b[0]}_{b[1]}.json'
        if p.exists():
            res[b] = json.loads(p.read_text())
    return res if len(res) == len(bugs) else None


def sa_lists(run):
    p = OUT_DIR / f'SA_results_{run}.csv'
    if not p.exists():
        return None
    res = {}
    with open(p) as f:
        for r in csv.DictReader(f):
            if r.get('status') == 'ok':
                res[(r['project'], int(r['bug_id']))] = as_list(json.loads(r['methods'] or '[]'))
    return res


def hyp_list(st_b):
    for c in st_b.get('calls', []):
        if str(c.get('agent', '')).startswith('hypo'):
            return as_list(tolerant_json(c.get('answer', '')).get('hypotheses'))
    return []


def report(label, lists):
    """Print every '$' item of one run and return (number of '$' items, number that really exist)."""
    dol = [(b, it) for b in M for it in lists.get(b, []) if base(it.get('file', '')).startswith('$')]
    ex = [exists_in_dollar_file(b, it) for b, it in dol]
    n_ok = sum(x is True for x in ex)
    out(f'- {label}: {len(dol)} item(s) in a "$" file, {n_ok} of them exist -> Cell 15 count is too high by {n_ok}'
        + ''.join(f'\n    {b[0]}-{b[1]}: {it.get("file", "")} / {it.get("method", "")} -> '
                  f'{"exists" if x else ("does NOT exist" if x is False else "not checkable")}'
                  for (b, it), x in zip(dol, ex)))
    return len(dol), n_ok


M = read_bugs(BASE / 'hard_bugs.csv')
out('# "$" file names in the Section 4.6 counts (Cell 50)')
out('Only items whose file name starts with "$" are counted differently by the Cell 15 rule (always "non-existing") '
    'and by the correct rule. Corrected count = Cell 15 count minus the "$" items that exist.')

out('\n## Single agent (Gemini; thesis: 3 of 84, 4 of 89, 4 of 97)')
for run in ('hard_run1', 'hard_run2', 'hard_run3'):
    lst = sa_lists(run)
    if lst is None:
        out(f'- {run}: file not found')
    else:
        report(f'SA {run}', lst)

GEM = ('ma_run', 'ma_run2', 'ma_run3')
out('\n## Team (Gemini; thesis: hypotheses 3 of 107, 4 of 100, 4 of 90; verified / final rankings)')
for run in GEM:
    orig, fix = states(run, M, False), states(run, M, True)
    if orig is None:
        out(f'- {run}: states incomplete')
        continue
    report(f'{run} hypotheses', {b: hyp_list(orig[b]) for b in M})
    report(f'{run} verified ranking (MA-coop)', {b: as_list(orig[b].get('ranking_coop')) for b in M})
    report(f'{run} final ranking, original debate', {b: as_list(orig[b].get('ranking_debate')) for b in M})
    if fix is not None:
        report(f'{run} final ranking, fixed round 2', {b: as_list(fix[b].get('ranking_debate')) for b in M})

out('\n## How often an agent named a method of a "$" file (the method-body tool then answered NOT FOUND)')
out('Counted in the stored ANSWERS of every agent call (the prompts are not stored).')
for run in GEM:
    st = states(run, M, False)
    if st is None:
        continue
    per = defaultdict(int)
    for b in M:
        for c in st[b].get('calls', []):
            ans = str(c.get('answer', ''))
            if re.search(r'"file"\s*:\s*"[^"]*/?\$', ans):
                per[(b, c.get('agent', ''))] += 1
    out(f'- {run}: ' + (', '.join(f'{b[0]}-{b[1]} {a}' for (b, a) in sorted(per)) or 'no agent named a "$" file'))

OUT.write_text('\n'.join(L), encoding='utf-8')
print(f'\nSaved: {OUT}')

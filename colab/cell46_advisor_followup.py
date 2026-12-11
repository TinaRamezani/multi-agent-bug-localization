# === Cell 46: follow-up checks after the review of Cell 44 (NO model calls, NO cost) ===
# Needs only Cell 1 (BASE, OUT_DIR, SNAP_DIR). Run it AFTER Cell 45 and after Cell 44 (_after_fix). Reads stored
# files only; writes ONE new file results_L2/analysis/advisor_followup_cell46.md (never overwrites anything).
# B1  Table 4.13 vs 4.5 MRR (0.594 vs 0.593, 0.593 vs 0.592): the exact bug-runs where the two matching rules give
#     a different rank (Cell 15: list as returned; Cells 34/35: duplicates removed, cut at 5), and unrounded MRRs.
# B2  Matching, three scores:
#     official     = name-only match (as in the thesis);
#     corrected    = official, minus hits that the model's OWN explicit signature (written parameter types, class
#                    qualifier or full path) shows to be an unchanged method, plus hits that were missed only because
#                    the model wrote an inner class as the file name; empty '()' or a parameter COUNT is no evidence;
#     conservative = only hits that are certainly the changed method (ambiguous ones counted as misses). This is a
#                    conservative estimate, not a lower bound (false negatives are possible).
#     Main tests (team vs single agent) under all three scores; direction of every Table 4.6 / 4.15 comparison.
# B3  All numbers that depend on file recall, recomputed from the raw files with the corrected definition (only
#     files that contain a faulty METHOD count), next to the old definition (any answer-key file):
#     "faulty file read" (Tables 4.15 / 4.16, Figs. 4.2 / 4.7), the conditional analysis (Cell 42 method and seed)
#     and the file-overlap / both-read analysis (Cell 43 method and seed); MA-debate also with the fixed round 2.
import subprocess, sys
subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'javalang'], check=True)

import csv, gzip, json, re, random, statistics
from collections import defaultdict, Counter, OrderedDict
from math import comb
import javalang

AN = OUT_DIR / 'analysis'
AN.mkdir(exist_ok=True)
OUT = AN / 'advisor_followup_cell46.md'
assert not OUT.exists(), f'{OUT} exists - rename it first (this cell never overwrites)'
L = []


def out(s=''):
    print(s)
    L.append(s)


SETS = {'main51': (BASE / 'ground_truth_all.csv', BASE / 'hard_bugs.csv'),
        'rep100': (BASE / 'ground_truth_all_ext.csv', BASE / 'hard_bugs_gptoss_ext_sample100.csv')}
GEM_MA = ['ma_run', 'ma_run2', 'ma_run3']
EXT_MA = ['ext_gptoss_ma_run1', 'ext_gptoss_ma_run2', 'ext_gptoss_ma_run3']


def read_bugs(path):
    with open(path) as f:
        return [(r['project'], int(r['bug_id'])) for r in csv.DictReader(f)]


BUGS = {s: read_bugs(p[1]) for s, p in SETS.items() if p[1].exists()}
GT = {}
for s, (p, _) in SETS.items():
    if p.exists():
        rows = defaultdict(list)
        with open(p) as f:
            for r in csv.DictReader(f):
                rows[(r['project'], int(r['bug_id']))].append(r)
        GT[s] = rows


def nf15(f):
    return str(f).strip().rsplit('/', 1)[-1].replace('.java', '').split('$')[0]


def nf34(f):
    name = str(f).strip().rsplit('/', 1)[-1].replace('.java', '')
    return name if name.startswith('$') else name.split('$')[0]


def nf42(f):
    """Cells 42 / 43 file key (basename; inner-class and dotted suffixes removed)."""
    return re.split(r'[$.]', str(f).strip().replace('\\', '/').rsplit('/', 1)[-1].removesuffix('.java'))[0]


def nm(m):
    return str(m).strip().split('(')[0].rsplit('.', 1)[-1].strip()


def as_list(x):
    return [i for i in x if isinstance(i, dict)] if isinstance(x, list) else []


def truth(s, b, nf):
    return {(nf(r['file']), nm(r['method'])) for r in GT[s][b] if r.get('method')}


def tfiles(s, b, nf, method_only):
    return {nf(r['file']) for r in GT[s][b] if (r.get('method') or not method_only)}


def fixed_ok(run, s):
    d = OUT_DIR / f'MA_states_{run}_fixr2'
    try:
        return d.exists() and all('fix_r2' in json.loads((d / f'{b[0]}_{b[1]}.json').read_text()) for b in BUGS[s])
    except Exception:
        return False


def load_sa(run, prefix='SA_results_', col='picked_files'):
    p = OUT_DIR / f'{prefix}{run}.csv'
    if not p.exists():
        return None
    res = {}
    with open(p) as f:
        for r in csv.DictReader(f):
            if r['status'] == 'ok':
                res[(r['project'], int(r['bug_id']))] = {'items': as_list(json.loads(r['methods'] or '[]')),
                                                         'files': json.loads(r.get(col) or '[]')}
    return res


def load_ma(run, s, fixed=False):
    d = OUT_DIR / (f'MA_states_{run}_fixr2' if fixed else f'MA_states_{run}')
    if not d.exists():
        return None
    res = {}
    for b in BUGS[s]:
        p = d / f'{b[0]}_{b[1]}.json'
        if p.exists():
            st = json.loads(p.read_text())
            res[b] = {'state': st, 'files': st.get('files', []), 'coop': as_list(st.get('ranking_coop')),
                      'debate': as_list(st.get('ranking_debate'))}
    return res


def complete(d, s):
    return d is not None and all(b in d for b in BUGS[s])


CFG = OrderedDict()                 # label -> (set, [(run, data)], field)


def add(label, s, loader_runs, field):
    got = [(r, d) for r, d in loader_runs if complete(d, s)]
    if len(got) == len(loader_runs) and got:
        CFG[label] = (s, got, field)
    elif loader_runs:
        out(f'NOTE: {label}: {len(loader_runs) - len(got)} run(s) missing or incomplete - not used')


if 'main51' in BUGS:
    add('SA', 'main51', [(r, load_sa(r)) for r in ('hard_run1', 'hard_run2', 'hard_run3')], 'items')
    add('SA-sameFiles', 'main51', [(r, load_sa(r, 'SAsame_results_', 'files')) for r in
                                   ('same_ma_run1', 'same_ma_run2', 'same_ma_run3')], 'items')
    add('MA-coop', 'main51', [(r, load_ma(r, 'main51')) for r in GEM_MA], 'coop')
    add('MA-debate', 'main51', [(r, load_ma(r, 'main51')) for r in GEM_MA], 'debate')
    if all(fixed_ok(r, 'main51') for r in GEM_MA):
        add('MA-debate (fixed r2)', 'main51', [(r, load_ma(r, 'main51', True)) for r in GEM_MA], 'debate')
    add('gpt-oss SA (51)', 'main51', [('gptoss_sa_run1', load_sa('gptoss_sa_run1'))], 'items')
    add('gpt-oss team (51) MA-coop', 'main51', [('gptoss_ma_run1', load_ma('gptoss_ma_run1', 'main51'))], 'coop')
    add('gpt-oss team (51) MA-debate', 'main51', [('gptoss_ma_run1', load_ma('gptoss_ma_run1', 'main51'))], 'debate')
    add('mixed team MA-coop', 'main51', [('mixed_ma_run1', load_ma('mixed_ma_run1', 'main51'))], 'coop')
    add('mixed team MA-debate', 'main51', [('mixed_ma_run1', load_ma('mixed_ma_run1', 'main51'))], 'debate')
if 'rep100' in BUGS:
    add('rep SA', 'rep100', [(r, load_sa(r)) for r in ('ext_gptoss_sa_run1', 'ext_gptoss_sa_run2', 'ext_gptoss_sa_run3')],
        'items')
    add('rep SA-sameFiles', 'rep100', [(r, load_sa(r, 'SAsame_results_', 'files')) for r in
                                       ('same_ext_gptoss_run1', 'same_ext_gptoss_run2', 'same_ext_gptoss_run3')], 'items')
    add('rep MA-coop', 'rep100', [(r, load_ma(r, 'rep100')) for r in EXT_MA], 'coop')
    add('rep MA-debate', 'rep100', [(r, load_ma(r, 'rep100')) for r in EXT_MA], 'debate')
    if all(fixed_ok(r, 'rep100') for r in EXT_MA):
        add('rep MA-debate (fixed r2)', 'rep100', [(r, load_ma(r, 'rep100', True)) for r in EXT_MA], 'debate')

out('# Follow-up checks after the review of Cell 44 (Cell 46)')
out('No model calls; only stored files were read. Configurations: ' + ', '.join(CFG))


def items(label, d, b):
    return d[b][CFG[label][2]]


def dedup(lst, nf):
    seen, res = set(), []
    for it in lst:
        k = (nf(it.get('file', '')), nm(it.get('method', '')))
        if k[1] and k not in seen:
            seen.add(k)
            res.append(it)
    return res


def rank(lst, tr, style):
    nf = nf15 if style == 'c15' else nf34
    seq = lst if style == 'c15' else dedup(lst, nf)[:5]
    for i, it in enumerate(seq, 1):
        if (nf(it.get('file', '')), nm(it.get('method', ''))) in tr:
            return i
    return None


def mcnemar(x, y):
    m = x + y
    return 1.0 if m == 0 else min(1.0, 2 * sum(comb(m, i) for i in range(min(x, y) + 1)) / 2 ** m)


# ================================================================ B1. MRR: Cell 15 rule vs Cell 34 rule
out('\n## B1. Why Table 4.13 shows MRR 0.594 / 0.593 and Table 4.5 0.593 / 0.592 (Gemini team)')
out('Cell 15 (Table 4.5) scores the list as returned; Cell 34 (Table 4.13) first removes duplicate methods and cuts at '
    'five. Bug-runs where the two rules give a different rank:')
for label in ('MA-coop', 'MA-debate', 'SA'):
    if label not in CFG:
        continue
    s, runs, _ = CFG[label]
    mrr = {'c15': [], 'c34': []}
    diffs = []
    for run, d in runs:
        for b in BUGS[s]:
            lst = items(label, d, b)
            r15, r34 = rank(lst, truth(s, b, nf15), 'c15'), rank(lst, truth(s, b, nf34), 'c34')
            mrr['c15'].append(1 / r15 if r15 else 0)
            mrr['c34'].append(1 / r34 if r34 else 0)
            if r15 != r34:
                diffs.append(f'{b[0]}-{b[1]} ({run}): rank {r15} -> {r34}; list ' +
                             ', '.join(f'{nf15(i.get("file", ""))}.{nm(i.get("method", ""))}' for i in lst[:6]))
    out(f'- {label}: MRR Cell 15 rule {statistics.mean(mrr["c15"]):.4f}, Cell 34 rule {statistics.mean(mrr["c34"]):.4f}; '
        f'{len(diffs)} bug-run(s) differ' + (':' if diffs else '.'))
    for x in diffs:
        out(f'    - {x}')

# ================================================================ B2. three matching scores
SNAP, SPANS = OrderedDict(), {}
CLASS_KINDS = tuple(getattr(javalang.tree, k) for k in ('ClassDeclaration', 'InterfaceDeclaration', 'EnumDeclaration')
                    if hasattr(javalang.tree, k))


def snapshot(b):
    if b not in SNAP:
        if len(SNAP) >= 25:
            SNAP.popitem(last=False)
        with gzip.open(SNAP_DIR / f'{b[0]}_{b[1]}.json.gz', 'rt', encoding='utf-8') as fh:
            SNAP[b] = json.load(fh)['files']
    return SNAP[b]


def skip_lc(src, i):
    if src.startswith('//', i):
        j = src.find('\n', i)
        return len(src) if j < 0 else j
    if src.startswith('/*', i):
        j = src.find('*/', i + 2)
        return len(src) if j < 0 else j + 2
    if src[i] in '"\'':
        q, j = src[i], i + 1
        while j < len(src) and src[j] != q:
            j += 2 if src[j] == '\\' else 1
        return j + 1
    return None


def match_close(src, i, o, c):
    depth = 0
    while i < len(src):
        nxt = skip_lc(src, i)
        if nxt is not None:
            i = nxt
            continue
        if src[i] == o:
            depth += 1
        elif src[i] == c:
            depth -= 1
            if depth == 0:
                return i
        i += 1
    return len(src) - 1


def type_name(t, varargs=False):
    if t is None:
        return ''
    if isinstance(t, str):
        s_ = re.sub(r'<.*>', '', t).strip()
        dims = s_.count('[]') + (1 if s_.endswith('...') else 0)
        s_ = s_.replace('[]', '').replace('...', '').strip().split()[-1] if s_.strip() else ''
        return s_.rsplit('.', 1)[-1] + '[]' * dims
    dims = len(getattr(t, 'dimensions', None) or []) + (1 if varargs else 0)
    return str(getattr(t, 'name', '')).rsplit('.', 1)[-1] + '[]' * dims


def spans(b, path):
    """Same parser and method boundaries as the answer key; None = file not parsable."""
    if (b, path) not in SPANS:
        src = snapshot(b).get(path)
        res = None
        if src is not None:
            try:
                tree = javalang.parse.parse(src)
                ls = [0] + [i + 1 for i, ch in enumerate(src) if ch == '\n']
                res = []
                for kind in (javalang.tree.MethodDeclaration, javalang.tree.ConstructorDeclaration):
                    for pth, node in tree.filter(kind):
                        if node.position is None or getattr(node, 'body', None) is None:
                            continue
                        if any(isinstance(p, javalang.tree.ClassCreator) for p in pth):
                            continue
                        cls = [p.name for p in pth if isinstance(p, CLASS_KINDS)]
                        pos = ls[node.position.line - 1] + node.position.column - 1
                        m = re.compile(r'\b' + re.escape(node.name) + r'\s*\(').search(src, pos)
                        if not m:
                            continue
                        cp = match_close(src, m.end() - 1, '(', ')')
                        end = match_close(src, src.find('{', cp), '{', '}')
                        res.append((node.position.line, src.count('\n', 0, end) + 1, node.name, cls[-1] if cls else '',
                                    [type_name(getattr(q, 'type', None), getattr(q, 'varargs', False))
                                     for q in (getattr(node, 'parameters', None) or [])]))
            except Exception:
                res = None
        SPANS[(b, path)] = res
    return SPANS[(b, path)]


def signature(item):
    """Explicit evidence written by the model: full path, class qualifier, parameter TYPES (empty '()' = none)."""
    f, m = str(item.get('file', '')).strip(), str(item.get('method', '')).strip()
    path = f if '/' in f else None
    inner = f.rsplit('/', 1)[-1].replace('.java', '').split('$')[-1] if '$' in f else None
    head = m.split('(')[0]
    qual = head.rsplit('.', 1)[0].rsplit('.', 1)[-1] if '.' in head else None
    types = None
    if '(' in m and ')' in m:
        txt = m[m.index('(') + 1:m.rindex(')')].strip()
        if txt:
            parts, depth, cur = [], 0, ''
            for ch in txt:
                depth += ch == '<'
                depth -= ch == '>'
                if ch == ',' and depth == 0:
                    parts.append(cur)
                    cur = ''
                else:
                    cur += ch
            parts.append(cur)
            toks = [re.sub(r'\bfinal\b', '', p).strip().split() for p in parts]
            types = [type_name(t[0] if len(t) == 1 else ' '.join(t[:-1])) if t else '' for t in toks]
    return path, (inner or qual), types


def classify(s, b, item):
    """unambiguous / resolved-correct / resolved-wrong (explicit evidence only) / ambiguous / unchecked."""
    F, m = nf15(item.get('file', '')), nm(item.get('method', ''))
    files = snapshot(b)
    path, cls, types = signature(item)
    kpaths = sorted({r['file'] for r in GT[s][b] if nf15(r['file']) == F and nm(r.get('method', '')) == m})
    if not kpaths:
        return 'unchecked'
    others = [p for p in files if p.rsplit('/', 1)[-1] == F + '.java' and p not in kpaths]
    if path:
        if any(p.endswith(path) or path.endswith(p) for p in kpaths):
            kpaths = [p for p in kpaths if p.endswith(path) or path.endswith(p)]
            others = []
        elif any(p.endswith(path) or path.endswith(p) for p in others):
            return 'resolved-wrong'
    cand = []
    for p in kpaths:
        sp = spans(b, p)
        if sp is None:
            return 'unchecked'
        lines = set()
        for r in GT[s][b]:
            if r['file'] == p and nm(r.get('method', '')) == m:
                try:
                    lines.add(int(float(r.get('changed_line') or 0)))
                except ValueError:
                    pass
        cand += [(c, pt, any(a <= ln <= z for ln in lines)) for (a, z, name, c, pt) in sp if name == m]
    if not cand:
        return 'unchecked'
    other_has = False
    for p in others:
        sp = spans(b, p)
        if sp is None:
            return 'unchecked'
        other_has = other_has or any(x[2] == m for x in sp)
    if len(cand) == sum(c[2] for c in cand) and not other_has:
        return 'unambiguous'
    sel, used = cand, False
    if cls and any(c[0] == cls for c in sel):
        sel, used = [c for c in sel if c[0] == cls], True
    if types:
        by_type = [c for c in sel if len(c[1]) == len(types) and
                   all((not t) or t.rstrip('[]') == u.rstrip('[]') for t, u in zip(types, c[1]))]
        if by_type:
            sel, used = by_type, True
    if used and not other_has:
        if all(c[2] for c in sel):
            return 'resolved-correct'
        if not any(c[2] for c in sel):
            return 'resolved-wrong'
    return 'ambiguous'


def inner_class_hit(s, b, item):
    """The model wrote an inner class as the file name; the method is faulty in the file that declares it."""
    F, m = nf15(item.get('file', '')), nm(item.get('method', ''))
    files = snapshot(b)
    if any(p.rsplit('/', 1)[-1] == F + '.java' for p in files):
        return False
    for p in {r['file'] for r in GT[s][b] if r.get('method')}:
        if re.search(r'\b(class|interface|enum)\s+' + re.escape(F) + r'\b', files.get(p, '')) and \
                (nf15(p), m) in truth(s, b, nf15):
            return True
    return False


STATUS = Counter()
CASES = OrderedDict()


def three_ranks(label, b, lst):
    """Ranks under the official, corrected and conservative scores (Cell 15 list order; Cell 34 order for rep)."""
    s = CFG[label][0]
    style = 'c15' if s == 'main51' else 'c34'
    nf = nf15 if style == 'c15' else nf34
    seq = lst if style == 'c15' else dedup(lst, nf)[:5]
    tr = truth(s, b, nf)
    off = cor = con = None
    for i, it in enumerate(seq, 1):
        k = (nf(it.get('file', '')), nm(it.get('method', '')))
        if k in tr:
            st = classify(s, b, it)
            STATUS[(label, st)] += i <= 5
            if st != 'unambiguous' and i <= 5:
                CASES.setdefault((f'{b[0]}-{b[1]}', nm(it.get('method', '')), st), set()).add(label)
            off = off or i
            if st != 'resolved-wrong':
                cor = cor or i
            if st in ('unambiguous', 'resolved-correct'):
                con = con or i
        elif k[1] in {t[1] for t in tr} and i <= 5 and inner_class_hit(s, b, it):
            CASES.setdefault((f'{b[0]}-{b[1]}', nm(it.get('method', '')), 'inner class given as file'), set()).add(label)
            cor = cor or i
    return off, cor, con


out('\n## B2. Official, corrected and conservative matching scores')
out('official = name-only (thesis); corrected = official minus hits that the model\'s own explicit types / class / '
    'path show to be an unchanged method, plus inner-class-as-file hits (empty "()" or a parameter count is NOT '
    'evidence); conservative = only certain hits (a conservative estimate, not a lower bound: false negatives are '
    'possible). Mean over runs.')
out('| configuration | Top-1 official | Top-1 corrected | Top-1 conservative | Top-5 official | Top-5 corrected | '
    'Top-5 conservative | MRR official | MRR corrected | MRR conservative |')
out('|---|---|---|---|---|---|---|---|---|---|')
RK = {}
for label, (s, runs, _) in CFG.items():
    rk = {b: [three_ranks(label, b, items(label, d, b)) for _, d in runs] for b in BUGS[s]}
    RK[label] = rk
    nr = len(runs)
    v = lambda j, K: statistics.mean(sum(x[j] is not None and x[j] <= K for x in rk[b]) / nr for b in BUGS[s])
    mr = lambda j: statistics.mean(sum(1 / x[j] for x in rk[b] if x[j]) / nr for b in BUGS[s])
    out(f'| {label} | {v(0, 1):.1%} | {v(1, 1):.1%} | {v(2, 1):.1%} | {v(0, 5):.1%} | {v(1, 5):.1%} | {v(2, 5):.1%} | '
        f'{mr(0):.3f} | {mr(1):.3f} | {mr(2):.3f} |')
out('\nCases that are not unambiguous (bug, method, status, configurations):')
for (bug, meth, st), cfgs in CASES.items():
    out(f'- {bug} {meth}: {st} [{", ".join(sorted(cfgs))}]')

out('\nPaired tests under the three scores (majority outcome over runs, exact McNemar, Top-1), and direction:')
out('| A vs B | official A-only / B-only (p) | corrected | conservative | direction (mean Top-1 A - B: official / '
    'corrected / conservative) |')
out('|---|---|---|---|---|')
PAIRS = [('MA-coop', 'SA'), ('MA-debate', 'SA'), ('MA-debate (fixed r2)', 'SA'),
         ('MA-coop', 'SA-sameFiles'), ('SA-sameFiles', 'SA'), ('MA-debate', 'MA-coop'),
         ('MA-debate (fixed r2)', 'MA-coop'), ('rep MA-coop', 'rep SA'), ('rep MA-debate', 'rep SA'),
         ('rep MA-debate (fixed r2)', 'rep SA'), ('rep SA-sameFiles', 'rep SA'), ('rep MA-coop', 'rep SA-sameFiles')]
for a, bb in PAIRS:
    if a not in RK or bb not in RK:
        continue
    bugs = BUGS[CFG[a][0]]
    cells, dirs = [], []
    for j in range(3):
        ma_ = {q: sum(x[j] == 1 for x in RK[a][q]) * 2 > len(RK[a][q]) for q in bugs}
        mb_ = {q: sum(x[j] == 1 for x in RK[bb][q]) * 2 > len(RK[bb][q]) for q in bugs}
        x = sum(ma_[q] and not mb_[q] for q in bugs)
        y = sum(mb_[q] and not ma_[q] for q in bugs)
        cells.append(f'{x} / {y} (p {mcnemar(x, y):.3f})')
        da = statistics.mean(sum(z[j] == 1 for z in RK[a][q]) / len(RK[a][q]) for q in bugs)
        db = statistics.mean(sum(z[j] == 1 for z in RK[bb][q]) / len(RK[bb][q]) for q in bugs)
        dirs.append(f'{100 * (da - db):+.1f}')
    out(f'| {a} vs {bb} | {cells[0]} | {cells[1]} | {cells[2]} | {" / ".join(dirs)} pts |')

# ================================================================ B3. numbers that depend on file recall
out('\n## B3. Numbers that depend on file recall, with the corrected definition (only files with a faulty METHOD)')
out('"old" = any answer-key file (as reported in the thesis); "corrected" = only files with a faulty method.')


def read_hit(s, b, paths, method_only, nf=nf42):
    tf = tfiles(s, b, nf, method_only)
    return any(nf(p) in tf for p in paths)


out('\n### B3a. Faulty file among the files read (bugs, mean over runs; Tables 4.15 / 4.16, Figs. 4.2 / 4.7)')
out('| configuration | bugs | old | corrected |')
out('|---|---|---|---|')
for label, (s, runs, field) in CFG.items():
    if field == 'debate' and 'fixed' not in label:
        continue                                   # same files as the coop row
    o = statistics.mean(sum(read_hit(s, b, d[b]['files'], False) for b in BUGS[s]) for _, d in runs)
    c = statistics.mean(sum(read_hit(s, b, d[b]['files'], True) for b in BUGS[s]) for _, d in runs)
    out(f'| {label.replace(" MA-coop", " (team files)").replace("MA-coop", "team files")} | {len(BUGS[s])} | '
        f'{o:.1f} | {c:.1f} |')


def top1_42(lst, tr):
    """Cell 42 / 43 rule: the first named item decides."""
    for it in lst:
        k = (nf42(it.get('file', '')), nm(it.get('method', '')))
        if k[1]:
            return k in tr
    return False


def conditional(title, s, labels, sa_label, team_labels, method_only):
    """Cell 42 method: per bug-run (file read?, Top-1?); team minus SA 'Top-1 if read' with a bootstrap over bugs
    (seed 20261205, 5000 resamples, as in Cell 42). SA-sameFiles uses the files of the paired team run."""
    bugs = BUGS[s]
    per = {}
    for lab in labels:
        if lab not in CFG:
            continue
        _, runs, _ = CFG[lab]
        pb = defaultdict(list)
        team_runs = CFG['MA-coop' if s == 'main51' else 'rep MA-coop'][1]
        for i, (run, d) in enumerate(runs):
            for b in bugs:
                files = team_runs[i][1][b]['files'] if 'sameFiles' in lab else d[b]['files']
                pb[b].append((read_hit(s, b, files, method_only), top1_42(items(lab, d, b), truth(s, b, nf42))))
        per[lab] = pb
    out(f'\n#### {title}')
    out('| configuration | bug-runs | faulty file read | Top-1 if read | Top-1 if NOT read | Top-1 overall |')
    out('|---|---|---|---|---|---|')
    for lab, pb in per.items():
        rd = [x for b in bugs for x in pb[b] if x[0]]
        nr = [x for b in bugs for x in pb[b] if not x[0]]
        tot = len(rd) + len(nr)
        pc = lambda v: f'{sum(t for _, t in v)}/{len(v)} = {100 * sum(t for _, t in v) / len(v):.1f}%' if v else '-'
        out(f'| {lab} | {tot} | {len(rd)} ({100 * len(rd) / tot:.1f}%) | {pc(rd)} | {pc(nr)} | {pc(rd + nr)} |')

    def cond(pb, sample):
        a = sum(t for b in sample for r, t in pb[b] if r)
        n = sum(1 for b in sample for r, _ in pb[b] if r)
        return a / n if n else float('nan')

    rnd = random.Random(20261205)
    for t in team_labels:
        if t not in per or sa_label not in per:
            continue
        d0 = cond(per[t], bugs) - cond(per[sa_label], bugs)
        bs = []
        for _ in range(5000):
            smp = [rnd.choice(bugs) for _ in bugs]
            bs.append(cond(per[t], smp) - cond(per[sa_label], smp))
        bs = sorted(x for x in bs if x == x)
        out(f'- {t} minus {sa_label}, Top-1 if faulty file read: {100 * d0:+.1f} pts, bootstrap 95% CI '
            f'[{100 * bs[int(0.025 * len(bs))]:+.1f}, {100 * bs[int(0.975 * len(bs)) - 1]:+.1f}]')


out('\n### B3b. Conditional analysis (Cell 42 method; thesis 4.5: 117 / 123 bug-runs, 69.2% / 68.3%, -0.9 '
    '[-6.0, +4.8]; thesis 4.15: 201 / 218, 57.2% / 58.3%, +1.0 [-5.4, +7.7])')
for method_only, tag in ((False, 'old definition (check: must equal the thesis)'), (True, 'CORRECTED definition')):
    if 'main51' in BUGS:
        conditional(f'gemini-3.5-flash, 51 bugs - {tag}', 'main51',
                    ['SA', 'SA-sameFiles', 'MA-coop', 'MA-debate', 'MA-debate (fixed r2)'], 'SA',
                    ['MA-coop', 'MA-debate', 'MA-debate (fixed r2)'], method_only)
    if 'rep100' in BUGS:
        conditional(f'gpt-oss-120b, 100 bugs - {tag}', 'rep100',
                    ['rep SA', 'rep SA-sameFiles', 'rep MA-coop', 'rep MA-debate', 'rep MA-debate (fixed r2)'], 'rep SA',
                    ['rep MA-coop', 'rep MA-debate', 'rep MA-debate (fixed r2)'], method_only)


def both_read(title, s, sa_label, team_coop, team_debates, method_only):
    """Cell 43 method: SA run i paired with team run i; file choosers; Top-1 on bug-runs where BOTH read a faulty
    file, bootstrap over bugs (seed 20261205, 5000)."""
    if sa_label not in CFG or team_coop not in CFG:
        return
    bugs = BUGS[s]
    sa_runs, tm_runs = CFG[sa_label][1], CFG[team_coop][1]
    deb = {lab: CFG[lab][1] for lab in team_debates if lab in CFG}
    rec, only_ti, only_in, both = [], 0, 0, 0
    for i in range(min(len(sa_runs), len(tm_runs))):
        for b in bugs:
            st = tm_runs[i][1][b]['state']
            tf = tfiles(s, b, nf42, method_only)
            ti = {nf42(x) for x in st.get('files_ti', [])}
            ins = {nf42(x) for x in st.get('files_inspector', [])}
            hti, hin = bool(ti & tf), bool(ins & tf)
            only_ti += hti and not hin
            only_in += hin and not hti
            both += hti and hin
            tr = truth(s, b, nf42)
            rec.append((b, read_hit(s, b, sa_runs[i][1][b]['files'], method_only),
                        read_hit(s, b, st.get('files', []), method_only),
                        top1_42(sa_runs[i][1][b]['items'], tr),
                        {lab: top1_42(runs[i][1][b]['debate'] if 'debate' in lab else runs[i][1][b]['coop'], tr)
                         for lab, runs in [(team_coop, tm_runs)] + list(deb.items())}))
    n = len(rec)
    out(f'\n#### {title}')
    out(f'- Faulty file found by: both team agents {both}, only Trace Interpreter {only_ti}, only Inspector {only_in} '
        f'(bug-runs); faulty file read: SA {sum(x[1] for x in rec)}/{n}, team {sum(x[2] for x in rec)}/{n}; '
        f'team only {sum(1 for x in rec if x[2] and not x[1])}, SA only {sum(1 for x in rec if x[1] and not x[2])}')
    bs_set = [x for x in rec if x[1] and x[2]]
    m = len(bs_set)
    if not m:
        return
    sa_t = sum(x[3] for x in bs_set)
    out(f'- Both read a faulty file: {m} bug-runs ({len({x[0] for x in bs_set})} bugs); SA Top-1 {sa_t}/{m} = '
        f'{100 * sa_t / m:.1f}%')
    rnd = random.Random(20261205)
    by_bug = defaultdict(list)
    for x in bs_set:
        by_bug[x[0]].append(x)
    ids = list(by_bug)
    for lab in [team_coop] + list(deb):
        t = sum(x[4][lab] for x in bs_set)
        bs = []
        for _ in range(5000):
            smp = [x for q in (rnd.choice(ids) for _ in ids) for x in by_bug[q]]
            bs.append(sum(x[4][lab] - x[3] for x in smp) / len(smp))
        bs.sort()
        out(f'- {lab}: {t}/{m} = {100 * t / m:.1f}%; minus SA {100 * (t - sa_t) / m:+.1f} pts; discordant '
            f'{sum(1 for x in bs_set if x[4][lab] and not x[3])} / {sum(1 for x in bs_set if x[3] and not x[4][lab])}; '
            f'95% CI [{100 * bs[124]:+.1f}, {100 * bs[4874]:+.1f}]')


out('\n### B3c. File choosers and Top-1 when BOTH read a faulty file (Cell 43 method; thesis: Gemini 110 bug-runs, '
    '68.2% vs 66.4%; gpt-oss 195, 57.4% vs 58.5%)')
for method_only, tag in ((False, 'old definition (check)'), (True, 'CORRECTED definition')):
    if 'main51' in BUGS:
        both_read(f'gemini-3.5-flash - {tag}', 'main51', 'SA', 'MA-coop', ['MA-debate', 'MA-debate (fixed r2)'],
                  method_only)
    if 'rep100' in BUGS:
        both_read(f'gpt-oss-120b - {tag}', 'rep100', 'rep SA', 'rep MA-coop', ['rep MA-debate', 'rep MA-debate (fixed r2)'],
                  method_only)

OUT.write_text('\n'.join(L), encoding='utf-8')
print(f'\nSaved: {OUT}')

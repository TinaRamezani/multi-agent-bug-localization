# === Cell 47: last free checks before the thesis text is corrected (NO model calls, NO cost) ===
# Needs only Cell 1 (BASE, OUT_DIR, SNAP_DIR). Run it after Cells 45 / 44 / 46. Reads stored files only and writes ONE
# new file results_L2/analysis/advisor_final_checks_cell47.md (never overwrites anything).
# C1  Hand check of the matching cases that change a score: every "resolved-wrong" case and every "inner class given
#     as the file name" case. For each case: the REAL declarations of all same-name methods in the buggy source
#     (enclosing class, parameter types incl. array dimensions, lines, changed or not, the declaration line as
#     written), and every distinct answer of the models for that method (as written, with configurations and ranks).
# C2  Every analysis of the thesis that uses MA-debate, recomputed with the FIXED debate round 2 next to the original
#     (the original column must equal the thesis; it is the check that the code is right):
#     Section 4.7 per-run numbers, Table 4.8, Table 4.9 (+ per project), Table 4.10 (37 bugs), the 46 bugs without
#     the pilot bugs, project macro-average / leave-one-out / cluster bootstrap (Section 4.11), Table 4.11 (SBFL, 27
#     bugs), Table 4.12 (agreement), Fig. 4.2 / 4.7 / Table 4.16 debate rows, Fig. 4.8 per-run Top-1 and the pooled
#     sign test of Section 4.15.
import subprocess, sys
subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'javalang'], check=True)

import csv, gzip, json, re, random, statistics
from collections import defaultdict, Counter, OrderedDict
from math import comb
import javalang

AN = OUT_DIR / 'analysis'
AN.mkdir(exist_ok=True)
OUT = AN / 'advisor_final_checks_cell47.md'
assert not OUT.exists(), f'{OUT} exists - rename it first (this cell never overwrites)'
L = []


def out(s=''):
    print(s)
    L.append(s)


SETS = {'main51': (BASE / 'ground_truth_all.csv', BASE / 'hard_bugs.csv'),
        'rep100': (BASE / 'ground_truth_all_ext.csv', BASE / 'hard_bugs_gptoss_ext_sample100.csv')}
GEM_MA = ['ma_run', 'ma_run2', 'ma_run3']
EXT_MA = ['ext_gptoss_ma_run1', 'ext_gptoss_ma_run2', 'ext_gptoss_ma_run3']
# Fixed facts of the thesis (results_for_writing 13.2 / 13.3; Section 3.8.4):
# hard bugs that were localized without code in at least one of the two repeated no-code runs (Cell 20)
NOCODE_RERUN_FOUND = {('Cli', 15), ('Cli', 27), ('Closure', 4), ('Closure', 5), ('Csv', 15), ('Gson', 2), ('Gson', 3),
                      ('JacksonCore', 7), ('Jsoup', 23), ('Lang', 8), ('Lang', 9), ('Time', 3), ('Compress', 3),
                      ('Jsoup', 12)}
PILOT = {('Chart', 15), ('Cli', 14), ('Closure', 12), ('Jsoup', 2), ('Lang', 9)}
# Ochiai rank of the first faulty method (Cell 21; ties = mean rank)
SBFL = {('Chart', 15): 10.5, ('Chart', 26): 22.5, ('Closure', 1): 13, ('Closure', 4): 19.5, ('Closure', 5): 20.5,
        ('Closure', 7): 1, ('Closure', 9): 1, ('Closure', 10): 17.5, ('Closure', 12): 214, ('Closure', 13): 106.5,
        ('Closure', 18): 440, ('Closure', 23): 1, ('Closure', 24): 1, ('Closure', 26): 4, ('Closure', 31): 317,
        ('Closure', 33): 2, ('Closure', 35): 3, ('Closure', 36): 229, ('Closure', 38): 1, ('Closure', 39): 1,
        ('Lang', 8): 1.5, ('Lang', 9): 10, ('Lang', 10): 14, ('Math', 20): 90.5, ('Time', 3): 1, ('Time', 22): 7,
        ('Time', 27): 69.5}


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


def nm(m):
    return str(m).strip().split('(')[0].rsplit('.', 1)[-1].strip()


def as_list(x):
    return [i for i in x if isinstance(i, dict)] if isinstance(x, list) else []


def truth(s, b, nf):
    return {(nf(r['file']), nm(r['method'])) for r in GT[s][b] if r.get('method')}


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


def load_sa(run, prefix='SA_results_', col='picked_files'):
    p = OUT_DIR / f'{prefix}{run}.csv'
    if not p.exists():
        return None
    res = {}
    with open(p) as f:
        for r in csv.DictReader(f):
            if r['status'] == 'ok':
                res[(r['project'], int(r['bug_id']))] = {'items': as_list(json.loads(r['methods'] or '[]'))}
    return res


def fixed_ok(run, s):
    d = OUT_DIR / f'MA_states_{run}_fixr2'
    try:
        return d.exists() and all('fix_r2' in json.loads((d / f'{b[0]}_{b[1]}.json').read_text()) for b in BUGS[s])
    except Exception:
        return False


def load_ma(run, s, fixed=False):
    d = OUT_DIR / (f'MA_states_{run}_fixr2' if fixed else f'MA_states_{run}')
    if not d.exists():
        return None
    res = {}
    for b in BUGS[s]:
        p = d / f'{b[0]}_{b[1]}.json'
        if p.exists():
            st = json.loads(p.read_text())
            res[b] = {'state': st, 'coop': as_list(st.get('ranking_coop')), 'debate': as_list(st.get('ranking_debate'))}
    return res


def complete(d, s):
    return d is not None and all(b in d for b in BUGS[s])


# runs: label -> (set, style, [(run, data)], field)
R = OrderedDict()


def add(label, s, style, runs, field):
    if runs and all(complete(d, s) for _, d in runs):
        R[label] = (s, style, runs, field)
    elif runs:
        out(f'NOTE: {label}: a run is missing or incomplete - not used')


if 'main51' in BUGS:
    add('SA', 'main51', 'c15', [(r, load_sa(r)) for r in ('hard_run1', 'hard_run2', 'hard_run3')], 'items')
    gem = [(r, load_ma(r, 'main51')) for r in GEM_MA]
    add('MA-coop', 'main51', 'c15', gem, 'coop')
    add('MA-debate', 'main51', 'c15', gem, 'debate')
    if all(fixed_ok(r, 'main51') for r in GEM_MA):
        add('MA-debate (fixed r2)', 'main51', 'c15', [(r, load_ma(r, 'main51', True)) for r in GEM_MA], 'debate')
    for name, run in (('gpt-oss team (51)', 'gptoss_ma_run1'), ('mixed team', 'mixed_ma_run1')):
        d = load_ma(run, 'main51')
        add(f'{name} MA-coop', 'main51', 'c34', [(run, d)], 'coop')
        add(f'{name} MA-debate', 'main51', 'c34', [(run, d)], 'debate')
        if fixed_ok(run, 'main51'):
            add(f'{name} MA-debate (fixed r2)', 'main51', 'c34', [(run, load_ma(run, 'main51', True))], 'debate')
    add('gpt-oss SA (51)', 'main51', 'c34', [('gptoss_sa_run1', load_sa('gptoss_sa_run1'))], 'items')
if 'rep100' in BUGS:
    add('rep SA', 'rep100', 'c34', [(r, load_sa(r)) for r in ('ext_gptoss_sa_run1', 'ext_gptoss_sa_run2',
                                                             'ext_gptoss_sa_run3')], 'items')
    ext = [(r, load_ma(r, 'rep100')) for r in EXT_MA]
    add('rep MA-coop', 'rep100', 'c34', ext, 'coop')
    add('rep MA-debate', 'rep100', 'c34', ext, 'debate')
    if all(fixed_ok(r, 'rep100') for r in EXT_MA):
        add('rep MA-debate (fixed r2)', 'rep100', 'c34', [(r, load_ma(r, 'rep100', True)) for r in EXT_MA], 'debate')

out('# Final free checks before the thesis text is corrected (Cell 47)')
out('No model calls; only stored files were read. Configurations: ' + ', '.join(R))

# ===================================================================================== C1. hand check of matching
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


def tname(t, varargs=False):
    """Simple type name WITH array dimensions (varargs = one dimension)."""
    if t is None:
        return ''
    dims = len(getattr(t, 'dimensions', None) or []) + (1 if varargs else 0)
    return str(getattr(t, 'name', '')).rsplit('.', 1)[-1] + '[]' * dims


def decls(b, path):
    """All method / constructor declarations of a file: (start, end, name, enclosing classes, param types, line)."""
    if (b, path) not in SPANS:
        src = snapshot(b).get(path)
        res = None
        if src is not None:
            try:
                tree = javalang.parse.parse(src)
                lines = src.split('\n')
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
                        res.append((node.position.line, src.count('\n', 0, end) + 1, node.name, cls,
                                    [tname(getattr(q, 'type', None), getattr(q, 'varargs', False))
                                     for q in (getattr(node, 'parameters', None) or [])],
                                    ' '.join(src[pos:cp + 1].split())[:160]))
            except Exception:
                res = None
        SPANS[(b, path)] = res
    return SPANS[(b, path)]


def written_types(m):
    """Parameter types as written by the model (with array dimensions), or None when nothing is written."""
    if '(' not in m or ')' not in m:
        return None
    txt = m[m.index('(') + 1:m.rindex(')')].strip()
    if not txt:
        return None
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
    res = []
    for p in parts:
        p = re.sub(r'<.*>', '', re.sub(r'\bfinal\b|@\w+', '', p)).strip()
        dims = p.count('[]') + (1 if '...' in p else 0)
        toks = p.replace('[]', ' ').replace('...', ' ').split()
        typ = toks[0] if len(toks) == 1 else (' '.join(toks[:-1]) if toks else '')
        res.append(typ.rsplit('.', 1)[-1] + '[]' * dims)
    return res


CASES = [('main51', 'Closure', 10, 'mayBeString'), ('main51', 'Time', 22, 'BasePeriod'),
         ('rep100', 'JacksonDatabind', 57, 'readValues'), ('rep100', 'JacksonXml', 5, 'XmlSerializerProvider'),
         ('rep100', 'JxPath', 9, 'equal'), ('rep100', 'JxPath', 22, 'getNamespaceURI'),
         ('rep100', 'Lang', 52, 'escapeJavaStyleString'), ('rep100', 'JacksonDatabind', 71, 'forType'),
         ('rep100', 'Closure', 89, 'canCollapseUnannotatedChildNames'), ('rep100', 'Closure', 137, 'visit')]

out('\n## C1. Hand check of the matching cases that change a score (resolved-wrong and inner class as file name)')
out('For each case: the real declarations in the buggy source, then every distinct answer of the models in the top '
    'five. "types match" compares the written parameter types with the declaration INCLUDING array dimensions; '
    '"types match without array dims" means they match only when [] is ignored.')
for s, proj, bid, meth in CASES:
    b = (proj, bid)
    if s not in GT or b not in GT[s]:
        continue
    out(f'\n### {proj}-{bid} `{meth}`')
    keyfiles = sorted({r['file'] for r in GT[s][b] if r.get('method')})
    changed = defaultdict(set)
    for r in GT[s][b]:
        if r.get('method'):
            try:
                changed[r['file']].add(int(float(r.get('changed_line') or 0)))
            except ValueError:
                pass
    files = snapshot(b)
    seen = defaultdict(list)
    for label, (s2, style, runs, field) in R.items():
        if s2 != s:
            continue
        for run, d in runs:
            lst = d[b][field]
            seq = lst if style == 'c15' else dedup(lst, nf34)[:5]
            for i, it in enumerate(seq[:5], 1):
                if nm(it.get('method', '')) == meth:
                    seen[(str(it.get('file', '')).strip(), str(it.get('method', '')).strip())].append(f'{label} {run} #{i}')
    names = {nf15(f) for f, _ in seen} | {nf15(p) for p in keyfiles}
    paths = sorted(set(keyfiles) | {p for p in files if nf15(p) in names})
    out('Declarations named `%s` in the buggy source (file: class, parameter types, lines, changed?):' % meth)
    for p in paths:
        for (a, z, name, cls, pt, line) in decls(b, p) or []:
            if name == meth:
                ch = any(a <= ln <= z for ln in changed.get(p, ()))
                out(f'- {p}: class {".".join(cls) or "-"}; ({", ".join(pt)}); lines {a}-{z}; '
                    f'**{"CHANGED" if ch else "not changed"}**; `{line}`')
        if decls(b, p) is None:
            out(f'- {p}: could not be parsed')
    out('Answers of the models (top five) naming this method:')
    for (f, m), where in seen.items():
        wt = written_types(m)
        note = 'no types written'
        if wt is not None:
            cands = [(cls, pt, any(a <= ln <= z for ln in changed.get(p, ())))
                     for p in paths for (a, z, name, cls, pt, _) in decls(b, p) or []
                     if name == meth and p.rsplit('/', 1)[-1].replace('.java', '') == nf15(f)]
            exact = [c for c in cands if c[1] == wt]
            loose = [c for c in cands if [t.rstrip('[]') for t in c[1]] == [t.rstrip('[]') for t in wt]]
            if exact:
                note = 'types match: ' + '; '.join(f'{".".join(c[0])}({", ".join(c[1])}) '
                                                   f'{"CHANGED" if c[2] else "not changed"}' for c in exact)
            elif loose:
                note = 'types match ONLY without array dims: ' + '; '.join(
                    f'{".".join(c[0])}({", ".join(c[1])}) {"CHANGED" if c[2] else "not changed"}' for c in loose)
            else:
                note = f'written types ({", ".join(wt)}) match no declaration in that file'
        out(f'- file `{f}`, method `{m}` -> {note} [{"; ".join(where[:8])}{" ..." if len(where) > 8 else ""}]')

# ===================================================================================== C2. analyses with MA-debate
out('\n## C2. Every analysis that uses MA-debate, original vs FIXED round 2 (original must equal the thesis)')


def ranks(label, b):
    s, style, runs, field = R[label]
    tr = truth(s, b, nf15 if style == 'c15' else nf34)
    return [rank(d[b][field], tr, style) for _, d in runs]


def top(rs, k):
    return [r is not None and r <= k for r in rs]


def mean_top(label, bugs, k):
    return 100 * statistics.mean(statistics.mean(top(ranks(label, b), k)) for b in bugs) if bugs else float('nan')


def mean_mrr(label, bugs):
    return statistics.mean(statistics.mean(1 / r if r else 0 for r in ranks(label, b)) for b in bugs) if bugs else 0


def maj(label, b, k):
    t = top(ranks(label, b), k)
    return sum(t) * 2 > len(t)


def paired(a, bb, bugs, k):
    x = sum(maj(a, q, k) and not maj(bb, q, k) for q in bugs)
    y = sum(maj(bb, q, k) and not maj(a, q, k) for q in bugs)
    return f'{x} / {y} (p {mcnemar(x, y):.3f})'


# SA-budget (Cell 15 rule)
if 'SA' in R:
    bud = {}
    for b in BUGS['main51']:
        score, best, first = defaultdict(float), {}, {}
        for ri, (_, d) in enumerate(R['SA'][2]):
            for r, it in enumerate(d[b]['items'][:5], 1):
                k = (nf15(it.get('file', '')), nm(it.get('method', '')))
                score[k] += 1 / r
                best[k] = min(best.get(k, 99), r)
                first.setdefault(k, ri)
        order = sorted(score, key=lambda k: (-score[k], best[k], first[k]))[:5]
        bud[b] = {'items': [{'file': k[0] + '.java', 'method': k[1]} for k in order]}
    R['SA-budget'] = ('main51', 'c15', [('budget', bud)], 'items')

DEB = [x for x in ('MA-debate', 'MA-debate (fixed r2)') if x in R]
M = BUGS.get('main51', [])

if 'SA' in R and DEB:
    # ---- Section 4.7 per run
    out('\n### Section 4.7 (Gemini, per run; thesis: rankings changed 26/23/28, rounds 1.45-1.55, correct up 1/1/2 and '
        'down 0/2/2, Top-1 gains 0/1/0 and losses 0/2/1)')
    out('| debate | run | rankings changed | rounds per bug | correct moved up | correct moved down | Top-1 gains | '
        'Top-1 losses | Top-1 | Top-5 | list length |')
    out('|---|---|---|---|---|---|---|---|---|---|---|')
    for lab in DEB:
        for i, (run, d) in enumerate(R[lab][2]):
            ch = rounds = up = down = g = lo = t1 = t5 = 0
            ln = []
            for b in M:
                tr = truth('main51', b, nf15)
                rc, rd = rank(d[b]['coop'], tr, 'c15'), rank(d[b]['debate'], tr, 'c15')
                ch += any(x.get('changed') for x in d[b]['state'].get('debate', []))
                rounds += len(d[b]['state'].get('debate', []))
                up += rd is not None and (rc is None or rd < rc)
                down += rc is not None and (rd is None or rd > rc)
                g += rc != 1 and rd == 1
                lo += rc == 1 and rd != 1
                t1 += rd == 1
                t5 += rd is not None and rd <= 5
                ln.append(len(d[b]['debate']))
            out(f'| {lab} | {run} | {ch} | {rounds / len(M):.2f} | {up} | {down} | {g} | {lo} | {t1} | {t5} | '
                f'{statistics.mean(ln):.2f} |')
    for lab in DEB:
        out(f'- {lab} vs MA-coop (majority): Top-1 {paired(lab, "MA-coop", M, 1)}, Top-5 {paired(lab, "MA-coop", M, 5)}')

    # ---- Table 4.8 + Table 4.9
    out('\n### Table 4.8 (thesis MA-debate: same outcome 37, always 25, never 12, unstable 14) and Table 4.9 '
        '(thesis MA-debate: always-SA 89% / 96%, never-SA 21% / 23%, unstable-SA 31% / 48%)')
    sa_cls = {}
    for b in M:
        t = top(ranks('SA', b), 5)
        sa_cls[b] = 'always' if all(t) else 'never' if not any(t) else 'unstable'
    out('| debate | same outcome | always | never | unstable | Top-1 / Top-5 on SA-always | SA-never | SA-unstable |')
    out('|---|---|---|---|---|---|---|---|')
    for lab in DEB:
        c = Counter('always' if all(top(ranks(lab, b), 5)) else 'never' if not any(top(ranks(lab, b), 5))
                    else 'unstable' for b in M)
        cl = []
        for k in ('always', 'never', 'unstable'):
            bs = [b for b in M if sa_cls[b] == k]
            cl.append(f'{mean_top(lab, bs, 1):.0f}% / {mean_top(lab, bs, 5):.0f}% (n={len(bs)})')
        out(f'| {lab} | {c["always"] + c["never"]} | {c["always"]} | {c["never"]} | {c["unstable"]} | ' + ' | '.join(cl)
            + ' |')
    out('Top-1 difference MA-debate minus SA by project (points; thesis: Cli +10, Time +11, Compress +8, Closure +4, '
        'Jsoup -7, Chart -17, others 0):')
    for lab in DEB:
        parts = []
        for proj in sorted({b[0] for b in M}):
            bs = [b for b in M if b[0] == proj]
            parts.append(f'{proj} {mean_top(lab, bs, 1) - mean_top("SA", bs, 1):+.0f} (n={len(bs)})')
        out(f'- {lab}: ' + ', '.join(parts))

    # ---- Table 4.10 (37 bugs) and 46 bugs without the pilot
    for title, bugs, thesis in (
            ('Table 4.10, 37 bugs unsolved without code in all three runs', [b for b in M if b not in NOCODE_RERUN_FOUND],
             'thesis MA-debate 46.8 / 57.7 / 0.515; vs SA Top-1 4/1 p .375, Top-5 5/3 p .727; vs SA-budget Top-5 3/6 '
             'p .508'),
            ('46 bugs without the five pilot bugs', [b for b in M if b not in PILOT],
             'thesis MA-debate 55.1 / 63.8; vs SA Top-1 4/1 p .375; vs SA-budget Top-5 2/6 p .289')):
        if not bugs or len(bugs) == len(M):
            continue
        out(f'\n### {title} ({len(bugs)} bugs; {thesis})')
        out('| configuration | Top-1 | Top-5 | MRR | vs SA Top-1 | vs SA Top-5 | vs SA-budget Top-5 |')
        out('|---|---|---|---|---|---|---|')
        for lab in ['SA', 'SA-budget', 'MA-coop'] + DEB:
            out(f'| {lab} | {mean_top(lab, bugs, 1):.1f}% | {mean_top(lab, bugs, 5):.1f}% | {mean_mrr(lab, bugs):.3f} | '
                + (f'{paired(lab, "SA", bugs, 1)} | {paired(lab, "SA", bugs, 5)} | {paired(lab, "SA-budget", bugs, 5)} |'
                   if lab not in ('SA', 'SA-budget') else '- | - | - |'))

    # ---- Section 4.11 projects
    out('\n### Section 4.11 projects, MA-debate minus SA, Top-1 mean over runs (thesis: +2.6 overall, +0.8 macro, '
        'leave-one-out +1.5 to +3.6, cluster bootstrap [-2.2, +5.8]; bootstrap: projects resampled, 10,000, seed 12345)')
    projs = sorted({b[0] for b in M})
    for lab in ['MA-coop'] + DEB:
        diff = {b: statistics.mean(top(ranks(lab, b), 1)) - statistics.mean(top(ranks('SA', b), 1)) for b in M}
        overall = 100 * statistics.mean(diff.values())
        macro = 100 * statistics.mean(statistics.mean(diff[b] for b in M if b[0] == p) for p in projs)
        loo = [100 * statistics.mean(diff[b] for b in M if b[0] != p) for p in projs] if len(projs) > 1 else [overall]
        rnd = random.Random(12345)
        bs = []
        for _ in range(10000):
            smp = [p for p in (rnd.choice(projs) for _ in projs)]
            vals = [diff[b] for p in smp for b in M if b[0] == p]
            bs.append(100 * statistics.mean(vals))
        bs.sort()
        out(f'- {lab}: overall {overall:+.1f}, macro {macro:+.1f}, leave-one-out {min(loo):+.1f} to {max(loo):+.1f}, '
            f'cluster bootstrap [{bs[249]:+.1f}, {bs[9749]:+.1f}]')

    # ---- Table 4.11 SBFL
    sb = [b for b in M if b in SBFL]
    if sb:
        out(f'\n### Table 4.11, SBFL (Ochiai) on {len(sb)} bugs (thesis MA-debate 49.4 / 54.3 / 0.516; vs SBFL Top-1 9/2 '
            'p .065, Top-5 8/4 p .388; union with Ochiai Top-5 19, Top-1 16)')
        for lab in ['MA-coop'] + DEB:
            x1 = sum(maj(lab, b, 1) and not SBFL[b] <= 1 for b in sb)
            y1 = sum(SBFL[b] <= 1 and not maj(lab, b, 1) for b in sb)
            x5 = sum(maj(lab, b, 5) and not SBFL[b] <= 5 for b in sb)
            y5 = sum(SBFL[b] <= 5 and not maj(lab, b, 5) for b in sb)
            u5 = sum(maj(lab, b, 5) or SBFL[b] <= 5 for b in sb)
            u1 = sum(maj(lab, b, 1) or SBFL[b] <= 1 for b in sb)
            out(f'- {lab}: Top-1 {mean_top(lab, sb, 1):.1f}%, Top-5 {mean_top(lab, sb, 5):.1f}%, MRR '
                f'{mean_mrr(lab, sb):.3f}; vs SBFL Top-1 {x1} / {y1} (p {mcnemar(x1, y1):.3f}), Top-5 {x5} / {y5} '
                f'(p {mcnemar(x5, y5):.3f}); majority alone Top-5 {sum(maj(lab, b, 5) for b in sb)}, Top-1 '
                f'{sum(maj(lab, b, 1) for b in sb)}; union with Ochiai Top-5 {u5}, Top-1 {u1}')
        out('(The hybrid "MA-debate filled up to five places with Ochiai" (69.1%) needs the Ochiai method lists and is '
            'not recomputed here.)')

    # ---- Table 4.12 agreement
    def first_key(lst, nf):
        for it in lst:
            k = (nf(it.get('file', '')), nm(it.get('method', '')))
            if k[1]:
                return k
        return None

    def agreement(lists_per_bug, n):
        tab = defaultdict(lambda: [0, 0])
        for b, lists in lists_per_bug.items():
            keys = [first_key(lst, nf15) for lst in lists]
            cnt = Counter(k for k in keys if k)
            if not cnt:
                continue
            k, c = max(cnt.items(), key=lambda kv: (kv[1], -keys.index(kv[0])))
            tab[c][0] += 1
            tab[c][1] += k in truth('main51', b, nf15)
        return ', '.join(f'{c} of {n}: {tab[c][1]}/{tab[c][0]}' for c in sorted(tab, reverse=True))

    out('\n### Table 4.12 agreement (most frequent first method; correct / bugs; thesis MA-debate 3 of 3: 21/30, 2 of 3: '
        '9/15, 1 of 3: 1/6; SA+MA-debate 6 of 6: 17/23, 5 of 6: 7/9, 4 of 6: 1/3, 3 of 6: 1/13, 2 of 6: 1/2, 1 of 6: 0/1)')
    for lab in DEB:
        runs = R[lab][2]
        out(f'- {lab}: ' + agreement({b: [d[b]['debate'] for _, d in runs] for b in M}, 3))
        out(f'- SA + {lab}: ' + agreement({b: [d[b]['items'] for _, d in R['SA'][2]] + [d[b]['debate'] for _, d in runs]
                                           for b in M}, 6))


# ---- Fig. 4.2 / 4.7 / Table 4.16 debate rows
def all_named(st):
    """Every (file, method) named in any answer of the team run (any dict with file and method)."""
    res = set()

    def walk(x):
        if isinstance(x, dict):
            if 'method' in x and 'file' in x:
                res.add((str(x['file']), str(x['method'])))
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    for c in st.get('calls', []):
        walk(tolerant_json(c.get('answer', '')))
    return res


def critic_new_correct(st, coop, tr, nf):
    calls = {c['agent']: tolerant_json(c['answer']) for c in st.get('calls', [])}
    before = coop
    for x in st.get('debate', []):
        crit, reply = calls.get(f'critic_r{x["round"]}', {}), calls.get(f'verifier_r{x["round"]}', {})
        bk = {(nf(i.get('file', '')), nm(i.get('method', ''))) for i in before}
        for a_ in as_list(crit.get('alternatives'))[:3]:
            k = (nf(a_.get('file', '')), nm(a_.get('method', '')))
            if k[1] and k not in bk and k in tr:
                return True
        before = as_list(reply.get('ranking'))[:5] or before
    return False


out('\n### Fig. 4.2 / 4.7 and Table 4.16, rows that depend on the debate (bugs, mean over runs; thesis Gemini: named '
    'by any agent 36.7, Critic correct new 5.3, final top 5 32.7, rank 1 28.3; gpt-oss 51: 14 / 24 / 16; mixed: 15 / 35 '
    '/ 24; replication: 24.3 / 63.0 / 43.0)')
out('| team | named by any agent | Critic proposed a correct new method | final top 5 | rank 1 |')
out('|---|---|---|---|---|')
for lab in [x for x in R if 'debate' in x and not x.startswith('critic')]:
    s, style, runs, _ = R[lab]
    nf = nf15 if style == 'c15' else nf34
    v = defaultdict(list)
    for _, d in runs:
        named = crit = f5 = f1 = 0
        for b in BUGS[s]:
            tr = truth(s, b, nf)
            st = d[b]['state']
            named += any((nf(f), nm(m)) in tr for f, m in all_named(st))
            crit += critic_new_correct(st, d[b]['coop'], tr, nf)
            r = rank(d[b]['debate'], tr, style)
            f5 += r is not None and r <= 5
            f1 += r == 1
        for k, x in (('named', named), ('crit', crit), ('f5', f5), ('f1', f1)):
            v[k].append(x)
    out(f'| {lab} | {statistics.mean(v["named"]):.1f} | {statistics.mean(v["crit"]):.1f} | {statistics.mean(v["f5"]):.1f}'
        f' | {statistics.mean(v["f1"]):.1f} |')

# ---- Fig. 4.8 per run + pooled sign test (Section 4.15)
out('\n### Fig. 4.8 per-run Top-1 (bugs) and the pooled sign test of Section 4.15 (thesis: team after the debate 16 '
    'gained / 7 lost, p = 0.093)')
for lab in [x for x in R if x.startswith(('SA', 'MA-', 'rep SA', 'rep MA'))]:
    s, style, runs, field = R[lab]
    tr = {b: truth(s, b, nf15 if style == 'c15' else nf34) for b in BUGS[s]}
    out(f'- {lab}: ' + ', '.join(f'{run} {sum(rank(d[b][field], tr[b], style) == 1 for b in BUGS[s])}'
                                 for run, d in runs))
for gem, rep in (('MA-debate', 'rep MA-debate'), ('MA-debate (fixed r2)', 'rep MA-debate (fixed r2)'),
                 ('MA-coop', 'rep MA-coop')):
    if gem in R and rep in R and 'SA' in R and 'rep SA' in R:
        x = sum(maj(gem, b, 1) and not maj('SA', b, 1) for b in M) + \
            sum(maj(rep, b, 1) and not maj('rep SA', b, 1) for b in BUGS['rep100'])
        y = sum(maj('SA', b, 1) and not maj(gem, b, 1) for b in M) + \
            sum(maj('rep SA', b, 1) and not maj(rep, b, 1) for b in BUGS['rep100'])
        out(f'- pooled {gem} + {rep} vs SA: {x} gained / {y} lost, exact sign test p = {mcnemar(x, y):.3f}')

OUT.write_text('\n'.join(L), encoding='utf-8')
print(f'\nSaved: {OUT}')

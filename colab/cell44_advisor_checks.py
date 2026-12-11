# === Cell 44 (v2): advisor checks A2-A5 + RQ4 debate statistics - completeness, answer-key matching, file recall, ===
# === cost per configuration, main tables compared with the thesis                                                ===
# NO model calls, NO cost. Needs only Cell 1 (BASE, OUT_DIR, INPUTS_DIR, SNAP_DIR). Reads stored files only and
# writes only two NEW files (never overwrites; no original file is changed).
# A0  Completeness: every run is checked against the expected bug list (51 / 100): missing, unreadable, duplicate
#     and error rows. An incomplete run is EXCLUDED (reported), never counted as localization failures.
# A2  Matching audit of every Top-5 hit against the buggy source (same parser as the answer key, changed lines):
#     ambiguous-same-name (an unchanged overload / inner-class method with the same name), ambiguous-same-file-name
#     (another file with this name also has the method), resolved-correct / resolved-wrong (the model's own
#     parameter types or count, class qualifier or full path decide), unchecked (source not parsable; separate).
#     Strict score = only certain hits count (lower bound). Near misses (right method, other file) are listed.
# A3  File recall: as reported (any key file), only files with a faulty METHOD, exact full path.
# A4  Cost per configuration (MA-hyp / MA-coop / MA-debate; SA-sameFiles with and without the team's file choice):
#     tokens of the stored answers, and a list-price ESTIMATE of all logged calls (the real bill is only in the
#     Google console); usage logs are checked against the stored calls.
# A5  Tables 4.5, 4.6, 4.13 (+ its paired tests), 4.15 (+ tests) regenerated with the rules and bootstrap seeds of
#     Cells 15 / 34 / 35; every value, p-value and count is marked OK / DIFF against the thesis; plus the corrected
#     file recall (method files) and mean-over-runs vs majority Top-1.
# A6  RQ4 debate statistics (Table 4.14, Section 4.7): Critic alternatives, Verifier acceptance, kept / dropped top-1.
# After Cell 45, COMPLETE fixed runs (MA_states_<run>_fixr2) are added as extra rows; the report then gets the
# name ..._after_fix, so this cell can be run before AND after Cell 45. Incomplete fixed runs are not used.
import subprocess, sys
subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'javalang'], check=True)

import csv, gzip, json, re, random, statistics
from collections import defaultdict, Counter, OrderedDict
from math import comb
import javalang
from scipy.stats import wilcoxon

AN = OUT_DIR / 'analysis'
AN.mkdir(exist_ok=True)
SETS = {
    'main51': {'gt': BASE / 'ground_truth_all.csv', 'bugs': BASE / 'hard_bugs.csv'},
    'rep100': {'gt': BASE / 'ground_truth_all_ext.csv', 'bugs': BASE / 'hard_bugs_gptoss_ext_sample100.csv'},
}
GEM_MA = ['ma_run', 'ma_run2', 'ma_run3']                  # team run 1 was stored as 'ma_run'
EXT_MA = ['ext_gptoss_ma_run1', 'ext_gptoss_ma_run2', 'ext_gptoss_ma_run3']
REPLAY = 'critic_replay_gpt_oss_120b'
FIXABLE = {r: 'main51' for r in GEM_MA + ['gptoss_ma_run1', 'mixed_ma_run1', REPLAY]}
FIXABLE.update({r: 'rep100' for r in EXT_MA})
PRICES = {'gemini': (1.50, 9.00), 'gpt-oss': (0.09, 0.36)}   # USD per 1M input / output(+thinking) tokens (list)
USD_TO_EUR = 0.95                                            # as in the thesis and Cells 34 / 35
L = []


def out(s=''):
    print(s)
    L.append(s)


def read_bugs(path):
    with open(path) as f:
        return [(r['project'], int(r['bug_id'])) for r in csv.DictReader(f)]


BUGS = {s: read_bugs(v['bugs']) for s, v in SETS.items() if v['bugs'].exists()}


def fix_complete(run):
    """A fixed run is used only if EVERY expected bug has a readable state with the fix_r2 field."""
    d = OUT_DIR / f'MA_states_{run}_fixr2'
    s = FIXABLE[run]
    if not d.exists() or s not in BUGS:
        return False
    for b in BUGS[s]:
        try:
            if 'fix_r2' not in json.loads((d / f'{b[0]}_{b[1]}.json').read_text()):
                return False
        except Exception:
            return False
    return True


FIXED_RUNS = [r for r in FIXABLE if fix_complete(r)]
PARTIAL_FIX = [r for r in FIXABLE if r not in FIXED_RUNS and (OUT_DIR / f'MA_states_{r}_fixr2').exists()]
SUFFIX = '_after_fix' if FIXED_RUNS else ''
OUT = AN / f'advisor_checks_cell44{SUFFIX}.md'
AMB_CSV = AN / f'cell44_ambiguous_hits{SUFFIX}.csv'
for p in (OUT, AMB_CSV):
    assert not p.exists(), f'{p} exists - rename it first (this cell never overwrites)'


# ---------------------------------------------------------------- helpers (same rules as Cells 15 / 34 / 35)
def nf15(f):
    """Cell 15 rule (Tables 4.5 / 4.6): basename without .java, inner-class suffix removed."""
    return str(f).strip().rsplit('/', 1)[-1].replace('.java', '').split('$')[0]


def nf34(f):
    """Cells 34 / 35 rule (Tables 4.13 / 4.14 / 4.15): same, but a name that starts with '$' is kept."""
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


class Key:
    """Answer key of one bug set: method keys, file keys and the changed lines per (path, method)."""

    def __init__(self, path):
        self.rows = defaultdict(list)
        with open(path) as f:
            for r in csv.DictReader(f):
                self.rows[(r['project'], int(r['bug_id']))].append(r)

    def truth(self, b, nf):
        return {(nf(r['file']), nm(r['method'])) for r in self.rows[b] if r.get('method')}

    def files_all(self, b, nf):
        return {nf(r['file']) for r in self.rows[b]}

    def files_meth(self, b, nf):
        return {nf(r['file']) for r in self.rows[b] if r.get('method')}

    def paths_meth(self, b):
        return {r['file'] for r in self.rows[b] if r.get('method')}

    def changed_lines(self, b, path, method):
        res = set()
        for r in self.rows[b]:
            if r['file'] == path and nm(r.get('method', '')) == method:
                try:
                    res.add(int(float(r.get('changed_line') or 0)))
                except ValueError:
                    pass
        return res


KEYS = {s: Key(v['gt']) for s, v in SETS.items() if v['gt'].exists()}


def dedup(items, nf):
    seen, res = set(), []
    for it in items:
        k = (nf(it.get('file', '')), nm(it.get('method', '')))
        if k[1] and k not in seen:
            seen.add(k)
            res.append(it)
    return res


def rank_of(items, truth, style):
    """style 'c15': Cell 15 (no de-duplication); 'c34': Cells 34/35 (duplicates removed, cut at 5)."""
    nf = nf15 if style == 'c15' else nf34
    lst = items if style == 'c15' else dedup(items, nf)[:5]
    for i, it in enumerate(lst, 1):
        if (nf(it.get('file', '')), nm(it.get('method', ''))) in truth:
            return i
    return None


# ================================================================ A0. loading + completeness
CHECK = []                         # rows of the completeness table


def load_sa(run, files_col='picked_files', prefix='SA_results_'):
    p = OUT_DIR / f'{prefix}{run}.csv'
    if not p.exists():
        return None, None
    res, ok_rows, err_rows = {}, Counter(), Counter()
    with open(p) as f:
        for r in csv.DictReader(f):
            b = (r['project'], int(r['bug_id']))
            if r['status'] == 'ok':
                ok_rows[b] += 1
                res[b] = {'items': as_list(json.loads(r['methods'] or '[]')),   # last ok row wins (as before)
                          'files': json.loads(r.get(files_col) or '[]'), 'latency': float(r.get('latency_s') or 0)}
            else:
                err_rows[b] += 1
    info = {'dup': sum(1 for v in ok_rows.values() if v > 1),
            'err_rows': sum(err_rows.values()), 'err_never_ok': sum(1 for b in err_rows if b not in res)}
    return res, info


def load_ma(run, bugs, folder=None):
    d = folder or OUT_DIR / f'MA_states_{run}'
    if not d.exists():
        return None, None
    res, bad = {}, 0
    for b in bugs:
        p = d / f'{b[0]}_{b[1]}.json'
        if not p.exists():
            continue
        try:
            st = json.loads(p.read_text())
        except Exception:
            bad += 1
            continue
        hyp = [c for c in st.get('calls', []) if c.get('agent') == 'hypothesis']
        res[b] = {'state': st, 'files': st.get('files', []), 'latency': st.get('latency_s'),
                  'coop': as_list(st.get('ranking_coop')), 'debate': as_list(st.get('ranking_debate')),
                  'hyp': as_list(tolerant_json(hyp[0]['answer']).get('hypotheses'))[:5] if hyp else []}
    return res, {'dup': 0, 'err_rows': 0, 'err_never_ok': 0, 'unreadable': bad}


def complete(label, run, s, d, info):
    """Record the completeness of one run; only complete runs are used."""
    exp = BUGS[s]
    missing = [b for b in exp if b not in d]
    extra = [b for b in d if b not in set(exp)]
    CHECK.append((label, run, len(exp), len(d) - len(extra), len(missing), info.get('dup', 0), info.get('err_rows', 0),
                  info.get('unreadable', 0), ', '.join(f'{b[0]}-{b[1]}' for b in missing[:8])))
    return not missing


ROWS = OrderedDict()               # label -> {'set', 'runs': [(run, data)], 'field', 'family', 'kind'}


def add_sa(label, s, runs, family, prefix='SA_results_', files_col='picked_files'):
    got = []
    for r in runs:
        d, info = load_sa(r, files_col, prefix)
        if d is not None and complete(label, r, s, d, info):
            got.append((r, d))
    if got:
        ROWS[label] = {'set': s, 'runs': got, 'field': 'items', 'family': family,
                       'kind': 'SAME' if prefix.startswith('SAsame') else 'SA'}


def add_ma(prefix, s, runs, family, variants=('hyp', 'coop', 'debate'), fixed=False):
    got = []
    for r in runs:
        d, info = load_ma(r, BUGS[s], OUT_DIR / f'MA_states_{r}_fixr2' if fixed else None)
        base = prefix.strip() if ('team' in prefix or 'replay' in prefix) else (prefix + 'team').strip()
        if d is not None and complete(base + (', fixed r2' if fixed else ''), r, s, d, info):
            got.append((r, d))
    if got:
        names = {'hyp': 'MA-hyp', 'coop': 'MA-coop', 'debate': 'MA-debate (fixed r2)' if fixed else 'MA-debate'}
        for v in variants:
            ROWS[f'{prefix}{names[v]}'] = {'set': s, 'runs': got, 'field': v, 'family': family, 'kind': 'MA'}


if 'main51' in BUGS:
    add_sa('SA', 'main51', ['hard_run1', 'hard_run2', 'hard_run3'], 'gemini')
    add_sa('SA-sameFiles', 'main51', ['same_ma_run1', 'same_ma_run2', 'same_ma_run3'], 'gemini',
           prefix='SAsame_results_', files_col='files')
    add_ma('', 'main51', GEM_MA, 'gemini')
    if all(r in FIXED_RUNS for r in GEM_MA):                        # all three fixed runs, or none
        add_ma('', 'main51', GEM_MA, 'gemini', variants=('debate',), fixed=True)
    add_sa('gpt-oss SA (51)', 'main51', ['gptoss_sa_run1'], 'gpt-oss')
    add_ma('gpt-oss team (51) ', 'main51', ['gptoss_ma_run1'], 'gpt-oss', variants=('coop', 'debate'))
    add_ma('mixed team ', 'main51', ['mixed_ma_run1'], 'mixed', variants=('coop', 'debate'))
    add_ma('critic replay ', 'main51', [REPLAY], 'mixed', variants=('debate',))
    add_ma('Gemini team run 1 ', 'main51', ['ma_run'], 'gemini', variants=('debate',))
    for r, lab, fam_ in (('gptoss_ma_run1', 'gpt-oss team (51) ', 'gpt-oss'), ('mixed_ma_run1', 'mixed team ', 'mixed'),
                         (REPLAY, 'critic replay ', 'mixed')):
        if r in FIXED_RUNS:
            add_ma(lab, 'main51', [r], fam_, variants=('debate',), fixed=True)
if 'rep100' in BUGS:
    add_sa('rep SA', 'rep100', ['ext_gptoss_sa_run1', 'ext_gptoss_sa_run2', 'ext_gptoss_sa_run3'], 'gpt-oss')
    add_sa('rep SA-sameFiles', 'rep100', ['same_ext_gptoss_run1', 'same_ext_gptoss_run2', 'same_ext_gptoss_run3'],
           'gpt-oss', prefix='SAsame_results_', files_col='files')
    add_ma('rep ', 'rep100', EXT_MA, 'gpt-oss', variants=('coop', 'debate'))
    if all(r in FIXED_RUNS for r in EXT_MA):
        add_ma('rep ', 'rep100', EXT_MA, 'gpt-oss', variants=('debate',), fixed=True)

# SA-budget (Cell 15 rule: sum of 1/r over the three SA runs; ties: best single rank, then earliest run)
if 'SA' in ROWS and len(ROWS['SA']['runs']) == 3:
    bud = {}
    for b in BUGS['main51']:
        score, best, first = defaultdict(float), {}, {}
        for ri, (_, d) in enumerate(ROWS['SA']['runs']):
            for r, it in enumerate(d[b]['items'][:5], 1):
                k = (nf15(it.get('file', '')), nm(it.get('method', '')))
                score[k] += 1 / r
                best[k] = min(best.get(k, 99), r)
                first.setdefault(k, ri)
        order = sorted(score, key=lambda k: (-score[k], best[k], first[k]))[:5]
        bud[b] = {'items': [{'file': k[0] + '.java', 'method': k[1]} for k in order], 'files': [], 'latency': None}
    ROWS['SA-budget'] = {'set': 'main51', 'runs': [('budget', bud)], 'field': 'items', 'family': 'gemini',
                         'kind': 'BUDGET'}

out('# Advisor checks A2-A5 and RQ4 debate statistics (Cell 44 v2)' +
    (' - AFTER the fixed debate round 2 (Cell 45)' if FIXED_RUNS else ''))
out('No model calls; only stored files were read.')
out('\n## A0. Completeness of every run (only complete runs are used; missing results are NOT counted as misses)')
out('| configuration | run | expected bugs | bugs with a result | missing | duplicate ok rows | error rows | '
    'unreadable states | missing bugs (first 8) |')
out('|---|---|---|---|---|---|---|---|---|')
for c in CHECK:
    out('| ' + ' | '.join(str(x) for x in c) + ' |')
n_incomplete = sum(1 for c in CHECK if c[4])
out(f'Incomplete runs (excluded from everything below): {n_incomplete}.' +
    ('' if not n_incomplete else ' SEND THIS TO CLAUDE before using any number.'))
out('Duplicate ok rows: the last ok row is used (the rule of all earlier cells). Error rows are failed calls that '
    'were re-run; they are never counted as misses.')
if FIXED_RUNS:
    out('Complete fixed debate runs (Cell 45): ' + ', '.join(FIXED_RUNS))
if PARTIAL_FIX:
    out('INCOMPLETE fixed debate runs NOT used (run Cell 45 again): ' + ', '.join(PARTIAL_FIX))
for s in SETS:
    if s not in BUGS:
        out(f'NOTE: bug set {s} not found - skipped')
out('Configurations used: ' + '; '.join(f'{k} ({len(v["runs"])} run{"s" if len(v["runs"]) > 1 else ""})'
                                       for k, v in ROWS.items()))


def items_of(row, d, b):
    return d[b][row['field']]


# ================================================================ A2. matching audit
SNAP, SPANS = OrderedDict(), {}
CLASS_KINDS = tuple(getattr(javalang.tree, k) for k in ('ClassDeclaration', 'InterfaceDeclaration', 'EnumDeclaration')
                    if hasattr(javalang.tree, k))


def snapshot(b):
    """Source files of the buggy version (only the last 25 bugs are kept in memory)."""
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
    """'java.util.List<String>' / javalang type -> 'List'; arrays and varargs -> 'Name[]'."""
    if t is None:
        return ''
    if isinstance(t, str):
        s = re.sub(r'<.*>', '', t).strip()
        dims = s.count('[]') + (1 if s.endswith('...') else 0)
        s = s.replace('[]', '').replace('...', '').strip().split()[-1] if s.strip() else ''
        return s.rsplit('.', 1)[-1] + '[]' * dims
    dims = len(getattr(t, 'dimensions', None) or []) + (1 if varargs else 0)
    return str(getattr(t, 'name', '')).rsplit('.', 1)[-1] + '[]' * dims


def spans(b, path):
    """(first_line, last_line, name, enclosing class, parameter types) of every method / constructor with a body -
    same parser and boundaries as the answer key (Cells 9 / 14); anonymous classes belong to the enclosing method.
    None = the file could not be parsed."""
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
                        ptypes = [type_name(getattr(q, 'type', None), getattr(q, 'varargs', False))
                                  for q in (getattr(node, 'parameters', None) or [])]
                        res.append((node.position.line, src.count('\n', 0, end) + 1, node.name,
                                    cls[-1] if cls else '', ptypes))
            except Exception:
                res = None
        SPANS[(b, path)] = res
    return SPANS[(b, path)]


def model_signature(item):
    """What the model itself wrote beyond 'file + method name': full path, class qualifier, parameter types."""
    f, m = str(item.get('file', '')).strip(), str(item.get('method', '')).strip()
    path = f if '/' in f else None
    inner = f.rsplit('/', 1)[-1].replace('.java', '').split('$')[-1] if '$' in f else None
    head = m.split('(')[0]
    qual = head.rsplit('.', 1)[0].rsplit('.', 1)[-1] if '.' in head else None
    types = None
    if '(' in m and ')' in m:
        inner_txt = m[m.index('(') + 1:m.rindex(')')].strip()
        if not inner_txt:
            types = []
        else:
            parts, depth, cur = [], 0, ''
            for ch in inner_txt:
                depth += ch == '<'
                depth -= ch == '>'
                if ch == ',' and depth == 0:
                    parts.append(cur)
                    cur = ''
                else:
                    cur += ch
            parts.append(cur)
            # 'String s' -> 'String'; 'final int x' -> 'int'; a bare name -> as is
            toks = [re.sub(r'\b(final)\b', '', p).strip().split() for p in parts]
            types = [type_name(t[0] if len(t) == 1 else ' '.join(t[:-1])) if t else '' for t in toks]
    return path, (inner or qual), types


def audit_hit(s, b, item):
    """Classify a hit: unambiguous / resolved-correct / resolved-wrong / ambiguous-same-name /
    ambiguous-same-file-name / unchecked."""
    F, m = nf15(item.get('file', '')), nm(item.get('method', ''))
    key = KEYS[s]
    files = snapshot(b)
    path, cls, types = model_signature(item)
    kpaths = sorted({r['file'] for r in key.rows[b] if nf15(r['file']) == F and nm(r.get('method', '')) == m})
    if not kpaths:
        return 'unchecked', 'answer-key path not found in the key'
    others = [p for p in files if p.rsplit('/', 1)[-1] == F + '.java' and p not in kpaths]
    if path:                                   # the model gave a full path: only that file counts
        if any(p.endswith(path) or path.endswith(p) for p in kpaths):
            kpaths = [p for p in kpaths if p.endswith(path) or path.endswith(p)]
            others = []
        elif any(p.endswith(path) or path.endswith(p) for p in others):
            return 'resolved-wrong', f'the model named {path}, not the faulty file'
    cand = []
    for p in kpaths:
        sp = spans(b, p)
        if sp is None:
            return 'unchecked', f'parse error in {p.rsplit("/", 1)[-1]}'
        lines = key.changed_lines(b, p, m)
        cand += [(p, c, pt, any(a <= ln <= z for ln in lines)) for (a, z, name, c, pt) in sp if name == m]
    if not cand:
        return 'unchecked', f'no method {m} found by the parser in {", ".join(p.rsplit("/", 1)[-1] for p in kpaths)}'
    other_has = []
    for p in others:
        sp = spans(b, p)
        if sp is None:
            return 'unchecked', f'parse error in {p}'
        if any(x[2] == m for x in sp):
            other_has.append(p)
    if len(cand) == sum(c[3] for c in cand) and not other_has:
        return 'unambiguous', ''                                   # every method with this name was changed
    sel, why = cand, []
    if cls and any(c[1] == cls for c in sel):                      # class qualifier / inner class from the answer
        sel = [c for c in sel if c[1] == cls]
        why.append(f'class {cls}')
    if types is not None:                                          # parameter list from the answer
        by_type = [c for c in sel if len(c[2]) == len(types) and all(
            (not t) or t.rstrip('[]') == u.rstrip('[]') for t, u in zip(types, c[2]))]
        if by_type:
            sel = by_type
            why.append('parameter types' if any(types) else f'{len(types)} parameters')
        else:
            by_n = [c for c in sel if len(c[2]) == len(types)]
            if by_n:
                sel = by_n
                why.append(f'{len(types)} parameters (the written types did not match)')
    if why and not other_has:
        if all(c[3] for c in sel):
            return 'resolved-correct', f'{" + ".join(why)} identify {len(sel)} changed method(s)'
        if not any(c[3] for c in sel):
            return 'resolved-wrong', f'{" + ".join(why)} identify method(s) that were not changed'
    if len(sel) > sum(c[3] for c in sel):
        return 'ambiguous-same-name', (f'{len(cand)} methods named {m} in '
                                       f'{", ".join(p.rsplit("/", 1)[-1] for p in kpaths)}, {sum(c[3] for c in cand)} changed')
    if other_has:
        return 'ambiguous-same-file-name', f'{m} also in {", ".join(other_has)}'
    return 'unambiguous', ''


def inner_class_file(s, b, item):
    """Near miss: the model gave an inner class as the file (no such file) and the method is faulty in the file
    that declares this class. Returns the outer file name or None."""
    F, m = nf15(item.get('file', '')), nm(item.get('method', ''))
    files = snapshot(b)
    if any(p.rsplit('/', 1)[-1] == F + '.java' for p in files):
        return None
    for p in KEYS[s].paths_meth(b):
        src = files.get(p, '')
        if re.search(r'\b(class|interface|enum)\s+' + re.escape(F) + r'\b', src) and \
                (nf15(p), m) in KEYS[s].truth(b, nf15):
            return nf15(p)
    return None


CERTAIN = ('unambiguous', 'resolved-correct')
out('\n## A2. Answer-key matching audit (file name + method name)')
out('Every hit in the top five (Cell 15 rule) was checked against the buggy source with the same parser as the '
    'answer key and its changed lines. Where the model wrote more than a name (full path, class, parameter types), '
    'that was used. "Strict" counts only certain hits (ambiguous, resolved-wrong and unchecked = misses): a lower '
    'bound. Mean over runs.')
out('| configuration | bug-runs | Top-1 hits | ambiguous | resolved by the answer (correct / wrong) | unchecked | '
    'Top-1 official | Top-1 strict | Top-5 official | Top-5 strict | near misses |')
out('|---|---|---|---|---|---|---|---|---|---|---|')
AMB = []
STRICT = {}
for label, row in ROWS.items():
    s = row['set']
    truth = {b: KEYS[s].truth(b, nf15) for b in BUGS[s]}
    t1o = t1s = t5o = t5s = hits1 = near = 0
    st1 = Counter()
    strict_runs = []
    for run, d in row['runs']:
        sr = {}
        for b in BUGS[s]:
            items = items_of(row, d, b)
            off = rank_of(items, truth[b], 'c15')
            strict = None
            for i, it in enumerate(items, 1):
                k = (nf15(it.get('file', '')), nm(it.get('method', '')))
                if k in truth[b]:
                    status, why = audit_hit(s, b, it)
                    if i <= 5 and status != 'unambiguous':
                        AMB.append({'configuration': label, 'run': run, 'bug': f'{b[0]}-{b[1]}', 'rank': i,
                                    'file': it.get('file', ''), 'method': it.get('method', ''), 'status': status,
                                    'detail': why})
                    if status in CERTAIN and strict is None:
                        strict = i
                    if off == 1 and i == 1:
                        hits1 += 1
                        st1[status] += 1
                elif k[1] in {t[1] for t in truth[b]} and i <= 5:
                    near += 1
                    oc = inner_class_file(s, b, it)
                    AMB.append({'configuration': label, 'run': run, 'bug': f'{b[0]}-{b[1]}', 'rank': i,
                                'file': it.get('file', ''), 'method': it.get('method', ''),
                                'status': 'near-miss (inner class given as file)' if oc else 'near-miss (other file)',
                                'detail': f'faulty in {oc}' if oc else 'method name is faulty in another file'})
            sr[b] = strict
            t1o += off == 1
            t5o += off is not None and off <= 5
            t1s += strict == 1
            t5s += strict is not None and strict <= 5
        strict_runs.append(sr)
    STRICT[label] = strict_runs
    nr, n = len(row['runs']), len(BUGS[s])
    amb = st1['ambiguous-same-name'] + st1['ambiguous-same-file-name']
    out(f'| {label} | {nr} x {n} | {hits1} | {amb} | {st1["resolved-correct"]} / {st1["resolved-wrong"]} | '
        f'{st1["unchecked"]} | {t1o / nr / n:.1%} | {t1s / nr / n:.1%} | {t5o / nr / n:.1%} | {t5s / nr / n:.1%} | '
        f'{near} |')

with open(AMB_CSV, 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=['configuration', 'run', 'bug', 'rank', 'file', 'method', 'status', 'detail'])
    w.writeheader()
    w.writerows(AMB)
cases = OrderedDict()
for a in AMB:
    cases.setdefault((a['bug'], nm(a['method']), a['status'], a['detail']), set()).add(a['configuration'])
out(f'\nDistinct cases ({len(cases)}; every bug-run is in {AMB_CSV.name}). Unchecked cases are listed separately:')
for (bug, meth, status, detail), cfgs in cases.items():
    if status != 'unchecked':
        out(f'- {bug} {meth}: {status} - {detail} [{", ".join(sorted(cfgs))}]')
unch = [(k, v) for k, v in cases.items() if k[2] == 'unchecked']
out(f'Unchecked (the parser could not decide; counted as misses only in the strict score): {len(unch)}')
for (bug, meth, status, detail), cfgs in unch:
    out(f'- {bug} {meth}: {detail} [{", ".join(sorted(cfgs))}]')
if not cases:
    out('- none: every hit is unambiguous')


def mcnemar(x, y):
    m = x + y
    return 1.0 if m == 0 else min(1.0, 2 * sum(comb(m, i) for i in range(min(x, y) + 1)) / 2 ** m)


out('\nStrict scoring, main paired comparisons (majority outcome, exact McNemar, Top-1):')
for a, bb in (('MA-coop', 'SA'), ('MA-debate', 'SA'), ('MA-debate (fixed r2)', 'SA'), ('MA-coop', 'SA-sameFiles'),
              ('rep MA-coop', 'rep SA'), ('rep MA-debate', 'rep SA'), ('rep MA-debate (fixed r2)', 'rep SA')):
    if a in STRICT and bb in STRICT:
        bugs = BUGS[ROWS[a]['set']]
        maj = lambda lab: {q: sum(r[q] == 1 for r in STRICT[lab]) * 2 > len(STRICT[lab]) for q in bugs}
        ma_, mb_ = maj(a), maj(bb)
        x = sum(ma_[q] and not mb_[q] for q in bugs)
        y = sum(mb_[q] and not ma_[q] for q in bugs)
        out(f'- {a} vs {bb}: {x} / {y}, p = {mcnemar(x, y):.3f}')

# ================================================================ A3. file recall
out('\n## A3. File recall (bugs per run, mean over runs, for which a read file contains a faulty method)')
out('"as reported" = any file in the answer key (also files with only non-method changes), file-name match; '
    '"method files" = only files with a faulty method (the corrected definition); "exact path" = full path.')
out('| configuration | bugs | as reported | method files | exact path | bug-runs that differ |')
out('|---|---|---|---|---|---|')
for label, row in ROWS.items():
    if row['kind'] == 'BUDGET' or row['field'] in ('hyp', 'debate'):
        continue                                       # same files as the coop row of the same team runs
    s = row['set']
    rep = mo = ex = diff = 0
    for run, d in row['runs']:
        for b in BUGS[s]:
            fs = d[b]['files']
            a1 = any(nf15(p) in KEYS[s].files_all(b, nf15) for p in fs)
            a2 = any(nf15(p) in KEYS[s].files_meth(b, nf15) for p in fs)
            a3 = any(p in KEYS[s].paths_meth(b) for p in fs)
            rep, mo, ex = rep + a1, mo + a2, ex + a3
            diff += not (a1 == a2 == a3)
    nr = len(row['runs'])
    lab = label.replace(' MA-coop', '').replace('MA-coop', 'team') + (' (files read by the team)' if row['kind'] == 'MA' else '')
    out(f'| {lab} | {len(BUGS[s])} | {rep / nr:.1f} | {mo / nr:.1f} | {ex / nr:.1f} | {diff} |')

# ================================================================ A4. cost per configuration
STAGE = {'trace_interpreter': 'files', 'inspector_files': 'files', 'inspector_code': 'hyp', 'hypothesis': 'hyp',
         'verifier': 'coop'}


def stage_of(agent):
    a = str(agent)
    return 'debate' if a.startswith(('critic', 'verifier_r')) else STAGE.get(a, '?')


def fam(u, default):
    m = str(u.get('model') or '').lower()
    if 'gpt-oss' in m:
        return 'gpt-oss'
    if 'gemini' in m:
        return 'gemini'
    return default


def tok(u):
    """Billed tokens: input; output + thinking (Gemini reports thinking separately; for gpt-oss the reasoning is
    already inside output_tokens and thinking_tokens is 0, so nothing is counted twice)."""
    return u.get('input_tokens', 0) or 0, (u.get('output_tokens', 0) or 0) + (u.get('thinking_tokens', 0) or 0)


def eur(u, family, logged=False):
    pi, po = PRICES[family]
    i, o = tok(u)
    k = max(1, int(u.get('attempts') or 1)) if (logged and family == 'gpt-oss') else 1   # re-asks after bad JSON
    return k * (i / 1e6 * pi + o / 1e6 * po) * USD_TO_EUR


def usage_lines(path):
    res = []
    if path.exists():
        with open(path) as f:
            for l in f:
                try:
                    res.append(json.loads(l))
                except ValueError:
                    pass
    return res


LOGCHECK = []


def team_cost(run, bugs, default, folder=None, log=None, check=True):
    d, _ = load_ma(run, bugs, folder)
    final = defaultdict(lambda: [0, 0, 0.0])
    n_calls = 0
    for b, x in (d or {}).items():
        for c in x['state'].get('calls', []):
            i, o = tok(c)
            g = stage_of(c.get('agent'))
            final[g][0] += i
            final[g][1] += o
            final[g][2] += eur(c, fam(c, default))
            n_calls += 1
    logged = defaultdict(float)
    lines = usage_lines(log or OUT_DIR / f'MA_usage_{run}.jsonl')
    for u in lines:
        logged[stage_of(u.get('agent'))] += eur(u, fam(u, default), logged=True)
    if check:
        LOGCHECK.append((run, n_calls, len(lines)))
    return final, logged, len(d or {})


def sa_cost(run, prefix_usage, default, n_ok, steps):
    lines = usage_lines(OUT_DIR / f'{prefix_usage}{run}.jsonl')
    last = {}
    for u in lines:
        last[(u['project'], int(u['bug_id']), u.get('step', 0))] = u
    LOGCHECK.append((f'{prefix_usage}{run}', n_ok * steps, len(lines)))
    return (sum(tok(u)[0] for u in last.values()), sum(tok(u)[1] for u in last.values()),
            sum(eur(u, fam(u, default)) for u in last.values()),
            sum(eur(u, fam(u, default), logged=True) for u in lines), len({k[:2] for k in last}))


def rel(i, o, ratio):
    return i + ratio * o


out('\n## A4. Cost of every configuration (per bug, mean over runs)')
out(f'List prices: Gemini USD {PRICES["gemini"][0]:.2f} / {PRICES["gemini"][1]:.2f}, gpt-oss USD '
    f'{PRICES["gpt-oss"][0]:.2f} / {PRICES["gpt-oss"][1]:.2f} per 1M input / output(+thinking) tokens; '
    f'EUR = {USD_TO_EUR} x USD (as in the thesis). Relative token cost = (input + r x output/thinking) / same for the '
    'single agent, r = 6 (Gemini) or 4 (gpt-oss). "stored answers" = the calls whose answers the results use; '
    '"all logged calls" = list-price ESTIMATE of every logged call, including calls of failed bug-runs and gpt-oss '
    're-asks (tokens x attempts). Neither is the real bill (Google Cloud console). MA-hyp = file choice + code '
    'reading + hypotheses; MA-coop = + verification; MA-debate = + debate.')
for s, sa_runs, same_runs, ma_runs, family, ratio, title in (
        ('main51', ['hard_run1', 'hard_run2', 'hard_run3'], ['same_ma_run1', 'same_ma_run2', 'same_ma_run3'],
         GEM_MA, 'gemini', 6, 'gemini-3.5-flash, 51 hard bugs (thesis: team 3.35, SA-sameFiles 1.45 incl. file '
                              'choice, SA-budget 3.0)'),
        ('rep100', ['ext_gptoss_sa_run1', 'ext_gptoss_sa_run2', 'ext_gptoss_sa_run3'],
         ['same_ext_gptoss_run1', 'same_ext_gptoss_run2', 'same_ext_gptoss_run3'], EXT_MA, 'gpt-oss', 4,
         'gpt-oss-120b, 100 new hard bugs')):
    lab_sa = 'SA' if s == 'main51' else 'rep SA'
    lab_same = 'SA-sameFiles' if s == 'main51' else 'rep SA-sameFiles'
    lab_ma = 'MA-coop' if s == 'main51' else 'rep MA-coop'
    if lab_sa not in ROWS:
        continue
    n = len(BUGS[s])
    sa = [sa_cost(r, 'SA_usage_', family, n, 2) for r, _ in ROWS[lab_sa]['runs']]
    sa_i = statistics.mean(x[0] for x in sa) / n
    sa_o = statistics.mean(x[1] for x in sa) / n
    base = rel(sa_i, sa_o, ratio)
    rows = [('SA', sa_i, sa_o, statistics.mean(x[2] for x in sa), statistics.mean(x[3] for x in sa))]
    if s == 'main51':
        rows.append(('SA-budget (3 SA runs)', 3 * sa_i, 3 * sa_o, 3 * rows[0][3], 3 * rows[0][4]))
    teams = [team_cost(r, BUGS[s], family) for r, _ in ROWS[lab_ma]['runs']] if lab_ma in ROWS else []

    def tp(stages, which=0):
        return statistics.mean(sum(t[0][g][which] for g in stages) for t in teams) / n if teams else 0

    def te(stages, logged=False):
        return statistics.mean(sum((t[1][g] if logged else t[0][g][2]) for g in stages) for t in teams) if teams else 0

    if lab_same in ROWS:
        same = [sa_cost(r, 'SAsame_usage_', family, n, 1) for r, _ in ROWS[lab_same]['runs']]
        si, so = statistics.mean(x[0] for x in same) / n, statistics.mean(x[1] for x in same) / n
        rows.append(('SA-sameFiles, method step only (as run)', si, so, statistics.mean(x[2] for x in same),
                     statistics.mean(x[3] for x in same)))
        rows.append(("SA-sameFiles + the team's file choice (2 calls)", si + tp(['files']), so + tp(['files'], 1),
                     statistics.mean(x[2] for x in same) + te(['files']),
                     statistics.mean(x[3] for x in same) + te(['files'], True)))
    for name, stages in (('MA-hyp', ['files', 'hyp']), ('MA-coop', ['files', 'hyp', 'coop']),
                         ('MA-debate', ['files', 'hyp', 'coop', 'debate'])):
        if teams:
            rows.append((name, tp(stages), tp(stages, 1), te(stages), te(stages, True)))
    fixed_runs = [r for r in (GEM_MA if s == 'main51' else EXT_MA) if r in FIXED_RUNS]
    if len(fixed_runs) == 3:
        ft = [team_cost(r, BUGS[s], family, OUT_DIR / f'MA_states_{r}_fixr2', OUT_DIR / f'MA_usage_{r}_fixr2.jsonl',
                        check=False) for r in fixed_runs]
        rows.append(('MA-debate (fixed r2), stored answers', statistics.mean(sum(t[0][g][0] for g in t[0]) for t in ft) / n,
                     statistics.mean(sum(t[0][g][1] for g in t[0]) for t in ft) / n,
                     statistics.mean(sum(t[0][g][2] for g in t[0]) for t in ft), float('nan')))
    out(f'\n### {title}')
    out(f'(single agent = {sa_i:,.0f} input / {sa_o:,.0f} output+thinking tokens per bug)')
    out('| configuration | tokens per bug in / out+thinking | relative token cost | EUR per run (stored answers) | '
        'EUR per run (all logged calls) |')
    out('|---|---|---|---|---|')
    for name, i, o, e_f, e_p in rows:
        out(f'| {name} | {i:,.0f} / {o:,.0f} | {rel(i, o, ratio) / base:.2f} | {e_f:.2f} | '
            f'{"-" if e_p != e_p else f"{e_p:.2f}"} |')
    if teams:
        tot = te(['files', 'hyp', 'coop', 'debate'])
        out('Team cost share by stage (stored answers): ' + ', '.join(
            f'{g} {te([g]) / tot:.0%}' for g in ('files', 'hyp', 'coop', 'debate')) +
            ' (files = the two file choices; hyp = code reading + hypotheses; coop = verification)')
out('\nUsage-log check (a log with FEWER lines than stored calls is incomplete; more lines = re-run calls):')
for run, n_calls, n_lines in LOGCHECK:
    flag = 'INCOMPLETE LOG' if n_lines < n_calls else 'ok'
    out(f'- {run}: stored calls {n_calls}, log lines {n_lines} -> {flag}')

# ================================================================ A5. main tables
def chk(val, exp, tol):
    if exp is None:
        return ''
    return ' OK' if abs(val - exp) <= tol else f' DIFF(thesis {exp})'


def chk_s(val, exp):
    return '' if exp is None else (' OK' if val == exp else f' DIFF(thesis {exp})')


def ranks(label, style):
    row = ROWS[label]
    s = row['set']
    truth = {b: KEYS[s].truth(b, nf15 if style == 'c15' else nf34) for b in BUGS[s]}
    return {b: [rank_of(items_of(row, d, b), truth[b], style) for _, d in row['runs']] for b in BUGS[s]}


def table_main(labels, style, exp, title, show_len=False):
    out(f'\n### {title}')
    out('| configuration | runs x bugs | Top-1 (mean) | Top-1 (majority) | Top-3 | Top-5 | MRR | file recall as reported | '
        'file recall, method files (corrected) | list length |')
    out('|---|---|---|---|---|---|---|---|---|---|')
    for label in labels:
        if label not in ROWS:
            continue
        row = ROWS[label]
        s = row['set']
        bugs = BUGS[s]
        rk = ranks(label, style)
        nr = len(row['runs'])
        e = exp.get(label, {})
        t = {K: statistics.mean(sum(r is not None and r <= K for r in rk[b]) / nr for b in bugs) for K in (1, 3, 5)}
        maj = statistics.mean(sum(r == 1 for r in rk[b]) * 2 > nr for b in bugs)
        mrr = statistics.mean(sum(1 / r for r in rk[b] if r) / nr for b in bugs)
        nfx = nf15 if style == 'c15' else nf34
        if row['kind'] != 'BUDGET' and row['field'] != 'hyp' and not label.startswith('critic replay'):
            fr = statistics.mean(sum(any(nfx(p) in KEYS[s].files_all(b, nfx) for p in d[b]['files']) for b in bugs)
                                 for _, d in row['runs'])
            fm = statistics.mean(sum(any(nfx(p) in KEYS[s].files_meth(b, nfx) for p in d[b]['files']) for b in bugs)
                                 for _, d in row['runs'])
            fr_s, fm_s = f'{fr:.1f}' + chk(fr, e.get('file'), 0.05), f'{fm:.1f}'
        else:
            fr_s = fm_s = '-'
        ll = statistics.mean(len(dedup(items_of(row, d, b), nfx)[:5]) for _, d in row['runs'] for b in bugs)
        out(f'| {label} | {nr} x {len(bugs)}{chk_s((nr, len(bugs)), e.get("n"))} | '
            f'{t[1]:.1%}{chk(t[1] * 100, e.get("t1"), 0.05)} | {maj:.1%} | '
            f'{t[3]:.1%}{chk(t[3] * 100, e.get("t3"), 0.05)} | {t[5]:.1%}{chk(t[5] * 100, e.get("t5"), 0.05)} | '
            f'{mrr:.3f}{chk(mrr, e.get("mrr"), 0.0005)} | {fr_s} | {fm_s} | '
            f'{ll:.2f}{chk(ll, e.get("len"), 0.005) if show_len else ""} |')


def boot_ci(xa, xb, rng, reps=10000):
    n = len(xa)
    diffs = []
    for _ in range(reps):
        idx = [rng.randrange(n) for _ in range(n)]
        diffs.append(sum(xa[i] - xb[i] for i in idx) / n)
    diffs.sort()
    return diffs[int(0.025 * reps)], diffs[int(0.975 * reps) - 1]


def table_pairs(pairs, style, exp, title, rng, ci_kind):
    """ci_kind 'majority' (Cell 15: Top-1 CI on majority outcomes, MRR CI on mean RR), 'mean' (Cells 34/35: Top-1
    CI on the mean over runs per bug) or 'none' (tests only, as in the text of Section 4.14)."""
    out(f'\n### {title}')
    out('| A vs B | bugs | Top-1 A-only / B-only | McNemar p | Top-5 A-only / B-only | McNemar p | MRR A-B | '
        'Wilcoxon p | 95% CI Top-1 diff | 95% CI MRR diff | Top-1 mean A / B | Top-1 majority A / B |')
    out('|---|---|---|---|---|---|---|---|---|---|---|---|')
    for a, bb in pairs:
        if a not in ROWS or bb not in ROWS:
            continue
        bugs = BUGS[ROWS[a]['set']]
        ra, rb = ranks(a, style), ranks(bb, style)
        cells = []
        for K in (1, 5):
            ma_ = {q: sum(r is not None and r <= K for r in ra[q]) * 2 > len(ra[q]) for q in bugs}
            mb_ = {q: sum(r is not None and r <= K for r in rb[q]) * 2 > len(rb[q]) for q in bugs}
            x = sum(ma_[q] and not mb_[q] for q in bugs)
            y = sum(mb_[q] and not ma_[q] for q in bugs)
            cells.append((x, y, mcnemar(x, y)))
        mra = [statistics.mean((1 / r) if r else 0 for r in ra[q]) for q in bugs]
        mrb = [statistics.mean((1 / r) if r else 0 for r in rb[q]) for q in bugs]
        d = [x - y for x, y in zip(mra, mrb)]
        try:
            wp = wilcoxon(mra, mrb).pvalue if any(d) else 1.0
        except ValueError:
            wp = 1.0
        lo1 = hi1 = lo2 = hi2 = float('nan')
        if ci_kind == 'majority':
            t1a = [1 if sum(r == 1 for r in ra[q]) * 2 > len(ra[q]) else 0 for q in bugs]
            t1b = [1 if sum(r == 1 for r in rb[q]) * 2 > len(rb[q]) else 0 for q in bugs]
            lo1, hi1 = boot_ci(t1a, t1b, rng)
            lo2, hi2 = boot_ci(mra, mrb, rng)
        elif ci_kind == 'mean':
            d1 = [sum(r == 1 for r in ra[q]) / len(ra[q]) - sum(r == 1 for r in rb[q]) / len(rb[q]) for q in bugs]
            bs = sorted(statistics.mean(d1[rng.randrange(len(bugs))] for _ in bugs) for _ in range(10000))
            lo1, hi1 = bs[250], bs[9750]
        mean_a = statistics.mean(sum(r == 1 for r in ra[q]) / len(ra[q]) for q in bugs)
        mean_b = statistics.mean(sum(r == 1 for r in rb[q]) / len(rb[q]) for q in bugs)
        maj_a = statistics.mean(sum(r == 1 for r in ra[q]) * 2 > len(ra[q]) for q in bugs)
        maj_b = statistics.mean(sum(r == 1 for r in rb[q]) * 2 > len(rb[q]) for q in bugs)
        e = exp.get((a, bb), {})
        (x1, y1, p1), (x5, y5, p5) = cells
        ci1 = '-' if lo1 != lo1 else (f'[{lo1 * 100:+.1f}, {hi1 * 100:+.1f}] pts' + chk(lo1 * 100, e.get('ci', (None, None))[0], 0.15)
                                      + chk(hi1 * 100, e.get('ci', (None, None))[1], 0.15))
        ci2 = '-' if lo2 != lo2 else (f'[{lo2:+.3f}, {hi2:+.3f}]' + chk(lo2, e.get('mci', (None, None))[0], 0.0015)
                                      + chk(hi2, e.get('mci', (None, None))[1], 0.0015))
        out(f'| {a} vs {bb} | {len(bugs)}{chk_s(len(bugs), e.get("n"))} | {x1} / {y1}{chk_s((x1, y1), e.get("t1"))} | '
            f'{p1:.3f}{chk(p1, e.get("p1"), 0.0015)} | {x5} / {y5}{chk_s((x5, y5), e.get("t5"))} | '
            f'{p5:.3f}{chk(p5, e.get("p5"), 0.0015)} | {statistics.mean(d):+.3f}{chk(statistics.mean(d), e.get("mrr"), 0.0015)} | '
            f'{wp:.3f}{chk(wp, e.get("wp"), 0.0015)} | {ci1} | {ci2} | {mean_a:.1%} / {mean_b:.1%} | '
            f'{maj_a:.1%} / {maj_b:.1%} |')


out('\n## A5. Main tables regenerated from the raw outputs (OK = same as the thesis; DIFF = differs)')
out('Top-1 (mean) = averaged over the runs (what the tables report); Top-1 (majority) = share of bugs localized at '
    'rank 1 in at least two of three runs. The McNemar tests use this majority outcome per bug (exact binomial); '
    'a non-significant test or a CI that contains zero is not evidence that two configurations are equal.')

EXP45 = {'SA': dict(n=(3, 51), t1=52.9, t3=60.8, t5=60.8, mrr=0.565, file=39.0),
         'SA-budget': dict(n=(1, 51), t1=52.9, t3=74.5, t5=74.5, mrr=0.624),
         'SA-sameFiles': dict(n=(3, 51), t1=56.2, t3=64.1, t5=64.1, mrr=0.598, file=41.0),
         'MA-hyp': dict(n=(3, 51), t1=56.9, t3=64.7, t5=64.7, mrr=0.603),
         'MA-coop': dict(n=(3, 51), t1=56.9, t3=62.1, t5=62.1, mrr=0.593, file=41.0),
         'MA-debate': dict(n=(3, 51), t1=55.6, t3=64.1, t5=64.1, mrr=0.592, file=41.0)}
table_main(['SA', 'SA-budget', 'SA-sameFiles', 'MA-hyp', 'MA-coop', 'MA-debate', 'MA-debate (fixed r2)'], 'c15',
           EXP45, 'Table 4.5 - main results on the 51 hard bugs (Cell 15 rules)')

EXP46 = {('MA-coop', 'SA'): dict(n=51, t1=(5, 1), p1=0.219, t5=(6, 5), p5=1.000, mrr=0.027, wp=0.696, ci=(0.0, 17.6),
                                 mci=(-0.042, 0.108)),
         ('MA-debate', 'SA'): dict(n=51, t1=(5, 1), p1=0.219, t5=(6, 3), p5=0.508, mrr=0.026, wp=0.974, ci=(0.0, 17.6),
                                   mci=(-0.039, 0.102)),
         ('MA-debate', 'SA-budget'): dict(n=51, t1=(5, 2), p1=0.453, t5=(3, 7), p5=0.344, mrr=-0.033, wp=0.180,
                                          ci=(-3.9, 15.7), mci=(-0.112, 0.056)),
         ('MA-coop', 'SA-sameFiles'): dict(n=51, t1=(3, 1), p1=0.625, t5=(2, 2), p5=1.000, mrr=-0.005, wp=0.399,
                                           ci=(-3.9, 11.8), mci=(-0.059, 0.054)),
         ('MA-coop', 'MA-hyp'): dict(n=51, t1=(2, 0), p1=0.500, t5=(0, 0), p5=1.000, mrr=-0.011, wp=0.397,
                                     ci=(0.0, 9.8), mci=(-0.038, 0.013)),
         ('MA-debate', 'MA-coop'): dict(n=51, t1=(0, 0), p1=1.000, t5=(2, 0), p5=0.500, mrr=-0.001, wp=0.932,
                                        ci=(0.0, 0.0), mci=(-0.019, 0.016)),
         ('SA-sameFiles', 'SA'): dict(n=51, t1=(5, 3), p1=0.727, t5=(4, 3), p5=1.000, mrr=0.033, wp=0.349,
                                      ci=(-5.9, 15.7), mci=(-0.036, 0.109))}
# same pair order and one seeded generator as Cell 15, so its bootstrap intervals can be reproduced exactly
table_pairs([('MA-coop', 'SA'), ('MA-debate', 'SA'), ('MA-debate', 'SA-budget'), ('MA-coop', 'SA-sameFiles'),
             ('MA-coop', 'MA-hyp'), ('MA-debate', 'MA-coop'), ('SA-sameFiles', 'SA')], 'c15', EXP46,
            'Table 4.6 - paired comparisons on the 51 hard bugs (Cell 15 rules and seed; CI on the majority outcome)',
            random.Random(12345), 'majority')
table_pairs([('MA-coop', 'SA'), ('MA-debate', 'SA')], 'c15', {},
            'Gemini team vs single agent: CI of the MEAN-over-runs Top-1 difference (thesis: MA-coop +3.9 pts, '
            '[-3.3, +11.8]; the seed of that earlier computation may differ, so +-0.5 pts is expected)',
            random.Random(12345), 'mean')
if 'MA-debate (fixed r2)' in ROWS:
    table_pairs([('MA-debate (fixed r2)', 'SA'), ('MA-debate (fixed r2)', 'SA-budget'),
                 ('MA-debate (fixed r2)', 'MA-coop'), ('MA-debate (fixed r2)', 'MA-debate')], 'c15', {},
                'NEW: fixed debate round 2 (Cell 45), same tests (majority CI, seed 12345)', random.Random(12345),
                'majority')

EXP413 = {'SA': dict(t1=52.9, t3=60.8, t5=60.8, mrr=0.565), 'MA-coop': dict(t1=56.9, t3=62.1, t5=62.1, mrr=0.593),
          'MA-debate': dict(t1=55.6, t3=64.1, t5=64.1, mrr=0.592),
          'gpt-oss SA (51)': dict(n=(1, 51), t1=37.3, t3=51.0, t5=56.9, mrr=0.445),
          'gpt-oss team (51) MA-coop': dict(n=(1, 51), t1=33.3, t3=51.0, t5=52.9, mrr=0.410),
          'gpt-oss team (51) MA-debate': dict(n=(1, 51), t1=31.4, t3=47.1, t5=47.1, mrr=0.386),
          'mixed team MA-coop': dict(n=(1, 51), t1=45.1, t3=58.8, t5=62.7, mrr=0.525),
          'mixed team MA-debate': dict(n=(1, 51), t1=47.1, t3=64.7, t5=68.6, mrr=0.559),
          'critic replay MA-debate': dict(n=(1, 51), t1=54.9, t5=62.7, mrr=0.588),
          'Gemini team run 1 MA-debate': dict(n=(1, 51), t1=56.9, t5=60.8, mrr=0.585)}
table_main(['SA', 'MA-coop', 'MA-debate', 'MA-debate (fixed r2)', 'gpt-oss SA (51)', 'gpt-oss team (51) MA-coop',
            'gpt-oss team (51) MA-debate', 'gpt-oss team (51) MA-debate (fixed r2)', 'mixed team MA-coop',
            'mixed team MA-debate', 'mixed team MA-debate (fixed r2)', 'Gemini team run 1 MA-debate',
            'critic replay MA-debate', 'critic replay MA-debate (fixed r2)'], 'c34', EXP413,
           'Table 4.13 (+ critic replay, Section 4.14) - two model families on the 51 hard bugs (Cell 34 rules)')
EXP413P = {('gpt-oss team (51) MA-coop', 'gpt-oss SA (51)'): dict(n=51, t1=(3, 5), p1=0.727),
           ('gpt-oss team (51) MA-debate', 'gpt-oss SA (51)'): dict(n=51, t1=(4, 7), p1=0.549),
           ('MA-debate', 'gpt-oss team (51) MA-debate'): dict(n=51, t1=(16, 2), p1=0.001),
           ('mixed team MA-debate', 'gpt-oss team (51) MA-debate'): dict(n=51, t1=(11, 3), p1=0.057, t5=(12, 1),
                                                                         p5=0.003),
           ('mixed team MA-debate', 'SA'): dict(n=51, t1=(6, 8), p1=0.791),
           ('mixed team MA-debate', 'MA-debate'): dict(n=51, t1=(3, 9), p1=0.146)}
table_pairs(list(EXP413P) + [(a, b) for a, b in (('MA-debate (fixed r2)', 'gpt-oss team (51) MA-debate (fixed r2)'),
                                                  ('gpt-oss team (51) MA-debate (fixed r2)', 'gpt-oss SA (51)'),
                                                  ('mixed team MA-debate (fixed r2)', 'gpt-oss team (51) MA-debate (fixed r2)'),
                                                  ('mixed team MA-debate (fixed r2)', 'SA'),
                                                  ('critic replay MA-debate (fixed r2)', 'Gemini team run 1 MA-debate'))],
            'c34', EXP413P, 'Section 4.14 paired tests (Cell 34 rules; one-run configurations: indicative only)',
            random.Random(12345), 'none')

EXP415 = {'rep SA': dict(n=(3, 100), t1=39.0, t3=53.0, t5=59.3, mrr=0.468, file=67.0, len=4.20),
          'rep SA-sameFiles': dict(n=(3, 100), t1=41.7, t3=57.7, t5=64.0, mrr=0.500, file=72.7),
          'rep MA-coop': dict(n=(3, 100), t1=43.0, t3=59.3, t5=64.0, mrr=0.515, file=72.7, len=4.29),
          'rep MA-debate': dict(n=(3, 100), t1=43.0, t3=60.0, t5=63.0, mrr=0.513, file=72.7, len=3.94)}
table_main(['rep SA', 'rep SA-sameFiles', 'rep MA-coop', 'rep MA-debate', 'rep MA-debate (fixed r2)'], 'c34', EXP415,
           'Table 4.15 - gpt-oss-120b on 100 new hard bugs (Cell 35 rules)', show_len=True)
EXP415P = {('rep MA-coop', 'rep SA'): dict(n=100, t1=(6, 3), p1=0.508, t5=(6, 3), p5=0.508, ci=(-1.0, 9.0)),
           ('rep MA-debate', 'rep SA'): dict(n=100, t1=(11, 6), p1=0.332, t5=(5, 5), p5=1.000, ci=(-2.0, 10.3)),
           ('rep SA-sameFiles', 'rep SA'): dict(n=100, t1=(6, 6), p1=1.000, t5=(7, 5), p5=0.774),
           ('rep MA-coop', 'rep SA-sameFiles'): dict(n=100, t1=(7, 4), p1=0.549),
           ('rep MA-debate', 'rep SA-sameFiles'): dict(n=100, t1=(11, 6), p1=0.332)}
# Cell 35 drew its intervals in this order with one generator: coop vs SA, debate vs SA, debate vs coop
table_pairs([('rep MA-coop', 'rep SA'), ('rep MA-debate', 'rep SA'), ('rep MA-debate', 'rep MA-coop'),
             ('rep SA-sameFiles', 'rep SA'), ('rep MA-coop', 'rep SA-sameFiles'), ('rep MA-debate', 'rep SA-sameFiles')],
            'c34', EXP415P, 'Table 4.15 tests - replication (Cell 35 rules and seed; CI on the mean over runs)',
            random.Random(12345), 'mean')
if 'rep MA-debate (fixed r2)' in ROWS:
    table_pairs([('rep MA-debate (fixed r2)', 'rep SA'), ('rep MA-debate (fixed r2)', 'rep MA-coop'),
                 ('rep MA-debate (fixed r2)', 'rep SA-sameFiles'), ('rep MA-debate (fixed r2)', 'rep MA-debate')],
                'c34', {}, 'NEW: replication with the fixed debate round 2 (Cell 45)', random.Random(12345), 'mean')

# ================================================================ A6. RQ4 debate statistics (Cell 34 section D)
out('\n## A6. Debate statistics (Table 4.14 and Section 4.7; Cell 34 rules; all debate rounds)')
out('New alternatives = alternatives of the Critic not already in the ranking it attacked. Taken = in the '
    'Verifier\'s revised ranking. Kept / dropped = after an objection against the current first method.')
out('| Critic / Verifier (runs) | rankings changed | Top-1 gains / losses | new alternatives | correct | correct taken | '
    'wrong taken | correct top-1 kept | wrong top-1 dropped |')
out('|---|---|---|---|---|---|---|---|---|')
EXP414 = {'MA-debate': dict(ch=(77, 153), gl=(1, 3), alts=323, right=12, rt=(7, 12), wt=(132, 311), kept=(74, 79),
                            drop=(27, 73)),
          'gpt-oss team (51) MA-debate': dict(ch=(43, 51), gl=(5, 6), alts=222, right=8, rt=(4, 8), wt=(95, 214),
                                              ),
          'mixed team MA-debate': dict(ch=(46, 51), gl=(3, 2), alts=89, right=8, rt=(7, 8), wt=(49, 81)),
          'critic replay MA-debate': dict(ch=(17, 51), gl=(0, 1), alts=196, right=7, rt=(4, 7), wt=(30, 189)),
          'rep MA-debate': dict(ch=(235, 300), gl=(21, 21), alts=1323, right=38, rt=(22, 38), wt=(404, 1285))}
NAMES = {'MA-debate': 'Gemini / Gemini', 'gpt-oss team (51) MA-debate': 'gpt-oss / gpt-oss (51 bugs)',
         'mixed team MA-debate': 'Gemini / gpt-oss (mixed)', 'critic replay MA-debate': 'gpt-oss / Gemini (replay)',
         'rep MA-debate': 'gpt-oss / gpt-oss (100 new bugs)'}
for base_label in NAMES:
    for label in (base_label, base_label + ' (fixed r2)'):
        if label not in ROWS:
            continue
        row = ROWS[label]
        s = row['set']
        truth = {b: KEYS[s].truth(b, nf34) for b in BUGS[s]}
        key = lambda it: (nf34(it.get('file', '')), nm(it.get('method', '')))
        changed = gains = losses = 0
        alt, obj = Counter(), Counter()
        for run, d in row['runs']:
            for b in BUGS[s]:
                st = d[b]['state']
                changed += any(x.get('changed') for x in st.get('debate', []))
                r_c, r_d = rank_of(d[b]['coop'], truth[b], 'c34'), rank_of(d[b]['debate'], truth[b], 'c34')
                gains += r_c != 1 and r_d == 1
                losses += r_c == 1 and r_d != 1
                calls = {c['agent']: tolerant_json(c['answer']) for c in st['calls']}
                before = d[b]['coop']
                for x in st.get('debate', []):
                    rnd = x['round']
                    crit, reply = calls.get(f'critic_r{rnd}', {}), calls.get(f'verifier_r{rnd}', {})
                    after = as_list(reply.get('ranking'))[:5] or before
                    bk, ak = [key(i) for i in before], [key(i) for i in after]
                    for a_ in as_list(crit.get('alternatives'))[:3]:
                        k = key(a_)
                        if not k[1] or k in bk:
                            continue
                        alt[(k in truth[b], k in ak)] += 1
                    if bk and any(key(o) == bk[0] for o in as_list(crit.get('objections'))):
                        obj[(bk[0] in truth[b], bool(ak) and ak[0] == bk[0])] += 1
                    before = after
        nr = len(row['runs'])
        right, wrong = alt[(True, True)] + alt[(True, False)], alt[(False, True)] + alt[(False, False)]
        e = EXP414.get(label, {})
        pc = lambda a_, b_: f'{a_}/{b_} ({a_ / b_:.0%})' if b_ else '0/0'
        kept = (obj[(True, True)], obj[(True, True)] + obj[(True, False)])
        drop = (obj[(False, False)], obj[(False, True)] + obj[(False, False)])
        out(f'| {NAMES[base_label]}{" FIXED r2" if "fixed" in label else ""} ({nr}) | '
            f'{changed}/{len(BUGS[s]) * nr}{chk_s((changed, len(BUGS[s]) * nr), e.get("ch"))} | '
            f'{gains} / {losses}{chk_s((gains, losses), e.get("gl"))} | {right + wrong}{chk_s(right + wrong, e.get("alts"))} | '
            f'{pc(right, right + wrong)}{chk_s(right, e.get("right"))} | '
            f'{pc(alt[(True, True)], right)}{chk_s((alt[(True, True)], right), e.get("rt"))} | '
            f'{pc(alt[(False, True)], wrong)}{chk_s((alt[(False, True)], wrong), e.get("wt"))} | '
            f'{pc(*kept)}{chk_s(kept, e.get("kept"))} | {pc(*drop)}{chk_s(drop, e.get("drop"))} |')
out('(Thesis values without an exact count are not checked here: their percentages are in Table 4.14.)')
out('Before / after the fix: the re-run round 2 is a new random sample (temperature 1.0) and the hosted model may '
    'have changed since November, so a difference mixes the effect of the fix with ordinary run-to-run variation.')

n_diff = sum(l.count('DIFF(') for l in L)
out(f'\nSummary: {n_diff} value(s) differ from the thesis (search for "DIFF"); incomplete runs excluded: '
    f'{n_incomplete}; ambiguous / near-miss / unchecked bug-runs: {len(AMB)} (see A2).')
OUT.write_text('\n'.join(L), encoding='utf-8')
print(f'\nSaved: {OUT}\nSaved: {AMB_CSV}')

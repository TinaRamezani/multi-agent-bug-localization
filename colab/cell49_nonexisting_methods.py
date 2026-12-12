# === Cell 49 (v4): non-existing methods in the final team rankings (Section 4.6) - NO model calls, NO cost, ~5-15 min ===
# Needs only Cell 1 (BASE, OUT_DIR, SNAP_DIR). Writes ONE new file results_L2/analysis/nonexisting_methods_cell49.md
# (never overwrites anything).
# It also prints the count with '$' file names handled correctly ('$Gson$Types.java'), and checks that the score of
# the Gson hard bugs is the same under the Cell 15 and Cell 34 matching rules.
# Rule = Cell 15 (method_exists): a named method counts as NON-EXISTING when it is not declared (javalang parser,
# methods and constructors) in a source file whose name equals the file the model named; if no such file exists,
# the method counts as non-existing too. Files that the parser cannot read are skipped (cannot check).
# Computed for the ORIGINAL debate (must reproduce the earlier thesis value 3 of 115, 1 of 114, 4 of 118) and for
# the FIXED round 2 of Cell 45 (thesis Section 4.6: 2 of 111, 1 of 111, 4 of 114).
import gzip, json, signal, subprocess, sys, time
try:
    import javalang
except ImportError:                       # fresh Colab runtime: install the Java parser first
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'javalang'], check=True)
    import javalang

AN = OUT_DIR / 'analysis'
AN.mkdir(exist_ok=True)
OUT = AN / 'nonexisting_methods_cell49.md'
assert not OUT.exists(), f'{OUT} exists - rename it first (this cell never overwrites)'
L = []


def out(s=''):
    print(s)
    L.append(s)


def nf15(f):
    # file name without directory, extension and inner-class suffix (Cell 15 rule)
    return str(f).strip().rsplit('/', 1)[-1].replace('.java', '').split('$')[0]


def nm(m):
    # bare method name: drop parameters and class qualifier
    return str(m).strip().split('(')[0].rsplit('.', 1)[-1].strip()


def as_list(x):
    return [i for i in x if isinstance(i, dict)] if isinstance(x, list) else []


def read_bugs(path):
    import csv
    with open(path) as f:
        return [(r['project'], int(r['bug_id'])) for r in csv.DictReader(f)]


PARSE_TIMEOUT = 60       # seconds per file; a file that javalang cannot parse in time counts as "not checkable"


class _Timeout(Exception):
    pass


def _alarm(signum, frame):
    raise _Timeout()


def decl_names(src, path=''):
    # names of all methods and constructors declared in one Java file; None if the parser fails or times out
    t0 = time.time()
    old = signal.signal(signal.SIGALRM, _alarm)
    signal.alarm(PARSE_TIMEOUT)
    try:
        tree = javalang.parse.parse(src)
        names = set()
        for kind in (javalang.tree.MethodDeclaration, javalang.tree.ConstructorDeclaration):
            for _, node in tree.filter(kind):
                names.add(node.name)
    except _Timeout:
        print(f'    ! parse timeout ({PARSE_TIMEOUT} s): {path}', flush=True)
        names = None
    except Exception:
        names = None
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, old)
    if time.time() - t0 > 10:
        print(f'    (slow parse {time.time() - t0:.0f} s: {path})', flush=True)
    return names


SNAP = {}               # snapshot of ONE bug at a time (memory); NAMES keeps the parsed names of every file
NAMES = {}


def nf34(f):
    # like nf15, but keeps a file name that starts with '$' (e.g. '$Gson$Types')
    name = str(f).strip().rsplit('/', 1)[-1].replace('.java', '')
    return name if name.startswith('$') else name.split('$')[0]


def method_exists(b, item, nf=nf15):
    """True / False / None (cannot check), same logic as Cell 15; nf34 = corrected for '$' file names."""
    f, m = nf(item.get('file', '')), nm(item.get('method', ''))
    if not m:
        return None
    if b not in SNAP:
        SNAP.clear()
        with gzip.open(SNAP_DIR / f'{b[0]}_{b[1]}.json.gz', 'rt', encoding='utf-8') as fh:
            SNAP[b] = json.load(fh)['files']
    files = SNAP[b]
    paths = [p for p in files if p.rsplit('/', 1)[-1] == f + '.java']
    if not paths:
        return False
    for p in paths:
        if (b, p) not in NAMES:
            NAMES[(b, p)] = decl_names(files[p], p)
        if NAMES[(b, p)] is None:
            return None
        if m in NAMES[(b, p)]:
            return True
    return False


def states(run, bugs, fixed):
    d = OUT_DIR / (f'MA_states_{run}_fixr2' if fixed else f'MA_states_{run}')
    res = {}
    for b in bugs:
        p = d / f'{b[0]}_{b[1]}.json'
        if p.exists():
            res[b] = json.loads(p.read_text())
    return res if len(res) == len(bugs) else None


M = read_bugs(BASE / 'hard_bugs.csv')
out('# Non-existing methods in the final team rankings (Cell 49, rule of Cell 15)')
out('A method is non-existing when it is not declared in a file with the name the model gave (or that file does '
    'not exist). Lists are scored as returned (no de-duplication), as in Cell 15.')
TAGS = (('original debate, Cell 15 rule (check: 3 of 115, 1 of 114, 4 of 118)', False, nf15),
        ('fixed round 2, Cell 15 rule (thesis: 2 of 111, 1 of 111, 4 of 114)', True, nf15),
        ('fixed round 2, corrected for "$" file names', True, nf34))
RUNS = ('ma_run', 'ma_run2', 'ma_run3')
ST = {(run, fixed): states(run, M, fixed) for run in RUNS for fixed in (False, True)}
RES = {}                # (tag, run) -> per-item result
t0 = time.time()
for i, b in enumerate(M, 1):                  # bug by bug: each snapshot is read once
    for tag, fixed, nf in TAGS:
        for run in RUNS:
            st = ST[(run, fixed)]
            if st is None:
                continue
            RES.setdefault((tag, run), []).extend(method_exists(b, it, nf) for it in as_list(st[b].get('ranking_debate')))
    print(f'  bug {i}/{len(M)} {b[0]}-{b[1]} done ({time.time() - t0:.0f} s)', flush=True)
SNAP.clear()
for tag, fixed, nf in TAGS:
    parts = []
    for run in RUNS:
        if ST[(run, fixed)] is None:
            parts.append(f'{run}: states incomplete')
            continue
        r = RES.get((tag, run), [])
        bad, unk = sum(x is False for x in r), sum(x is None for x in r)
        parts.append(f'{run}: {bad} of {len(r)}' + (f' ({unk} not checkable)' if unk else ''))
    out(f'- MA-debate, {tag}: ' + '; '.join(parts))

# ---------------------------------------------------------------------------------------------- Gson check
# The method-body tool of Cell 14 cuts file names at '$', so '$Gson$Types.java' becomes ''. Check that the SCORE of
# every Gson hard bug is the same under the Cell 15 rule (cut at '$') and the Cell 34 rule (keeps a leading '$').
import csv
from collections import defaultdict


def truth(nf):
    t = defaultdict(set)
    with open(BASE / 'ground_truth_all.csv') as f:
        for r in csv.DictReader(f):
            if r['method']:
                t[(r['project'], int(r['bug_id']))].add((nf(r['file']), nm(r['method'])))
    return t


T15, T34 = truth(nf15), truth(nf34)


def rank(lst, tr, nf):
    for i, it in enumerate(lst[:5], 1):
        if (nf(it.get('file', '')), nm(it.get('method', ''))) in tr:
            return i
    return None


def csv_lists(path):
    res = {}
    if not path.exists():
        return None
    with open(path) as f:
        for r in csv.DictReader(f):
            if r.get('status') == 'ok':
                res[(r['project'], int(r['bug_id']))] = as_list(json.loads(r['methods'] or '[]'))
    return res


GSON = [b for b in M if b[0] == 'Gson']
out(f'\n## Gson check: score under the Cell 15 rule vs the Cell 34 rule (Gson hard bugs: '
    f'{", ".join(f"{p}-{i}" for p, i in GSON)})')
SOURCES = []
for r in ('hard_run1', 'hard_run2', 'hard_run3', 'gptoss_sa_run1'):
    SOURCES.append((f'SA {r}', csv_lists(OUT_DIR / f'SA_results_{r}.csv')))
for r in ('same_ma_run1', 'same_ma_run2', 'same_ma_run3'):
    SOURCES.append((f'SA-sameFiles {r}', csv_lists(OUT_DIR / f'SAsame_results_{r}.csv')))
for run in ('ma_run', 'ma_run2', 'ma_run3', 'gptoss_ma_run1', 'mixed_ma_run1'):
    for fixed in (False, True):
        st = states(run, M, fixed)
        tag = 'fixed' if fixed else 'original'
        SOURCES.append((f'{run} MA-coop ({tag})', {b: as_list(st[b].get('ranking_coop')) for b in M} if st else None))
        SOURCES.append((f'{run} MA-debate ({tag})', {b: as_list(st[b].get('ranking_debate')) for b in M} if st else None))
diff = checked = 0
for name, lists in SOURCES:
    if lists is None:
        out(f'- {name}: file not found (skipped)')
        continue
    for b in GSON:
        if b not in lists:
            continue
        checked += 1
        r15, r34 = rank(lists[b], T15[b], nf15), rank(lists[b], T34[b], nf34)
        if r15 != r34:
            diff += 1
            out(f'- DIFFERENT: {name}, {b[0]}-{b[1]}: Cell 15 rule rank {r15}, Cell 34 rule rank {r34}')
out(f'- {checked} Gson bug-runs checked, {diff} with a different score.')

# how often the tool answered NOT FOUND for a '$' file inside the stored team prompts (Gemini team, original)
nf_count = defaultdict(int)
for run in ('ma_run', 'ma_run2', 'ma_run3'):
    st = states(run, M, False)
    if not st:
        continue
    for b in GSON:
        for c in st[b].get('calls', []):
            txt = str(c.get('prompt', ''))
            nf_count[(run, b)] += txt.count('=== .java :: ')
out('- "NOT FOUND" answers of the method-body tool for a "$" file (shown as "=== .java :: ") in the stored Gemini '
    'team prompts: ' + (', '.join(f'{r} {b[0]}-{b[1]}: {n}' for (r, b), n in sorted(nf_count.items()))
                        or 'prompts not stored'))

OUT.write_text('\n'.join(L), encoding='utf-8')
print(f'\nSaved: {OUT}')

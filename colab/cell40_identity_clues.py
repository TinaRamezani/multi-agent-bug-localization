# === Cell 40: bug-IDENTITY clues vs. no-code success (paper analysis; no model calls, no cost, ~1 min) ===
# Needs only Cell 1 (BASE, OUT_DIR, INPUTS_DIR). Reads stored files only; writes only NEW files:
#   results_L2/analysis/identity_cell40.md and results_L2/analysis/identity_labels_cell40.csv
# Question: when the failing test reveals the bug's IDENTITY (an issue / bug-tracker number such as testIssue820,
#   testLang747, test2947660, a JIRA key "LANG-747" in a test comment), do the models localize the bug without
#   code more often - in particular among bugs whose test does NOT name the faulty method (Cell 19 criterion)?
# The rule below was fixed on 2026-12-05 BEFORE looking at any result (see paper_package_README / identity note).
#   STRONG identity clue (primary):
#     S1 test method or test class name: keyword + number, e.g. Issue820, Bug1955483, Lang747, LANG_832, CLI13,
#        COMPRESS178, Csv106, Math905 (keyword = Issue/Bug/Defect or a Defects4J/JIRA project key; >= 2 digits)
#     S2 test method name: a bare number of >= 5 digits (SourceForge bug ids, e.g. test2947660)
#     S3 test code or stack trace: a JIRA key "LANG-747", "issue 820" / "issue #820" / "bug #1955483",
#        or an issue-tracker URL (.../issues/820, show_bug.cgi?id=, sourceforge tracker, /jira/browse/)
#   WEAK identity clue (reported separately, never pooled with STRONG):
#     W1 test method name ends in a number of 3-4 digits that is not a year 1900-2099 (e.g. testWonkyNumber173)
# Method clue = Cell 19 criterion (faulty method name in the test name, called in the test code, or a stack frame).
# Statistics: Fisher exact test per stratum (method clue yes / no) + Mantel-Haenszel over projects within the
#   no-method-clue stratum. Exploratory and associational: an identity clue does not prove recall.
import csv, json, re
from collections import defaultdict, Counter

AN_DIR = OUT_DIR / 'analysis'
AN_DIR.mkdir(exist_ok=True)
OUT_MD, OUT_CSV = AN_DIR / 'identity_cell40.md', AN_DIR / 'identity_labels_cell40.csv'
assert not OUT_MD.exists() and not OUT_CSV.exists(), 'Cell 40 output already exists - rename the old files first'
LINES = []


def out(s=''):
    print(s)
    LINES.append(s)


def norm_file(f):
    return str(f).strip().rsplit('/', 1)[-1].replace('.java', '').split('$')[0]


def norm_method(m):
    return str(m).strip().split('(')[0].rsplit('.', 1)[-1].strip()


# ------------------------------------------------------------------ answer keys (read only)
def load_truth(path):
    t = defaultdict(set)
    if path.exists():
        with open(path) as f:
            for r in csv.DictReader(f):
                if r.get('method'):
                    t[(r['project'], int(r['bug_id']))].add((norm_file(r['file']), norm_method(r['method'])))
    return t


TRUTH_MAIN = load_truth(BASE / 'ground_truth_all.csv')
TRUTH = load_truth(BASE / 'ground_truth_all_ext.csv')
for b, v in TRUTH_MAIN.items():               # main-study key wins for the 268 main bugs
    TRUTH[b] = v
MAIN = set(TRUTH_MAIN)


# ------------------------------------------------------------------ no-code results (read only)
def found_top5(paths, truth):
    res = {}
    for p in paths:
        if not p.exists():
            print('missing (skipped):', p)
            continue
        with open(p) as f:
            for r in csv.DictReader(f):
                if r.get('status') != 'ok':
                    continue
                b = (r['project'], int(r['bug_id']))
                if b not in truth:
                    continue
                ms = json.loads(r.get('methods') or '[]')[:5]
                res[b] = any((norm_file(m.get('file', '')), norm_method(m.get('method', ''))) in truth[b]
                             for m in ms if isinstance(m, dict))
    return res


GEM = found_top5([OUT_DIR / 'control_results_control_run1.csv', OUT_DIR / 'control_results_new_run1.csv'], TRUTH)
OSS = found_top5([OUT_DIR / 'control_results_control_gpt_oss_120b.csv'], TRUTH)
out('# Bug-identity clues vs. no-code localization (Cell 40)')
out(f'Sanity check (must match the thesis): Gemini no-code Top-5 {sum(GEM.values())}/{len(GEM)} '
    f'(thesis: 217/268 = 81.0%); gpt-oss {sum(OSS.values())}/{len(OSS)} (thesis: 49.3% of 812; '
    f'on the 268: {sum(v for b, v in OSS.items() if b in MAIN)}/{sum(b in MAIN for b in OSS)}, thesis 61.6%)')

# ------------------------------------------------------------------ clue detection (rule fixed above)
KEYS = (r'Issue|Bug|Defect|Lang|Math|Cli|Compress|Csv|Codec|Collections|JxPath|Jxpath|IO|Io|Configuration|'
        r'Jackson|Databind|Gson|Time|Chart|Closure|Mockito|Jsoup|JFreeChart|Joda')
RE_NAME_KEYNUM = re.compile(r'(?i)(?:' + KEYS + r')[_\-]?(\d{2,7})(?![\d])')
RE_NAME_BIGNUM = re.compile(r'(?<![\d])(\d{5,})(?![\d])')
RE_TEXT = [re.compile(r'\b(?:LANG|MATH|CLI|COMPRESS|CSV|CODEC|COLLECTIONS|JXPATH|IO|CONFIGURATION|JACKSON|GSON|'
                      r'MOCKITO|TIME|CHART|CLOSURE|JSOUP)-\d{1,6}\b'),
           re.compile(r'(?i)\b(?:issue|bug|defect)\s*(?:no\.?|number)?\s*#?\s*\d{2,7}\b'),
           re.compile(r'(?i)(?:/issues?/\d+|show_bug\.cgi\?id=\d+|sourceforge\.net/\S*tracker\S*|/jira/browse/\S+|'
                      r'code\.google\.com/p/\S+/issues/detail\?id=\d+)')]
RE_WEAK = re.compile(r'(?<![\d])(\d{3,4})$')


COMPOUND = ('fast', 'strict', 'date', 'local', 'zoned', 'offset', 'instant', 'period', 'interval', 'part')


def keynum_ok(name, m, project):
    """A keyword+number counts only where it reads as an id, e.g. testIssue820, TestLang747, testLANG_832,
    BugCLI18Test, testNullRecordSeparatorCsv106 (own project key); NOT FastMath10 or a year (Time2010)."""
    st, kw, num = m.start(), re.match(r'[A-Za-z]+', m.group(0)).group(0), int(m.group(1))
    if not (st == 0 or name[st].isupper() or name[st - 1] in '_-'):
        return False                                    # keyword must start a camel-case word
    if kw.lower() in ('issue', 'bug', 'defect'):
        return True
    if 1900 <= num <= 2099:
        return False                                    # a year, not an id
    pre = name[:st].lower()
    if pre.endswith(COMPOUND):
        return False                                    # FastMath10, DateTime12, ...
    return pre == '' or pre.endswith(('test', 'bug', '_', '-')) or kw.lower() == project.lower()


def identity(inp, project):
    test = str(inp.get('test', ''))
    cls, _, meth = test.rpartition('::')
    cls = cls.rsplit('.', 1)[-1]
    code, trace = inp.get('test_code', '') or '', inp.get('trace', '') or ''
    hits = []
    for where, name in (('test method name', meth), ('test class name', cls)):
        for m in RE_NAME_KEYNUM.finditer(name):
            if keynum_ok(name, m, project):
                hits.append(('S1', where, m.group(0)))
    for m in RE_NAME_BIGNUM.finditer(meth):
        hits.append(('S2', 'test method name', m.group(0)))
    for where, text in (('test code', code), ('stack trace', trace)):
        for rx in RE_TEXT:
            for m in rx.finditer(text):
                hits.append(('S3', where, m.group(0)[:60]))
    weak = []
    m = RE_WEAK.search(meth)
    if m and not (1900 <= int(m.group(1)) <= 2099) and not any(h[1] == 'test method name' for h in hits) \
            and not re.search(r'(?i)(iso|utf|base|sha|md|crc|int|float|zip|x)\d{3,4}$', meth):   # ISO8601, UTF16...
        weak.append(('W1', 'test method name', m.group(0)))
    return hits, weak


def method_clue(b, inp):
    test_name = str(inp.get('test', '')).split('::')[-1].lower()
    code, trace = inp.get('test_code', '') or '', inp.get('trace', '') or ''
    for f, m in TRUTH[b]:
        is_ctor = m == f
        if len(m) >= 4 and m.lower() in test_name:
            return True
        if (is_ctor and re.search(r'\bnew\s+' + re.escape(f) + r'\s*[(<]', code)) or \
                (not is_ctor and re.search(r'\b' + re.escape(m) + r'\s*\(', code)):
            return True
        meth = '<init>' if is_ctor else re.escape(m)
        if re.search(r'\b' + re.escape(f) + r'(\$\w+)*\.' + meth + r'\(', trace):
            return True
    return False


ROWS, missing = [], 0
for b in sorted(TRUTH):
    p = INPUTS_DIR / f'{b[0]}_{b[1]}.json'
    if not p.exists():
        missing += 1
        continue
    inp = json.loads(p.read_text())
    hits, weak = identity(inp, b[0])
    ROWS.append({'project': b[0], 'bug_id': b[1], 'in_main_268': b in MAIN,
                 'test': str(inp.get('test', '')).split('::')[-1],
                 'method_clue': method_clue(b, inp), 'id_strong': bool(hits), 'id_weak': bool(weak),
                 'id_channels': ';'.join(sorted({h[1] for h in hits})),
                 'id_matches': ' | '.join(sorted({h[2] for h in hits}))[:200],
                 'weak_match': weak[0][2] if weak else '',
                 'gemini_nocode_top5': GEM.get(b, ''), 'gptoss_nocode_top5': OSS.get(b, '')})
with open(OUT_CSV, 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(ROWS[0].keys()))
    w.writeheader()
    w.writerows(ROWS)
out(f'\nBugs with an answer key: {len(TRUTH)}; with a stored input: {len(ROWS)} (missing inputs: {missing})')
ch = Counter(c for r in ROWS for c in r['id_channels'].split(';') if c)
out(f'STRONG identity clue: {sum(r["id_strong"] for r in ROWS)} bugs (main 268: '
    f'{sum(r["id_strong"] for r in ROWS if r["in_main_268"])}); by channel: {dict(ch)}; '
    f'WEAK only: {sum(r["id_weak"] for r in ROWS)}')
out('For comparison: the external audit (test method name only, 268 bugs) listed 39 bugs.')

# ------------------------------------------------------------------ statistics
try:
    from scipy.stats import fisher_exact
except Exception:
    fisher_exact = None
try:
    from statsmodels.stats.contingency_tables import StratifiedTable
except Exception:
    StratifiedTable = None


def pct(k, n):
    return f'{k}/{n} ({k / n:.0%})' if n else '-'


def block(model, key, rows):
    rows = [r for r in rows if r[key] != '']
    out(f'\n## {model}: found without code (Top-5), {len(rows)} bugs')
    out('| method clue | identity clue | bugs | found |')
    out('|---|---|---|---|')
    for mc in (True, False):
        for idc in (True, False):
            g = [r for r in rows if r['method_clue'] == mc and r['id_strong'] == idc]
            out(f'| {"yes" if mc else "no"} | {"yes" if idc else "no"} | {len(g)} | {pct(sum(r[key] for r in g), len(g))} |')
        g = [r for r in rows if r['method_clue'] == mc and not r['id_strong'] and r['id_weak']]
        out(f'| {"yes" if mc else "no"} | weak only | {len(g)} | {pct(sum(r[key] for r in g), len(g))} |')
    for mc in (True, False):
        a = [r for r in rows if r['method_clue'] == mc]
        t = [[sum(r[key] for r in a if r['id_strong']), sum(not r[key] for r in a if r['id_strong'])],
             [sum(r[key] for r in a if not r['id_strong']), sum(not r[key] for r in a if not r['id_strong'])]]
        if fisher_exact and min(sum(t[0]), sum(t[1])) > 0:
            orr, p = fisher_exact(t)
            out(f'- method clue {"yes" if mc else "NO"}: identity vs no identity, Fisher exact OR = {orr:.2f}, p = {p:.3g} '
                f'(table found/not found: {t})')
    nc = [r for r in rows if not r['method_clue']]
    tabs = []
    for pr in sorted({r['project'] for r in nc}):
        g = [r for r in nc if r['project'] == pr]
        t = [[sum(r[key] for r in g if r['id_strong']), sum(not r[key] for r in g if r['id_strong'])],
             [sum(r[key] for r in g if not r['id_strong']), sum(not r[key] for r in g if not r['id_strong'])]]
        if sum(t[0]) and sum(t[1]):
            tabs.append(t)
    if StratifiedTable and len(tabs) >= 2:
        st = StratifiedTable([[[x + 0.0 for x in row] for row in t] for t in tabs])
        out(f'- NO method clue, stratified by project ({len(tabs)} projects with both groups): Mantel-Haenszel '
            f'OR = {st.oddsratio_pooled:.2f}, p = {st.test_null_odds().pvalue:.3g} (controls for project difficulty)')


block('Gemini (268 main-study bugs, control run 1)', 'gemini_nocode_top5', ROWS)
block('gpt-oss-120b (812 bugs)', 'gptoss_nocode_top5', ROWS)
block('gpt-oss-120b (same 268 bugs as Gemini)', 'gptoss_nocode_top5', [r for r in ROWS if r['in_main_268']])

out('\n## Per project (all bugs with input): bugs / strong identity clue / no method clue and strong identity')
out('| project | bugs | identity | identity & no method clue |')
out('|---|---|---|---|')
for pr in sorted({r['project'] for r in ROWS}):
    g = [r for r in ROWS if r['project'] == pr]
    out(f'| {pr} | {len(g)} | {sum(r["id_strong"] for r in g)} | '
        f'{sum(r["id_strong"] and not r["method_clue"] for r in g)} |')

out('\n## Every matched string (for a MANUAL check of false positives / negatives)')
for r in ROWS:
    if r['id_strong'] or r['id_weak']:
        out(f'- {r["project"]}-{r["bug_id"]} [{r["test"]}] strong: {r["id_matches"] or "-"}'
            f' ({r["id_channels"] or "-"}); weak: {r["weak_match"] or "-"}')
out('\nNotes: exploratory, associational analysis defined after the thesis results (rule fixed before this run). '
    'Identity clues and method clues can co-occur; project difficulty confounds the raw comparison (hence the '
    'project-stratified test). A visible identifier does not prove that the model recalled the bug report.')
OUT_MD.write_text('\n'.join(LINES), encoding='utf-8')
print(f'\nSaved: {OUT_MD}\nSaved: {OUT_CSV}')

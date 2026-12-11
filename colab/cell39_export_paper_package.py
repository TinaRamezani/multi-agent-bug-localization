# === Cell 39: READ-ONLY export of everything for the paper (no model calls, no cost, ~2-5 min) ===
# Needs only Cell 1 (BASE, OUT_DIR, INPUTS_DIR). Do NOT run Cell 2 or any experiment cell.
# Guarantees:
#   - no API call, no new experiment
#   - no existing file is changed, moved or deleted: files are only READ; the single new file written is
#     MyDrive/thesis/export/paper_package_<UTC date>.zip
#   - API keys, tokens and private keys are removed from the COPIES inside the zip (the originals stay as they are);
#     every removal is listed in REDACTION_REPORT.csv, and credential files are left out entirely
# Contents of the zip:
#   drive/          every file under MyDrive/thesis (all Gemini and gpt-oss runs: raw answers, team transcripts,
#                   usage logs, per-bug tables incl. failed calls, no-code controls, answer keys, bug lists, inputs),
#                   same folder structure as on Drive
#   notebooks/      the Colab notebook(s) of this thesis (all cells = all code, prompts and statistics), keys removed
#   derived/clue_labels.csv   per bug: is a faulty method name visible in the test name / test code / stack trace
#                   (exactly the Cell 19 criterion, recomputed from the stored inputs; nothing else is derived)
#   MANIFEST.csv    every exported file: source path, size, SHA-256 of the original, SHA-256 of the exported copy,
#                   last-modified time (UTC), redacted yes/no
#   RUNS.csv        per result file: rows, columns, status counts (successes / failures), models, first/last time
#   PROMPT_COVERAGE.csv  which files contain stored prompts / messages / raw model text (JSON keys found)
#   SKIPPED.csv, REDACTION_REPORT.csv, README_EXPORT.md
import csv, hashlib, io, json, os, re, zipfile
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

MAX_MB = 100                                   # larger single files are listed in SKIPPED.csv, not exported
SKIP_DIRS = {'export', '.git', '__pycache__', '.ipynb_checkpoints'}
SKIP_DIR_PARTS = ('checkout', 'defects4j')     # Defects4J source checkouts: public, huge, re-creatable
NB_ROOT = Path('/content/drive/MyDrive/Colab Notebooks')
NB_MARKERS = ('hard_bugs', 'RUN_ID', 'ground_truth_all', 'Defects4J')
TEXT_EXT = {'.py', '.ipynb', '.json', '.jsonl', '.csv', '.tsv', '.md', '.txt', '.log', '.yaml', '.yml',
            '.cfg', '.ini', '.env', '.sh', '.toml', '.html'}

EXPORT = BASE / 'export'
EXPORT.mkdir(exist_ok=True)
STAMP = datetime.now(timezone.utc).strftime('%Y%m%d')
ZIP = EXPORT / f'paper_package_{STAMP}.zip'
assert not ZIP.exists(), f'{ZIP} already exists - rename or delete it yourself first (this cell never overwrites)'

# ------------------------------------------------------------------ secret removal (applied to copies only)
SECRET_PATTERNS = [
    ('private_key_block', re.compile(r'-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z ]*PRIVATE KEY-----')),
    ('google_api_key', re.compile(r'AIza[0-9A-Za-z_\-]{35}')),
    ('oauth_token', re.compile(r'ya29\.[0-9A-Za-z_\-\.]{20,}')),
    ('openai_style_key', re.compile(r'\bsk-[A-Za-z0-9_\-]{20,}')),
    ('huggingface_token', re.compile(r'\bhf_[A-Za-z0-9]{30,}')),
    ('github_token', re.compile(r'\bgh[pousr]_[A-Za-z0-9]{30,}')),
    ('bearer_header', re.compile(r'(?i)(bearer\s+)[A-Za-z0-9_\-\.=]{20,}')),
    ('key_assignment', re.compile(r'(?i)((?:api[_-]?key|access[_-]?token|auth[_-]?token|client[_-]?secret|password)'
                                  r'["\']?\s*[:=]\s*["\']?)([A-Za-z0-9_\-\.]{16,})')),
]
ENV_SECRETS = [v for k, v in os.environ.items()
               if re.search(r'KEY|TOKEN|SECRET|PASSWORD', k, re.I) and v and len(v) >= 12]


def is_credential_file(text):
    return '"private_key"' in text or '"type": "service_account"' in text or '"refresh_token"' in text


def redact(text):
    hits = Counter()
    for v in ENV_SECRETS:
        if v in text:
            hits['env_secret_value'] += text.count(v)
            text = text.replace(v, '[REDACTED]')
    for name, pat in SECRET_PATTERNS:
        def _sub(m, name=name):
            hits[name] += 1
            if name in ('key_assignment', 'bearer_header'):
                return m.group(1) + '[REDACTED]'
            return '[REDACTED]'
        text = pat.sub(_sub, text)
    return text, hits


def sha(b):
    return hashlib.sha256(b).hexdigest()


# ------------------------------------------------------------------ collect files
def wanted(p, root):
    rel = p.relative_to(root).parts
    if any(part in SKIP_DIRS for part in rel[:-1]):
        return False
    if any(s in part.lower() for part in rel[:-1] for s in SKIP_DIR_PARTS):
        return False
    return True


drive_files = sorted(p for p in BASE.rglob('*') if p.is_file() and not p.is_symlink() and wanted(p, BASE))
notebooks = []
if NB_ROOT.exists():
    for p in sorted(NB_ROOT.rglob('*.ipynb')):
        try:
            t = p.read_text(encoding='utf-8', errors='replace')
        except Exception:
            continue
        if sum(m in t for m in NB_MARKERS) >= 2:
            notebooks.append(p)
print(f'{len(drive_files)} files under {BASE}; {len(notebooks)} thesis notebook(s) in {NB_ROOT}')

MANIFEST, SKIPPED, REDACTIONS, RUNS, PROMPTS = [], [], [], [], []
PROMPT_KEYS = {'prompt', 'prompts', 'messages', 'system', 'system_prompt', 'user_prompt', 'raw', 'raw_response',
               'response', 'response_text', 'completion', 'content', 'transcript', 'reasoning'}


def json_keys(obj, acc, depth=0):
    if depth > 6:
        return
    if isinstance(obj, dict):
        for k, v in obj.items():
            acc[str(k)] += 1
            json_keys(v, acc, depth + 1)
    elif isinstance(obj, list):
        for v in obj[:200]:
            json_keys(v, acc, depth + 1)


def describe(arcname, raw):
    """Read-only summary of a result file for RUNS.csv / PROMPT_COVERAGE.csv."""
    ext = Path(arcname).suffix.lower()
    text = raw.decode('utf-8', errors='replace')
    if ext == '.csv':
        try:
            rows = list(csv.DictReader(io.StringIO(text)))
        except Exception:
            return
        cols = list(rows[0].keys()) if rows else []
        status = Counter(r.get('status', '') for r in rows) if 'status' in cols else {}
        models = sorted({r.get('model', '') for r in rows if r.get('model')}) if 'model' in cols else []
        tcol = next((c for c in cols if c and re.search(r'time|date', c, re.I)), None)
        times = sorted(r[tcol] for r in rows if tcol and r.get(tcol))
        RUNS.append({'file': arcname, 'rows': len(rows), 'columns': ';'.join(cols),
                     'status_counts': json.dumps(dict(status)), 'models': ';'.join(models),
                     'first_time': times[0] if times else '', 'last_time': times[-1] if times else ''})
    elif ext in ('.json', '.jsonl'):
        acc = Counter()
        try:
            if ext == '.jsonl':
                for line in text.splitlines()[:2000]:
                    if line.strip():
                        json_keys(json.loads(line), acc)
            else:
                json_keys(json.loads(text), acc)
        except Exception:
            return
        found = sorted(k for k in acc if k.lower() in PROMPT_KEYS)
        if found:
            PROMPTS.append({'file': arcname, 'prompt_like_keys': ';'.join(found)})
        if ext == '.jsonl' and ('model' in acc):
            models, times, n = set(), [], 0
            for line in text.splitlines():
                if not line.strip():
                    continue
                n += 1
                try:
                    d = json.loads(line)
                except Exception:
                    continue
                if isinstance(d, dict):
                    if d.get('model'):
                        models.add(str(d['model']))
                    for k in ('time', 'timestamp', 'ts', 'date'):
                        if d.get(k):
                            times.append(str(d[k]))
            times.sort()
            RUNS.append({'file': arcname, 'rows': n, 'columns': ';'.join(sorted(acc)[:40]), 'status_counts': '',
                         'models': ';'.join(sorted(models)), 'first_time': times[0] if times else '',
                         'last_time': times[-1] if times else ''})


def add(z, src, arcname):
    size = src.stat().st_size
    mtime = datetime.fromtimestamp(src.stat().st_mtime, timezone.utc).isoformat(timespec='seconds')
    if size > MAX_MB * 1e6:
        SKIPPED.append({'source': str(src), 'reason': f'larger than {MAX_MB} MB', 'bytes': size})
        return
    raw = src.read_bytes()                       # read only
    out, red = raw, Counter()
    if src.suffix.lower() in TEXT_EXT or src.name.startswith('.env'):
        text = raw.decode('utf-8', errors='replace')
        if is_credential_file(text):
            SKIPPED.append({'source': str(src), 'reason': 'credential file (not exported)', 'bytes': size})
            return
        new, red = redact(text)
        if red:
            out = new.encode('utf-8')
            for k, v in red.items():
                REDACTIONS.append({'file': arcname, 'pattern': k, 'count': v})
    z.writestr(arcname, out)
    MANIFEST.append({'zip_path': arcname, 'source': str(src), 'bytes': size, 'sha256_original': sha(raw),
                     'sha256_exported': sha(out), 'modified_utc': mtime, 'redacted': 'yes' if red else 'no'})
    describe(arcname, out)


def write_csv(z, name, rows, fields):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=fields)
    w.writeheader()
    w.writerows(rows)
    z.writestr(name, buf.getvalue())


# ------------------------------------------------------------------ clue labels (Cell 19 criterion, unchanged)
def norm_file(f):
    return str(f).strip().rsplit('/', 1)[-1].replace('.java', '').split('$')[0]


def norm_method(m):
    return str(m).strip().split('(')[0].rsplit('.', 1)[-1].strip()


def clue_rows():
    gt_path = BASE / 'ground_truth_all_ext.csv'
    if not gt_path.exists():
        gt_path = BASE / 'ground_truth_all.csv'
    truth = defaultdict(set)
    with open(gt_path) as f:
        for r in csv.DictReader(f):
            if r.get('method'):
                truth[(r['project'], int(r['bug_id']))].add((norm_file(r['file']), norm_method(r['method'])))
    main268 = set()
    if (BASE / 'ground_truth_all.csv').exists():
        with open(BASE / 'ground_truth_all.csv') as f:
            main268 = {(r['project'], int(r['bug_id'])) for r in csv.DictReader(f)}
    rows = []
    for b in sorted(truth):
        p = INPUTS_DIR / f'{b[0]}_{b[1]}.json'
        if not p.exists():
            rows.append({'project': b[0], 'bug_id': b[1], 'in_main_268': b in main268, 'input_found': False})
            continue
        inp = json.loads(p.read_text())
        test_name = str(inp.get('test', '')).split('::')[-1].lower()
        code, trace = inp.get('test_code', '') or '', inp.get('trace', '') or ''
        c = set()
        for f, m in truth[b]:
            is_ctor = m == f
            ml = m.lower()
            if len(ml) >= 4 and ml in test_name:
                c.add('test name')
            if (is_ctor and re.search(r'\bnew\s+' + re.escape(f) + r'\s*[(<]', code)) or \
                    (not is_ctor and re.search(r'\b' + re.escape(m) + r'\s*\(', code)):
                c.add('test code')
            meth = '<init>' if is_ctor else re.escape(m)
            if re.search(r'\b' + re.escape(f) + r'(\$\w+)*\.' + meth + r'\(', trace):
                c.add('stack trace')
        rows.append({'project': b[0], 'bug_id': b[1], 'in_main_268': b in main268, 'input_found': True,
                     'clue_test_name': 'test name' in c, 'clue_test_code': 'test code' in c,
                     'clue_stack_trace': 'stack trace' in c, 'any_clue': bool(c)})
    return rows, gt_path.name


CLUE_RULE = ('A faulty method name counts as a direct clue if (1) the method name (>= 4 letters) occurs inside the '
             'failing test method name (case-insensitive), or (2) the test code calls it (m( or .m(; a constructor: '
             'new F( ), or (3) the stack trace contains a frame F.m( (constructor: F.<init>( ). Faulty methods = '
             'methods changed by the developer fix (answer key). Simple text match: a lower bound on visible hints.')

# ------------------------------------------------------------------ build the zip
with zipfile.ZipFile(ZIP, 'w', zipfile.ZIP_DEFLATED) as z:
    for p in drive_files:
        add(z, p, 'drive/' + str(p.relative_to(BASE)))
    for p in notebooks:
        add(z, p, 'notebooks/' + p.name)
    try:
        crow, gt_name = clue_rows()
        write_csv(z, 'derived/clue_labels.csv', crow,
                  ['project', 'bug_id', 'in_main_268', 'input_found', 'clue_test_name', 'clue_test_code',
                   'clue_stack_trace', 'any_clue'])
        z.writestr('derived/clue_rule.txt', CLUE_RULE + f'\nAnswer key used: {gt_name}\n'
                   'Code: identical to clues() in Cell 19 (colab_cells_19.py).\n')
        print(f'clue labels: {len(crow)} bugs, {sum(r.get("any_clue", False) for r in crow)} with a direct clue, '
              f'{sum(not r["input_found"] for r in crow)} without a stored input')
    except Exception as e:
        print('clue labels skipped:', repr(e))
    write_csv(z, 'MANIFEST.csv', MANIFEST, ['zip_path', 'source', 'bytes', 'sha256_original', 'sha256_exported',
                                            'modified_utc', 'redacted'])
    write_csv(z, 'RUNS.csv', RUNS, ['file', 'rows', 'columns', 'status_counts', 'models', 'first_time', 'last_time'])
    write_csv(z, 'PROMPT_COVERAGE.csv', PROMPTS, ['file', 'prompt_like_keys'])
    write_csv(z, 'SKIPPED.csv', SKIPPED, ['source', 'reason', 'bytes'])
    write_csv(z, 'REDACTION_REPORT.csv', REDACTIONS, ['file', 'pattern', 'count'])
    z.writestr('README_EXPORT.md', f"""# Paper package (Cell 39, created {datetime.now(timezone.utc).isoformat(timespec='seconds')})
Read-only export: no model was called, no experiment was run, no original file was changed.
- drive/: every file under MyDrive/thesis except export/ and Defects4J checkouts (same structure as on Drive).
- notebooks/: Colab notebook(s) of the thesis (code of every cell incl. prompts and statistics).
- derived/clue_labels.csv + clue_rule.txt: the only derived file (Cell 19 criterion, recomputed from stored inputs).
- MANIFEST.csv: SHA-256 of every original; if redacted = yes, the exported copy differs ONLY by [REDACTED] markers.
- RUNS.csv: row counts, status counts (ok / error = successes and failed calls), models and time range per file.
- PROMPT_COVERAGE.csv: files that store prompts, messages or raw model text.
- SKIPPED.csv: files left out (too large or credential files). REDACTION_REPORT.csv: removed secrets per file.
Files: {len(MANIFEST)} exported, {len(SKIPPED)} skipped, {len(REDACTIONS)} redaction entries.
""")

print(f'\n{len(MANIFEST)} files -> {ZIP} ({ZIP.stat().st_size / 1e6:.1f} MB)')
print(f'skipped: {len(SKIPPED)}  |  files with removed secrets: {len({r["file"] for r in REDACTIONS})}')
for r in SKIPPED[:20]:
    print('  SKIPPED', r['reason'], '-', r['source'])
for r in REDACTIONS[:20]:
    print('  REDACTED', r['pattern'], 'x', r['count'], 'in', r['file'])
print(f'prompt-like content found in {len(PROMPTS)} JSON/JSONL files; result tables described: {len(RUNS)}')
print('Download from Google Drive: MyDrive/thesis/export/' + ZIP.name)

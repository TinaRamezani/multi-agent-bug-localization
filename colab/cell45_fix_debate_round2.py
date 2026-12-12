# === Cell 45: fix of debate round 2 (A1) - the Critic gets the Verifier's LATEST judgments - and re-run of ONLY ===
# === round 2, starting from the saved states (PAID, budget-capped; run with DRY_RUN = True first: no calls)      ===
# The bug (found by the advisor, confirmed in Cell 14): in round 2 the Critic received the NEW ranking (after
# round 1) but still the Verifier's verdicts from BEFORE the debate, so ranking and verdicts could disagree.
# Fix: in round 2 the Critic receives the Verifier's verdicts from the verification step UNCHANGED, followed by the
# Verifier's round-1 replies, each labelled with what it answered (an objection against a ranked method, or an
# alternative proposed by the Critic) and what accept / reject means there, so no new ambiguity is created.
# Nothing else changes: same prompts (Appendix 1, A1.9 / A1.10), same tools, same models per role, same settings.
# Only bug-runs that HAD a round 2 are affected (a round 2 happens only when round 1 changed the ranking);
# everything before round 2 (files, hypotheses, MA-coop ranking, round 1) is kept exactly as stored.
# Original states are NEVER changed. New folders: MA_states_<run>_fixr2 (all bugs: the affected ones with the new
# round 2, the others copied unchanged) and usage logs MA_usage_<run>_fixr2.jsonl.
# Steps:  1) DRY_RUN = True  -> prints how many bug-runs are affected and the expected cost; NO model calls.
#         2) set DRY_RUN = False and run again (needs Cell 1, Cell 4 and Cell 26). Resumable: finished bugs are
#            skipped; errors are retried on the next run and never counted as misses.
#         3) afterwards run Cell 44 again (it then also reports the fixed debate).
import subprocess, sys
subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'javalang'], check=True)

import csv, gzip, json, os, re, time, copy
from collections import defaultdict, OrderedDict
import javalang

DRY_RUN = True                       # True: only count and estimate the cost (no model calls, nothing written)
BUDGET_EUR = 15.0                   # cap on the list-price estimate of all calls of this cell, checked before EVERY call
GROUPS_TO_RUN = ['gemini_main', 'gptoss_replication', 'gptoss_51', 'mixed_51', 'critic_replay']   # in this order

GEM = 'gemini-3.5-flash'
GPT = 'openai/gpt-oss-120b-maas'
PRICES = {GEM: (1.50, 9.00), GPT: (0.09, 0.36)}       # USD per 1M input / output(+thinking) tokens (list prices)
USD_TO_EUR = 0.95
MAIN = {'gt': BASE / 'ground_truth_all.csv', 'bugs': BASE / 'hard_bugs.csv'}
EXT = {'gt': BASE / 'ground_truth_all_ext.csv', 'bugs': BASE / 'hard_bugs_gptoss_ext_sample100.csv'}
RUNS = OrderedDict([          # run -> group, bug set, model of the Critic, model of the Verifier (as in the original)
    ('ma_run', ('gemini_main', MAIN, GEM, GEM)),
    ('ma_run2', ('gemini_main', MAIN, GEM, GEM)),
    ('ma_run3', ('gemini_main', MAIN, GEM, GEM)),
    ('ext_gptoss_ma_run1', ('gptoss_replication', EXT, GPT, GPT)),
    ('ext_gptoss_ma_run2', ('gptoss_replication', EXT, GPT, GPT)),
    ('ext_gptoss_ma_run3', ('gptoss_replication', EXT, GPT, GPT)),
    ('gptoss_ma_run1', ('gptoss_51', MAIN, GPT, GPT)),
    ('mixed_ma_run1', ('mixed_51', MAIN, GEM, GPT)),                       # Gemini Critic, gpt-oss Verifier
    ('critic_replay_gpt_oss_120b', ('critic_replay', MAIN, GPT, GEM)),     # gpt-oss Critic, Gemini Verifier
])
MAX_RANK = 5                 # same constants as Cell 14
MAX_BODIES = 12
MAX_BODY_CHARS = 6000
MAX_OUTLINE_PER_FILE = 300


# ================================================================ helpers copied unchanged from Cell 14
def jsonl(path, obj):
    with open(path, 'a') as f:
        f.write(json.dumps(obj, ensure_ascii=False) + '\n')


def as_dict(x):
    return x if isinstance(x, dict) else {}


def as_list(x):
    return [i for i in x if isinstance(i, dict)] if isinstance(x, list) else []


def norm_file(f):
    """'src/a/b/Foo.java' or 'Foo' -> 'Foo'."""
    return str(f).strip().rsplit('/', 1)[-1].replace('.java', '').split('$')[0]


def norm_method(m):
    """'Foo.bar(int)' -> 'bar'."""
    return str(m).strip().split('(')[0].rsplit('.', 1)[-1].strip()


def key_of(item):
    return (norm_file(item.get('file', '')), norm_method(item.get('method', '')))


def short(items, fields=('file', 'method')):
    """Compact JSON of a list of dicts, keeping only some fields (saves tokens)."""
    return json.dumps([{k: i.get(k, '') for k in fields} for i in items], ensure_ascii=False)


def skip_literal_or_comment(src, i):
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


def match_close(src, i, open_ch, close_ch):
    depth = 0
    while i < len(src):
        nxt = skip_literal_or_comment(src, i)
        if nxt is not None:
            i = nxt
            continue
        if src[i] == open_ch:
            depth += 1
        elif src[i] == close_ch:
            depth -= 1
            if depth == 0:
                return i
        i += 1
    return len(src) - 1


def method_spans(src):
    """(first_line, last_line, name) of every method/constructor with a body."""
    tree = javalang.parse.parse(src)
    line_start = [0] + [i + 1 for i, ch in enumerate(src) if ch == '\n']
    spans = []
    for kind in (javalang.tree.MethodDeclaration, javalang.tree.ConstructorDeclaration):
        for path, node in tree.filter(kind):
            if node.position is None or getattr(node, 'body', None) is None:
                continue
            if any(isinstance(p, javalang.tree.ClassCreator) for p in path):
                continue
            pos = line_start[node.position.line - 1] + node.position.column - 1
            m = re.compile(r'\b' + re.escape(node.name) + r'\s*\(').search(src, pos)
            if not m:
                continue
            close_paren = match_close(src, m.end() - 1, '(', ')')
            brace = src.find('{', close_paren)
            end = match_close(src, brace, '{', '}')
            spans.append((node.position.line, src.count('\n', 0, end) + 1, node.name))
    return sorted(spans)


class CodeTools:
    """Gives agents method bodies and method-name outlines of the buggy version."""

    def __init__(self, snap):
        self.files = snap['files']
        self.cache = {}

    def spans(self, path):
        if path not in self.cache:
            try:
                self.cache[path] = method_spans(self.files[path])
            except Exception:
                self.cache[path] = []
        return self.cache[path]

    def resolve(self, file_name, preferred):
        base = norm_file(file_name) + '.java'
        for p in list(preferred) + list(self.files):
            if p.rsplit('/', 1)[-1] == base:
                return p
        return None

    def outline(self, paths):
        lines = []
        for p in paths:
            names = list(dict.fromkeys(n for _, _, n in self.spans(p)))[:MAX_OUTLINE_PER_FILE]
            lines.append(f'{p.rsplit("/", 1)[-1]}: ' + ', '.join(names))
        return '\n'.join(lines) or '(none)'

    def bodies(self, candidates, preferred):
        out, seen = [], set()
        for c in candidates:
            f, m = key_of(c)
            if not m or (f, m) in seen:
                continue
            seen.add((f, m))
            path = self.resolve(f, preferred)
            parts = []
            if path:
                src_lines = self.files[path].split('\n')
                parts = ['\n'.join(src_lines[s - 1:e]) for s, e, n in self.spans(path) if n == m]
            if parts:
                out.append(f'=== {f}.java :: {m} ===\n' + '\n\n'.join(parts)[:MAX_BODY_CHARS])
            else:
                out.append(f'=== {f}.java :: {m} === (NOT FOUND in the project code)')
            if len(out) >= MAX_BODIES:
                break
        return '\n\n'.join(out) or '(none)'


def ctx(inp, with_trace=True):
    s = f"Failing test: {inp['test']}\n\nTest code:\n{inp.get('test_code', '')}\n\n"
    if with_trace:
        s += f"Error and stack trace:\n{inp['trace']}\n\n"
    return s


def p_critic(inp, ranking, verdicts, outline, bodies):
    return f"""You are the Adversarial Critic in a debugging team that must find the method containing a bug in a Java project.
Your job is to challenge the team's current ranking. Look for counter-evidence against the top-ranked methods and for other methods that could explain the failure better. Be specific and refer to the code. Do not agree just to be polite.

{ctx(inp)}Current ranking (most likely first):
{json.dumps(ranking, ensure_ascii=False)}

Verifier's verdicts:
{json.dumps(verdicts, ensure_ascii=False)}

Methods available in the inspected files:
{outline}

Code of the ranked methods:
{bodies}

Give objections against ranked methods and at most 3 alternative methods (they must exist in the project).
Answer ONLY with JSON:
{{"objections": [{{"file": "Name.java", "method": "methodName", "argument": "..."}}], "alternatives": [{{"file": "Name.java", "method": "methodName", "argument": "..."}}]}}
"""


def p_verifier_reply(inp, ranking, critique, outline, bodies):
    return f"""You are the Verification and Validation Agent in a debugging team that must find the method containing a bug in a Java project.
The Adversarial Critic challenged your ranking. Answer each objection and alternative using the code: accept it only if the code supports it. Then give your revised ranking.

{ctx(inp)}Your current ranking (most likely first):
{json.dumps(ranking, ensure_ascii=False)}

Critic's objections and alternatives:
{json.dumps(critique, ensure_ascii=False)}

Methods available in the inspected files:
{outline}

Code of the ranked and alternative methods:
{bodies}

Answer ONLY with JSON:
{{"responses": [{{"file": "Name.java", "method": "methodName", "decision": "accept|reject", "reason": "..."}}], "ranking": [{{"file": "Name.java", "method": "methodName"}}]}}
"""


# ================================================================ new in this cell
def parse_stored(text):
    """Read a stored answer like parse_json (Cell 4) did in the original run; works also without Cell 4."""
    if 'parse_json' in globals():
        try:
            return as_dict(parse_json(text))
        except Exception:
            pass
    t = re.sub(r'^```(?:json)?\s*|\s*```$', '', str(text).strip())
    try:
        return as_dict(json.loads(t))
    except Exception:
        m = re.search(r'\{.*\}', t, re.S)
        try:
            return as_dict(json.loads(m.group(0))) if m else {}
        except Exception:
            return {}


MEANING = {('objection', 'accept'): 'the Verifier agreed with the objection against this method',
           ('objection', 'reject'): 'the Verifier rejected the objection and kept its view of this method',
           ('alternative', 'accept'): 'the Verifier accepted this alternative method proposed by the Critic',
           ('alternative', 'reject'): 'the Verifier rejected this alternative method proposed by the Critic'}


def verdicts_for_round2(verdicts, responses, critique1):
    """THE FIX. The verification verdicts stay exactly as they were; the Verifier's round-1 replies are added after
    them, each labelled: did it answer an objection against a ranked method or an alternative of the Critic, and
    what its accept / reject means there ('accept' of an objection must not read as 'this method is faulty')."""
    obj = {key_of(o) for o in as_list(critique1.get('objections'))}
    alt = {key_of(a) for a in as_list(critique1.get('alternatives'))[:3]}
    res = [dict(v) for v in verdicts]
    for r in responses:
        k = key_of(r)
        about = 'objection' if k in obj else 'alternative' if k in alt else 'other'
        dec = str(r.get('decision', '')).strip().lower()
        res.append({'file': r.get('file', ''), 'method': r.get('method', ''), 'round': 'debate round 1',
                    'reply_to': {'objection': 'an objection of the Critic against this ranked method',
                                 'alternative': 'an alternative method proposed by the Critic',
                                 'other': 'a point of the Critic'}[about],
                    'decision': r.get('decision', ''), 'meaning': MEANING.get((about, dec), ''),
                    'reason': r.get('reason', '')})
    return res


def call_as(model, prompt):
    """call_model (Cell 4 / Cell 26: same retries and settings) with the given model; the model is logged."""
    global MODEL
    had = 'MODEL' in globals()
    old = globals().get('MODEL')
    MODEL = model
    try:
        text, usage = call_model(prompt)
    finally:
        if had:
            MODEL = old
    return text, dict(usage, model=model)


def eur_of(model, i, o):
    pi, po = PRICES[model]
    return (i / 1e6 * pi + o / 1e6 * po) * USD_TO_EUR


def tokens(c):
    return c.get('input_tokens', 0) or 0, (c.get('output_tokens', 0) or 0) + (c.get('thinking_tokens', 0) or 0)


def fix_dir(run):
    return OUT_DIR / f'MA_states_{run}_fixr2'


def fix_usage(run):
    return OUT_DIR / f'MA_usage_{run}_fixr2.jsonl'


def call_cost(model, usage):
    """List-price ESTIMATE of one logged call. gpt-oss: Cell 26 may ask again after an answer without JSON; those
    extra attempts are billed but only the last one is in the usage, so the tokens are multiplied by the attempts
    (an over-estimate when an attempt was an unbilled API error). Gemini attempts are only API errors."""
    k = max(1, int(usage.get('attempts') or 1)) if model == GPT else 1
    return k * eur_of(model, *tokens(usage))


def spent_eur():
    """List-price estimate of everything this cell has logged (the real bill is only in the Google console)."""
    total = 0.0
    for run in RUNS:
        p = fix_usage(run)
        if p.exists():
            with open(p) as f:
                for l in f:
                    try:
                        u = json.loads(l)
                    except ValueError:
                        continue                       # a line cut by a Colab stop
                    total += u.get('eur_estimate', call_cost(u['model'], u))
    return total


class BudgetStop(Exception):
    pass


def write_json_atomic(path, obj):
    """Write to a temporary file first and rename it: a Colab stop can never leave a half-written state file."""
    tmp = path.with_name(path.name + '.tmp')
    tmp.write_text(json.dumps(obj, ensure_ascii=False))
    os.replace(tmp, path)


def valid_fixed(path):
    """A fixed state counts as done only if it can be read completely and carries the fix_r2 field."""
    try:
        return 'fix_r2' in json.loads(path.read_text())
    except Exception:
        return False


def read_bugs(path):
    with open(path) as f:
        return [(r['project'], int(r['bug_id'])) for r in csv.DictReader(f)]


def check_models(st, critic, verifier):
    """If the stored round-2 calls name their model, it must be the configured one (safety check)."""
    for c in st.get('calls', []):
        want = critic if c['agent'].startswith('critic_r') else verifier if c['agent'].startswith('verifier_r') else None
        if want and c.get('model') and c['model'] != want:
            return f'stored {c["agent"]} model {c["model"]} != configured {want}'
    return ''


def reconstruct(st, source_states):
    """Rebuild exactly what round 2 received in the original run. Returns (info, problem)."""
    calls = {c['agent']: c for c in st['calls']}
    if 'verifier' in calls:
        ver = parse_stored(calls['verifier']['answer'])
    else:                                              # critic replay: verification is in the source state
        src = source_states.get((st['project'], st['bug_id']))
        if src is None:
            return None, 'source state not found'
        ver = parse_stored({c['agent']: c for c in src['calls']}['verifier']['answer'])
    verdicts0 = as_list(ver.get('verdicts'))
    ranking0 = as_list(st['ranking_coop'])
    if not all(a in calls for a in ('critic_r1', 'verifier_r1', 'critic_r2', 'verifier_r2')):
        return None, 'round-1 or round-2 calls missing'
    r1 = parse_stored(calls['verifier_r1']['answer'])
    ranking1 = as_list(r1.get('ranking'))[:MAX_RANK] or ranking0
    if [key_of(x) for x in ranking1] == [key_of(x) for x in ranking0]:
        return None, 'round 1 did not change the ranking although a round 2 exists'
    r2 = parse_stored(calls['verifier_r2']['answer'])
    final_old = as_list(r2.get('ranking'))[:MAX_RANK] or ranking1
    if [key_of(x) for x in final_old] != [key_of(x) for x in as_list(st['ranking_debate'])]:
        return None, 'stored final ranking does not match the stored round-2 reply'
    return {'verdicts0': verdicts0, 'ranking1': ranking1, 'responses1': as_list(r1.get('responses')),
            'critic1': parse_stored(calls['critic_r1']['answer']) if 'critic_r1' in calls else {},
            'old_r2': [calls['critic_r2'], calls['verifier_r2']]}, ''


def rerun_round2(st, info, critic, verifier):
    with open(INPUTS_DIR / f'{st["project"]}_{st["bug_id"]}.json') as f:
        inp = json.load(f)
    with gzip.open(SNAP_DIR / f'{st["project"]}_{st["bug_id"]}.json.gz', 'rt', encoding='utf-8') as f:
        snap = json.load(f)
    tools = CodeTools(snap)
    files = st['files']
    outline = tools.outline(files)
    ranking = info['ranking1']
    verdicts = verdicts_for_round2(info['verdicts0'], info['responses1'], info['critic1'])
    new_calls = []
    old_cost = {c['agent']: call_cost(critic if c['agent'].startswith('critic') else verifier, c) for c in info['old_r2']}

    def agent(name, model, prompt):
        # budget check before EVERY call: estimate of this call = cost of the original call of the same agent
        if spent_eur() + 1.5 * old_cost.get(name, 0.0) > BUDGET_EUR:
            raise BudgetStop(f'budget EUR {BUDGET_EUR} would be passed before {name}')
        text, usage = call_as(model, prompt)
        new_calls.append({'agent': name, 'answer': text, **usage})
        jsonl(fix_usage(st['run_id_fix']), {'project': st['project'], 'bug_id': st['bug_id'], 'agent': name,
                                            **usage, 'eur_estimate': call_cost(model, usage)})
        return as_dict(parse_json(text))     # a parse error fails the bug -> retried next time (as in Cell 14)

    crit = agent('critic_r2', critic, p_critic(inp, json.loads(short(ranking)), verdicts, outline,
                                                tools.bodies(ranking, files)))
    alts = as_list(crit.get('alternatives'))[:3]
    reply = agent('verifier_r2', verifier, p_verifier_reply(inp, json.loads(short(ranking)), crit, outline,
                                                             tools.bodies(ranking + alts, files)))
    new = as_list(reply.get('ranking'))[:MAX_RANK] or ranking
    changed = [key_of(x) for x in new] != [key_of(x) for x in ranking]
    ns = copy.deepcopy(st)
    ns.pop('run_id_fix', None)
    ns['calls'] = [c for c in st['calls'] if c['agent'] not in ('critic_r2', 'verifier_r2')] + new_calls
    ns['debate'] = [d for d in st['debate'] if d['round'] != 2] + [
        {'round': 2, 'changed': changed, 'n_objections': len(as_list(crit.get('objections'))),
         'n_alternatives': len(alts), 'fixed': True}]
    ns['ranking_debate'] = [{'file': r.get('file', ''), 'method': r.get('method', '')} for r in new]
    ns['replaced_round2_calls'] = info['old_r2']
    ns['fix_r2'] = {'done': True, 'critic_model': critic, 'verifier_model': verifier,
                    'verdicts_given_to_critic_r2': verdicts, 'time': time.strftime('%Y-%m-%d %H:%M:%S'),
                    # same rule as Cell 14 (missing ranking = keep the previous one), but flagged and counted
                    'verifier_r2_ranking_missing': not as_list(reply.get('ranking')),
                    'critic_r2_empty': not as_list(crit.get('objections')) and not alts}
    return ns


# ================================================================ 1. count, check and estimate (no calls)
SRC_CACHE = {}
PLAN = []                          # (run, bug, state, info); info None = no round 2 (copied unchanged)
EXPECTED = {}                      # run -> list of expected bugs (51 or 100)
print(f'{"run":<28}{"group":<20}{"critic / verifier":<32}{"expected":>9}{"states":>7}{"round 2":>9}{"problems":>10}'
      f'{"est. EUR":>10}')
total_est = 0.0
for run, (group, bset, critic, verifier) in RUNS.items():
    if group not in GROUPS_TO_RUN:
        continue
    sdir = OUT_DIR / f'MA_states_{run}'
    if not sdir.exists() or not bset['bugs'].exists():
        print(f'{run:<28}{group:<20}(not found - skipped)')
        continue
    bugs = read_bugs(bset['bugs'])
    EXPECTED[run] = bugs
    src_states = {}
    if run.startswith('critic_replay'):
        for b in bugs:
            p = OUT_DIR / 'MA_states_ma_run' / f'{b[0]}_{b[1]}.json'
            if p.exists():
                src_states[b] = json.loads(p.read_text())
    n_states = n_r2 = n_prob = 0
    est = 0.0
    missing = []
    for b in bugs:
        p = sdir / f'{b[0]}_{b[1]}.json'
        try:
            st = json.loads(p.read_text())
        except Exception:
            missing.append(f'{b[0]}-{b[1]}')
            continue
        n_states += 1
        st['project'], st['bug_id'] = b
        if len(st.get('debate', [])) < 2:
            PLAN.append((run, b, st, None))
            continue
        n_r2 += 1
        prob = check_models(st, critic, verifier)
        info, prob2 = (None, prob) if prob else reconstruct(st, src_states)
        if prob or prob2:
            n_prob += 1
            print(f'   PROBLEM {run} {b[0]}-{b[1]}: {prob or prob2} (this bug is skipped, nothing spent)')
            continue
        est += sum(call_cost(critic if c['agent'].startswith('critic') else verifier, c) for c in info['old_r2'])
        PLAN.append((run, b, st, info))
    total_est += est
    print(f'{run:<28}{group:<20}{(critic.split("/")[-1] + " / " + verifier.split("/")[-1]):<32}{len(bugs):>9}'
          f'{n_states:>7}{n_r2:>9}{n_prob:>10}{est:>10.2f}')
    if missing:
        print(f'   MISSING or unreadable original states ({len(missing)}): {", ".join(missing)} - this run cannot be '
              f'complete; tell Claude')
print(f'\nExpected cost of all selected runs: EUR {total_est:.2f} (list-price ESTIMATE from the tokens of the original '
      f'round-2 calls; the new calls should be of similar size). Budget cap: EUR {BUDGET_EUR:.2f} (checked before '
      f'every call). Already logged by this cell: EUR {spent_eur():.2f}.')

# ================================================================ 2. the re-run (only when DRY_RUN is False)
if DRY_RUN:
    print('\nDRY RUN: no model was called and nothing was written. Send this output to Claude; then set '
          'DRY_RUN = False to run.')
else:
    need_gpt = any(RUNS[r][2] == GPT or RUNS[r][3] == GPT for r, _, _, i in PLAN if i)
    assert 'call_model' in globals(), 'Run Cell 4 first (Gemini client)'
    assert not need_gpt or 'call_model_maas' in globals(), 'Run Cell 26 first (gpt-oss through Vertex AI)'
    # 2a. free part first: bugs without a round 2 are copied unchanged into every fixed folder
    for run, b, st, info in PLAN:
        if info is None:
            fdir = fix_dir(run)
            fdir.mkdir(exist_ok=True)
            target = fdir / f'{b[0]}_{b[1]}.json'
            if not valid_fixed(target):
                ns = copy.deepcopy(st)
                ns['fix_r2'] = {'done': False, 'reason': 'no second debate round (round 1 did not change the ranking)'}
                write_json_atomic(target, ns)
    # 2b. paid part: round 2 again for the affected bug-runs
    stopped = False
    for run in RUNS:
        items = [x for x in PLAN if x[0] == run and x[3] is not None]
        if not items or stopped:
            continue
        group, bset, critic, verifier = RUNS[run]
        fdir = fix_dir(run)
        fdir.mkdir(exist_ok=True)
        todo = [x for x in items if not valid_fixed(fdir / f'{x[1][0]}_{x[1][1]}.json')]
        print(f'\n################ {run} ({group}): {len(todo)} of {len(items)} affected bugs still to run; '
              f'logged so far EUR {spent_eur():.2f}')
        for i, (_, b, st, info) in enumerate(todo, 1):
            t0 = time.time()
            try:
                st['run_id_fix'] = run
                ns = rerun_round2(st, info, critic, verifier)
                write_json_atomic(fdir / f'{b[0]}_{b[1]}.json', ns)
                old = [key_of(x) for x in st['ranking_debate']]
                new = [key_of(x) for x in ns['ranking_debate']]
                print(f'[{i}/{len(todo)}] {b[0]}-{b[1]}: ok, final ranking {"CHANGED" if old != new else "same"} '
                      f'vs original; {time.time() - t0:.0f}s; logged EUR {spent_eur():.2f}')
            except BudgetStop as e:
                print(f'STOP: {e}. Finished bugs are kept; raise BUDGET_EUR only after asking Tina.')
                stopped = True
                break
            except Exception as e:
                # API or parsing errors are NOT counted as misses; run the cell again to retry this bug
                print(f'[{i}/{len(todo)}] {b[0]}-{b[1]}: ERROR (will retry next run): {str(e)[:150]}')
    if 'MODEL' in globals():
        MODEL = GEM
    print(f'\nLogged by this cell in total: EUR {spent_eur():.2f} (list-price estimate; check the real bill in the '
          f'Google Cloud console)')


# ================================================================ 3. summary: original vs fixed MA-debate
def truth_of(path):
    t = defaultdict(set)
    with open(path) as f:
        for r in csv.DictReader(f):
            if r.get('method'):
                name = str(r['file']).strip().rsplit('/', 1)[-1].replace('.java', '')
                fk = name if name.startswith('$') else name.split('$')[0]
                t[(r['project'], int(r['bug_id']))].add((fk, norm_method(r['method'])))
    return t


def rank5(items, tr):
    """Cell 34/35 rule: duplicates removed, cut at 5."""
    seen, lst = set(), []
    for it in items:
        name = str(it.get('file', '')).strip().rsplit('/', 1)[-1].replace('.java', '')
        k = (name if name.startswith('$') else name.split('$')[0], norm_method(it.get('method', '')))
        if k[1] and k not in seen:
            seen.add(k)
            lst.append(k)
    for i, k in enumerate(lst[:5], 1):
        if k in tr:
            return i
    return None


print('\n================ SUMMARY: MA-debate before (original) and after the fix (ONLY complete fixed runs)')
print('A run is complete when every expected bug (51 or 100) has a readable fixed state. Differences mix the effect '
      'of the fix with ordinary run-to-run randomness (temperature 1.0): read them as tendencies.')
print(f'{"run":<28}{"bugs":>5}{"round 2 re-run":>16}{"Top-1 orig":>12}{"Top-1 fixed":>13}{"Top-5 orig":>12}'
      f'{"Top-5 fixed":>13}{"T1 gained/lost":>16}{"ranking changed":>17}{"no ranking":>12}{"critic empty":>14}')
for run, (group, bset, critic, verifier) in RUNS.items():
    fdir, sdir = fix_dir(run), OUT_DIR / f'MA_states_{run}'
    if group not in GROUPS_TO_RUN or run not in EXPECTED:
        continue
    bugs = EXPECTED[run]
    done = [b for b in bugs if valid_fixed(fdir / f'{b[0]}_{b[1]}.json')]
    if len(done) < len(bugs):
        print(f'{run:<28}NOT complete: {len(done)} of {len(bugs)} bugs - not compared (run this cell again)')
        continue
    tr = truth_of(bset['gt'])
    o1 = f1 = o5 = f5 = g = l = ch = rr = nr = ce = 0
    for b in bugs:
        so = json.loads((sdir / f'{b[0]}_{b[1]}.json').read_text())
        sf = json.loads((fdir / f'{b[0]}_{b[1]}.json').read_text())
        ro, rf = rank5(as_list(so['ranking_debate']), tr[b]), rank5(as_list(sf['ranking_debate']), tr[b])
        o1, f1 = o1 + (ro == 1), f1 + (rf == 1)
        o5, f5 = o5 + (ro is not None), f5 + (rf is not None)
        g, l = g + (rf == 1 and ro != 1), l + (ro == 1 and rf != 1)
        ch += [key_of(x) for x in so['ranking_debate']] != [key_of(x) for x in sf['ranking_debate']]
        fx = sf.get('fix_r2', {})
        rr += fx.get('done', False)
        nr += bool(fx.get('verifier_r2_ranking_missing'))
        ce += bool(fx.get('critic_r2_empty'))
    n = len(bugs)
    print(f'{run:<28}{n:>5}{rr:>16}{o1 / n:>12.1%}{f1 / n:>13.1%}{o5 / n:>12.1%}{f5 / n:>13.1%}{f"{g} / {l}":>16}'
          f'{ch:>17}{nr:>12}{ce:>14}')
print('"no ranking" = new round-2 replies without a ranking (the previous ranking was kept, as in Cell 14); '
      '"critic empty" = Critic gave no objection and no alternative.')
print('Full tables, tests and debate statistics: run Cell 44 again (it adds the fixed rows).')

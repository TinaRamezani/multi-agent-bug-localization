# === Cell 51: round-2 labels that may contradict the Verifier's own reason (NO model calls, NO cost, ~1 min) ===
# Reads only the corrected states MA_states_<run>_fixr2 (in data/raw_outputs_fixr2.zip). Writes ONE new file
# results_L2/analysis/round2_label_check_cell51.md (never overwrites anything).
# Background: the round-2 fix (Cell 45) adds each round-1 reply of the Verifier to the Critic's input, with an automatic
# 'meaning' derived from the decision word. 'reject' of an objection is read as "the Verifier rejected the objection".
# Some replies use 'reject' for the METHOD instead, while their reason agrees with the Critic ("The critic is correct
# ..."). This cell FLAGS such cases with a simple keyword search. It is a heuristic, not an exhaustive semantic
# validation: a flagged label is potentially inconsistent (e.g. the reason itself may be mixed, or several
# 'X.process' methods collapse to the same name), and unflagged inconsistent labels may exist.
import glob, json, re
from collections import Counter

AN = OUT_DIR / 'analysis'
AN.mkdir(exist_ok=True)
OUT = AN / 'round2_label_check_cell51.md'
assert not OUT.exists(), f'{OUT} exists - rename it first (this cell never overwrites)'
L = []


def out(s=''):
    print(s, flush=True)
    L.append(s)


# reason text that agrees with the Critic's objection (keyword search)
AGREE = re.compile(r"critic is (correct|right)|critic('s| is)? (objection|point|argument)s? (is|are) (valid|correct|right)"
                   r"|i agree|we agree|agree(s)? with the critic|valid (objection|point|concern)|the critic correctly"
                   r"|critic rightly|is not the (root cause|source|origin)|not the (root cause|source)", re.I)

labels, hits = Counter(), []
for d in sorted(glob.glob(str(OUT_DIR / 'MA_states_*_fixr2'))):
    run = d.rsplit('MA_states_', 1)[1].replace('_fixr2', '')
    for p in sorted(glob.glob(d + '/*.json')):
        st = json.load(open(p))
        fr = st.get('fix_r2', {})
        if not fr.get('done'):
            continue                                   # bug-run without a second round
        for v in fr.get('verdicts_given_to_critic_r2', []):
            if v.get('round') != 'debate round 1':
                continue
            if v.get('meaning'):
                labels[run] += 1
            if (str(v.get('reply_to', '')).startswith('an objection')
                    and str(v.get('decision', '')).strip().lower() == 'reject' and AGREE.search(v.get('reason', ''))):
                hits.append((run, p.rsplit('/', 1)[1][:-5], v.get('method', ''), v.get('reason', '')[:140]))

out('# Round-2 labels that may contradict the Verifier\'s reason (Cell 51)')
out('Label = the automatic "meaning" that Cell 45 added to each round-1 reply of the Verifier. Counted: replies to an '
    'objection with decision "reject" whose reason seems to agree with the Critic (keyword search; a heuristic, not an '
    'exhaustive semantic validation).')
out(f'\n- labels with a meaning: {sum(labels.values())} ' + str(dict(labels)))
bugruns = Counter((r, b) for r, b, _, _ in hits)
out(f'- potentially inconsistent labels flagged: {len(hits)} in {len(bugruns)} bug-runs')
for run in sorted({r for r, _ in bugruns}):
    out(f'  - {run}: {sum(1 for r, _ in bugruns if r == run)} bug-run(s)')
out('\n## Cases')
for r, b, m, why in hits:
    out(f'- {r}, {b}, {m}: {why}')
OUT.write_text('\n'.join(L), encoding='utf-8')
print(f'\nSaved: {OUT}')

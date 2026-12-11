# === Cell 41b: independent check of SA-sameFiles (run right after Cell 41, same Colab session; no cost) ===
# Uses the evaluator functions defined by Cell 41 (rank, compare, summary, ...). Writes a NEW file only.
assert 'compare' in globals() and 'G_SA' in globals(), 'Run Cell 41 first in this session'
import csv, json
OUT_B = OUT_DIR / 'analysis' / 'verify_cell41b_samefiles.md'
assert not OUT_B.exists(), f'{OUT_B} exists - rename it first'
L.clear()


def load_same(run, bugs, truth):
    p = OUT_DIR / f'SAsame_results_{run}.csv'
    got = {}
    with open(p) as f:
        for r in csv.DictReader(f):
            if r.get('status') == 'ok':
                b = (r['project'], int(r['bug_id']))
                got[b] = rank(json.loads(r.get('methods') or '[]'), truth[b])
    miss = sum(b not in got for b in bugs)
    if miss:
        say(f'  ! {run}: {miss} bugs without a final answer (counted as not found)')
    return {b: got.get(b) for b in bugs}


say('# SA-sameFiles, independent check (Cell 41b)')
say('| configuration | Top-1 % (runs) | Top-5 % | MRR | runs |')
say('|---|---|---|---|---|')
GS = [load_same(f'same_ma_run{i}', H, TR) for i in (1, 2, 3)]
RS = [load_same(f'same_ext_gptoss_run{i}', S, TRX) for i in (1, 2, 3)]
summary('Gemini SA-sameFiles, 51 bugs (paper 56.2)', GS, n)
summary('gpt-oss SA-sameFiles, 100 bugs (paper 41.7 Top-1, 64.0 Top-5)', RS, m)
compare('Gemini SA-sameFiles vs SA', GS, G_SA, H, 1)
compare('Gemini MA-coop vs SA-sameFiles', G_COOP, GS, H, 1)
compare('gpt-oss SA-sameFiles vs SA', RS, R_SA, S, 1)
compare('gpt-oss MA-coop vs SA-sameFiles', R_COOP, RS, S, 1)
OUT_B.write_text('\n'.join(L), encoding='utf-8')
print(f'\nSaved: {OUT_B}')

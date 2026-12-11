# Secondary numbers, independent check (Cell 41c)

## 1. Critic and Verifier (own definition: up to 3 NEW alternatives per Critic round; top-1 kept/dropped per round)
Paper: Gemini 12/323 correct (4%), taken 58% vs 42%, correct top-1 kept 74/79 (94%), wrong dropped 27/73 (37%); gpt-oss 51 bugs 8/222; replication 38/1323 (3%).
| runs | alternatives correct | correct taken | wrong taken | correct top-1 kept | wrong top-1 dropped |
|---|---|---|---|---|---|
| ma_run, ma_run2, ma_run3 | 12/323 (4%) | 7/12 (58%) | 132/311 (42%) | 129/136 (95%) | 32/94 (34%) |
| gptoss_ma_run1 | 8/222 (4%) | 4/8 (50%) | 95/214 (44%) | 22/30 (73%) | 42/64 (66%) |
| mixed_ma_run1 | 8/89 (9%) | 7/8 (88%) | 49/81 (60%) | 37/46 (80%) | 31/51 (61%) |
| ext_gptoss_ma_run1, ext_gptoss_ma_run2, ext_gptoss_ma_run3 | 38/1323 (3%) | 22/38 (58%) | 404/1285 (31%) | 156/213 (73%) | 203/322 (63%) |
| critic_replay_gpt_oss_120b | 7/196 (4%) | 4/7 (57%) | 30/189 (16%) | 38/39 (97%) | 6/29 (21%) |

## 2. Team funnel, Gemini, 51 bugs, mean over 3 runs (paper: file 41.0, named by any agent 36.7, hypotheses 33.0, after verification 31.7, after debate 32.7, rank 1 28.3)
- file: 41.0 (42/42/39)
- named (TI or Inspector): 33.7 (33/35/33)
- named (any agent incl. critic): 36.7 (37/37/36)
- hypotheses top 5: 33.0 (32/36/31)
- after verification top 5: 31.7 (30/35/30)
- after debate top 5: 32.7 (31/35/32)
- rank 1: 28.3 (29/28/28)

## 3. Agreement between independent runs (paper: >= 5 of 6 agree on 32 bugs, 75% correct; otherwise 19 bugs, 16% correct; 3 SA runs: 67% vs 28%)
- SA x3 + team x3, >= 5 of 6: agree -> 32 bugs, 75% correct; otherwise -> 19 bugs, 16% correct (most frequent top-1 judged)
- SA x3, all 3 agree: agree -> 33 bugs, 67% correct; otherwise -> 18 bugs, 28% correct (most frequent top-1 judged)
- SA x3, >= 2 of 3 agree: agree -> 48 bugs, 54% correct; otherwise -> 3 bugs, 33% correct (most frequent top-1 judged)

## 4. Mixed team, 51 bugs, 1 run (paper: coop 45.1 / 62.7 / 0.525; debate 47.1 / 68.6 / 0.559)
| configuration | Top-1 % (runs) | Top-5 % | MRR | runs |
|---|---|---|---|---|
| mixed MA-coop | 45.1 (45) | 62.7 | 0.525 | 1 |
| mixed MA-debate | 47.1 (47) | 68.6 | 0.559 | 1 |
| MA_states_critic_replay_gpt_oss_120b (paper replay: 54.9 / 62.7 / 0.588) | 54.9 (55) | 62.7 | 0.588 | 1 |

## 5. Strict hard set (paper: 37 bugs; accuracies 4.2-8.8 points lower; no comparison significant)
Gemini control files found: ['control_results_control_rerun2.csv', 'control_results_control_rerun3.csv', 'control_results_control_run1.csv', 'control_results_new_run1.csv']
Hard bugs never localized in any Gemini control file: 37
| configuration | Top-1 % (runs) | Top-5 % | MRR | runs |
|---|---|---|---|---|
| SA | 45.0 (43/49/43) | 55.9 | 0.500 | 3 |
| MA-coop | 49.5 (49/51/49) | 55.0 | 0.521 | 3 |
| MA-debate | 46.8 (49/46/46) | 57.7 | 0.515 | 3 |
- strict set: MA-coop vs SA (Top-1): 4 vs 1, exact McNemar p = 0.375; bootstrap 95% CI majority diff [-2.7, +18.9], mean-of-runs diff +4.5 pts [-4.5, +15.3]

## 6. Ochiai on 27 bugs (paper: Top-1 25.9%, Top-5 40.7%)
Candidate files: ['results_L2/SBFL_ochiai.csv', 'results_L2/SBFL_ochiai_v2.csv']
- SBFL_ochiai.csv: 27 rows, columns ['project', 'bug_id', 'status', 'rank', 'n_methods', 'n_tests', 'n_failed', 'unmapped_share', 'top5', 'error']
  Top-1 5/27, Top-5 7/27 (rank column: rank)
- SBFL_ochiai_v2.csv: 27 rows, columns ['project', 'bug_id', 'status', 'rank', 'n_methods', 'n_tests', 'n_failed', 'unmapped_share', 'top5', 'error']
  Top-1 8/27, Top-5 11/27 (rank column: rank)
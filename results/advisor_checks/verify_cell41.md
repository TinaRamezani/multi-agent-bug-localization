# Independent check of the paper numbers (Cell 41)

## 1. Gemini, 51 hard bugs (paper: SA 52.9 / 60.8 / 0.565; coop 56.9 / 62.1 / 0.593; debate 55.6 / 64.1 / 0.592; SA-sameFiles 56.2)
| configuration | Top-1 % (runs) | Top-5 % | MRR | runs |
|---|---|---|---|---|
(SA-sameFiles runs found: [])
| SA | 52.9 (53/53/53) | 60.8 | 0.565 | 3 |
| MA-hyp | 56.9 (59/55/57) | 64.7 | 0.605 | 3 |
| MA-coop | 56.9 (57/57/57) | 62.1 | 0.594 | 3 |
| MA-debate | 55.6 (57/55/55) | 64.1 | 0.593 | 3 |
SA found in >= 1 of 3 runs (Top-5): 38/51 = 74.5% (paper SA-budget Top-5: 74.5%, 38/51)

- MA-coop vs SA (Top-1): 5 vs 1, exact McNemar p = 0.219; bootstrap 95% CI majority diff [+0.0, +17.6], mean-of-runs diff +3.9 pts [-3.3, +11.8]  | paper: 5 vs 1, p = 0.219, CI 0 to +17.6
- MA-debate vs SA (Top-1): 5 vs 1, exact McNemar p = 0.219; bootstrap 95% CI majority diff [+0.0, +17.6], mean-of-runs diff +2.6 pts [-4.6, +10.5]
- MA-coop vs MA-hyp (verification) (Top-1): 2 vs 0, exact McNemar p = 0.500; bootstrap 95% CI majority diff [+0.0, +9.8], mean-of-runs diff -0.0 pts [-3.3, +3.3]  | paper: 2 vs 0, p = 0.50
- MA-debate vs MA-coop (debate) (Top-1): 0 vs 0, exact McNemar p = 1.000; bootstrap 95% CI majority diff [+0.0, +0.0], mean-of-runs diff -1.3 pts [-3.9, +1.3]
- MA-coop vs SA: leave-one-project-out mean-of-runs diff +1.5 to +5.1 pts
- without the 5 pilot bugs: mean-of-runs diff +1.4 pts (paper: 3.9 -> 1.4)
- consistency SA: same Top-5 outcome in all 3 runs for 37/51 bugs (paper: team 38, SA 37)
- consistency MA-coop: same Top-5 outcome in all 3 runs for 38/51 bugs (paper: team 38, SA 37)

## 2. gpt-oss-120b on the same 51 bugs, 1 run (paper: SA 37.3, coop 33.3, debate 31.4)
| configuration | Top-1 % (runs) | Top-5 % | MRR | runs |
|---|---|---|---|---|
| SA | 37.3 (37) | 56.9 | 0.445 | 1 |
| MA-coop | 33.3 (33) | 52.9 | 0.410 | 1 |
| MA-debate | 31.4 (31) | 47.1 | 0.386 | 1 |
- gpt-oss MA-coop vs SA (Top-1): 3 vs 5, exact McNemar p = 0.727; bootstrap 95% CI majority diff [-15.7, +5.9], mean-of-runs diff -3.9 pts [-15.7, +5.9]  | paper: 3 vs 5, p = 0.727
- Gemini team (debate, majority) vs gpt-oss team (debate) (Top-1): 16 vs 2, exact McNemar p = 0.001; bootstrap 95% CI majority diff [+13.7, +41.2], mean-of-runs diff +24.2 pts [+11.1, +37.9]  | paper: 16 vs 2, p = 0.001

## 3. Replication, gpt-oss-120b, 100 pre-registered bugs (paper: SA 39.0 (41/37/39), coop 43.0, debate 43.0, SA-sameFiles 41.7)
| configuration | Top-1 % (runs) | Top-5 % | MRR | runs |
|---|---|---|---|---|
  ! missing run same_ext_gptoss_run1 (skipped)
  ! missing run same_ext_gptoss_run2 (skipped)
  ! missing run same_ext_gptoss_run3 (skipped)
| SA | 39.0 (41/37/39) | 59.3 | 0.468 | 3 |
| MA-coop | 43.0 (43/43/43) | 64.0 | 0.515 | 3 |
| MA-debate | 43.0 (42/42/45) | 63.0 | 0.513 | 3 |
- MA-coop vs SA (Top-1): 6 vs 3, exact McNemar p = 0.508; bootstrap 95% CI majority diff [-3.0, +9.0], mean-of-runs diff +4.0 pts [-1.0, +9.0]  | paper: 6 vs 3, p = 0.508, CI -1.0 to +9.0
- MA-debate vs SA (Top-1): 11 vs 6, exact McNemar p = 0.332; bootstrap 95% CI majority diff [-3.0, +13.0], mean-of-runs diff +4.0 pts [-2.0, +10.3]  | paper: 11 vs 6, p = 0.332
- MA-coop vs SA: leave-one-project-out mean-of-runs diff +2.7 to +5.1 pts
- pooled (exploratory): 11 vs 4, exact p = 0.118 (paper: 11 vs 4, p = 0.12)

## 4. Design sensitivity (exact McNemar, alpha 0.05; discordance = observed rate)
- 51 bugs, discordant share 0.12: smallest difference with 80% power = > discordance (not reachable)
- 51 bugs, discordant share 0.20: smallest difference with 80% power = 18 pts
- 100 bugs, discordant share 0.09: smallest difference with 80% power = > discordance (not reachable)
- 100 bugs, discordant share 0.20: smallest difference with 80% power = 13 pts
(paper: about 8-16 points with 51/100 bugs; 4 points needs about 400-800 bugs)
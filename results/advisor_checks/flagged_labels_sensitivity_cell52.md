# Sensitivity of the results to the flagged round-2 labels (Cell 52)
Flagged labels: the potentially inconsistent round-2 labels of Cell 51 (keyword heuristic). Matching rule of Tables 4.14 / 4.16 (Cells 34 / 35). No model calls.

- flagged labels: 18 in 17 bug-runs

## Check 1: rank of the first faulty method before (cooperative) and after the corrected debate
| Run | Bug | Before debate | After debate | Effect |
|---|---|---|---|---|
| critic_replay_gpt_oss_120b | Compress-3 | - | - | none |
| ext_gptoss_ma_run1 | Closure-128 | - | - | none |
| ext_gptoss_ma_run1 | JacksonDatabind-37 | - | - | none |
| ext_gptoss_ma_run1 | JacksonDatabind-70 | 1 | 1 | none |
| ext_gptoss_ma_run1 | Math-30 | 1 | 1 | none |
| ext_gptoss_ma_run1 | Mockito-9 | 2 | - | Top-5 changed |
| ext_gptoss_ma_run2 | Closure-105 | 1 | 1 | none |
| ext_gptoss_ma_run2 | Jsoup-65 | 2 | 2 | none |
| ext_gptoss_ma_run3 | Closure-95 | 3 | 5 | rank within Top-5 changed |
| ext_gptoss_ma_run3 | Closure-112 | - | - | none |
| ext_gptoss_ma_run3 | JacksonDatabind-25 | - | - | none |
| gptoss_ma_run1 | Closure-12 | - | - | none |
| ma_run2 | Closure-4 | 2 | 1 | Top-1 changed |
| ma_run2 | Closure-33 | - | - | none |
| ma_run3 | Cli-16 | - | - | none |
| mixed_ma_run1 | Closure-4 | 1 | 3 | Top-1 changed |
| mixed_ma_run1 | Jsoup-12 | 4 | 3 | rank within Top-5 changed |

Summary: {'none': 12, 'Top-5 changed': 1, 'rank within Top-5 changed': 2, 'Top-1 changed': 2}

## Check 2: MA-debate with the cooperative ranking in the flagged bug-runs (mean over runs, %)
| Configuration | Flagged bug-runs | Top-1 reported | Top-1 sensitivity | Top-5 reported | Top-5 sensitivity |
|---|---|---|---|---|---|
| Gemini team, 51 hard bugs (3 runs) | 3 | 55.6 | 54.9 | 63.4 | 63.4 |
| gpt-oss-120b team, 51 hard bugs (1 run) | 1 | 37.3 | 37.3 | 49.0 | 49.0 |
| Mixed team, 51 hard bugs (1 run) | 2 | 47.1 | 49.0 | 64.7 | 64.7 |
| Critic replay (gpt-oss Critic), 51 hard bugs (1 run) | 1 | 56.9 | 56.9 | 60.8 | 60.8 |
| gpt-oss-120b team, 100 new bugs (3 runs) | 10 | 41.0 | 41.0 | 59.3 | 59.7 |

## Check 3: Gemini team, paired Top-1 tests by majority outcome (exact McNemar)
| Comparison | Reported: discordant bugs, p | Sensitivity: discordant bugs, p |
|---|---|---|
| MA-debate vs SA | 5 against 2, p = 0.453 | 5 against 3, p = 0.727 |
| MA-debate vs MA-coop | 0 against 1, p = 1.000 | 0 against 2, p = 0.500 |

Reading: the sensitivity values assume that the debate had no effect in the flagged bug-runs. They show how much the results move under that assumption; they do not show what a re-run with corrected labels would return.
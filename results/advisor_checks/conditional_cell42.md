# Conditional file-selection analysis (Cell 42)

## gemini-3.5-flash, 51 hard bugs, 3 runs each (paper ratio of means: SA 69%, SA-sameFiles 70%, MA-coop 71%, MA-debate 69%)
| configuration | bug-runs | faulty file read | Top-1 if read | Top-1 if NOT read | Top-1 overall |
|---|---|---|---|---|---|
| SA | 153 | 117 (76.5%) | 81/117 = 69.2% | 0/36 = 0.0% | 81/153 = 52.9% |
| SA-sameFiles | 153 | 123 (80.4%) | 84/123 = 68.3% | 2/30 = 6.7% | 86/153 = 56.2% |
| MA-coop | 153 | 123 (80.4%) | 84/123 = 68.3% | 3/30 = 10.0% | 87/153 = 56.9% |
| MA-debate | 153 | 123 (80.4%) | 82/123 = 66.7% | 3/30 = 10.0% | 85/153 = 55.6% |
- MA-coop minus SA, Top-1 if faulty file read: -0.9 pts, bootstrap 95% CI over bugs [-6.0, +4.8]
- MA-debate minus SA, Top-1 if faulty file read: -2.6 pts, bootstrap 95% CI over bugs [-7.2, +2.1]
Reading: if the team minus SA difference "if read" is near 0 while the team reads the faulty file more often, the team's lead is associated with file selection, not with better ranking once the file is read.

## gpt-oss-120b replication, 100 bugs, 3 runs each (paper ratio of means: SA 58%, team 59%)
| configuration | bug-runs | faulty file read | Top-1 if read | Top-1 if NOT read | Top-1 overall |
|---|---|---|---|---|---|
| SA | 300 | 201 (67.0%) | 115/201 = 57.2% | 2/99 = 2.0% | 117/300 = 39.0% |
| SA-sameFiles | 300 | 218 (72.7%) | 124/218 = 56.9% | 1/82 = 1.2% | 125/300 = 41.7% |
| MA-coop | 300 | 218 (72.7%) | 127/218 = 58.3% | 2/82 = 2.4% | 129/300 = 43.0% |
| MA-debate | 300 | 218 (72.7%) | 124/218 = 56.9% | 5/82 = 6.1% | 129/300 = 43.0% |
- MA-coop minus SA, Top-1 if faulty file read: +1.0 pts, bootstrap 95% CI over bugs [-5.4, +7.7]
- MA-debate minus SA, Top-1 if faulty file read: -0.3 pts, bootstrap 95% CI over bugs [-7.9, +7.4]
Reading: if the team minus SA difference "if read" is near 0 while the team reads the faulty file more often, the team's lead is associated with file selection, not with better ranking once the file is read.
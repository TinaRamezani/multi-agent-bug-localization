# File count, overlap and paired "both read" analysis (Cell 43)

## gemini-3.5-flash, 51 hard bugs
Paired bug-runs: 153

### A) How many files were read
| | mean files per bug-run | median | max |
|---|---|---|---|
| SA (own choice) | 2.08 | 2 | 3 |
| Trace Interpreter choice | 2.27 | 2 | 3 |
| Inspector choice | 2.54 | 3 | 3 |
| Team union (read by the team) | 3.07 | 3 | 6 |
- Files chosen by BOTH team agents: mean 1.75 per bug-run; mean overlap (Jaccard) 0.65; identical choices in 57 of 153 bug-runs
- Faulty file found by: both agents 104, only Trace Interpreter 12, only Inspector 7 (bug-runs)
- Faulty file read: SA 117/153, team 123/153; team only 13, SA only 7
- In bug-runs where only the team read a faulty file, the team read 3.62 files on average (all bug-runs: 3.07; SA: 2.08)

### B) Top-1 on the bug-runs where BOTH SA and the team read a faulty file (same set, paired)
Bug-runs where both read a faulty file: 110 of 153 (39 distinct bugs)
| configuration | Top-1 |
|---|---|
| SA | 75/110 = 68.2% |
| MA-coop | 73/110 = 66.4% |
| MA-debate | 71/110 = 64.5% |
- MA-coop minus SA: -1.8 pts; discordant bug-runs: team right only 4, SA right only 6; bootstrap 95% CI over bugs [-6.4, +3.6]
- MA-debate minus SA: -3.6 pts; discordant bug-runs: team right only 3, SA right only 7; bootstrap 95% CI over bugs [-8.0, +0.0]
Reading: a difference near 0 here means that, on the same bug-runs with the faulty file in view, the team does not rank better than the single agent.

## gpt-oss-120b replication, 100 bugs
Paired bug-runs: 300

### A) How many files were read
| | mean files per bug-run | median | max |
|---|---|---|---|
| SA (own choice) | 2.70 | 3 | 3 |
| Trace Interpreter choice | 2.92 | 3 | 3 |
| Inspector choice | 2.84 | 3 | 3 |
| Team union (read by the team) | 4.01 | 4 | 6 |
- Files chosen by BOTH team agents: mean 1.76 per bug-run; mean overlap (Jaccard) 0.51; identical choices in 66 of 300 bug-runs
- Faulty file found by: both agents 168, only Trace Interpreter 32, only Inspector 18 (bug-runs)
- Faulty file read: SA 201/300, team 218/300; team only 23, SA only 6
- In bug-runs where only the team read a faulty file, the team read 4.52 files on average (all bug-runs: 4.01; SA: 2.70)

### B) Top-1 on the bug-runs where BOTH SA and the team read a faulty file (same set, paired)
Bug-runs where both read a faulty file: 195 of 300 (71 distinct bugs)
| configuration | Top-1 |
|---|---|
| SA | 112/195 = 57.4% |
| MA-coop | 114/195 = 58.5% |
| MA-debate | 110/195 = 56.4% |
- MA-coop minus SA: +1.0 pts; discordant bug-runs: team right only 21, SA right only 19; bootstrap 95% CI over bugs [-5.3, +7.3]
- MA-debate minus SA: -1.0 pts; discordant bug-runs: team right only 23, SA right only 25; bootstrap 95% CI over bugs [-8.5, +6.8]
Reading: a difference near 0 here means that, on the same bug-runs with the faulty file in view, the team does not rank better than the single agent.
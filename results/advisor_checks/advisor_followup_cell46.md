# Follow-up checks after the review of Cell 44 (Cell 46)
No model calls; only stored files were read. Configurations: SA, SA-sameFiles, MA-coop, MA-debate, MA-debate (fixed r2), gpt-oss SA (51), gpt-oss team (51) MA-coop, gpt-oss team (51) MA-debate, mixed team MA-coop, mixed team MA-debate, rep SA, rep SA-sameFiles, rep MA-coop, rep MA-debate, rep MA-debate (fixed r2)

## B1. Why Table 4.13 shows MRR 0.594 / 0.593 and Table 4.5 0.593 / 0.592 (Gemini team)
Cell 15 (Table 4.5) scores the list as returned; Cell 34 (Table 4.13) first removes duplicate methods and cuts at five. Bug-runs where the two rules give a different rank:
- MA-coop: MRR Cell 15 rule 0.5926, Cell 34 rule 0.5937; 1 bug-run(s) differ:
    - Time-3 (ma_run2): rank 3 -> 2; list ZonedChronology.add, ZonedChronology.add, MutableDateTime.addYears
- MA-debate: MRR Cell 15 rule 0.5915, Cell 34 rule 0.5926; 1 bug-run(s) differ:
    - Time-3 (ma_run2): rank 3 -> 2; list ZonedChronology.add, ZonedChronology.add, MutableDateTime.addYears
- SA: MRR Cell 15 rule 0.5654, Cell 34 rule 0.5654; 0 bug-run(s) differ.

## B2. Official, corrected and conservative matching scores
official = name-only (thesis); corrected = official minus hits that the model's own explicit types / class / path show to be an unchanged method, plus inner-class-as-file hits (empty "()" or a parameter count is NOT evidence); conservative = only certain hits (a conservative estimate, not a lower bound: false negatives are possible). Mean over runs.
| configuration | Top-1 official | Top-1 corrected | Top-1 conservative | Top-5 official | Top-5 corrected | Top-5 conservative | MRR official | MRR corrected | MRR conservative |
|---|---|---|---|---|---|---|---|---|---|
| SA | 52.9% | 52.9% | 47.7% | 60.8% | 60.8% | 53.6% | 0.565 | 0.565 | 0.504 |
| SA-sameFiles | 56.2% | 56.2% | 45.1% | 64.1% | 64.1% | 54.9% | 0.598 | 0.598 | 0.497 |
| MA-coop | 56.9% | 56.9% | 49.0% | 62.1% | 62.1% | 54.9% | 0.593 | 0.593 | 0.517 |
| MA-debate | 55.6% | 55.6% | 49.0% | 64.1% | 64.1% | 56.9% | 0.592 | 0.592 | 0.524 |
| MA-debate (fixed r2) | 55.6% | 55.6% | 48.4% | 63.4% | 63.4% | 56.2% | 0.588 | 0.588 | 0.516 |
| gpt-oss SA (51) | 37.3% | 37.3% | 35.3% | 56.9% | 56.9% | 52.9% | 0.440 | 0.440 | 0.415 |
| gpt-oss team (51) MA-coop | 33.3% | 33.3% | 31.4% | 52.9% | 52.9% | 51.0% | 0.407 | 0.407 | 0.387 |
| gpt-oss team (51) MA-debate | 31.4% | 31.4% | 27.5% | 47.1% | 47.1% | 43.1% | 0.384 | 0.384 | 0.345 |
| mixed team MA-coop | 45.1% | 45.1% | 41.2% | 62.7% | 62.7% | 60.8% | 0.525 | 0.525 | 0.496 |
| mixed team MA-debate | 47.1% | 47.1% | 45.1% | 68.6% | 68.6% | 62.7% | 0.559 | 0.559 | 0.525 |
| rep SA | 39.0% | 38.7% | 34.3% | 59.3% | 58.7% | 51.0% | 0.468 | 0.463 | 0.406 |
| rep SA-sameFiles | 41.7% | 42.0% | 36.0% | 64.0% | 64.0% | 54.7% | 0.500 | 0.502 | 0.429 |
| rep MA-coop | 43.0% | 42.7% | 36.7% | 64.0% | 63.3% | 54.0% | 0.515 | 0.510 | 0.439 |
| rep MA-debate | 43.0% | 43.0% | 37.3% | 63.0% | 62.7% | 53.7% | 0.513 | 0.512 | 0.443 |
| rep MA-debate (fixed r2) | 41.0% | 41.0% | 35.7% | 59.3% | 58.7% | 51.0% | 0.480 | 0.478 | 0.418 |

Cases that are not unambiguous (bug, method, status, configurations):
- Closure-7 caseObjectType: ambiguous [MA-coop, MA-debate, MA-debate (fixed r2), SA, SA-sameFiles, gpt-oss team (51) MA-coop, gpt-oss team (51) MA-debate, mixed team MA-coop, mixed team MA-debate]
- Compress-25 ZipArchiveInputStream: ambiguous [MA-coop, MA-debate, MA-debate (fixed r2), SA, SA-sameFiles, gpt-oss SA (51), mixed team MA-debate]
- JacksonCore-1 parseBigDecimal: ambiguous [SA, gpt-oss SA (51), gpt-oss team (51) MA-debate]
- Jsoup-15 process: ambiguous [MA-coop, MA-debate, MA-debate (fixed r2), SA, SA-sameFiles]
- Lang-8 appendTo: resolved-correct [MA-coop, MA-debate, MA-debate (fixed r2), SA, gpt-oss SA (51), gpt-oss team (51) MA-coop, gpt-oss team (51) MA-debate, mixed team MA-coop, mixed team MA-debate]
- Lang-8 appendTo: ambiguous [MA-coop, MA-debate, MA-debate (fixed r2), SA, SA-sameFiles, gpt-oss SA (51)]
- Time-27 toFormatter: ambiguous [SA]
- Closure-10 mayBeString: ambiguous [MA-coop, MA-debate, MA-debate (fixed r2), SA-sameFiles, gpt-oss team (51) MA-debate, mixed team MA-coop, mixed team MA-debate]
- Time-22 BasePeriod: ambiguous [MA-coop, MA-debate, MA-debate (fixed r2), SA-sameFiles, mixed team MA-debate]
- Closure-10 mayBeString: resolved-correct [MA-coop, MA-debate, MA-debate (fixed r2), gpt-oss SA (51)]
- Closure-7 caseObjectType: resolved-correct [gpt-oss SA (51), gpt-oss team (51) MA-debate, mixed team MA-coop, mixed team MA-debate]
- Closure-10 mayBeString: resolved-wrong [gpt-oss SA (51)]
- Time-22 BasePeriod: resolved-correct [gpt-oss SA (51), gpt-oss team (51) MA-coop, gpt-oss team (51) MA-debate, mixed team MA-coop]
- Time-22 BasePeriod: resolved-wrong [gpt-oss SA (51)]
- Time-27 toFormatter: resolved-correct [gpt-oss SA (51)]
- Closure-61 functionCallHasSideEffects: ambiguous [rep MA-coop, rep MA-debate, rep MA-debate (fixed r2), rep SA, rep SA-sameFiles]
- Closure-86 evaluatesToLocalValue: ambiguous [rep MA-coop, rep MA-debate, rep MA-debate (fixed r2), rep SA, rep SA-sameFiles]
- Closure-95 defineSlot: ambiguous [rep MA-coop, rep MA-debate, rep MA-debate (fixed r2), rep SA, rep SA-sameFiles]
- Closure-137 visit: resolved-correct [rep MA-coop, rep MA-debate, rep MA-debate (fixed r2), rep SA, rep SA-sameFiles]
- JacksonDatabind-8 verifyNonDup: ambiguous [rep MA-coop, rep MA-debate, rep MA-debate (fixed r2), rep SA, rep SA-sameFiles]
- JacksonDatabind-28 deserialize: resolved-correct [rep MA-coop, rep MA-debate, rep MA-debate (fixed r2), rep SA, rep SA-sameFiles]
- JacksonDatabind-57 readValues: resolved-wrong [rep MA-coop, rep MA-debate, rep MA-debate (fixed r2), rep SA, rep SA-sameFiles]
- JacksonDatabind-71 forType: ambiguous [rep MA-coop, rep MA-debate, rep MA-debate (fixed r2), rep SA, rep SA-sameFiles]
- Jsoup-49 addChildren: ambiguous [rep MA-coop, rep MA-debate, rep MA-debate (fixed r2), rep SA, rep SA-sameFiles]
- Jsoup-65 process: ambiguous [rep MA-coop, rep MA-debate, rep MA-debate (fixed r2), rep SA, rep SA-sameFiles]
- JxPath-9 equal: resolved-correct [rep MA-debate, rep MA-debate (fixed r2), rep SA, rep SA-sameFiles]
- JxPath-9 equal: ambiguous [rep MA-coop, rep MA-debate, rep MA-debate (fixed r2), rep SA, rep SA-sameFiles]
- JxPath-22 getNamespaceURI: resolved-correct [rep MA-debate, rep MA-debate (fixed r2), rep SA, rep SA-sameFiles]
- JxPath-22 getNamespaceURI: ambiguous [rep MA-coop, rep MA-debate, rep MA-debate (fixed r2), rep SA, rep SA-sameFiles]
- Lang-52 escapeJavaStyleString: ambiguous [rep MA-coop, rep MA-debate, rep MA-debate (fixed r2), rep SA, rep SA-sameFiles]
- Lang-52 escapeJavaStyleString: resolved-correct [rep MA-coop, rep MA-debate, rep MA-debate (fixed r2), rep SA]
- Math-79 distance: ambiguous [rep MA-debate, rep MA-debate (fixed r2), rep SA]
- Math-83 getBasicRow: ambiguous [rep MA-coop, rep MA-debate, rep MA-debate (fixed r2), rep SA]
- Closure-41 inferParameterTypes: ambiguous [rep MA-debate, rep MA-debate (fixed r2), rep SA-sameFiles]
- Closure-89 canCollapseUnannotatedChildNames: inner class given as file [rep SA-sameFiles]
- JacksonDatabind-57 readValues: ambiguous [rep MA-coop, rep MA-debate, rep SA-sameFiles]
- JacksonXml-5 XmlSerializerProvider: ambiguous [rep MA-debate, rep SA-sameFiles]
- JacksonXml-5 XmlSerializerProvider: resolved-correct [rep MA-debate, rep MA-debate (fixed r2), rep SA-sameFiles]
- Jsoup-49 addChildren: resolved-correct [rep MA-debate, rep SA-sameFiles]
- Closure-137 visit: ambiguous [rep MA-coop, rep MA-debate, rep MA-debate (fixed r2)]
- Closure-137 visit: inner class given as file [rep MA-coop]
- JacksonXml-5 XmlSerializerProvider: resolved-wrong [rep MA-coop, rep MA-debate (fixed r2)]
- JacksonDatabind-28 deserialize: ambiguous [rep MA-debate]

Paired tests under the three scores (majority outcome over runs, exact McNemar, Top-1), and direction:
| A vs B | official A-only / B-only (p) | corrected | conservative | direction (mean Top-1 A - B: official / corrected / conservative) |
|---|---|---|---|---|
| MA-coop vs SA | 5 / 1 (p 0.219) | 5 / 1 (p 0.219) | 2 / 1 (p 1.000) | +3.9 / +3.9 / +1.3 pts |
| MA-debate vs SA | 5 / 1 (p 0.219) | 5 / 1 (p 0.219) | 2 / 1 (p 1.000) | +2.6 / +2.6 / +1.3 pts |
| MA-debate (fixed r2) vs SA | 5 / 2 (p 0.453) | 5 / 2 (p 0.453) | 2 / 1 (p 1.000) | +2.6 / +2.6 / +0.7 pts |
| MA-coop vs SA-sameFiles | 3 / 1 (p 0.625) | 3 / 1 (p 0.625) | 4 / 1 (p 0.375) | +0.7 / +0.7 / +3.9 pts |
| SA-sameFiles vs SA | 5 / 3 (p 0.727) | 5 / 3 (p 0.727) | 2 / 4 (p 0.688) | +3.3 / +3.3 / -2.6 pts |
| MA-debate vs MA-coop | 0 / 0 (p 1.000) | 0 / 0 (p 1.000) | 0 / 0 (p 1.000) | -1.3 / -1.3 / +0.0 pts |
| MA-debate (fixed r2) vs MA-coop | 0 / 1 (p 1.000) | 0 / 1 (p 1.000) | 0 / 0 (p 1.000) | -1.3 / -1.3 / -0.7 pts |
| rep MA-coop vs rep SA | 6 / 3 (p 0.508) | 6 / 3 (p 0.508) | 6 / 2 (p 0.289) | +4.0 / +4.0 / +2.3 pts |
| rep MA-debate vs rep SA | 11 / 6 (p 0.332) | 11 / 6 (p 0.332) | 9 / 4 (p 0.267) | +4.0 / +4.3 / +3.0 pts |
| rep MA-debate (fixed r2) vs rep SA | 6 / 7 (p 1.000) | 6 / 7 (p 1.000) | 5 / 5 (p 1.000) | +2.0 / +2.3 / +1.3 pts |
| rep SA-sameFiles vs rep SA | 6 / 6 (p 1.000) | 7 / 6 (p 1.000) | 4 / 5 (p 1.000) | +2.7 / +3.3 / +1.7 pts |
| rep MA-coop vs rep SA-sameFiles | 7 / 4 (p 0.549) | 7 / 5 (p 0.774) | 8 / 3 (p 0.227) | +1.3 / +0.7 / +0.7 pts |

## B3. Numbers that depend on file recall, with the corrected definition (only files with a faulty METHOD)
"old" = any answer-key file (as reported in the thesis); "corrected" = only files with a faulty method.

### B3a. Faulty file among the files read (bugs, mean over runs; Tables 4.15 / 4.16, Figs. 4.2 / 4.7)
| configuration | bugs | old | corrected |
|---|---|---|---|
| SA | 51 | 39.0 | 39.0 |
| SA-sameFiles | 51 | 41.0 | 41.0 |
| team files | 51 | 41.0 | 41.0 |
| MA-debate (fixed r2) | 51 | 41.0 | 41.0 |
| gpt-oss SA (51) | 51 | 34.0 | 34.0 |
| gpt-oss team (51) (team files) | 51 | 36.0 | 36.0 |
| mixed team (team files) | 51 | 41.0 | 41.0 |
| rep SA | 100 | 67.0 | 66.7 |
| rep SA-sameFiles | 100 | 72.7 | 71.7 |
| rep (team files) | 100 | 72.7 | 71.7 |
| rep MA-debate (fixed r2) | 100 | 72.7 | 71.7 |

### B3b. Conditional analysis (Cell 42 method; thesis 4.5: 117 / 123 bug-runs, 69.2% / 68.3%, -0.9 [-6.0, +4.8]; thesis 4.15: 201 / 218, 57.2% / 58.3%, +1.0 [-5.4, +7.7])

#### gemini-3.5-flash, 51 bugs - old definition (check: must equal the thesis)
| configuration | bug-runs | faulty file read | Top-1 if read | Top-1 if NOT read | Top-1 overall |
|---|---|---|---|---|---|
| SA | 153 | 117 (76.5%) | 81/117 = 69.2% | 0/36 = 0.0% | 81/153 = 52.9% |
| SA-sameFiles | 153 | 123 (80.4%) | 84/123 = 68.3% | 2/30 = 6.7% | 86/153 = 56.2% |
| MA-coop | 153 | 123 (80.4%) | 84/123 = 68.3% | 3/30 = 10.0% | 87/153 = 56.9% |
| MA-debate | 153 | 123 (80.4%) | 82/123 = 66.7% | 3/30 = 10.0% | 85/153 = 55.6% |
| MA-debate (fixed r2) | 153 | 123 (80.4%) | 82/123 = 66.7% | 3/30 = 10.0% | 85/153 = 55.6% |
- MA-coop minus SA, Top-1 if faulty file read: -0.9 pts, bootstrap 95% CI [-6.0, +4.8]
- MA-debate minus SA, Top-1 if faulty file read: -2.6 pts, bootstrap 95% CI [-7.2, +2.1]
- MA-debate (fixed r2) minus SA, Top-1 if faulty file read: -2.6 pts, bootstrap 95% CI [-8.9, +4.1]

#### gpt-oss-120b, 100 bugs - old definition (check: must equal the thesis)
| configuration | bug-runs | faulty file read | Top-1 if read | Top-1 if NOT read | Top-1 overall |
|---|---|---|---|---|---|
| rep SA | 300 | 201 (67.0%) | 115/201 = 57.2% | 2/99 = 2.0% | 117/300 = 39.0% |
| rep SA-sameFiles | 300 | 218 (72.7%) | 124/218 = 56.9% | 1/82 = 1.2% | 125/300 = 41.7% |
| rep MA-coop | 300 | 218 (72.7%) | 127/218 = 58.3% | 2/82 = 2.4% | 129/300 = 43.0% |
| rep MA-debate | 300 | 218 (72.7%) | 124/218 = 56.9% | 5/82 = 6.1% | 129/300 = 43.0% |
| rep MA-debate (fixed r2) | 300 | 218 (72.7%) | 120/218 = 55.0% | 3/82 = 3.7% | 123/300 = 41.0% |
- rep MA-coop minus rep SA, Top-1 if faulty file read: +1.0 pts, bootstrap 95% CI [-5.4, +7.7]
- rep MA-debate minus rep SA, Top-1 if faulty file read: -0.3 pts, bootstrap 95% CI [-7.9, +7.4]
- rep MA-debate (fixed r2) minus rep SA, Top-1 if faulty file read: -2.2 pts, bootstrap 95% CI [-9.4, +5.6]

#### gemini-3.5-flash, 51 bugs - CORRECTED definition
| configuration | bug-runs | faulty file read | Top-1 if read | Top-1 if NOT read | Top-1 overall |
|---|---|---|---|---|---|
| SA | 153 | 117 (76.5%) | 81/117 = 69.2% | 0/36 = 0.0% | 81/153 = 52.9% |
| SA-sameFiles | 153 | 123 (80.4%) | 84/123 = 68.3% | 2/30 = 6.7% | 86/153 = 56.2% |
| MA-coop | 153 | 123 (80.4%) | 84/123 = 68.3% | 3/30 = 10.0% | 87/153 = 56.9% |
| MA-debate | 153 | 123 (80.4%) | 82/123 = 66.7% | 3/30 = 10.0% | 85/153 = 55.6% |
| MA-debate (fixed r2) | 153 | 123 (80.4%) | 82/123 = 66.7% | 3/30 = 10.0% | 85/153 = 55.6% |
- MA-coop minus SA, Top-1 if faulty file read: -0.9 pts, bootstrap 95% CI [-6.0, +4.8]
- MA-debate minus SA, Top-1 if faulty file read: -2.6 pts, bootstrap 95% CI [-7.2, +2.1]
- MA-debate (fixed r2) minus SA, Top-1 if faulty file read: -2.6 pts, bootstrap 95% CI [-8.9, +4.1]

#### gpt-oss-120b, 100 bugs - CORRECTED definition
| configuration | bug-runs | faulty file read | Top-1 if read | Top-1 if NOT read | Top-1 overall |
|---|---|---|---|---|---|
| rep SA | 300 | 200 (66.7%) | 115/200 = 57.5% | 2/100 = 2.0% | 117/300 = 39.0% |
| rep SA-sameFiles | 300 | 215 (71.7%) | 124/215 = 57.7% | 1/85 = 1.2% | 125/300 = 41.7% |
| rep MA-coop | 300 | 215 (71.7%) | 127/215 = 59.1% | 2/85 = 2.4% | 129/300 = 43.0% |
| rep MA-debate | 300 | 215 (71.7%) | 124/215 = 57.7% | 5/85 = 5.9% | 129/300 = 43.0% |
| rep MA-debate (fixed r2) | 300 | 215 (71.7%) | 120/215 = 55.8% | 3/85 = 3.5% | 123/300 = 41.0% |
- rep MA-coop minus rep SA, Top-1 if faulty file read: +1.6 pts, bootstrap 95% CI [-4.9, +8.3]
- rep MA-debate minus rep SA, Top-1 if faulty file read: +0.2 pts, bootstrap 95% CI [-7.4, +8.0]
- rep MA-debate (fixed r2) minus rep SA, Top-1 if faulty file read: -1.7 pts, bootstrap 95% CI [-9.0, +6.2]

### B3c. File choosers and Top-1 when BOTH read a faulty file (Cell 43 method; thesis: Gemini 110 bug-runs, 68.2% vs 66.4%; gpt-oss 195, 57.4% vs 58.5%)

#### gemini-3.5-flash - old definition (check)
- Faulty file found by: both team agents 104, only Trace Interpreter 12, only Inspector 7 (bug-runs); faulty file read: SA 117/153, team 123/153; team only 13, SA only 7
- Both read a faulty file: 110 bug-runs (39 bugs); SA Top-1 75/110 = 68.2%
- MA-coop: 73/110 = 66.4%; minus SA -1.8 pts; discordant 4 / 6; 95% CI [-6.4, +3.6]
- MA-debate: 71/110 = 64.5%; minus SA -3.6 pts; discordant 3 / 7; 95% CI [-8.0, +0.0]
- MA-debate (fixed r2): 71/110 = 64.5%; minus SA -3.6 pts; discordant 3 / 7; 95% CI [-10.3, +2.9]

#### gpt-oss-120b - old definition (check)
- Faulty file found by: both team agents 168, only Trace Interpreter 32, only Inspector 18 (bug-runs); faulty file read: SA 201/300, team 218/300; team only 23, SA only 6
- Both read a faulty file: 195 bug-runs (71 bugs); SA Top-1 112/195 = 57.4%
- rep MA-coop: 114/195 = 58.5%; minus SA +1.0 pts; discordant 21 / 19; 95% CI [-5.3, +7.3]
- rep MA-debate: 110/195 = 56.4%; minus SA -1.0 pts; discordant 23 / 25; 95% CI [-8.5, +6.8]
- rep MA-debate (fixed r2): 106/195 = 54.4%; minus SA -3.1 pts; discordant 22 / 28; 95% CI [-10.5, +4.6]

#### gemini-3.5-flash - CORRECTED definition
- Faulty file found by: both team agents 104, only Trace Interpreter 12, only Inspector 7 (bug-runs); faulty file read: SA 117/153, team 123/153; team only 13, SA only 7
- Both read a faulty file: 110 bug-runs (39 bugs); SA Top-1 75/110 = 68.2%
- MA-coop: 73/110 = 66.4%; minus SA -1.8 pts; discordant 4 / 6; 95% CI [-6.4, +3.6]
- MA-debate: 71/110 = 64.5%; minus SA -3.6 pts; discordant 3 / 7; 95% CI [-8.0, +0.0]
- MA-debate (fixed r2): 71/110 = 64.5%; minus SA -3.6 pts; discordant 3 / 7; 95% CI [-10.3, +2.9]

#### gpt-oss-120b - CORRECTED definition
- Faulty file found by: both team agents 166, only Trace Interpreter 32, only Inspector 17 (bug-runs); faulty file read: SA 200/300, team 215/300; team only 22, SA only 7
- Both read a faulty file: 193 bug-runs (70 bugs); SA Top-1 112/193 = 58.0%
- rep MA-coop: 114/193 = 59.1%; minus SA +1.0 pts; discordant 21 / 19; 95% CI [-5.9, +7.8]
- rep MA-debate: 110/193 = 57.0%; minus SA -1.0 pts; discordant 23 / 25; 95% CI [-8.8, +6.8]
- rep MA-debate (fixed r2): 106/193 = 54.9%; minus SA -3.1 pts; discordant 22 / 28; 95% CI [-10.4, +4.8]
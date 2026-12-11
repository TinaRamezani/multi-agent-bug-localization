# SA-sameFiles, independent check (Cell 41b)
| configuration | Top-1 % (runs) | Top-5 % | MRR | runs |
|---|---|---|---|---|
| Gemini SA-sameFiles, 51 bugs (paper 56.2) | 56.2 (57/57/55) | 64.1 | 0.598 | 3 |
| gpt-oss SA-sameFiles, 100 bugs (paper 41.7 Top-1, 64.0 Top-5) | 41.7 (40/44/41) | 64.0 | 0.500 | 3 |
- Gemini SA-sameFiles vs SA (Top-1): 5 vs 3, exact McNemar p = 0.727; bootstrap 95% CI majority diff [-5.9, +15.7], mean-of-runs diff +3.3 pts [-4.6, +11.8]
- Gemini MA-coop vs SA-sameFiles (Top-1): 3 vs 1, exact McNemar p = 0.625; bootstrap 95% CI majority diff [-3.9, +11.8], mean-of-runs diff +0.7 pts [-5.2, +6.5]
- gpt-oss SA-sameFiles vs SA (Top-1): 6 vs 6, exact McNemar p = 1.000; bootstrap 95% CI majority diff [-7.0, +7.0], mean-of-runs diff +2.7 pts [-2.3, +7.7]
- gpt-oss MA-coop vs SA-sameFiles (Top-1): 7 vs 4, exact McNemar p = 0.549; bootstrap 95% CI majority diff [-3.0, +10.0], mean-of-runs diff +1.3 pts [-3.3, +6.3]
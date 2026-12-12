# Power / design-sensitivity analysis (thesis Sections 5.6 and 6)

No model calls. Computed on 4 December 2026 from the observed shares of discordant bugs.

**Test:** exact two-sided McNemar test (binomial sign test on the discordant bugs); unit = bug; outcome = majority Top-1 over the three runs.
**Assumptions:** alpha = 0.05 (two-sided), target power 0.80; discordant share psi = p10 + p01, difference delta = p10 - p01.
**Methods:**
(a) analytic sample size for paired proportions (normal approximation, Connor 1987):
n = [z(0.975) * sqrt(psi) + z(0.80) * sqrt(psi - delta^2)]^2 / delta^2, with z(0.975) = 1.96 and z(0.80) = 0.84;
(b) Monte-Carlo check with the exact test: 4,000 simulated studies per n, multinomial (p10, p01, 1 - psi), seed 1.

## 1. Smallest Top-1 difference detectable with 80% power

| bugs | psi = 9% | psi = 12% | psi = 17% |
|---|---|---|---|
| 51 | not detectable | not detectable | about 16 points |
| 100 | about 8 points | about 10 points | about 11 points |

Observed psi: 9% (gpt-oss MA-coop vs SA, 100 bugs); 12% (Gemini MA-coop vs SA, 51 bugs); 17% (gpt-oss MA-debate vs SA, 100 bugs).
Thesis wording: "roughly 8 to 16 points, depending on the share of discordant bugs".

## 2. Bugs needed for a 4-point difference (planning values)

- psi = 8%, delta = 4 points: about 390 bugs.
- psi = 9%, delta = 3 points: about 780 bugs.
- Monte Carlo with p10 = 6%, p01 = 3%: power 2% (51 bugs), 9% (100), 45% (400), 79% (800).

Thesis wording: "roughly 400 to 800 bugs".

Cell 41 (section 4) runs a coarser Monte-Carlo grid (discordant share 0.20: about 18 points for 51 bugs and 13 points for 100 bugs). It is a separate check with other inputs, not the source of the numbers above.

## How to read it

These numbers describe what the design could detect. They are not evidence about the size of the observed effect. Post-hoc power from the observed effect is a function of the p-value and is not reported. The size of the effect is described by the confidence intervals in the thesis.

# Coordinated Multi-Agent Reasoning with LLMs for Automated Bug Localization

Code, data and results of the M.Sc. thesis by **Tina Ramezani**
(M.Sc. Artificial Intelligence, Department of Computer Engineering, Istinye University, Istanbul, 2026;
advisor: Dr. Ali Asghar Pourhaji Kazem).

The thesis asks whether a **team of LLM agents with different roles** (Trace Interpreter, Static Code Inspector,
Hypothesis Formulator, Verifier and an Adversarial Critic that debates with the Verifier) localizes the faulty
**method** of a Java bug better than a **single LLM agent**, on real bugs from [Defects4J](https://github.com/rjust/defects4j).
The main study uses `gemini-3.5-flash`; all key comparisons were repeated with a second model family,
OpenAI's open-weight `gpt-oss-120b`, including a replication on 100 new bugs whose sample was fixed before any run.

> **Version note (11 December 2026; last update 13 December 2026).** After the advisor's review, one implementation error was corrected
> (debate round 2, see [Corrections after the advisor's review](#corrections-after-the-advisors-review)) and several
> extra checks were added (Cells 40-52). All numbers below are the corrected ones and match the final thesis.
> The original result files are kept unchanged next to the corrected ones.

## Main findings

1. **Solvable without code.** Without seeing *any* source code (only the failing test's name, its code and the stack
   trace), Gemini localized **81% (Top-5)** of 268 public Defects4J bugs (stable over three runs: 81.0%, 82.1%, 81.3%);
   gpt-oss-120b localized 62% of the same bugs and 49% of all 812 usable Defects4J bugs. When the test or stack trace
   names the faulty method, both models find it (94% vs 90%); the difference between the models lies in the bugs
   without such a clue (62% vs 23%), which is consistent with prior exposure to the public benchmark (possible data
   contamination); it does not prove memorization
   ([`results/clue_analysis.md`](results/clue_analysis.md)). All main experiments therefore use **no-code-filtered
   "hard" bugs** that the model could *not* localize without code.
2. **Team vs. single agent - the same small, non-significant tendency in both studies.** Top-1 values are means over
   three runs; the McNemar tests use the majority outcome per bug (localized in at least two of three runs).
   - Gemini, 51 hard bugs, 3 runs each: team 56.9% before and 55.6% after the debate vs single agent 52.9% Top-1
     (5 vs 1 discordant bugs, exact McNemar p = 0.219, before the debate; 5 vs 2, p = 0.453, after it).
   - gpt-oss-120b, **100 new hard bugs** (random sample with a fixed seed, drawn before any run, not used in the main
     study), 3 runs each: team 43.0% before and 41.0% after the debate vs single agent 39.0% Top-1 (6 vs 3, p = 0.508,
     before the debate; 6 vs 7, p = 1.000, after it). Before the debate the team was ahead in every run.
   - **No Top-1 or Top-5 difference between a team and its own single agent is statistically significant.** The few
     p-values below 0.05 in the additional comparisons (for example the replication MRR of the team before the debate
     against the single agent, Wilcoxon p = 0.033) are uncorrected and exploratory. With 51 or 100 bugs the exact
     McNemar test (alpha 0.05, power 80%) can only detect differences of roughly 8-16 points; a 4-point difference
     would need about 400-800 bugs ([`docs/power_analysis.md`](docs/power_analysis.md)). A non-significant result is not
   evidence that the configurations are equal.
3. **The small gain appears to be associated with file selection.** A single agent given *the same files the team
   chose* (SA-sameFiles) reaches most of the team's accuracy: Gemini 56.2% vs team 56.9% Top-1; gpt-oss on the 100 new
   bugs 41.7% vs team 43.0% (single agent alone 39.0%), and the same Top-5 as the team (64.0%). Caveat: not a full
   equal-information control, because the team's orchestrator can also fetch the body of any *named* method from the
   whole project.
4. **Verification and debate show no measurable benefit** for either model: the debate changes many rankings
   (235 of 300 in the replication) without improving accuracy (19 Top-1 gains, 25 losses there; on the 51 Gemini
   bugs 0 vs 1 against the team before the debate, p = 1.000). Only 2-9% of the Critic's new alternatives are
   correct, also with a Critic from another model family; the Verifier's model decides how the debate behaves
   (Gemini rarely changes its answer, gpt-oss changes it easily).
5. **Under these conditions the model mattered far more than the coordination.** All-Gemini team vs all-gpt-oss
   team on the same 51 bugs: 55.6% vs 37.3% Top-1 after the debate (13 vs 3 discordant bugs, p = 0.021) and 56.9% vs
   33.3% before it, i.e. about 18-24 points, against about four points for the team structure. A mixed team (Gemini
   as Trace Interpreter and Critic, gpt-oss in the other roles) did better than the gpt-oss team (Top-1 10 vs 5,
   p = 0.302) but did not beat the Gemini single agent (6 vs 8, p = 0.791).
6. **Where bugs are lost.** Stage by stage, the team loses bugs mainly between reading the faulty file and naming the
   faulty method (6-9 bugs) and between the final top-5 list and rank 1; hypotheses, verification and debate each
   change the number of bugs with a correct candidate by at most a few bugs.
7. **Top-5 partly measures list length.** Gemini returns about 1.5-2.3 methods per answer (Top-3 = Top-5 everywhere),
   gpt-oss about 4. Top-1 is the most meaningful metric in this study.
8. **When to trust the answer.** If at least 5 of 6 separate runs (3 single-agent + 3 team runs) agreed on the same
   top-1 method (34 of 51 bugs), it was correct 68% of the time, against 35% otherwise - exploratory, post hoc.
9. **Cost grows with every stage.** Relative token cost (single agent = 1): team up to the hypotheses 1.82, with
   verification (MA-coop) 2.23, with the debate (MA-debate) 3.39; SA-sameFiles incl. the team's two file-choice
   calls 1.45; SA-budget 3.0.

| Configuration | Bugs | Runs | Top-1 | Top-5 | MRR |
|---|---|---|---|---|---|
| Gemini single agent (SA) | 51 | 3 | 52.9% | 60.8% | 0.565 |
| Gemini SA-budget (rank vote of 3 SA runs) | 51 | 1 | 52.9% | 74.5% | 0.624 |
| Gemini SA-sameFiles | 51 | 3 | 56.2% | 64.1% | 0.598 |
| Gemini team, cooperative (MA-coop) | 51 | 3 | 56.9% | 62.1% | 0.593 |
| Gemini team, with debate (MA-debate) | 51 | 3 | 55.6% | 63.4% | 0.588 |
| gpt-oss SA / team (coop / debate) | 51 | 1 | 37.3% / 33.3% / 37.3% | 56.9% / 52.9% / 49.0% | 0.445 / 0.410 / 0.431 |
| Mixed team (coop / debate) | 51 | 1 | 45.1% / 47.1% | 62.7% / 64.7% | 0.525 / 0.528 |
| gpt-oss SA, 100 new bugs | 100 | 3 | 39.0% | 59.3% | 0.468 |
| gpt-oss SA-sameFiles, 100 new bugs | 100 | 3 | 41.7% | 64.0% | 0.500 |
| gpt-oss team coop / debate, 100 new bugs | 100 | 3 | 43.0% / 41.0% | 64.0% / 59.3% | 0.515 / 0.480 |

All MA-debate rows use the corrected debate round 2. Top-1 = mean over runs. MRR of Gemini MA-coop is 0.594 when
duplicate methods are removed from each list first (rule of Tables 4.14 and 4.16 of the thesis); the table above
scores the lists as returned (Table 4.5).

Full statistics: [`results/analysis_report.md`](results/analysis_report.md) (Gemini main study),
[`results/cross_model_cell34.md`](results/cross_model_cell34.md) (other models, mixed team, critic replay),
[`results/replication_cell35.md`](results/replication_cell35.md) (100 new bugs),
[`results/validation_cell37.md`](results/validation_cell37.md) (answer-key check, stage-by-stage recall, re-runs),
[`results/advisor_checks/`](results/advisor_checks/) (corrected debate, matching check, file recall, cost per stage;
Cells 40-52). Reports written before the correction (for example `cross_model_cell34.md`, `replication_cell35.md`)
contain the ORIGINAL debate numbers; they are kept for reference.
Table numbers inside the reports in `results/advisor_checks/` follow the thesis draft at the time each report
was written. A table was later added to Chapter 4, so some later tables are numbered one higher in the final thesis
(for example, Tables 4.13 and 4.15 of those reports are Tables 4.14 and 4.16 of the thesis). The heading of each
report section says what the table contains.

![Single agent and team before and after the debate](results/figures/fig_4_8_before_after_debate_fixed.png)
![Where bugs are lost, three teams](results/figures/fig_4_7_stages_three_teams_fixed.png)
![Accuracy versus cost](results/figures/fig_4_1_accuracy_cost_v3.png)

## Which code gives the final numbers

The thesis reports the results **after** the correction of debate round 2. Some cells are kept unchanged on purpose,
so that the original runs stay reproducible:

- `cell14_multi_agent.py` is the **historical** team code that produced the runs. Its debate round 2 gives the Critic
  the verdicts from before the debate; for new runs, use the round-2 logic of `cell45_fix_debate_round2.py`.
- `cell45_fix_debate_round2.py` is **the correction**. It re-runs only round 2 from the stored states and writes
  `MA_states_<run>_fixr2/`. `DRY_RUN = True` by default (no model calls); set it to `False` only to pay for API calls.
- `cell15_analysis_statistics.py` is the **original** analysis: it reads `MA_states_<run>/` (before the correction),
  counts any answer-key file for file recall and one team cost for all stages.
- The **final** numbers come from Cells 44 (`advisor_checks_cell44_after_fix.md`), 46, 47, 48, 49 and 50 (reports in
  `results/advisor_checks/`); the mean-over-runs confidence intervals from Cell 41; the power numbers from
  `docs/power_analysis.md`.

## Corrections after the advisor's review

Made on 10 December 2026, before the thesis was submitted. No new algorithm and no new experiment was added.

1. **Debate round 2 (implementation error, corrected and re-run).** In the first implementation the Critic in
   round 2 received the new ranking but still the Verifier's verdicts from before the debate. The Critic now receives
   the verification verdicts followed by the Verifier's labelled round-1 replies (`colab/cell45_fix_debate_round2.py`).
   Only round 2 was re-run, from the stored states, for every bug-run that had a second round (77 of 153 Gemini
   bug-runs, 235 of 300 replication bug-runs, 43, 46 and 17 bug-runs of the gpt-oss team, the mixed team and the
   critic replay), with the same models and settings (about EUR 10.2 at list prices). Everything before round 2 is
   unchanged. The original states are kept; the corrected ones are in `MA_states_<run>_fixr2/`. Because the
   re-run is a new random sample (temperature 1.0), small before/after differences mix the fix with run-to-run noise.
2. **Answer-key matching check.** Methods are matched by file and method name, so overloads are not distinguished.
   Every hit in the first five answers was checked against the buggy source: with explicit evidence (parameter
   types, class or path written by the model) the scores did not change on the 51 bugs and changed by less than one
   point on the 100 new bugs. A conservative estimate (every ambiguous hit counted as a miss) changed no test result.
3. **File recall** now counts only files that contain a faulty method (replication: single agent 66.7, team 71.7
   bugs per run); all dependent numbers were recomputed.
4. **Cost per stage** (MA-hyp, MA-coop, MA-debate) instead of one team cost for all stages.
5. **Every table of the thesis was regenerated from the raw outputs** (Cells 44, 46-48). The only differences were
   one copied confidence interval (corrected) and the documented 0.001 MRR rounding difference.
6. **File names that begin with `$` (12 December 2026).** Some helper functions cut file names at the `$` sign, so
   `$Gson$Types.java` (Gson) became an empty name. (a) The count of non-existing methods (thesis Section 4.6) had
   counted the real methods of this file as non-existing; corrected: single agent 1/84, 2/89, 3/97, team hypotheses
   1/107, 3/100, 2/90, final team rankings after the corrected debate 0/111, 0/111, 0/114 (Cells 49 and 50).
   (b) The team's method-body tool could not supply methods of this file (Gson-18, all three Gemini team runs).
   (c) Scores are not affected: 81 Gson bug-runs give the same result under both matching rules (Cell 49).
   The answer key itself names the file correctly.
7. **Labels of the corrected round 2 (known limitation, 12 December 2026).** Cell 45 adds an automatic meaning to
   each round-1 reply of the Verifier, derived from its decision word. In a few replies the model wrote "reject" for
   the method while its reason agreed with the Critic, so the label contradicts the reason. A keyword search
   (Cell 51) flagged 18 potentially inconsistent labels in 17 bug-runs, among 2,319 labels (3 of the 77 Gemini
   bug-runs with a second round); this heuristic is not an exhaustive semantic validation. The Critic always also
   received the Verifier's own decision and reason. These bug-runs were not re-run. A free sensitivity check
   (Cell 52, 13 December 2026) replaces the debate ranking of the 17 flagged bug-runs by the cooperative ranking
   (as if the debate had no effect there): in 12 of the 17 bug-runs the rank of the first faulty method was the same
   before and after the debate; Top-1 of MA-debate moves by at most one bug per configuration (Gemini 55.6% -> 54.9%,
   mixed team 47.1% -> 49.0%, others unchanged), Top-5 by at most 0.4 points, and no paired test of the Gemini team
   becomes significant (MA-debate vs SA 5 against 3, p = 0.727; vs MA-coop 0 against 2, p = 0.500). This does not
   show what a re-run with corrected labels would return. Thesis Section 5.6 reports this.

## Contributions

1. **A role-based multi-agent framework for method-level bug localization** (Trace Interpreter, Code Inspector,
   Hypothesis Formulator, Verifier, Adversarial Critic) with a deterministic orchestrator, evaluated as a cooperative
   variant and a debate variant on real Defects4J bugs.
2. **A contamination-aware evaluation.** A no-code control shows how much of the benchmark a model can solve from the
   test alone (two models, up to 812 bugs); comparisons use only no-code-filtered bugs.
3. **Controls that separate the ingredients of the team**: SA-sameFiles, the ranking before verification (MA-hyp) and
   before the debate (MA-coop), a cost-matched ensemble (SA-budget), a Critic from another model family and a mixed
   team.
4. **Replication** with a second model family and on a sample of 100 new bugs fixed before any run, with a power/sensitivity
   analysis, bug-level paired statistics, project-level robustness checks and token costs.

## How it works

The study:

```mermaid
flowchart LR
    A["268 Defects4J bugs<br/>11 Java projects"] --> B["No-code control<br/>test + trace only"]
    B -->|"found in top 5: 217"| X["excluded<br/>(localized without code: possible<br/>contamination or test clues)"]
    B -->|"not found: 51"| H["51 hard bugs"]
    H --> SA["Single agent<br/>3 runs"]
    H --> MA["Multi-agent team<br/>3 runs"]
    SA --> SB["SA-budget<br/>rank vote of the 3 runs"]
    MA --> SF["SA-sameFiles<br/>single agent reads the team's files"]
    SA --> E["Top-1/3/5, MRR, cost<br/>paired tests per bug"]
    SB --> E
    MA --> E
    SF --> E
    P["All 812 usable Defects4J bugs<br/>17 projects"] --> Q["No-code control with gpt-oss<br/>412 hard"]
    Q --> R["Random sample of 100 new hard bugs<br/>(fixed seed, before any run)"]
    R --> E2["gpt-oss: SA x3, team x3,<br/>SA-sameFiles x3"]
```

The multi-agent team (one bug):

```mermaid
flowchart TD
    IN["Failing test + test code + stack trace<br/>+ list of all project files"]
    IN --> TI["Trace Interpreter<br/>reads the stack trace<br/>picks up to 3 files"]
    IN --> IF["Code Inspector, file choice<br/>does NOT see the trace<br/>picks up to 3 files"]
    TI --> U["Union of the chosen files (up to 6)"]
    IF --> U
    U --> IC["Code Inspector, code reading<br/>up to 8 suspicious methods"]
    IC --> HF["Hypothesis Formulator<br/>up to 5 ranked hypotheses"]
    TI --> HF
    HF --> V["Verifier<br/>checks each hypothesis against the code"]
    V --> COOP(["MA-coop ranking"])
    V <-->|"up to 2 debate rounds"| C["Adversarial Critic<br/>objections + alternative methods"]
    V -->|"after the debate"| DEB(["MA-debate ranking"])
    T[["Orchestrator tools: method bodies and method lists<br/>from the buggy code snapshot"]] -.-> HF
    T -.-> V
    T -.-> C
```

Within a configuration all agents use the same model and settings (except the mixed team and the critic replay).
The orchestrator never uses the answer key. The Critic sees the code of the ranked methods only.

## Setup used

- Models: `gemini-3.5-flash` through Google Cloud Vertex AI (`google-genai` SDK 2.12.1), temperature 1.0, JSON output;
  `openai/gpt-oss-120b-maas` through the OpenAI-compatible Vertex AI endpoint (temperature 1.0, JSON mode off,
  tolerant parser). Prompts were written once and used unchanged for both models.
- Benchmark: Defects4J (Java 11 version). Main study: 268 bugs from 11 projects -> 51 hard bugs. Extension: all 812
  usable bugs of 17 projects -> 412 hard for gpt-oss -> random sample of 100.
- Evaluation at method level: a prediction is correct if the file name and method name match a method changed by
  the developer's fix (answer key built from the Defects4J patches with a Java parser; it agrees with the official
  Defects4J lists of modified classes for all 812 bugs; the check first reported 809 of 812 because it cut the class
  name `$Gson$Types` at the `$` sign). Metrics: Top-1/3/5, MRR, file recall, tokens, latency.
  Statistics use the bug as the unit (exact McNemar on majority outcomes, Wilcoxon, bootstrap 95% CI, project-level
  checks). API or format errors are never counted as misses: the bug is run again.
- Experiments ran between 2026-11-10 and 2026-12-04 in Google Colab; the corrected debate round 2 was re-run on
  2026-12-10. Total billed: EUR 128.38 of the EUR 134.72 Google Cloud free-trial credit (billing state
  10 December 2026), including the re-run (about EUR 10.2 at list prices).
- Random seeds: replication sample 20261203; bootstrap of majority-outcome differences and project-cluster
  bootstrap 10,000 resamples, seed 12345; bootstrap of mean-over-runs differences and the conditional / both-read
  analyses 5,000 resamples, seed 20261205 (Cell 41); the interval after the corrected debate in the replication
  10,000 resamples, seed 12345 (Cell 44). Model sampling has no fixed seed.

## Limitations

- **Sample size**: 51 and 100 hard bugs can only detect differences of roughly 8-16 points
  ([`docs/power_analysis.md`](docs/power_analysis.md)); "not significant" does not mean "equal".
- **Two model families**, **one language and benchmark** (Java, Defects4J); the mixed team and the critic replay were
  run once each; prompts were not tuned per model.
- **The hard set** was chosen with one no-code run at temperature 1.0. Two repeated runs found 14 of the 51 bugs at
  least once without code; on the 37 bugs unsolved in all three runs no comparison becomes significant and the Top-1
  order is unchanged (`colab/cell22_robustness.py`). "Hard" means hard for that model.
- **SA-sameFiles** is not a full equal-information control (project-wide method-body tool of the team).
- **Pilot bugs inside the test set**: the 5 bugs of the multi-agent pilot are part of the 51; no prompt or code was
  changed after the pilot, except for the later correction of debate round 2, and the pilot run is not part of any
  reported result.
- **Unequal information and list lengths**: the team reads more files than the single agent (3.07 vs 2.08 with
  Gemini), and gpt-oss returns longer lists than Gemini; both can affect the comparisons.
- **Proposal vs. study**: the proposal listed Tarantula and GPT-4 / LLaMA-3 / DeepSeek-Coder; without a paid API
  budget or a GPU, Gemini, gpt-oss-120b and Ochiai (27 bugs with public coverage data) were evaluated.
- **Answer key**: method names are matched without overloads (effect checked, see Corrections, point 2); the fixed
  method is taken as the faulty method.
- **Inputs**: only the first failing test is used; stack traces are cut at 8,000 characters.
- **Reproducibility**: hosted API models can change; temperature 1.0 is handled with 3 runs per main configuration,
  and all raw model outputs are published so every analysis can be repeated without model calls.

## Repository layout

```
colab/   the Colab cells, in the order they were run (paste each "=== Cell N" block into its own cell)
data/    ground_truth_all.csv (answer key of the 268 main-study bugs), ground_truth_v2.csv (40 pilot bugs),
         hard_bugs.csv (the 51 hard bugs), raw_outputs.zip (main study: every model answer, team transcripts,
         usage logs and inputs), raw_outputs_extension.zip (extension: 812-bug answer key, gpt-oss hard bugs,
         the 100-bug sample, all runs with gpt-oss / mixed team / critic replay, inputs of the 100 bugs),
         raw_outputs_fixr2.zip (the corrected debate round 2: MA_states_<run>_fixr2/ and
         MA_usage_<run>_fixr2.jsonl for the 9 team runs; the original files are unchanged)
results/ analysis reports and figures; results/advisor_checks/ = reports of Cells 40-52;
         results/SBFL_ochiai_v2.csv = Ochiai ranking of the 27 bugs with coverage data (Cell 21)
docs/    power_analysis.md (source of the power numbers in thesis Sections 5.6 and 6)
```

| File | What it does |
|---|---|
| `cell01_06_setup_and_baseline.py` | Drive, Defects4J, code snapshots, Gemini client, single-agent baseline on 40 Lang/Math bugs |
| `cell07_10_inspection_answer_key_control.py` | inspect misses, show patches, rebuild the answer key from patches, no-code control |
| `cell11_12_more_bugs_memorization_filter.py` | add 228 bugs from 9 more projects, no-code control on all 268, select the 51 hard bugs |
| `cell13_single_agent.py` | single agent (SA) on the hard bugs (`RUN_ID` hard_run1/2/3) |
| `cell14_multi_agent.py` | the multi-agent framework (`RUN_ID` ma_run, ma_run2, ma_run3) |
| `cell15_analysis_statistics.py` | all configurations, paired statistics, consistency, subgroups, per-bug table |
| `cell16_sa_samefiles.py` | control: single agent given exactly the files the team chose |
| `cell17_error_excerpts.py` | transcript excerpts for the error analysis |
| `cell18_extra_analyses.py` | "named but lost" analysis, funnel and accuracy-vs-cost figures |
| `cell19_clue_analysis_and_export.py` | does the test / stack trace name the faulty method? + export of raw outputs |
| `cell20_control_reruns.py` | two repeated no-code runs: stability of the hard-bug filter |
| `cell21_ochiai.py` | SBFL Ochiai baseline from the published GZoltar coverage data (27 of the 51 bugs) |
| `cell22_robustness.py` | strict 37-bug set, "found in >= 1 run", rank 4-5 check, project clustering |
| `cell23_trust_and_critic.py` | agreement between runs as a trust signal; was the Critic heard; hybrid with Ochiai |
| `cell25_critic_replay.py` | debate of team run 1 replayed with a gpt-oss-120b Critic |
| `cell26_other_models_setup.py` | router: `call_model` also reaches Vertex AI MaaS models (gpt-oss-120b) |
| `cell27_control_other_models.py` | no-code control with gpt-oss-120b on the 268 bugs |
| `cell28_sa_other_model.py` / `cell29_team_other_model.py` | Cell 13 / Cell 14 unchanged, with gpt-oss-120b |
| `cell30_mixed_team.py` | mixed team: one model per role |
| `cell31_extend_pool.py` | build all 812 usable Defects4J bugs (same rules as Cell 11) |
| `cell32_control_ext_gptoss.py` | no-code control with gpt-oss on all 812 bugs -> 412 hard bugs |
| `cell33_sample_gptoss.py` | random sample (fixed seed, saved before any run) of 100 new hard bugs; SA x3 and team x3 (Cell 13/14 code embedded unchanged) |
| `cell34_cross_model_analysis.py` | cross-model analysis (main table, paired tests, funnel, critic, cost, clue split) |
| `cell35_replication_analysis.py` | the same analysis for the 100-bug replication, with project clustering |
| `cell36_samefiles_ext_gptoss.py` | SA-sameFiles with gpt-oss on the 100 new bugs (Cell 16 code embedded unchanged) |
| `cell37_validation_checks.py` | answer key vs Defects4J modified classes; stage-by-stage candidate recall; effect of re-runs |
| `cell38_export_extension.py` | export of the extension data (`data/raw_outputs_extension.zip`) |
| `cell39_export_paper_package.py` | read-only export of all stored files for the paper (credentials removed from the copies) |
| `cell40_identity_clues.py` | do visible bug or issue numbers in the test go with no-code success? (exploratory) |
| `cell41_independent_check.py` | independent recomputation of the main numbers from the raw files; mean-over-runs bootstrap intervals |
| `cell41b_independent_check_samefiles.py` / `cell41c_independent_check_secondary.py` | the same for SA-sameFiles and for the secondary numbers |
| `cell42_conditional_on_file.py` | Top-1 accuracy given that the faulty file was read |
| `cell43_file_choice_overlap.py` | which file-choosing agent found the faulty file; number of files read |
| `cell44_advisor_checks.py` | completeness, answer-key matching audit, file recall, cost per stage, all main tables regenerated |
| `cell45_fix_debate_round2.py` | correction of debate round 2 and re-run of only round 2 from the stored states (paid, budget-capped) |
| `cell46_advisor_followup.py` | matching scores (official / corrected / conservative), corrected file recall and dependent analyses |
| `cell47_advisor_final_checks.py` / `cell48_advisor_last_numbers.py` | every remaining number with the corrected debate |
| `cell49_nonexisting_methods.py` | non-existing methods in the final team rankings (Section 4.6); Gson scores under both matching rules |
| `cell50_dollar_files.py` | `$` file names in all Section 4.6 counts (single agent, hypotheses, rankings) |
| `cell51_round2_label_check.py` | round-2 labels that may contradict the Verifier's own reason (keyword-search heuristic) |
| `cell52_flagged_labels_sensitivity.py` | sensitivity of the results to the 18 flagged round-2 labels (no model calls) |

Run names: Gemini team run 1 is stored as `ma_run` (without the 1), runs 2 and 3 as `ma_run2`, `ma_run3`; Gemini SA
runs `hard_run1..3`, SA-sameFiles `same_ma_run1..3`; gpt-oss on the 51 bugs `gptoss_sa_run1`, `gptoss_ma_run1`; mixed
team `mixed_ma_run1`; critic replay `critic_replay_gpt_oss_120b`; 100-bug replication `ext_gptoss_sa_run1..3`,
`ext_gptoss_ma_run1..3`, `same_ext_gptoss_run1..3`. (Cell 24, a planned "exactly five answers" variant, was not run.)

## How to reproduce

1. Create a Google Cloud project with Vertex AI enabled and put its id in `PROJECT_ID` (Cell 1). For gpt-oss, enable
   the `openai/gpt-oss-120b-maas` model in Vertex AI Model Garden.
2. In Colab, install the client: `!pip -q install google-genai==2.12.1 openai javalang scipy pandas matplotlib`.
3. Run Cells 1-4 (and Cell 26 for gpt-oss), then the cells in the table above in order. Every model cell is
   resumable: after a Colab reset, run Cell 1, Cell 4 (and Cell 26) again and re-run the same cell.

Results will not be identical (temperature 1.0, model updates), which is why main configurations were run 3 times.
All analyses can be repeated **without any model calls** from `data/raw_outputs.zip`,
`data/raw_outputs_extension.zip` and `data/raw_outputs_fixr2.zip`: unzip all three into `MyDrive/thesis/` together
with the CSV files in `data/`, then run Cell 1 and the analysis cells (15, 18, 34, 35, 41-44, 46-52).
**Exception:** the checks that read the buggy source code (method identity and existence in Cells 44, 46, 49 and
50; Ochiai in Cell 21) need the per-bug source snapshots (`snapshots/<Project>_<id>.json.gz`), which are not in the
three zips because of their size. Generate them in a separate, clean preparation directory **before** importing the
archived inputs (Cells 2, 3 and 11 for the main study, Cell 31 for the extension; Cell 31 skips bugs whose input file
already exists, so it would not rebuild their snapshots in a directory that already holds the archived inputs). Then
copy only the generated `snapshots/` into the analysis directory with the archived results, keeping the archived
inputs, predictions and answer keys unchanged. All other numbers are recomputed from the zips alone.

## Citation

> T. Ramezani. *Coordinated Multi-Agent Reasoning with Large Language Models for Automated Bug Localization.*
> M.Sc. thesis, Istinye University, Istanbul, 2026. Code and data: this repository, final version of
> 13 December 2026 (commit given in reference [18] of the thesis).

## License

Code: MIT (see `LICENSE`). Defects4J and the projects it contains keep their own licenses.

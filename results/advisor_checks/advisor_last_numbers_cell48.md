# Last numbers that depend on MA-debate (Cell 48)
No model calls. "original" must equal the thesis; "fixed" = debate round 2 re-run in Cell 45.

## D1. Table 4.16 / Figs. 4.2, 4.7: Critic proposed a correct method (Cell 37 definition: any correct alternative of the Critic, any round; thesis: Gemini 5.3, gpt-oss 51: 14, mixed 15, 100 new bugs 24.3)
- Gemini team (3 runs), original: 5.3 (per run [6, 4, 6])
- Gemini team (3 runs), fixed: 5.0 (per run [4, 5, 6])
- gpt-oss team (51), original: 14.0 (per run [14])
- gpt-oss team (51), fixed: 10.0 (per run [10])
- mixed team, original: 15.0 (per run [15])
- mixed team, fixed: 13.0 (per run [13])
- gpt-oss team (100 new bugs), original: 24.3 (per run [29, 21, 23])
- gpt-oss team (100 new bugs), fixed: 21.0 (per run [23, 21, 19])

## D2. Section 4.4 (thesis: localized at Top-5 in at least one run: MA-coop 38, MA-debate 39, MA-hyp 41, SA-budget 38; no correct method at rank 4 or 5 in any run)
- MA-debate original: localized in at least one run 39; correct method at rank 4 or 5: 0 bug-runs
- MA-debate fixed: localized in at least one run 40; correct method at rank 4 or 5: 0 bug-runs

## D3. Section 4.4 per-run sensitivity (thesis: lowest p 0.092, MA-debate vs SA-budget, run 1, Top-5, 3 vs 10)
- original: lowest p = 0.092 (run 1, MA-debate vs SA-budget, Top-5, 3 vs 10) [MA-debate comparisons only]
- fixed: lowest p = 0.065 (run 3, MA-debate vs SA-budget, Top-5, 2 vs 9) [MA-debate comparisons only]

## D5. Fig. 4.3 data (most frequent first method; k = minimum number of agreeing runs; kept = bugs that keep an answer, correct = of those, how many are a faulty method)
- MA-debate (3 runs), original: k=3: kept 30/51, correct 21; k=2: kept 45/51, correct 30; k=1: kept 51/51, correct 31
- SA + MA-debate (6 runs), original: k=6: kept 23/51, correct 17; k=5: kept 32/51, correct 24; k=4: kept 35/51, correct 25; k=3: kept 48/51, correct 26; k=2: kept 50/51, correct 27; k=1: kept 51/51, correct 27
- MA-debate (3 runs), fixed: k=3: kept 34/51, correct 23; k=2: kept 47/51, correct 29; k=1: kept 51/51, correct 29
- SA + MA-debate (6 runs), fixed: k=6: kept 24/51, correct 18; k=5: kept 34/51, correct 23; k=4: kept 39/51, correct 26; k=3: kept 48/51, correct 28; k=2: kept 50/51, correct 29; k=1: kept 51/51, correct 29

## D4. Section 4.6: methods in the final rankings that do not exist in the project (thesis, MA-debate: 3 of 115, 1 of 114, 4 of 118)
- MA-debate original: 0 of 115, 0 of 114, 0 of 118
- MA-debate fixed: 0 of 111, 0 of 111, 0 of 114

## D6. Section 4.12 hybrid: MA-debate filled up to five with Ochiai's top methods (Cell 23 method; thesis: team Top-5 54.3% -> hybrid 69.1%, Top-1 49.4%)
- original (27 bugs): team Top-1 49.4%, Top-5 54.3%; hybrid Top-1 49.4%, Top-5 69.1%
- fixed (27 bugs): team Top-1 49.4%, Top-5 55.6%; hybrid Top-1 49.4%, Top-5 70.4%

## D7. Raw answers behind the remaining matching cases
- gpt-oss SA (51), Closure-10, full list as returned: #1 NodeUtil.java / mayBeString(Node n, boolean recurse); #2 NodeUtil.java / mayBeString(Node n); #3 PeepholeFoldConstants.java / tryFoldAdd(Node node, Node left, Node right)
- gpt-oss SA (51), Time-22, full list as returned: #1 BasePeriod.java / BasePeriod(long duration); #2 BasePeriod.java / BasePeriod(long duration, PeriodType type, Chronology chrono); #3 BaseDuration.java / toPeriod; #4 Duration.java / toPeriod; #5 DateTimeUtils.java / getChronology
- SA-sameFiles same_ext_gptoss_run1, Closure-89: files read ['src/com/google/javascript/jscomp/CollapseProperties.java', 'src/com/google/javascript/jscomp/GlobalNamespace.java', 'src/com/google/javascript/jscomp/AnalyzePrototypeProperties.java', 'src/com/google/javascript/jscomp/Compiler.java', 'src/com/google/javascript/jscomp/NodeUtil.java']; answers naming canCollapseUnannotatedChildNames: none
- SA-sameFiles same_ext_gptoss_run1, Closure-137: files read ['src/com/google/javascript/jscomp/MakeDeclaredNamesUnique.java', 'src/com/google/javascript/jscomp/NameGenerator.java', 'src/com/google/javascript/jscomp/Scope.java']; answers naming visit: #1 src/com/google/javascript/jscomp/MakeDeclaredNamesUnique.java / ContextualRenameInverter.visit
- SA-sameFiles same_ext_gptoss_run2, Closure-89: files read ['src/com/google/javascript/jscomp/CollapseProperties.java', 'src/com/google/javascript/jscomp/GlobalNamespace.java', 'src/com/google/javascript/jscomp/AnalyzePrototypeProperties.java', 'src/com/google/javascript/jscomp/NameAnalyzer.java']; answers naming canCollapseUnannotatedChildNames: #1 src/com/google/javascript/jscomp/GlobalNamespace.java / Name.canCollapseUnannotatedChildNames
- SA-sameFiles same_ext_gptoss_run2, Closure-137: files read ['src/com/google/javascript/jscomp/MakeDeclaredNamesUnique.java', 'src/com/google/javascript/jscomp/NameGenerator.java', 'src/com/google/javascript/jscomp/SyntacticScopeCreator.java', 'src/com/google/javascript/jscomp/VariableRenamingPolicy.java']; answers naming visit: #1 MakeDeclaredNamesUnique.java / ContextualRenameInverter.visit
- SA-sameFiles same_ext_gptoss_run3, Closure-89: files read ['src/com/google/javascript/jscomp/CollapseProperties.java', 'src/com/google/javascript/jscomp/GlobalNamespace.java', 'src/com/google/javascript/jscomp/NodeUtil.java']; answers naming canCollapseUnannotatedChildNames: #1 Name.java / canCollapseUnannotatedChildNames
- SA-sameFiles same_ext_gptoss_run3, Closure-137: files read ['src/com/google/javascript/jscomp/MakeDeclaredNamesUnique.java', 'src/com/google/javascript/jscomp/NameGenerator.java', 'src/com/google/javascript/jscomp/VariableRenamingPolicy.java', 'src/com/google/javascript/jscomp/RenameVars.java']; answers naming visit: #1 src/com/google/javascript/jscomp/MakeDeclaredNamesUnique.java / ContextualRenameInverter.visit
# Note on Cells 49 and 50 (12 December 2026)

- `nonexisting_methods_cell49.md` was produced by an earlier version of `colab/cell49_nonexisting_methods.py` with the
  same counting logic; the published version (v4) only adds progress output, a parse timeout and memory handling.
- Its last line ("NOT FOUND ... 0") is not informative: the stored team states contain the agents' answers, not the
  prompts. Cell 50 replaces it (last section of `dollar_files_cell50.md`).
- Result: the Cell 15 existence rule cut the file name `$Gson$Types.java` at the `$` sign and counted its (existing)
  methods as non-existing. Corrected counts (thesis Section 4.6): single agent 1/84, 2/89, 3/97; team hypotheses
  1/107, 3/100, 2/90; final team rankings after the corrected debate 0/111, 0/111, 0/114. Scores are not affected
  (81 Gson bug-runs, 0 differences between the two matching rules).

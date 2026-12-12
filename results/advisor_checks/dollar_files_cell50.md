# "$" file names in the Section 4.6 counts (Cell 50)
Only items whose file name starts with "$" are counted differently by the Cell 15 rule (always "non-existing") and by the correct rule. Corrected count = Cell 15 count minus the "$" items that exist.

## Single agent (Gemini; thesis: 3 of 84, 4 of 89, 4 of 97)
- SA hard_run1: 2 item(s) in a "$" file, 2 of them exist -> Cell 15 count is too high by 2
    Gson-18: $Gson$Types.java / resolve -> exists
    Gson-18: $Gson$Types.java / resolveTypeVariable -> exists
- SA hard_run2: 2 item(s) in a "$" file, 2 of them exist -> Cell 15 count is too high by 2
    Gson-18: gson/src/main/java/com/google/gson/internal/$Gson$Types.java / getSupertype -> exists
    Gson-18: gson/src/main/java/com/google/gson/internal/$Gson$Types.java / resolve -> exists
- SA hard_run3: 1 item(s) in a "$" file, 1 of them exist -> Cell 15 count is too high by 1
    Gson-18: $Gson$Types.java / resolve -> exists

## Team (Gemini; thesis: hypotheses 3 of 107, 4 of 100, 4 of 90; verified / final rankings)
- ma_run hypotheses: 2 item(s) in a "$" file, 2 of them exist -> Cell 15 count is too high by 2
    Gson-18: gson/src/main/java/com/google/gson/internal/$Gson$Types.java / resolve -> exists
    Gson-18: gson/src/main/java/com/google/gson/internal/$Gson$Types.java / getSupertype -> exists
- ma_run verified ranking (MA-coop): 2 item(s) in a "$" file, 2 of them exist -> Cell 15 count is too high by 2
    Gson-18: gson/src/main/java/com/google/gson/internal/$Gson$Types.java / getSupertype -> exists
    Gson-18: gson/src/main/java/com/google/gson/internal/$Gson$Types.java / resolve -> exists
- ma_run final ranking, original debate: 3 item(s) in a "$" file, 3 of them exist -> Cell 15 count is too high by 3
    Gson-18: gson/src/main/java/com/google/gson/internal/$Gson$Types.java / getSupertype -> exists
    Gson-18: gson/src/main/java/com/google/gson/internal/$Gson$Types.java / resolve -> exists
    Gson-18: gson/src/main/java/com/google/gson/internal/$Gson$Types.java / getGenericSupertype -> exists
- ma_run final ranking, fixed round 2: 2 item(s) in a "$" file, 2 of them exist -> Cell 15 count is too high by 2
    Gson-18: gson/src/main/java/com/google/gson/internal/$Gson$Types.java / resolve -> exists
    Gson-18: gson/src/main/java/com/google/gson/internal/$Gson$Types.java / resolveTypeVariable -> exists
- ma_run2 hypotheses: 1 item(s) in a "$" file, 1 of them exist -> Cell 15 count is too high by 1
    Gson-18: gson/src/main/java/com/google/gson/internal/$Gson$Types.java / resolve -> exists
- ma_run2 verified ranking (MA-coop): 1 item(s) in a "$" file, 1 of them exist -> Cell 15 count is too high by 1
    Gson-18: gson/src/main/java/com/google/gson/internal/$Gson$Types.java / resolve -> exists
- ma_run2 final ranking, original debate: 1 item(s) in a "$" file, 1 of them exist -> Cell 15 count is too high by 1
    Gson-18: gson/src/main/java/com/google/gson/internal/$Gson$Types.java / resolve -> exists
- ma_run2 final ranking, fixed round 2: 1 item(s) in a "$" file, 1 of them exist -> Cell 15 count is too high by 1
    Gson-18: gson/src/main/java/com/google/gson/internal/$Gson$Types.java / resolve -> exists
- ma_run3 hypotheses: 2 item(s) in a "$" file, 2 of them exist -> Cell 15 count is too high by 2
    Gson-18: gson/src/main/java/com/google/gson/internal/$Gson$Types.java / resolve -> exists
    Gson-18: gson/src/main/java/com/google/gson/internal/$Gson$Types.java / getSupertype -> exists
- ma_run3 verified ranking (MA-coop): 2 item(s) in a "$" file, 2 of them exist -> Cell 15 count is too high by 2
    Gson-18: gson/src/main/java/com/google/gson/internal/$Gson$Types.java / resolve -> exists
    Gson-18: gson/src/main/java/com/google/gson/internal/$Gson$Types.java / getSupertype -> exists
- ma_run3 final ranking, original debate: 4 item(s) in a "$" file, 4 of them exist -> Cell 15 count is too high by 4
    Gson-18: gson/src/main/java/com/google/gson/internal/$Gson$Types.java / getGenericSupertype -> exists
    Gson-18: gson/src/main/java/com/google/gson/internal/$Gson$Types.java / resolve -> exists
    Gson-18: gson/src/main/java/com/google/gson/internal/$Gson$Types.java / getSupertype -> exists
    Gson-18: gson/src/main/java/com/google/gson/internal/$Gson$Types.java / resolveTypeVariable -> exists
- ma_run3 final ranking, fixed round 2: 4 item(s) in a "$" file, 4 of them exist -> Cell 15 count is too high by 4
    Gson-18: gson/src/main/java/com/google/gson/internal/$Gson$Types.java / resolve -> exists
    Gson-18: gson/src/main/java/com/google/gson/internal/$Gson$Types.java / resolveTypeVariable -> exists
    Gson-18: gson/src/main/java/com/google/gson/internal/$Gson$Types.java / getSupertype -> exists
    Gson-18: gson/src/main/java/com/google/gson/internal/$Gson$Types.java / getCollectionElementType -> exists

## How often an agent named a method of a "$" file (the method-body tool then answered NOT FOUND)
Counted in the stored ANSWERS of every agent call (the prompts are not stored).
- ma_run: Gson-18 critic_r1, Gson-18 critic_r2, Gson-18 hypothesis, Gson-18 inspector_code, Gson-18 trace_interpreter, Gson-18 verifier, Gson-18 verifier_r1, Gson-18 verifier_r2
- ma_run2: Gson-18 critic_r1, Gson-18 hypothesis, Gson-18 inspector_code, Gson-18 trace_interpreter, Gson-18 verifier, Gson-18 verifier_r1
- ma_run3: Gson-18 critic_r1, Gson-18 critic_r2, Gson-18 hypothesis, Gson-18 inspector_code, Gson-18 trace_interpreter, Gson-18 verifier, Gson-18 verifier_r1, Gson-18 verifier_r2

# Advisor checks A2-A5 and RQ4 debate statistics (Cell 44 v2)
No model calls; only stored files were read.

## A0. Completeness of every run (only complete runs are used; missing results are NOT counted as misses)
| configuration | run | expected bugs | bugs with a result | missing | duplicate ok rows | error rows | unreadable states | missing bugs (first 8) |
|---|---|---|---|---|---|---|---|---|
| SA | hard_run1 | 51 | 51 | 0 | 0 | 0 | 0 |  |
| SA | hard_run2 | 51 | 51 | 0 | 0 | 0 | 0 |  |
| SA | hard_run3 | 51 | 51 | 0 | 0 | 0 | 0 |  |
| SA-sameFiles | same_ma_run1 | 51 | 51 | 0 | 0 | 0 | 0 |  |
| SA-sameFiles | same_ma_run2 | 51 | 51 | 0 | 0 | 0 | 0 |  |
| SA-sameFiles | same_ma_run3 | 51 | 51 | 0 | 0 | 0 | 0 |  |
| team | ma_run | 51 | 51 | 0 | 0 | 0 | 0 |  |
| team | ma_run2 | 51 | 51 | 0 | 0 | 0 | 0 |  |
| team | ma_run3 | 51 | 51 | 0 | 0 | 0 | 0 |  |
| gpt-oss SA (51) | gptoss_sa_run1 | 51 | 51 | 0 | 0 | 1 | 0 |  |
| gpt-oss team (51) | gptoss_ma_run1 | 51 | 51 | 0 | 0 | 0 | 0 |  |
| mixed team | mixed_ma_run1 | 51 | 51 | 0 | 0 | 0 | 0 |  |
| critic replay | critic_replay_gpt_oss_120b | 51 | 51 | 0 | 0 | 0 | 0 |  |
| Gemini team run 1 | ma_run | 51 | 51 | 0 | 0 | 0 | 0 |  |
| rep SA | ext_gptoss_sa_run1 | 100 | 100 | 0 | 0 | 2 | 0 |  |
| rep SA | ext_gptoss_sa_run2 | 100 | 100 | 0 | 0 | 2 | 0 |  |
| rep SA | ext_gptoss_sa_run3 | 100 | 100 | 0 | 0 | 4 | 0 |  |
| rep SA-sameFiles | same_ext_gptoss_run1 | 100 | 100 | 0 | 0 | 0 | 0 |  |
| rep SA-sameFiles | same_ext_gptoss_run2 | 100 | 100 | 0 | 0 | 0 | 0 |  |
| rep SA-sameFiles | same_ext_gptoss_run3 | 100 | 100 | 0 | 0 | 0 | 0 |  |
| rep team | ext_gptoss_ma_run1 | 100 | 100 | 0 | 0 | 0 | 0 |  |
| rep team | ext_gptoss_ma_run2 | 100 | 100 | 0 | 0 | 0 | 0 |  |
| rep team | ext_gptoss_ma_run3 | 100 | 100 | 0 | 0 | 0 | 0 |  |
Incomplete runs (excluded from everything below): 0.
Duplicate ok rows: the last ok row is used (the rule of all earlier cells). Error rows are failed calls that were re-run; they are never counted as misses.
Configurations used: SA (3 runs); SA-sameFiles (3 runs); MA-hyp (3 runs); MA-coop (3 runs); MA-debate (3 runs); gpt-oss SA (51) (1 run); gpt-oss team (51) MA-coop (1 run); gpt-oss team (51) MA-debate (1 run); mixed team MA-coop (1 run); mixed team MA-debate (1 run); critic replay MA-debate (1 run); Gemini team run 1 MA-debate (1 run); rep SA (3 runs); rep SA-sameFiles (3 runs); rep MA-coop (3 runs); rep MA-debate (3 runs); SA-budget (1 run)

## A2. Answer-key matching audit (file name + method name)
Every hit in the top five (Cell 15 rule) was checked against the buggy source with the same parser as the answer key and its changed lines. Where the model wrote more than a name (full path, class, parameter types), that was used. "Strict" counts only certain hits (ambiguous, resolved-wrong and unchecked = misses): a lower bound. Mean over runs.
| configuration | bug-runs | Top-1 hits | ambiguous | resolved by the answer (correct / wrong) | unchecked | Top-1 official | Top-1 strict | Top-5 official | Top-5 strict | near misses |
|---|---|---|---|---|---|---|---|---|---|---|
| SA | 3 x 51 | 81 | 8 | 3 / 0 | 0 | 52.9% | 47.7% | 60.8% | 53.6% | 14 |
| SA-sameFiles | 3 x 51 | 86 | 17 | 0 / 0 | 0 | 56.2% | 45.1% | 64.1% | 54.9% | 20 |
| MA-hyp | 3 x 51 | 87 | 10 | 6 / 0 | 0 | 56.9% | 50.3% | 64.7% | 58.2% | 19 |
| MA-coop | 3 x 51 | 87 | 12 | 3 / 0 | 0 | 56.9% | 49.0% | 62.1% | 54.9% | 16 |
| MA-debate | 3 x 51 | 85 | 10 | 3 / 0 | 0 | 55.6% | 49.0% | 64.1% | 56.9% | 23 |
| gpt-oss SA (51) | 1 x 51 | 19 | 1 | 3 / 0 | 0 | 37.3% | 35.3% | 56.9% | 52.9% | 15 |
| gpt-oss team (51) MA-coop | 1 x 51 | 17 | 1 | 2 / 0 | 0 | 33.3% | 31.4% | 52.9% | 51.0% | 8 |
| gpt-oss team (51) MA-debate | 1 x 51 | 16 | 2 | 1 / 0 | 0 | 31.4% | 27.5% | 47.1% | 43.1% | 7 |
| mixed team MA-coop | 1 x 51 | 23 | 2 | 1 / 0 | 0 | 45.1% | 41.2% | 62.7% | 60.8% | 9 |
| mixed team MA-debate | 1 x 51 | 24 | 1 | 2 / 0 | 0 | 47.1% | 45.1% | 68.6% | 62.7% | 8 |
| critic replay MA-debate | 1 x 51 | 28 | 4 | 1 / 0 | 0 | 54.9% | 47.1% | 62.7% | 54.9% | 9 |
| Gemini team run 1 MA-debate | 1 x 51 | 29 | 4 | 1 / 0 | 0 | 56.9% | 49.0% | 60.8% | 52.9% | 8 |
| rep SA | 3 x 100 | 117 | 13 | 8 / 1 | 0 | 39.0% | 34.3% | 59.3% | 51.0% | 29 |
| rep SA-sameFiles | 3 x 100 | 125 | 17 | 10 / 0 | 0 | 41.7% | 36.0% | 64.0% | 55.3% | 35 |
| rep MA-coop | 3 x 100 | 129 | 18 | 6 / 1 | 0 | 43.0% | 36.7% | 64.0% | 54.3% | 30 |
| rep MA-debate | 3 x 100 | 129 | 17 | 10 / 0 | 0 | 43.0% | 37.3% | 63.0% | 53.7% | 29 |
| SA-budget | 1 x 51 | 27 | 3 | 0 / 0 | 0 | 52.9% | 47.1% | 74.5% | 64.7% | 7 |

Distinct cases (82; every bug-run is in cell44_ambiguous_hits.csv). Unchecked cases are listed separately:
- Cli-14 validate: near-miss (other file) - method name is faulty in another file [Gemini team run 1 MA-debate, MA-coop, MA-debate, MA-hyp, SA, SA-budget, SA-sameFiles, critic replay MA-debate, gpt-oss SA (51), gpt-oss team (51) MA-coop, gpt-oss team (51) MA-debate, mixed team MA-coop, mixed team MA-debate]
- Closure-7 caseObjectType: ambiguous-same-name - 3 methods named caseObjectType in ChainableReverseAbstractInterpreter.java, 1 changed [Gemini team run 1 MA-debate, MA-coop, MA-debate, MA-hyp, SA, SA-budget, SA-sameFiles, critic replay MA-debate, gpt-oss team (51) MA-coop, gpt-oss team (51) MA-debate, mixed team MA-coop, mixed team MA-debate]
- Compress-25 ZipArchiveInputStream: ambiguous-same-name - 4 methods named ZipArchiveInputStream in ZipArchiveInputStream.java, 1 changed [Gemini team run 1 MA-debate, MA-coop, MA-debate, MA-hyp, SA, SA-budget, SA-sameFiles, critic replay MA-debate, gpt-oss SA (51), mixed team MA-debate]
- Jsoup-15 process: ambiguous-same-name - 23 methods named process in TreeBuilderState.java, 1 changed [MA-coop, MA-debate, MA-hyp, SA, SA-budget, SA-sameFiles]
- Lang-8 appendTo: resolved-correct - class TimeZoneNameRule identify 1 changed method(s) [Gemini team run 1 MA-debate, MA-coop, MA-debate, MA-hyp, SA, critic replay MA-debate, gpt-oss SA (51), gpt-oss team (51) MA-coop, gpt-oss team (51) MA-debate, mixed team MA-coop, mixed team MA-debate]
- Lang-8 appendTo: ambiguous-same-name - 21 methods named appendTo in FastDatePrinter.java, 1 changed [MA-coop, MA-debate, SA, SA-budget, SA-sameFiles, gpt-oss SA (51)]
- Time-3 add: near-miss (other file) - method name is faulty in another file [Gemini team run 1 MA-debate, MA-coop, MA-debate, MA-hyp, SA, SA-budget, SA-sameFiles, critic replay MA-debate, gpt-oss SA (51), gpt-oss team (51) MA-coop, mixed team MA-coop, mixed team MA-debate]
- Closure-39 toStringHelper: near-miss (other file) - method name is faulty in another file [Gemini team run 1 MA-debate, MA-coop, MA-debate, MA-hyp, SA, SA-budget, SA-sameFiles, critic replay MA-debate, gpt-oss SA (51), gpt-oss team (51) MA-debate, mixed team MA-coop, mixed team MA-debate]
- Compress-3 finish: near-miss (other file) - method name is faulty in another file [Gemini team run 1 MA-debate, MA-coop, MA-debate, MA-hyp, SA, SA-budget, SA-sameFiles, critic replay MA-debate, gpt-oss SA (51), gpt-oss team (51) MA-coop, gpt-oss team (51) MA-debate, mixed team MA-coop, mixed team MA-debate]
- Compress-3 putArchiveEntry: near-miss (other file) - method name is faulty in another file [Gemini team run 1 MA-debate, MA-coop, MA-debate, MA-hyp, SA, SA-budget, SA-sameFiles, critic replay MA-debate, gpt-oss team (51) MA-debate, mixed team MA-coop]
- Compress-3 closeArchiveEntry: near-miss (other file) - method name is faulty in another file [Gemini team run 1 MA-debate, MA-debate, SA, SA-budget, SA-sameFiles, critic replay MA-debate]
- Time-27 toFormatter: ambiguous-same-name - 2 methods named toFormatter in PeriodFormatterBuilder.java, 1 changed [SA, SA-budget]
- JacksonCore-1 parseBigDecimal: ambiguous-same-name - 3 methods named parseBigDecimal in NumberInput.java, 2 changed [MA-hyp, SA, SA-budget, gpt-oss SA (51), gpt-oss team (51) MA-debate]
- Closure-10 mayBeString: ambiguous-same-name - 2 methods named mayBeString in NodeUtil.java, 1 changed [Gemini team run 1 MA-debate, MA-coop, MA-debate, MA-hyp, SA-sameFiles, critic replay MA-debate, gpt-oss team (51) MA-debate, mixed team MA-coop, mixed team MA-debate]
- Time-22 BasePeriod: ambiguous-same-name - 10 methods named BasePeriod in BasePeriod.java, 1 changed [Gemini team run 1 MA-debate, MA-coop, MA-debate, SA-sameFiles, critic replay MA-debate, mixed team MA-debate]
- Time-22 BasePeriod: resolved-correct - parameter types identify 1 changed method(s) [MA-hyp, gpt-oss SA (51), gpt-oss team (51) MA-coop, gpt-oss team (51) MA-debate, mixed team MA-coop]
- Closure-4 resolveInternal: near-miss (other file) - method name is faulty in another file [MA-coop, MA-debate, MA-hyp]
- Closure-10 mayBeString: resolved-correct - parameter types identify 1 changed method(s) [MA-coop, MA-debate, MA-hyp, gpt-oss SA (51)]
- Time-22 BasePeriod: resolved-wrong - parameter types identify method(s) that were not changed [MA-hyp, gpt-oss SA (51)]
- Cli-15 getValues: near-miss (other file) - method name is faulty in another file [Gemini team run 1 MA-debate, MA-debate, critic replay MA-debate, gpt-oss SA (51), gpt-oss team (51) MA-coop, gpt-oss team (51) MA-debate, mixed team MA-debate]
- Chart-15 initialise: near-miss (other file) - method name is faulty in another file [gpt-oss SA (51)]
- Cli-9 checkRequiredOptions: near-miss (other file) - method name is faulty in another file [gpt-oss SA (51)]
- Closure-7 caseObjectType: resolved-correct - class RestrictByOneTypeOfResultVisitor identify 1 changed method(s) [gpt-oss SA (51), gpt-oss team (51) MA-debate, mixed team MA-coop, mixed team MA-debate]
- Closure-10 mayBeString: resolved-wrong - parameter types identify method(s) that were not changed [gpt-oss SA (51)]
- Time-27 toFormatter: resolved-correct - parameter types identify 1 changed method(s) [gpt-oss SA (51)]
- Jsoup-15 process: near-miss (other file) - method name is faulty in another file [mixed team MA-coop]
- Closure-61 functionCallHasSideEffects: ambiguous-same-name - 2 methods named functionCallHasSideEffects in NodeUtil.java, 1 changed [rep MA-coop, rep MA-debate, rep SA, rep SA-sameFiles]
- Closure-86 evaluatesToLocalValue: ambiguous-same-name - 2 methods named evaluatesToLocalValue in NodeUtil.java, 1 changed [rep MA-coop, rep MA-debate, rep SA, rep SA-sameFiles]
- Closure-106 recordBlockDescription: near-miss (other file) - method name is faulty in another file [rep SA]
- Closure-137 visit: resolved-correct - class ContextualRenameInverter identify 1 changed method(s) [rep MA-coop, rep MA-debate, rep SA, rep SA-sameFiles]
- JacksonDatabind-4 deserialize: near-miss (other file) - method name is faulty in another file [rep MA-coop, rep MA-debate, rep SA, rep SA-sameFiles]
- JacksonDatabind-8 verifyNonDup: ambiguous-same-name - 2 methods named verifyNonDup in CreatorCollector.java, 1 changed [rep MA-coop, rep MA-debate, rep SA, rep SA-sameFiles]
- JacksonDatabind-28 deserialize: resolved-correct - class ObjectDeserializer identify 1 changed method(s) [rep MA-coop, rep MA-debate, rep SA, rep SA-sameFiles]
- JacksonDatabind-28 deserialize: ambiguous-same-name - 3 methods named deserialize in JsonNodeDeserializer.java, 1 changed [rep MA-coop, rep MA-debate, rep SA, rep SA-sameFiles]
- JacksonDatabind-57 readValues: near-miss (other file) - method name is faulty in another file [rep SA]
- JacksonDatabind-71 forType: ambiguous-same-name - 2 methods named forType in StdKeyDeserializer.java, 1 changed [rep MA-coop, rep MA-debate, rep SA, rep SA-sameFiles]
- JacksonDatabind-107 _findDeserializer: near-miss (other file) - method name is faulty in another file [rep MA-debate, rep SA]
- Jsoup-49 addChildren: ambiguous-same-name - 2 methods named addChildren in Node.java, 1 changed [rep MA-coop, rep MA-debate, rep SA, rep SA-sameFiles]
- Jsoup-65 process: ambiguous-same-name - 23 methods named process in HtmlTreeBuilderState.java, 2 changed [rep MA-coop, rep MA-debate, rep SA, rep SA-sameFiles]
- JxPath-3 createPath: near-miss (other file) - method name is faulty in another file [rep MA-coop, rep MA-debate, rep SA, rep SA-sameFiles]
- JxPath-9 equal: resolved-correct - parameter types identify 1 changed method(s) [rep MA-debate, rep SA, rep SA-sameFiles]
- JxPath-9 equal: resolved-wrong - parameter types identify method(s) that were not changed [rep MA-debate, rep SA, rep SA-sameFiles]
- JxPath-15 setPosition: near-miss (other file) - method name is faulty in another file [rep SA]
- JxPath-22 getNamespaceURI: resolved-correct - parameter types identify 1 changed method(s) [rep MA-debate, rep SA, rep SA-sameFiles]
- JxPath-22 getNamespaceURI: ambiguous-same-name - 3 methods named getNamespaceURI in DOMNodePointer.java, 1 changed [rep MA-coop, rep MA-debate, rep SA, rep SA-sameFiles]
- Lang-52 escapeJavaStyleString: ambiguous-same-name - 2 methods named escapeJavaStyleString in StringEscapeUtils.java, 1 changed [rep MA-coop, rep MA-debate, rep SA, rep SA-sameFiles]
- Math-74 integrate: near-miss (other file) - method name is faulty in another file [rep MA-coop, rep MA-debate, rep SA, rep SA-sameFiles]
- Math-79 distance: ambiguous-same-name - 2 methods named distance in MathUtils.java, 1 changed [rep MA-debate, rep SA]
- Math-106 parse: near-miss (other file) - method name is faulty in another file [rep MA-coop, rep MA-debate, rep SA]
- Mockito-15 filterCandidate: near-miss (other file) - method name is faulty in another file [rep SA, rep SA-sameFiles]
- Closure-95 defineSlot: ambiguous-same-name - 2 methods named defineSlot in TypedScopeCreator.java, 1 changed [rep MA-coop, rep MA-debate, rep SA, rep SA-sameFiles]
- JacksonDatabind-7 deserialize: near-miss (other file) - method name is faulty in another file [rep MA-coop, rep MA-debate, rep SA, rep SA-sameFiles]
- JacksonDatabind-57 readValues: resolved-wrong - parameter types identify method(s) that were not changed [rep MA-coop, rep MA-debate, rep SA, rep SA-sameFiles]
- JacksonDatabind-81 refineSerializationType: near-miss (other file) - method name is faulty in another file [rep MA-coop, rep SA]
- JacksonDatabind-100 getBinaryValue: near-miss (other file) - method name is faulty in another file [rep MA-coop, rep MA-debate, rep SA, rep SA-sameFiles]
- JxPath-9 equal: ambiguous-same-name - 2 methods named equal in CoreOperationCompare.java, 1 changed [rep MA-coop, rep MA-debate, rep SA, rep SA-sameFiles]
- Closure-89 canCollapseUnannotatedChildNames: near-miss (other file) - method name is faulty in another file [rep SA]
- Closure-102 process: near-miss (other file) - method name is faulty in another file [rep MA-coop, rep SA, rep SA-sameFiles]
- JacksonDatabind-15 findConvertingSerializer: near-miss (other file) - method name is faulty in another file [rep SA]
- JxPath-22 getNamespaceURI: resolved-wrong - 0 parameters identify method(s) that were not changed [rep SA, rep SA-sameFiles]
- Lang-52 escapeJavaStyleString: resolved-correct - parameter types identify 1 changed method(s) [rep MA-coop, rep MA-debate, rep SA]
- Lang-52 escapeJavaStyleString: resolved-wrong - parameter types identify method(s) that were not changed [rep MA-coop, rep MA-debate, rep SA]
- Math-83 getBasicRow: ambiguous-same-name - 2 methods named getBasicRow in SimplexTableau.java, 1 changed [rep MA-coop, rep MA-debate, rep SA]
- JacksonDatabind-28 deserialize: near-miss (other file) - method name is faulty in another file [rep MA-coop, rep MA-debate, rep SA-sameFiles]
- JacksonDatabind-47 refineSerializationType: near-miss (other file) - method name is faulty in another file [rep SA-sameFiles]
- JacksonDatabind-57 readValues: ambiguous-same-name - 12 methods named readValues in ObjectReader.java, 1 changed [rep MA-coop, rep MA-debate, rep SA-sameFiles]
- JacksonXml-5 XmlSerializerProvider: ambiguous-same-name - 3 methods named XmlSerializerProvider in XmlSerializerProvider.java, 1 changed [rep MA-debate, rep SA-sameFiles]
- Closure-41 inferParameterTypes: ambiguous-same-name - 2 methods named inferParameterTypes in FunctionTypeBuilder.java, 1 changed [rep MA-debate, rep SA-sameFiles]
- Jsoup-52 outerHtmlHead: near-miss (other file) - method name is faulty in another file [rep SA-sameFiles]
- Closure-89 canCollapseUnannotatedChildNames: near-miss (inner class given as file) - faulty in GlobalNamespace [rep SA-sameFiles]
- JacksonDatabind-15 serialize: near-miss (other file) - method name is faulty in another file [rep SA-sameFiles]
- JacksonDatabind-112 createContextual: near-miss (other file) - method name is faulty in another file [rep MA-coop, rep MA-debate, rep SA-sameFiles]
- JacksonXml-5 XmlSerializerProvider: resolved-correct - parameter types identify 1 changed method(s) [rep MA-coop, rep MA-debate, rep SA-sameFiles]
- Jsoup-49 addChildren: resolved-correct - parameter types identify 1 changed method(s) [rep MA-debate, rep SA-sameFiles]
- JxPath-22 getNamespaceURI: resolved-wrong - parameter types identify method(s) that were not changed [rep SA-sameFiles]
- Closure-137 visit: ambiguous-same-name - 2 methods named visit in MakeDeclaredNamesUnique.java, 1 changed [rep MA-coop, rep MA-debate]
- Closure-137 visit: near-miss (inner class given as file) - faulty in MakeDeclaredNamesUnique [rep MA-coop]
- JacksonDatabind-12 isCachable: near-miss (other file) - method name is faulty in another file [rep MA-coop, rep MA-debate]
- JacksonDatabind-25 modifyTypeByAnnotation: near-miss (other file) - method name is faulty in another file [rep MA-coop]
- JacksonDatabind-71 forType: resolved-wrong - class StringKD identify method(s) that were not changed [rep MA-coop]
- JacksonXml-5 XmlSerializerProvider: resolved-wrong - parameter types identify method(s) that were not changed [rep MA-coop]
- Math-71 integrate: near-miss (other file) - method name is faulty in another file [rep MA-debate]
Unchecked (the parser could not decide; counted as misses only in the strict score): 0

Strict scoring, main paired comparisons (majority outcome, exact McNemar, Top-1):
- MA-coop vs SA: 2 / 1, p = 1.000
- MA-debate vs SA: 2 / 1, p = 1.000
- MA-coop vs SA-sameFiles: 4 / 1, p = 0.375
- rep MA-coop vs rep SA: 6 / 2, p = 0.289
- rep MA-debate vs rep SA: 9 / 4, p = 0.267

## A3. File recall (bugs per run, mean over runs, for which a read file contains a faulty method)
"as reported" = any file in the answer key (also files with only non-method changes), file-name match; "method files" = only files with a faulty method (the corrected definition); "exact path" = full path.
| configuration | bugs | as reported | method files | exact path | bug-runs that differ |
|---|---|---|---|---|---|
| SA | 51 | 39.0 | 39.0 | 39.0 | 0 |
| SA-sameFiles | 51 | 41.0 | 41.0 | 41.0 | 0 |
| team (files read by the team) | 51 | 41.0 | 41.0 | 41.0 | 0 |
| gpt-oss SA (51) | 51 | 34.0 | 34.0 | 34.0 | 0 |
| gpt-oss team (51) (files read by the team) | 51 | 36.0 | 36.0 | 36.0 | 0 |
| mixed team (files read by the team) | 51 | 41.0 | 41.0 | 41.0 | 0 |
| rep SA | 100 | 67.0 | 66.7 | 66.7 | 1 |
| rep SA-sameFiles | 100 | 72.7 | 71.7 | 71.7 | 3 |
| rep (files read by the team) | 100 | 72.7 | 71.7 | 71.7 | 3 |

## A4. Cost of every configuration (per bug, mean over runs)
List prices: Gemini USD 1.50 / 9.00, gpt-oss USD 0.09 / 0.36 per 1M input / output(+thinking) tokens; EUR = 0.95 x USD (as in the thesis). Relative token cost = (input + r x output/thinking) / same for the single agent, r = 6 (Gemini) or 4 (gpt-oss). "stored answers" = the calls whose answers the results use; "all logged calls" = list-price ESTIMATE of every logged call, including calls of failed bug-runs and gpt-oss re-asks (tokens x attempts). Neither is the real bill (Google Cloud console). MA-hyp = file choice + code reading + hypotheses; MA-coop = + verification; MA-debate = + debate.

### gemini-3.5-flash, 51 hard bugs (thesis: team 3.35, SA-sameFiles 1.45 incl. file choice, SA-budget 3.0)
(single agent = 24,823 input / 7,666 output+thinking tokens per bug)
| configuration | tokens per bug in / out+thinking | relative token cost | EUR per run (stored answers) | EUR per run (all logged calls) |
|---|---|---|---|---|
| SA | 24,823 / 7,666 | 1.00 | 5.15 | 5.15 |
| SA-budget (3 SA runs) | 74,470 / 22,999 | 3.00 | 15.44 | 15.44 |
| SA-sameFiles, method step only (as run) | 26,956 / 6,626 | 0.94 | 4.85 | 4.85 |
| SA-sameFiles + the team's file choice (2 calls) | 37,020 / 10,971 | 1.45 | 7.47 | 7.47 |
| MA-hyp | 39,673 / 14,868 | 1.82 | 9.37 | 9.37 |
| MA-coop | 42,653 / 19,191 | 2.23 | 11.47 | 11.47 |
| MA-debate | 52,287 / 30,804 | 3.35 | 17.23 | 17.23 |
Team cost share by stage (stored answers): files 15%, hyp 39%, coop 12%, debate 33% (files = the two file choices; hyp = code reading + hypotheses; coop = verification)

### gpt-oss-120b, 100 new hard bugs
(single agent = 21,054 input / 2,038 output+thinking tokens per bug)
| configuration | tokens per bug in / out+thinking | relative token cost | EUR per run (stored answers) | EUR per run (all logged calls) |
|---|---|---|---|---|
| SA | 21,054 / 2,038 | 1.00 | 0.25 | 0.25 |
| SA-sameFiles, method step only (as run) | 21,411 / 1,524 | 0.94 | 0.24 | 0.24 |
| SA-sameFiles + the team's file choice (2 calls) | 33,154 / 2,988 | 1.54 | 0.39 | 0.40 |
| MA-hyp | 36,923 / 4,488 | 1.88 | 0.47 | 0.49 |
| MA-coop | 40,156 / 6,396 | 2.25 | 0.56 | 0.58 |
| MA-debate | 52,895 / 13,176 | 3.62 | 0.90 | 0.92 |
Team cost share by stage (stored answers): files 17%, hyp 35%, coop 10%, debate 38% (files = the two file choices; hyp = code reading + hypotheses; coop = verification)

Usage-log check (a log with FEWER lines than stored calls is incomplete; more lines = re-run calls):
- SA_usage_hard_run1: stored calls 102, log lines 102 -> ok
- SA_usage_hard_run2: stored calls 102, log lines 102 -> ok
- SA_usage_hard_run3: stored calls 102, log lines 102 -> ok
- ma_run: stored calls 409, log lines 409 -> ok
- ma_run2: stored calls 403, log lines 403 -> ok
- ma_run3: stored calls 413, log lines 413 -> ok
- SAsame_usage_same_ma_run1: stored calls 51, log lines 51 -> ok
- SAsame_usage_same_ma_run2: stored calls 51, log lines 51 -> ok
- SAsame_usage_same_ma_run3: stored calls 51, log lines 51 -> ok
- SA_usage_ext_gptoss_sa_run1: stored calls 200, log lines 202 -> ok
- SA_usage_ext_gptoss_sa_run2: stored calls 200, log lines 202 -> ok
- SA_usage_ext_gptoss_sa_run3: stored calls 200, log lines 204 -> ok
- ext_gptoss_ma_run1: stored calls 860, log lines 865 -> ok
- ext_gptoss_ma_run2: stored calls 854, log lines 863 -> ok
- ext_gptoss_ma_run3: stored calls 856, log lines 868 -> ok
- SAsame_usage_same_ext_gptoss_run1: stored calls 100, log lines 100 -> ok
- SAsame_usage_same_ext_gptoss_run2: stored calls 100, log lines 100 -> ok
- SAsame_usage_same_ext_gptoss_run3: stored calls 100, log lines 100 -> ok

## A5. Main tables regenerated from the raw outputs (OK = same as the thesis; DIFF = differs)
Top-1 (mean) = averaged over the runs (what the tables report); Top-1 (majority) = share of bugs localized at rank 1 in at least two of three runs. The McNemar tests use this majority outcome per bug (exact binomial); a non-significant test or a CI that contains zero is not evidence that two configurations are equal.

### Table 4.5 - main results on the 51 hard bugs (Cell 15 rules)
| configuration | runs x bugs | Top-1 (mean) | Top-1 (majority) | Top-3 | Top-5 | MRR | file recall as reported | file recall, method files (corrected) | list length |
|---|---|---|---|---|---|---|---|---|---|
| SA | 3 x 51 OK | 52.9% OK | 51.0% | 60.8% OK | 60.8% OK | 0.565 OK | 39.0 OK | 39.0 | 1.75 |
| SA-budget | 1 x 51 OK | 52.9% OK | 52.9% | 74.5% OK | 74.5% OK | 0.624 OK | - | - | 2.57 |
| SA-sameFiles | 3 x 51 OK | 56.2% OK | 54.9% | 64.1% OK | 64.1% OK | 0.598 OK | 41.0 OK | 41.0 | 1.75 |
| MA-hyp | 3 x 51 OK | 56.9% OK | 54.9% | 64.7% OK | 64.7% OK | 0.603 OK | - | - | 1.90 |
| MA-coop | 3 x 51 OK | 56.9% OK | 58.8% | 62.1% OK | 62.1% OK | 0.593 OK | 41.0 OK | 41.0 | 1.50 |
| MA-debate | 3 x 51 OK | 55.6% OK | 58.8% | 64.1% OK | 64.1% OK | 0.592 OK | 41.0 OK | 41.0 | 2.25 |

### Table 4.6 - paired comparisons on the 51 hard bugs (Cell 15 rules and seed; CI on the majority outcome)
| A vs B | bugs | Top-1 A-only / B-only | McNemar p | Top-5 A-only / B-only | McNemar p | MRR A-B | Wilcoxon p | 95% CI Top-1 diff | 95% CI MRR diff | Top-1 mean A / B | Top-1 majority A / B |
|---|---|---|---|---|---|---|---|---|---|---|---|
| MA-coop vs SA | 51 OK | 5 / 1 OK | 0.219 OK | 6 / 5 OK | 1.000 OK | +0.027 OK | 0.696 OK | [+0.0, +17.6] pts OK OK | [-0.042, +0.108] OK OK | 56.9% / 52.9% | 58.8% / 51.0% |
| MA-debate vs SA | 51 OK | 5 / 1 OK | 0.219 OK | 6 / 3 OK | 0.508 OK | +0.026 OK | 0.974 OK | [+0.0, +17.6] pts OK OK | [-0.039, +0.102] OK OK | 55.6% / 52.9% | 58.8% / 51.0% |
| MA-debate vs SA-budget | 51 OK | 5 / 2 OK | 0.453 OK | 3 / 7 OK | 0.344 OK | -0.033 OK | 0.180 OK | [-3.9, +15.7] pts OK OK | [-0.112, +0.056] OK OK | 55.6% / 52.9% | 58.8% / 52.9% |
| MA-coop vs SA-sameFiles | 51 OK | 3 / 1 OK | 0.625 OK | 2 / 2 OK | 1.000 OK | -0.005 OK | 0.399 OK | [-3.9, +11.8] pts OK OK | [-0.059, +0.054] OK OK | 56.9% / 56.2% | 58.8% / 54.9% |
| MA-coop vs MA-hyp | 51 OK | 2 / 0 OK | 0.500 OK | 0 / 0 OK | 1.000 OK | -0.011 OK | 0.397 OK | [+0.0, +9.8] pts OK OK | [-0.038, +0.013] OK OK | 56.9% / 56.9% | 58.8% / 54.9% |
| MA-debate vs MA-coop | 51 OK | 0 / 0 OK | 1.000 OK | 2 / 0 OK | 0.500 OK | -0.001 OK | 0.932 OK | [+0.0, +0.0] pts OK OK | [-0.019, +0.016] OK OK | 55.6% / 56.9% | 58.8% / 58.8% |
| SA-sameFiles vs SA | 51 OK | 5 / 3 OK | 0.727 OK | 4 / 3 OK | 1.000 OK | +0.033 OK | 0.349 OK | [-5.9, +13.7] pts OK DIFF(thesis 15.7) | [-0.036, +0.109] OK OK | 56.2% / 52.9% | 54.9% / 51.0% |

### Gemini team vs single agent: CI of the MEAN-over-runs Top-1 difference (thesis: MA-coop +3.9 pts, [-3.3, +11.8]; the seed of that earlier computation may differ, so +-0.5 pts is expected)
| A vs B | bugs | Top-1 A-only / B-only | McNemar p | Top-5 A-only / B-only | McNemar p | MRR A-B | Wilcoxon p | 95% CI Top-1 diff | 95% CI MRR diff | Top-1 mean A / B | Top-1 majority A / B |
|---|---|---|---|---|---|---|---|---|---|---|---|
| MA-coop vs SA | 51 | 5 / 1 | 0.219 | 6 / 5 | 1.000 | +0.027 | 0.696 | [-3.3, +12.4] pts | - | 56.9% / 52.9% | 58.8% / 51.0% |
| MA-debate vs SA | 51 | 5 / 1 | 0.219 | 6 / 3 | 0.508 | +0.026 | 0.974 | [-4.6, +10.5] pts | - | 55.6% / 52.9% | 58.8% / 51.0% |

### Table 4.13 (+ critic replay, Section 4.14) - two model families on the 51 hard bugs (Cell 34 rules)
| configuration | runs x bugs | Top-1 (mean) | Top-1 (majority) | Top-3 | Top-5 | MRR | file recall as reported | file recall, method files (corrected) | list length |
|---|---|---|---|---|---|---|---|---|---|
| SA | 3 x 51 | 52.9% OK | 51.0% | 60.8% OK | 60.8% OK | 0.565 OK | 39.0 | 39.0 | 1.75 |
| MA-coop | 3 x 51 | 56.9% OK | 58.8% | 62.1% OK | 62.1% OK | 0.594 DIFF(thesis 0.593) | 41.0 | 41.0 | 1.50 |
| MA-debate | 3 x 51 | 55.6% OK | 58.8% | 64.1% OK | 64.1% OK | 0.593 DIFF(thesis 0.592) | 41.0 | 41.0 | 2.25 |
| gpt-oss SA (51) | 1 x 51 OK | 37.3% OK | 37.3% | 51.0% OK | 56.9% OK | 0.445 OK | 34.0 | 34.0 | 3.86 |
| gpt-oss team (51) MA-coop | 1 x 51 OK | 33.3% OK | 33.3% | 51.0% OK | 52.9% OK | 0.410 OK | 36.0 | 36.0 | 4.16 |
| gpt-oss team (51) MA-debate | 1 x 51 OK | 31.4% OK | 31.4% | 47.1% OK | 47.1% OK | 0.386 OK | 36.0 | 36.0 | 3.71 |
| mixed team MA-coop | 1 x 51 OK | 45.1% OK | 45.1% | 58.8% OK | 62.7% OK | 0.525 OK | 41.0 | 41.0 | 4.12 |
| mixed team MA-debate | 1 x 51 OK | 47.1% OK | 47.1% | 64.7% OK | 68.6% OK | 0.559 OK | 41.0 | 41.0 | 3.47 |
| Gemini team run 1 MA-debate | 1 x 51 OK | 56.9% OK | 56.9% | 60.8% | 60.8% OK | 0.585 OK | 42.0 | 42.0 | 2.25 |
| critic replay MA-debate | 1 x 51 OK | 54.9% OK | 54.9% | 62.7% | 62.7% OK | 0.588 OK | - | - | 2.04 |

### Section 4.14 paired tests (Cell 34 rules; one-run configurations: indicative only)
| A vs B | bugs | Top-1 A-only / B-only | McNemar p | Top-5 A-only / B-only | McNemar p | MRR A-B | Wilcoxon p | 95% CI Top-1 diff | 95% CI MRR diff | Top-1 mean A / B | Top-1 majority A / B |
|---|---|---|---|---|---|---|---|---|---|---|---|
| gpt-oss team (51) MA-coop vs gpt-oss SA (51) | 51 OK | 3 / 5 OK | 0.727 OK | 5 / 7 | 0.774 | -0.035 | 0.585 | - | - | 33.3% / 37.3% | 33.3% / 37.3% |
| gpt-oss team (51) MA-debate vs gpt-oss SA (51) | 51 OK | 4 / 7 OK | 0.549 OK | 3 / 8 | 0.227 | -0.059 | 0.293 | - | - | 31.4% / 37.3% | 31.4% / 37.3% |
| MA-debate vs gpt-oss team (51) MA-debate | 51 OK | 16 / 2 OK | 0.001 OK | 14 / 4 | 0.031 | +0.207 | 0.004 | - | - | 55.6% / 31.4% | 58.8% / 31.4% |
| mixed team MA-debate vs gpt-oss team (51) MA-debate | 51 OK | 11 / 3 OK | 0.057 OK | 12 / 1 OK | 0.003 OK | +0.173 | 0.008 | - | - | 47.1% / 31.4% | 47.1% / 31.4% |
| mixed team MA-debate vs SA | 51 OK | 6 / 8 OK | 0.791 OK | 8 / 4 | 0.388 | -0.007 | 0.939 | - | - | 47.1% / 52.9% | 47.1% / 51.0% |
| mixed team MA-debate vs MA-debate | 51 OK | 3 / 9 OK | 0.146 OK | 5 / 4 | 1.000 | -0.034 | 0.493 | - | - | 47.1% / 55.6% | 47.1% / 58.8% |

### Table 4.15 - gpt-oss-120b on 100 new hard bugs (Cell 35 rules)
| configuration | runs x bugs | Top-1 (mean) | Top-1 (majority) | Top-3 | Top-5 | MRR | file recall as reported | file recall, method files (corrected) | list length |
|---|---|---|---|---|---|---|---|---|---|
| rep SA | 3 x 100 OK | 39.0% OK | 38.0% | 53.0% OK | 59.3% OK | 0.468 OK | 67.0 OK | 66.7 | 4.20 OK |
| rep SA-sameFiles | 3 x 100 OK | 41.7% OK | 38.0% | 57.7% OK | 64.0% OK | 0.500 OK | 72.7 OK | 71.7 | 4.05 |
| rep MA-coop | 3 x 100 OK | 43.0% OK | 41.0% | 59.3% OK | 64.0% OK | 0.515 OK | 72.7 OK | 71.7 | 4.29 OK |
| rep MA-debate | 3 x 100 OK | 43.0% OK | 43.0% | 60.0% OK | 63.0% OK | 0.513 OK | 72.7 OK | 71.7 | 3.94 OK |

### Table 4.15 tests - replication (Cell 35 rules and seed; CI on the mean over runs)
| A vs B | bugs | Top-1 A-only / B-only | McNemar p | Top-5 A-only / B-only | McNemar p | MRR A-B | Wilcoxon p | 95% CI Top-1 diff | 95% CI MRR diff | Top-1 mean A / B | Top-1 majority A / B |
|---|---|---|---|---|---|---|---|---|---|---|---|
| rep MA-coop vs rep SA | 100 OK | 6 / 3 OK | 0.508 OK | 6 / 3 OK | 0.508 OK | +0.047 | 0.033 | [-1.0, +9.0] pts OK OK | - | 43.0% / 39.0% | 41.0% / 38.0% |
| rep MA-debate vs rep SA | 100 OK | 11 / 6 OK | 0.332 OK | 5 / 5 OK | 1.000 OK | +0.045 | 0.143 | [-2.0, +10.3] pts OK OK | - | 43.0% / 39.0% | 43.0% / 38.0% |
| rep MA-debate vs rep MA-coop | 100 | 6 / 4 | 0.754 | 1 / 4 | 0.375 | -0.001 | 0.990 | [-5.3, +5.0] pts | - | 43.0% / 43.0% | 43.0% / 41.0% |
| rep SA-sameFiles vs rep SA | 100 OK | 6 / 6 OK | 1.000 OK | 7 / 5 OK | 0.774 OK | +0.032 | 0.082 | [-2.3, +7.7] pts | - | 41.7% / 39.0% | 38.0% / 38.0% |
| rep MA-coop vs rep SA-sameFiles | 100 OK | 7 / 4 OK | 0.549 OK | 7 / 6 | 1.000 | +0.015 | 0.607 | [-3.3, +6.3] pts | - | 43.0% / 41.7% | 41.0% / 38.0% |
| rep MA-debate vs rep SA-sameFiles | 100 OK | 11 / 6 OK | 0.332 OK | 6 / 8 | 0.791 | +0.014 | 0.832 | [-4.7, +7.3] pts | - | 43.0% / 41.7% | 43.0% / 38.0% |

## A6. Debate statistics (Table 4.14 and Section 4.7; Cell 34 rules; all debate rounds)
New alternatives = alternatives of the Critic not already in the ranking it attacked. Taken = in the Verifier's revised ranking. Kept / dropped = after an objection against the current first method.
| Critic / Verifier (runs) | rankings changed | Top-1 gains / losses | new alternatives | correct | correct taken | wrong taken | correct top-1 kept | wrong top-1 dropped |
|---|---|---|---|---|---|---|---|---|
| Gemini / Gemini (3) | 77/153 OK | 1 / 3 OK | 323 OK | 12/323 (4%) OK | 7/12 (58%) OK | 132/311 (42%) OK | 74/79 (94%) OK | 27/73 (37%) OK |
| gpt-oss / gpt-oss (51 bugs) (1) | 43/51 OK | 5 / 6 OK | 222 OK | 8/222 (4%) OK | 4/8 (50%) OK | 95/214 (44%) OK | 22/30 (73%) | 42/60 (70%) |
| Gemini / gpt-oss (mixed) (1) | 46/51 OK | 3 / 2 OK | 89 OK | 8/89 (9%) OK | 7/8 (88%) OK | 49/81 (60%) OK | 11/17 (65%) | 26/32 (81%) |
| gpt-oss / Gemini (replay) (1) | 17/51 OK | 0 / 1 OK | 196 OK | 7/196 (4%) OK | 4/7 (57%) OK | 30/189 (16%) OK | 35/36 (97%) | 6/29 (21%) |
| gpt-oss / gpt-oss (100 new bugs) (3) | 235/300 OK | 21 / 21 OK | 1323 OK | 38/1323 (3%) OK | 22/38 (58%) OK | 404/1285 (31%) OK | 150/206 (73%) | 203/319 (64%) |
(Thesis values without an exact count are not checked here: their percentages are in Table 4.14.)
Before / after the fix: the re-run round 2 is a new random sample (temperature 1.0) and the hosted model may have changed since November, so a difference mixes the effect of the fix with ordinary run-to-run variation.

Summary: 3 value(s) differ from the thesis (search for "DIFF"); incomplete runs excluded: 0; ambiguous / near-miss / unchecked bug-runs: 621 (see A2).
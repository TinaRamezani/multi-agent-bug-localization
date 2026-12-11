# Bug-identity clues vs. no-code localization (Cell 40)
Sanity check (must match the thesis): Gemini no-code Top-5 217/268 (thesis: 217/268 = 81.0%); gpt-oss 400/812 (thesis: 49.3% of 812; on the 268: 166/268, thesis 61.6%)

Bugs with an answer key: 812; with a stored input: 812 (missing inputs: 0)
STRONG identity clue: 199 bugs (main 268: 59); by channel: {'test method name': 154, 'test class name': 16, 'stack trace': 4, 'test code': 35}; WEAK only: 21
For comparison: the external audit (test method name only, 268 bugs) listed 39 bugs.

## Gemini (268 main-study bugs, control run 1): found without code (Top-5), 268 bugs
| method clue | identity clue | bugs | found |
|---|---|---|---|
| yes | yes | 32 | 28/32 (88%) |
| yes | no | 124 | 119/124 (96%) |
| yes | weak only | 1 | 1/1 (100%) |
| no | yes | 27 | 15/27 (56%) |
| no | no | 85 | 55/85 (65%) |
| no | weak only | 0 | - |
- method clue yes: identity vs no identity, Fisher exact OR = 0.29, p = 0.0864 (table found/not found: [[28, 4], [119, 5]])
- method clue NO: identity vs no identity, Fisher exact OR = 0.68, p = 0.494 (table found/not found: [[15, 12], [55, 30]])
- NO method clue, stratified by project (8 projects with both groups): Mantel-Haenszel OR = 0.68, p = 0.455 (controls for project difficulty)

## gpt-oss-120b (812 bugs): found without code (Top-5), 812 bugs
| method clue | identity clue | bugs | found |
|---|---|---|---|
| yes | yes | 97 | 89/97 (92%) |
| yes | no | 291 | 248/291 (85%) |
| yes | weak only | 8 | 3/8 (38%) |
| no | yes | 102 | 13/102 (13%) |
| no | no | 322 | 50/322 (16%) |
| no | weak only | 12 | 1/12 (8%) |
- method clue yes: identity vs no identity, Fisher exact OR = 1.93, p = 0.119 (table found/not found: [[89, 8], [248, 43]])
- method clue NO: identity vs no identity, Fisher exact OR = 0.79, p = 0.632 (table found/not found: [[13, 89], [50, 272]])
- NO method clue, stratified by project (12 projects with both groups): Mantel-Haenszel OR = 0.64, p = 0.265 (controls for project difficulty)

## gpt-oss-120b (same 268 bugs as Gemini): found without code (Top-5), 268 bugs
| method clue | identity clue | bugs | found |
|---|---|---|---|
| yes | yes | 32 | 28/32 (88%) |
| yes | no | 124 | 112/124 (90%) |
| yes | weak only | 1 | 1/1 (100%) |
| no | yes | 27 | 4/27 (15%) |
| no | no | 85 | 22/85 (26%) |
| no | weak only | 0 | - |
- method clue yes: identity vs no identity, Fisher exact OR = 0.75, p = 0.743 (table found/not found: [[28, 4], [112, 12]])
- method clue NO: identity vs no identity, Fisher exact OR = 0.50, p = 0.301 (table found/not found: [[4, 23], [22, 63]])
- NO method clue, stratified by project (8 projects with both groups): Mantel-Haenszel OR = 0.46, p = 0.32 (controls for project difficulty)

## Per project (all bugs with input): bugs / strong identity clue / no method clue and strong identity
| project | bugs | identity | identity & no method clue |
|---|---|---|---|
| Chart | 24 | 7 | 0 |
| Cli | 37 | 13 | 8 |
| Closure | 170 | 54 | 50 |
| Codec | 14 | 6 | 0 |
| Collections | 24 | 11 | 1 |
| Compress | 47 | 13 | 6 |
| Csv | 15 | 1 | 1 |
| Gson | 16 | 1 | 1 |
| JacksonCore | 25 | 2 | 1 |
| JacksonDatabind | 102 | 13 | 10 |
| JacksonXml | 5 | 0 | 0 |
| Jsoup | 86 | 5 | 3 |
| JxPath | 22 | 3 | 3 |
| Lang | 59 | 30 | 5 |
| Math | 104 | 38 | 13 |
| Mockito | 37 | 0 | 0 |
| Time | 25 | 2 | 0 |

## Every matched string (for a MANUAL check of false positives / negatives)
- Chart-1 [test2947660] strong: 2947660 (test method name); weak: -
- Chart-2 [testBug2849731_2] strong: 2849731 | Bug2849731 (test method name); weak: -
- Chart-5 [testBug1955483] strong: 1955483 | Bug1955483 (test method name); weak: -
- Chart-9 [testBug1864222] strong: 1864222 | Bug1864222 (test method name); weak: -
- Chart-17 [testBug1832432] strong: 1832432 | Bug1832432 (test method name); weak: -
- Chart-18 [testBug1835955] strong: 1835955 | Bug1835955 (test method name); weak: -
- Chart-20 [test1808376] strong: 1808376 (test method name); weak: -
- Cli-1 [testCLI13] strong: CLI13 (test class name;test method name); weak: -
- Cli-2 [test] strong: CLI51 (test class name); weak: -
- Cli-14 [testFileValidator] strong: CLI144 (test class name); weak: -
- Cli-15 [testSingleOptionSingleArgument] strong: CLI158 (test class name); weak: -
- Cli-16 [testMultipleChildOptions] strong: CLI123 (test class name); weak: -
- Cli-21 [testNegativeNumber] strong: CLI150 (test class name); weak: -
- Cli-23 [testInfiniteLoop] strong: CLI-162 | CLI162 (stack trace;test class name); weak: -
- Cli-24 [testLongLineChunkingIndentIgnored] strong: CLI162 (test class name); weak: -
- Cli-25 [testLongLineChunkingIndentIgnored] strong: CLI162 (test class name); weak: -
- Cli-33 [testIndentedHeaderAndFooter] strong: CLI-207 (test code); weak: -
- Cli-35 [testExactOptionNameMatch] strong: CLI252 (test class name); weak: -
- Cli-37 [shouldParseShortOptionWithoutValue] strong: CLI265 (test class name); weak: -
- Cli-38 [shouldParseConcatenatedShortOptions] strong: CLI265 (test class name); weak: -
- Closure-8 [testIssue820] strong: Issue820 (test method name); weak: -
- Closure-10 [testIssue821] strong: Issue821 (test method name); weak: -
- Closure-12 [testIssue794b] strong: Issue794 (test method name); weak: -
- Closure-13 [testIssue787] strong: Issue787 (test method name); weak: -
- Closure-14 [testIssue779] strong: Issue779 (test method name); weak: -
- Closure-16 [testIssue772] strong: Issue772 (test method name); weak: -
- Closure-17 [testIssue688] strong: Issue688 (test method name); weak: -
- Closure-27 [testIssue727_1] strong: Issue727 (test method name); weak: -
- Closure-32 [testIssue701] strong: Issue701 (test method name); weak: -
- Closure-33 [testIssue700] strong: Issue700 (test method name); weak: -
- Closure-35 [testIssue669] strong: Issue669 (test method name); weak: -
- Closure-40 [testIssue284] strong: Issue284 (test method name); weak: -
- Closure-44 [testIssue620] strong: Issue620 (test method name); weak: -
- Closure-45 [testIssue618_1] strong: Issue618 (test method name); weak: -
- Closure-48 [testIssue586] strong: Issue586 (test method name); weak: -
- Closure-51 [testIssue582] strong: Issue582 (test method name); weak: -
- Closure-53 [testBug545] strong: Bug545 (test method name); weak: -
- Closure-54 [testIssue537a] strong: Issue537 (test method name); weak: -
- Closure-55 [testIssue538] strong: Issue538 (test method name); weak: -
- Closure-60 [testIssue504] strong: Issue504 (test method name); weak: -
- Closure-68 [testIssue477] strong: Issue477 (test method name); weak: -
- Closure-82 [testIssue301] strong: Issue301 (test method name); weak: -
- Closure-87 [testIssue291] strong: Issue291 (test method name); weak: -
- Closure-88 [testIssue297] strong: Issue297 (test method name); weak: -
- Closure-92 [testProvideInIndependentModules4] strong: bug 261 | code.google.com/p/closure-compiler/issues/detail?id=261 (test code); weak: -
- Closure-102 [testIssue115] strong: Issue115 (test method name); weak: -
- Closure-108 [testIssue1144] strong: Issue1144 (test method name); weak: -
- Closure-112 [testIssue1058] strong: Issue1058 (test method name); weak: -
- Closure-115 [testBug4944818] strong: 4944818 | Bug4944818 (test method name); weak: -
- Closure-116 [testIssue1101a] strong: Issue1101 (test method name); weak: -
- Closure-117 [testIssue1047] strong: Issue1047 (test method name); weak: -
- Closure-120 [testExternalIssue1053] strong: Issue1053 (test method name); weak: -
- Closure-121 [testExternalIssue1053] strong: Issue1053 (test method name); weak: -
- Closure-124 [testIssue1017] strong: Issue1017 (test method name); weak: -
- Closure-125 [testIssue1002] strong: Issue1002 (test method name); weak: -
- Closure-127 [testIssue4177428_return] strong: 4177428 | Issue4177428 (test method name); weak: -
- Closure-128 [testIssue942] strong: Issue942 (test method name); weak: -
- Closure-129 [testIssue937] strong: Issue937 (test method name); weak: -
- Closure-130 [testIssue931] strong: Issue931 (test method name); weak: -
- Closure-132 [testIssue925] strong: Issue925 (test method name); weak: -
- Closure-136 [testIssue2508576_1] strong: 2508576 | Issue2508576 (test method name); weak: -
- Closure-147 [testIssue182a] strong: Issue182 (test method name); weak: -
- Closure-159 [testIssue423] strong: Issue423 (test method name); weak: -
- Closure-161 [testIssue522] strong: Issue522 (test method name); weak: -
- Closure-163 [testIssue600b] strong: Issue600 (test method name); weak: -
- Closure-165 [testIssue725] strong: Issue725 (test method name); weak: -
- Closure-167 [testIssue783] strong: Issue783 (test method name); weak: -
- Closure-168 [testIssue726] strong: Issue726 (test method name); weak: -
- Closure-170 [testVarAssinInsideHookIssue965] strong: Issue965 (test method name); weak: -
- Closure-171 [testIssue1023] strong: Issue1023 (test method name); weak: -
- Closure-172 [testIssue1024] strong: Issue1024 (test method name); weak: -
- Closure-174 [testIssue1103a] strong: Issue1103 (test method name); weak: -
- Closure-175 [testIssue1101a] strong: Issue1101 (test method name); weak: -
- Closure-176 [testIssue1056] strong: Issue1056 (test method name); weak: -
- Codec-4 [testEncoder] strong: Codec13 (test class name); weak: -
- Codec-5 [testCodec98NPE] strong: Codec98 (test method name); weak: -
- Codec-6 [testCodec101] strong: Codec101 (test method name); weak: -
- Codec-8 [testCodec105] strong: Codec105 (test method name); weak: -
- Codec-9 [testCodec112] strong: Codec112 (test method name); weak: -
- Codec-17 [testNewStringNullInput_CODEC229] strong: CODEC229 (test method name); weak: -
- Collections-6 [testCollections261] strong: Collections261 (test method name); weak: -
- Collections-8 [testCollections220] strong: Collections220 (test method name); weak: -
- Collections-9 [testCollections271] strong: Collections271 (test method name); weak: -
- Collections-12 [testCollections271] strong: Collections271 (test method name); weak: -
- Collections-13 [testCollections299] strong: Collections299 (test method name); weak: -
- Collections-15 [testCollections304] strong: Collections304 (test method name); weak: -
- Collections-16 [testCollections307] strong: Collections307 (test method name); weak: -
- Collections-18 [testRetainAllCollections426] strong: Collections426 (test method name); weak: -
- Collections-19 [testSetCollections444] strong: Collections444 (test method name); weak: -
- Collections-20 [testBugCollections447] strong: Collections447 (test method name); weak: -
- Collections-22 [testCOLLECTIONS_474_nullValues] strong: COLLECTIONS_474 (test method name); weak: -
- Compress-7 [testRoundTripNames] strong: COMPRESS-114 (test code); weak: -
- Compress-12 [testCOMPRESS178] strong: COMPRESS-178 | COMPRESS178 (test code;test method name); weak: -
- Compress-17 [testCompress197] strong: COMPRESS-197 | Compress197 (stack trace;test code;test method name); weak: -
- Compress-19 [testExcessDataInZip64ExtraField] strong: COMPRESS-228 (test code); weak: -
- Compress-23 [testCompressedHeaderWithNonDefaultDictionarySize] strong: COMPRESS-256 (test code); weak: -
- Compress-25 [testReadingOfFirstStoredEntry] strong: COMPRESS-264 (test code); weak: -
- Compress-28 [shouldThrowAnExceptionOnTruncatedEntries] strong: COMPRESS-279 (test code); weak: -
- Compress-31 [testCOMPRESS178] strong: COMPRESS-178 | COMPRESS178 (test code;test method name); weak: -
- Compress-35 [testCOMPRESS335] strong: COMPRESS-335 | COMPRESS335 (test code;test method name); weak: -
- Compress-36 [readEntriesOfSize0] strong: COMPRESS-348 (test code); weak: -
- Compress-37 [survivesBlankLinesInPaxHeader] strong: COMPRESS-355 (test code); weak: -
- Compress-38 [survivesPaxHeaderWithNameEndingInSlash] strong: COMPRESS-356 (test code); weak: -
- Compress-42 [isUnixSymlinkIsFalseIfMoreThanOneFlagIsSet] strong: COMPRESS-379 (test code); weak: -
- Csv-5 [testNullRecordSeparatorCsv106] strong: Csv106 (test method name); weak: -
- Gson-18 [testIssue1107] strong: Issue1107 (test method name); weak: -
- JacksonCore-5 [testWonkyNumber173] strong: - (-); weak: 173
- JacksonCore-10 [testIssue207] strong: Issue207 (test method name); weak: -
- JacksonCore-25 [testUnquotedIssue510] strong: Issue510 (test method name); weak: -
- JacksonDatabind-5 [testDisappearingMixins515] strong: - (-); weak: 515
- JacksonDatabind-10 [testIssue705] strong: Issue705 (test method name); weak: -
- JacksonDatabind-11 [testLocalType728] strong: Issue728 (test code); weak: 728
- JacksonDatabind-12 [testCustomMapValueDeser735] strong: - (-); weak: 735
- JacksonDatabind-14 [testIssue744] strong: Issue744 (test method name); weak: -
- JacksonDatabind-15 [testIssue731] strong: Issue731 (test method name); weak: -
- JacksonDatabind-25 [testByteArrayTypeOverride890] strong: - (-); weak: 890
- JacksonDatabind-27 [testInverseExternalId928] strong: - (-); weak: 928
- JacksonDatabind-28 [testIssue941] strong: Issue941 (test method name); weak: -
- JacksonDatabind-30 [testBigDecimal965] strong: - (-); weak: 965
- JacksonDatabind-32 [testNestedUntyped989] strong: - (-); weak: 989
- JacksonDatabind-44 [testIssue1125WithDefault] strong: Issue1125 (test method name); weak: -
- JacksonDatabind-46 [testGenericSignature1195] strong: - (-); weak: 1195
- JacksonDatabind-49 [testIssue1255] strong: Issue1255 (test method name); weak: -
- JacksonDatabind-50 [testObjectIds1261] strong: - (-); weak: 1261
- JacksonDatabind-54 [testEmpty1256] strong: - (-); weak: 1256
- JacksonDatabind-59 [testMapKeyRefinement1384] strong: - (-); weak: 1384
- JacksonDatabind-64 [testIssue1351] strong: Issue1351 (test method name); weak: -
- JacksonDatabind-72 [testIssue1501] strong: Issue1501 (test method name); weak: -
- JacksonDatabind-74 [testWithEmptyStringAsNullObject1533] strong: - (-); weak: 1533
- JacksonDatabind-77 [testIssue1599] strong: Issue1599 (test method name); weak: -
- JacksonDatabind-78 [testIssue1599] strong: Issue1599 (test method name); weak: -
- JacksonDatabind-79 [testIssue1607] strong: Issue1607 (test method name); weak: -
- JacksonDatabind-80 [testBaseTypeId1616] strong: - (-); weak: 1616
- JacksonDatabind-81 [testTypeCoercion1592] strong: - (-); weak: 1592
- JacksonDatabind-82 [testIgnoreGetterNotSetter1595] strong: - (-); weak: 1595
- JacksonDatabind-88 [testNestedTypeCheck1735] strong: - (-); weak: 1735
- JacksonDatabind-90 [testDelegatingArray1804] strong: - (-); weak: 1804
- JacksonDatabind-93 [testJDKTypes1872] strong: - (-); weak: 1872
- JacksonDatabind-101 [testIssue2088UnwrappedFieldsAfterLastCreatorProp] strong: Issue2088 (test method name); weak: -
- JacksonXml-1 [testNestedUnwrappedLists180] strong: - (-); weak: 180
- Jsoup-47 [escapesGtInXmlAttributesButNotInHtml] strong: /issues/528 (test code); weak: -
- Jsoup-66 [testNextElementSiblingAfterClone] strong: /issues/951 (test code); weak: -
- Jsoup-67 [handlesDeepStack] strong: /issues/955 (test code); weak: -
- Jsoup-73 [namespacePreservation] strong: /issues/977 (test code); weak: -
- Jsoup-86 [handlesLTinScript] strong: /issues/1139 (test code); weak: -
- JxPath-20 [testComplexOperationWithVariables] strong: JXPath149 (test class name); weak: -
- JxPath-21 [testMapValueEquality] strong: JXPath151 (test class name); weak: -
- JxPath-22 [testInnerEmptyNamespaceDOM] strong: JXPath154 (test class name); weak: -
- Lang-1 [TestLang747] strong: Lang747 (test method name); weak: -
- Lang-4 [testLang882] strong: Lang882 (test method name); weak: -
- Lang-5 [testLang865] strong: Lang865 (test method name); weak: -
- Lang-7 [testCreateNumber] strong: LANG-521 | LANG-638 | LANG-693 | LANG-822 (test code); weak: -
- Lang-9 [testLANG_832] strong: LANG_832 (test method name); weak: -
- Lang-10 [testLANG_831] strong: LANG_831 (test method name); weak: -
- Lang-11 [testLANG807] strong: LANG807 (test method name); weak: -
- Lang-16 [testCreateNumber] strong: LANG-521 | LANG-638 | LANG-693 (test code); weak: -
- Lang-17 [testLang720] strong: Lang720 (test method name); weak: -
- Lang-21 [testIsSameLocalTime_Cal] strong: LANG-677 (stack trace;test code); weak: -
- Lang-24 [testIsNumber] strong: LANG-521 | LANG-664 (stack trace;test code); weak: -
- Lang-26 [testLang645] strong: Lang645 (test method name); weak: -
- Lang-27 [testCreateNumber] strong: LANG-521 | LANG-638 (test code); weak: -
- Lang-35 [testLANG571] strong: LANG571 (test method name); weak: -
- Lang-36 [testCreateNumber] strong: LANG-521 (test code); weak: -
- Lang-37 [testJira567] strong: - (-); weak: 567
- Lang-38 [testLang538] strong: Lang538 (test method name); weak: -
- Lang-39 [testReplace_StringStringArrayStringArray] strong: LANG-552 (test code); weak: -
- Lang-41 [test_getShortClassName_Class] strong: LANG-535 (test code); weak: -
- Lang-43 [testEscapedQuote_LANG_477] strong: LANG_477 (test method name); weak: -
- Lang-44 [testLang457] strong: Lang457 (test method name); weak: -
- Lang-47 [testLang412Left] strong: Lang412 (test method name); weak: -
- Lang-53 [testRoundLang346] strong: Lang346 (test method name); weak: -
- Lang-54 [testLang328] strong: Lang328 (test method name); weak: -
- Lang-55 [testLang315] strong: Lang315 (test method name); weak: -
- Lang-58 [testLang300] strong: Lang300 (test method name); weak: -
- Lang-59 [testLang299] strong: Lang299 (test method name); weak: -
- Lang-60 [testLang295] strong: Lang295 (test method name); weak: -
- Lang-61 [testIndexOfLang294] strong: Lang294 (test method name); weak: -
- Lang-63 [testJiraLang281] strong: Lang281 (test method name); weak: -
- Lang-65 [testTruncateLang59] strong: Lang59 (test method name); weak: -
- Math-1 [testDigitLimitConstructor] strong: MATH-996 (test code); weak: -
- Math-2 [testMath1021] strong: Math1021 (test method name); weak: -
- Math-6 [testTrivial] strong: MATH-949 (test code); weak: -
- Math-8 [testIssue942] strong: Issue942 (test method name); weak: -
- Math-15 [testMath904] strong: Math904 (test method name); weak: -
- Math-16 [testMath905LargePositive] strong: Math905 (test method name); weak: -
- Math-20 [testMath864] strong: Math864 (test method name); weak: -
- Math-21 [testMath789] strong: Math789 (test method name); weak: -
- Math-24 [testMath855] strong: Math855 (test method name); weak: -
- Math-25 [testMath844] strong: Math844 (test method name); weak: -
- Math-27 [testMath835] strong: MATH-835 | Math835 (test code;test method name); weak: -
- Math-28 [testMath828Cycle] strong: Math828 (test method name); weak: -
- Math-31 [testMath718] strong: Math718 (test method name); weak: -
- Math-32 [testIssue780] strong: Issue780 (test method name); weak: -
- Math-33 [testMath781] strong: Math781 (test method name); weak: -
- Math-40 [testIssue716] strong: Issue716 (test method name); weak: -
- Math-42 [testMath713NegativeVariable] strong: Math713 (test method name); weak: -
- Math-44 [testIssue695] strong: Issue695 (test method name); weak: -
- Math-45 [testMath679] strong: Math679 (test method name); weak: -
- Math-48 [testIssue631] strong: Issue631 (test method name); weak: -
- Math-50 [testIssue631] strong: Issue631 (test method name); weak: -
- Math-51 [testIssue631] strong: Issue631 (test method name); weak: -
- Math-52 [testIssue639] strong: Issue639 (test method name); weak: -
- Math-54 [testIssue567] strong: Issue567 (test method name); weak: -
- Math-58 [testMath519] strong: Math519 (test method name); weak: -
- Math-60 [testExtremeValues] strong: MATH-364 (test code); weak: -
- Math-69 [testPValueNearZero] strong: MATH-371 (test code); weak: -
- Math-70 [testMath369] strong: Math369 (test method name); weak: -
- Math-75 [testPcts] strong: MATH-329 (test code); weak: -
- Math-76 [testMath320A] strong: Math320 (test method name); weak: -
- Math-81 [testMath308] strong: Math308 (test method name); weak: -
- Math-82 [testMath288] strong: Math288 (test method name); weak: -
- Math-83 [testMath286] strong: Math286 (test method name); weak: -
- Math-85 [testMath280] strong: Math280 (test method name); weak: -
- Math-86 [testMath274] strong: Math274 (test method name); weak: -
- Math-88 [testMath272] strong: Math272 (test method name); weak: -
- Math-96 [testMath221] strong: Math221 (test method name); weak: -
- Math-98 [testMath209] strong: Math209 (test method name); weak: -
- Time-17 [testBug3476684_adjustOffset] strong: 3476684 | Bug3476684 (test method name); weak: -
- Time-27 [testBug2495455] strong: 2495455 | Bug2495455 (test method name); weak: -

Notes: exploratory, associational analysis defined after the thesis results (rule fixed before this run). Identity clues and method clues can co-occur; project difficulty confounds the raw comparison (hence the project-stratified test). A visible identifier does not prove that the model recalled the bug report.
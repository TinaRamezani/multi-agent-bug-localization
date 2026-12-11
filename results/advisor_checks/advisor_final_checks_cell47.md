# Final free checks before the thesis text is corrected (Cell 47)
No model calls; only stored files were read. Configurations: SA, MA-coop, MA-debate, MA-debate (fixed r2), gpt-oss team (51) MA-coop, gpt-oss team (51) MA-debate, gpt-oss team (51) MA-debate (fixed r2), mixed team MA-coop, mixed team MA-debate, mixed team MA-debate (fixed r2), gpt-oss SA (51), rep SA, rep MA-coop, rep MA-debate, rep MA-debate (fixed r2)

## C1. Hand check of the matching cases that change a score (resolved-wrong and inner class as file name)
For each case: the real declarations in the buggy source, then every distinct answer of the models in the top five. "types match" compares the written parameter types with the declaration INCLUDING array dimensions; "types match without array dims" means they match only when [] is ignored.

### Closure-10 `mayBeString`
Declarations named `mayBeString` in the buggy source (file: class, parameter types, lines, changed?):
- src/com/google/javascript/jscomp/NodeUtil.java: class NodeUtil; (Node); lines 1411-1413; **not changed**; `boolean mayBeString(Node n)`
- src/com/google/javascript/jscomp/NodeUtil.java: class NodeUtil; (Node, boolean); lines 1415-1421; **CHANGED**; `boolean mayBeString(Node n, boolean recurse)`
Answers of the models (top five) naming this method:
- file `src/com/google/javascript/jscomp/NodeUtil.java`, method `mayBeString` -> no types written [MA-coop ma_run #1; MA-coop ma_run3 #1; MA-debate ma_run #1; MA-debate ma_run3 #1; MA-debate (fixed r2) ma_run #1; MA-debate (fixed r2) ma_run3 #1]
- file `src/com/google/javascript/jscomp/NodeUtil.java`, method `mayBeString(Node, boolean)` -> types match: NodeUtil(Node, boolean) CHANGED [MA-coop ma_run2 #1; MA-debate ma_run2 #1; MA-debate (fixed r2) ma_run2 #1]
- file `NodeUtil.java`, method `mayBeString` -> no types written [gpt-oss team (51) MA-debate gptoss_ma_run1 #1; mixed team MA-coop mixed_ma_run1 #1; mixed team MA-debate mixed_ma_run1 #1; mixed team MA-debate (fixed r2) mixed_ma_run1 #1]
- file `NodeUtil.java`, method `mayBeString(Node n, boolean recurse)` -> types match: NodeUtil(Node, boolean) CHANGED [gpt-oss SA (51) gptoss_sa_run1 #1]

### Time-22 `BasePeriod`
Declarations named `BasePeriod` in the buggy source (file: class, parameter types, lines, changed?):
- src/main/java/org/joda/time/base/BasePeriod.java: class BasePeriod; (int, int, int, int, int, int, int, int, PeriodType); lines 78-85; **not changed**; `BasePeriod(int years, int months, int weeks, int days, int hours, int minutes, int seconds, int millis, PeriodType type)`
- src/main/java/org/joda/time/base/BasePeriod.java: class BasePeriod; (long, long, PeriodType, Chronology); lines 96-102; **not changed**; `BasePeriod(long startInstant, long endInstant, PeriodType type, Chronology chrono)`
- src/main/java/org/joda/time/base/BasePeriod.java: class BasePeriod; (ReadableInstant, ReadableInstant, PeriodType); lines 112-125; **not changed**; `BasePeriod(ReadableInstant startInstant, ReadableInstant endInstant, PeriodType type)`
- src/main/java/org/joda/time/base/BasePeriod.java: class BasePeriod; (ReadablePartial, ReadablePartial, PeriodType); lines 145-175; **not changed**; `BasePeriod(ReadablePartial start, ReadablePartial end, PeriodType type)`
- src/main/java/org/joda/time/base/BasePeriod.java: class BasePeriod; (ReadableInstant, ReadableDuration, PeriodType); lines 184-193; **not changed**; `BasePeriod(ReadableInstant startInstant, ReadableDuration duration, PeriodType type)`
- src/main/java/org/joda/time/base/BasePeriod.java: class BasePeriod; (ReadableDuration, ReadableInstant, PeriodType); lines 202-211; **not changed**; `BasePeriod(ReadableDuration duration, ReadableInstant endInstant, PeriodType type)`
- src/main/java/org/joda/time/base/BasePeriod.java: class BasePeriod; (long); lines 221-224; **CHANGED**; `BasePeriod(long duration)`
- src/main/java/org/joda/time/base/BasePeriod.java: class BasePeriod; (long, PeriodType, Chronology); lines 238-244; **not changed**; `BasePeriod(long duration, PeriodType type, Chronology chrono)`
- src/main/java/org/joda/time/base/BasePeriod.java: class BasePeriod; (Object, PeriodType, Chronology); lines 255-268; **not changed**; `BasePeriod(Object period, PeriodType type, Chronology chrono)`
- src/main/java/org/joda/time/base/BasePeriod.java: class BasePeriod; (int[], PeriodType); lines 277-281; **not changed**; `BasePeriod(int[] values, PeriodType type)`
Answers of the models (top five) naming this method:
- file `BasePeriod.java`, method `BasePeriod` -> no types written [MA-coop ma_run #1; MA-debate ma_run #1; MA-debate (fixed r2) ma_run #1; mixed team MA-debate mixed_ma_run1 #4; mixed team MA-debate (fixed r2) mixed_ma_run1 #4]
- file `org/joda/time/base/BasePeriod.java`, method `BasePeriod` -> no types written [MA-coop ma_run2 #1; MA-debate ma_run2 #1; MA-debate (fixed r2) ma_run2 #1]
- file `BasePeriod.java`, method `BasePeriod(long duration)` -> types match: BasePeriod(long) CHANGED [gpt-oss team (51) MA-coop gptoss_ma_run1 #1; gpt-oss team (51) MA-debate gptoss_ma_run1 #1; gpt-oss team (51) MA-debate (fixed r2) gptoss_ma_run1 #1; mixed team MA-coop mixed_ma_run1 #2; gpt-oss SA (51) gptoss_sa_run1 #1]

### JacksonDatabind-57 `readValues`
Declarations named `readValues` in the buggy source (file: class, parameter types, lines, changed?):
- src/main/java/com/fasterxml/jackson/databind/ObjectMapper.java: class ObjectMapper; (JsonParser, ResolvedType); lines 2186-2190; **not changed**; `<T> MappingIterator<T> readValues(JsonParser p, ResolvedType valueType)`
- src/main/java/com/fasterxml/jackson/databind/ObjectMapper.java: class ObjectMapper; (JsonParser, JavaType); lines 2200-2209; **not changed**; `<T> MappingIterator<T> readValues(JsonParser p, JavaType valueType)`
- src/main/java/com/fasterxml/jackson/databind/ObjectMapper.java: class ObjectMapper; (JsonParser, Class); lines 2220-2224; **not changed**; `<T> MappingIterator<T> readValues(JsonParser p, Class<T> valueType)`
- src/main/java/com/fasterxml/jackson/databind/ObjectMapper.java: class ObjectMapper; (JsonParser, TypeReference); lines 2230-2234; **not changed**; `<T> MappingIterator<T> readValues(JsonParser p, TypeReference<?> valueTypeRef)`
- src/main/java/com/fasterxml/jackson/databind/ObjectReader.java: class ObjectReader; (JsonParser, Class); lines 1028-1030; **not changed**; `<T> Iterator<T> readValues(JsonParser p, Class<T> valueType)`
- src/main/java/com/fasterxml/jackson/databind/ObjectReader.java: class ObjectReader; (JsonParser, TypeReference); lines 1052-1054; **not changed**; `<T> Iterator<T> readValues(JsonParser p, TypeReference<?> valueTypeRef)`
- src/main/java/com/fasterxml/jackson/databind/ObjectReader.java: class ObjectReader; (JsonParser, ResolvedType); lines 1076-1078; **not changed**; `<T> Iterator<T> readValues(JsonParser p, ResolvedType valueType)`
- src/main/java/com/fasterxml/jackson/databind/ObjectReader.java: class ObjectReader; (JsonParser, JavaType); lines 1099-1101; **not changed**; `<T> Iterator<T> readValues(JsonParser p, JavaType valueType)`
- src/main/java/com/fasterxml/jackson/databind/ObjectReader.java: class ObjectReader; (JsonParser); lines 1358-1364; **not changed**; `<T> MappingIterator<T> readValues(JsonParser p)`
- src/main/java/com/fasterxml/jackson/databind/ObjectReader.java: class ObjectReader; (InputStream); lines 1386-1394; **not changed**; `<T> MappingIterator<T> readValues(InputStream src)`
- src/main/java/com/fasterxml/jackson/databind/ObjectReader.java: class ObjectReader; (Reader); lines 1400-1411; **not changed**; `<T> MappingIterator<T> readValues(Reader src)`
- src/main/java/com/fasterxml/jackson/databind/ObjectReader.java: class ObjectReader; (String); lines 1419-1430; **not changed**; `<T> MappingIterator<T> readValues(String json)`
- src/main/java/com/fasterxml/jackson/databind/ObjectReader.java: class ObjectReader; (byte[], int, int); lines 1435-1443; **CHANGED**; `<T> MappingIterator<T> readValues(byte[] src, int offset, int length)`
- src/main/java/com/fasterxml/jackson/databind/ObjectReader.java: class ObjectReader; (byte[]); lines 1448-1451; **not changed**; `<T> MappingIterator<T> readValues(byte[] src)`
- src/main/java/com/fasterxml/jackson/databind/ObjectReader.java: class ObjectReader; (File); lines 1456-1464; **not changed**; `<T> MappingIterator<T> readValues(File src)`
- src/main/java/com/fasterxml/jackson/databind/ObjectReader.java: class ObjectReader; (URL); lines 1471-1479; **not changed**; `<T> MappingIterator<T> readValues(URL src)`
Answers of the models (top five) naming this method:
- file `ObjectMapper.java`, method `readValues` -> no types written [rep SA ext_gptoss_sa_run1 #3]
- file `ObjectReader.java`, method `readValues(InputStream src)` -> types match: ObjectReader(InputStream) not changed [rep SA ext_gptoss_sa_run2 #2; rep SA ext_gptoss_sa_run3 #1]
- file `ObjectReader.java`, method `readValues(Reader src)` -> types match: ObjectReader(Reader) not changed [rep MA-coop ext_gptoss_ma_run1 #2; rep MA-debate ext_gptoss_ma_run1 #3; rep MA-debate (fixed r2) ext_gptoss_ma_run3 #4]
- file `ObjectReader.java`, method `readValues` -> no types written [rep MA-coop ext_gptoss_ma_run2 #1; rep MA-coop ext_gptoss_ma_run3 #3; rep MA-debate ext_gptoss_ma_run2 #1; rep MA-debate ext_gptoss_ma_run3 #1]

### JacksonXml-5 `XmlSerializerProvider`
Declarations named `XmlSerializerProvider` in the buggy source (file: class, parameter types, lines, changed?):
- src/main/java/com/fasterxml/jackson/dataformat/xml/ser/XmlSerializerProvider.java: class XmlSerializerProvider; (XmlRootNameLookup); lines 39-43; **not changed**; `XmlSerializerProvider(XmlRootNameLookup rootNames)`
- src/main/java/com/fasterxml/jackson/dataformat/xml/ser/XmlSerializerProvider.java: class XmlSerializerProvider; (XmlSerializerProvider, SerializationConfig, SerializerFactory); lines 45-50; **not changed**; `XmlSerializerProvider(XmlSerializerProvider src, SerializationConfig config, SerializerFactory f)`
- src/main/java/com/fasterxml/jackson/dataformat/xml/ser/XmlSerializerProvider.java: class XmlSerializerProvider; (XmlSerializerProvider); lines 55-60; **CHANGED**; `XmlSerializerProvider(XmlSerializerProvider src)`
Answers of the models (top five) naming this method:
- file `XmlSerializerProvider.java`, method `XmlSerializerProvider(XmlSerializerProvider src, SerializationConfig config, SerializerFactory f)` -> types match: XmlSerializerProvider(XmlSerializerProvider, SerializationConfig, SerializerFactory) not changed [rep MA-coop ext_gptoss_ma_run3 #1; rep MA-debate (fixed r2) ext_gptoss_ma_run1 #2]
- file `XmlSerializerProvider.java`, method `XmlSerializerProvider(XmlSerializerProvider src)` -> types match: XmlSerializerProvider(XmlSerializerProvider) CHANGED [rep MA-debate ext_gptoss_ma_run1 #1; rep MA-debate ext_gptoss_ma_run2 #1; rep MA-debate (fixed r2) ext_gptoss_ma_run3 #1]
- file `XmlSerializerProvider.java`, method `XmlSerializerProvider` -> no types written [rep MA-debate ext_gptoss_ma_run3 #1]

### JxPath-9 `equal`
Declarations named `equal` in the buggy source (file: class, parameter types, lines, changed?):
- src/java/org/apache/commons/jxpath/ri/compiler/CoreOperationCompare.java: class CoreOperationCompare; (EvalContext, Expression, Expression); lines 55-97; **not changed**; `boolean equal( EvalContext context, Expression left, Expression right)`
- src/java/org/apache/commons/jxpath/ri/compiler/CoreOperationCompare.java: class CoreOperationCompare; (Object, Object); lines 122-151; **CHANGED**; `boolean equal(Object l, Object r)`
Answers of the models (top five) naming this method:
- file `CoreOperationCompare.java`, method `equal(Object, Object)` -> types match: CoreOperationCompare(Object, Object) CHANGED [rep SA ext_gptoss_sa_run1 #1; rep MA-debate ext_gptoss_ma_run1 #1]
- file `CoreOperationCompare.java`, method `equal` -> no types written [rep SA ext_gptoss_sa_run2 #2; rep SA ext_gptoss_sa_run3 #1; rep MA-coop ext_gptoss_ma_run1 #1; rep MA-coop ext_gptoss_ma_run2 #1; rep MA-coop ext_gptoss_ma_run3 #1; rep MA-debate ext_gptoss_ma_run2 #1; rep MA-debate ext_gptoss_ma_run3 #1; rep MA-debate (fixed r2) ext_gptoss_ma_run1 #1 ...]
- file `CoreOperationCompare.java`, method `equal(Object,Object)` -> types match: CoreOperationCompare(Object, Object) CHANGED [rep MA-debate (fixed r2) ext_gptoss_ma_run2 #1]

### JxPath-22 `getNamespaceURI`
Declarations named `getNamespaceURI` in the buggy source (file: class, parameter types, lines, changed?):
- src/java/org/apache/commons/jxpath/ri/model/dom/DOMNodePointer.java: class DOMNodePointer; (); lines 194-196; **not changed**; `String getNamespaceURI()`
- src/java/org/apache/commons/jxpath/ri/model/dom/DOMNodePointer.java: class DOMNodePointer; (String); lines 223-272; **not changed**; `String getNamespaceURI(String prefix)`
- src/java/org/apache/commons/jxpath/ri/model/dom/DOMNodePointer.java: class DOMNodePointer; (Node); lines 672-697; **CHANGED**; `String getNamespaceURI(Node node)`
Answers of the models (top five) naming this method:
- file `DOMNodePointer.java`, method `getNamespaceURI(Node)` -> types match: DOMNodePointer(Node) CHANGED [rep SA ext_gptoss_sa_run1 #2; rep MA-debate ext_gptoss_ma_run3 #1; rep MA-debate (fixed r2) ext_gptoss_ma_run1 #1; rep MA-debate (fixed r2) ext_gptoss_ma_run3 #2]
- file `DOMNodePointer.java`, method `getNamespaceURI` -> no types written [rep SA ext_gptoss_sa_run2 #1; rep MA-coop ext_gptoss_ma_run1 #1; rep MA-coop ext_gptoss_ma_run2 #1; rep MA-coop ext_gptoss_ma_run3 #1; rep MA-debate ext_gptoss_ma_run1 #2; rep MA-debate ext_gptoss_ma_run2 #3; rep MA-debate (fixed r2) ext_gptoss_ma_run2 #3]
- file `DOMNodePointer.java`, method `getNamespaceURI(Node node)` -> types match: DOMNodePointer(Node) CHANGED [rep SA ext_gptoss_sa_run3 #1]

### Lang-52 `escapeJavaStyleString`
Declarations named `escapeJavaStyleString` in the buggy source (file: class, parameter types, lines, changed?):
- src/java/org/apache/commons/lang/StringEscapeUtils.java: class StringEscapeUtils; (String, boolean); lines 148-161; **not changed**; `String escapeJavaStyleString(String str, boolean escapeSingleQuotes)`
- src/java/org/apache/commons/lang/StringEscapeUtils.java: class StringEscapeUtils; (Writer, String, boolean); lines 171-242; **CHANGED**; `void escapeJavaStyleString(Writer out, String str, boolean escapeSingleQuote)`
Answers of the models (top five) naming this method:
- file `StringEscapeUtils.java`, method `escapeJavaStyleString` -> no types written [rep SA ext_gptoss_sa_run1 #1; rep SA ext_gptoss_sa_run2 #1; rep MA-coop ext_gptoss_ma_run3 #1; rep MA-debate (fixed r2) ext_gptoss_ma_run3 #1]
- file `StringEscapeUtils.java`, method `escapeJavaStyleString(Writer out, String str, boolean escapeSingleQuote)` -> types match: StringEscapeUtils(Writer, String, boolean) CHANGED [rep SA ext_gptoss_sa_run3 #1; rep MA-coop ext_gptoss_ma_run2 #1; rep MA-debate ext_gptoss_ma_run2 #1]
- file `StringEscapeUtils.java`, method `escapeJavaStyleString(Writer, String, boolean)` -> types match: StringEscapeUtils(Writer, String, boolean) CHANGED [rep MA-coop ext_gptoss_ma_run1 #1; rep MA-debate ext_gptoss_ma_run1 #1; rep MA-debate (fixed r2) ext_gptoss_ma_run1 #1; rep MA-debate (fixed r2) ext_gptoss_ma_run2 #1]
- file `StringEscapeUtils.java`, method `escapeJavaStyleString (Writer overload)` -> written types (Writer) match no declaration in that file [rep MA-debate ext_gptoss_ma_run3 #1]

### JacksonDatabind-71 `forType`
Declarations named `forType` in the buggy source (file: class, parameter types, lines, changed?):
- src/main/java/com/fasterxml/jackson/databind/deser/std/StdKeyDeserializer.java: class StdKeyDeserializer; (Class); lines 70-116; **CHANGED**; `StdKeyDeserializer forType(Class<?> raw)`
- src/main/java/com/fasterxml/jackson/databind/deser/std/StdKeyDeserializer.java: class StdKeyDeserializer.StringKD; (Class); lines 251-260; **not changed**; `StringKD forType(Class<?> nominalType)`
Answers of the models (top five) naming this method:
- file `StdKeyDeserializer.java`, method `forType` -> no types written [rep SA ext_gptoss_sa_run1 #2; rep SA ext_gptoss_sa_run2 #1; rep SA ext_gptoss_sa_run3 #1; rep MA-coop ext_gptoss_ma_run1 #1; rep MA-coop ext_gptoss_ma_run2 #1; rep MA-coop ext_gptoss_ma_run3 #1; rep MA-debate ext_gptoss_ma_run1 #2; rep MA-debate ext_gptoss_ma_run2 #2 ...]

### Closure-89 `canCollapseUnannotatedChildNames`
Declarations named `canCollapseUnannotatedChildNames` in the buggy source (file: class, parameter types, lines, changed?):
- src/com/google/javascript/jscomp/GlobalNamespace.java: class GlobalNamespace.Name; (); lines 896-925; **CHANGED**; `boolean canCollapseUnannotatedChildNames()`
Answers of the models (top five) naming this method:
- file `src/com/google/javascript/jscomp/CollapseProperties.java`, method `canCollapseUnannotatedChildNames` -> no types written [rep SA ext_gptoss_sa_run3 #5]
- file `GlobalNamespace.java`, method `canCollapseUnannotatedChildNames` -> no types written [rep MA-coop ext_gptoss_ma_run1 #2; rep MA-coop ext_gptoss_ma_run2 #2; rep MA-debate ext_gptoss_ma_run2 #2; rep MA-debate ext_gptoss_ma_run3 #3; rep MA-debate (fixed r2) ext_gptoss_ma_run1 #5; rep MA-debate (fixed r2) ext_gptoss_ma_run2 #3]

### Closure-137 `visit`
Declarations named `visit` in the buggy source (file: class, parameter types, lines, changed?):
- src/com/google/javascript/jscomp/MakeDeclaredNamesUnique.java: class MakeDeclaredNamesUnique; (NodeTraversal, Node, Node); lines 141-166; **not changed**; `void visit(NodeTraversal t, Node n, Node parent)`
- src/com/google/javascript/jscomp/MakeDeclaredNamesUnique.java: class MakeDeclaredNamesUnique.ContextualRenameInverter; (NodeTraversal, Node, Node); lines 285-343; **CHANGED**; `void visit(NodeTraversal t, Node node, Node parent)`
- src/com/google/javascript/jscomp/Normalize.java: class Normalize.PropogateConstantAnnotations; (NodeTraversal, Node, Node); lines 124-153; **not changed**; `void visit(NodeTraversal t, Node n, Node parent)`
- src/com/google/javascript/jscomp/Normalize.java: class Normalize.VerifyConstants; (NodeTraversal, Node, Node); lines 183-230; **not changed**; `void visit(NodeTraversal t, Node n, Node parent)`
- src/com/google/javascript/jscomp/Normalize.java: class Normalize.NormalizeStatements; (NodeTraversal, Node, Node); lines 267-279; **not changed**; `void visit(NodeTraversal t, Node n, Node parent)`
- src/com/google/javascript/jscomp/Normalize.java: class Normalize.ScopeTicklingCallback; (NodeTraversal, Node, Node); lines 559-561; **not changed**; `void visit(NodeTraversal t, Node n, Node parent)`
Answers of the models (top five) naming this method:
- file `MakeDeclaredNamesUnique.java`, method `ContextualRenameInverter.visit` -> no types written [rep SA ext_gptoss_sa_run1 #1; rep MA-coop ext_gptoss_ma_run3 #1; rep MA-debate ext_gptoss_ma_run3 #1; rep MA-debate (fixed r2) ext_gptoss_ma_run3 #1]
- file `src/com/google/javascript/jscomp/MakeDeclaredNamesUnique.java`, method `ContextualRenameInverter.visit` -> no types written [rep SA ext_gptoss_sa_run2 #1; rep SA ext_gptoss_sa_run3 #1]
- file `MakeDeclaredNamesUnique.java`, method `visit` -> no types written [rep MA-coop ext_gptoss_ma_run1 #3; rep MA-coop ext_gptoss_ma_run2 #3; rep MA-debate ext_gptoss_ma_run1 #3; rep MA-debate (fixed r2) ext_gptoss_ma_run2 #3]
- file `ContextualRenameInverter.java`, method `visit` -> no types written [rep MA-coop ext_gptoss_ma_run1 #5]
- file `MakeDeclaredNamesUnique.java`, method `visit (separator‑handling overload)` -> written types (separator‑handling) match no declaration in that file [rep MA-debate ext_gptoss_ma_run2 #2]

## C2. Every analysis that uses MA-debate, original vs FIXED round 2 (original must equal the thesis)

### Section 4.7 (Gemini, per run; thesis: rankings changed 26/23/28, rounds 1.45-1.55, correct up 1/1/2 and down 0/2/2, Top-1 gains 0/1/0 and losses 0/2/1)
| debate | run | rankings changed | rounds per bug | correct moved up | correct moved down | Top-1 gains | Top-1 losses | Top-1 | Top-5 | list length |
|---|---|---|---|---|---|---|---|---|---|---|
| MA-debate | ma_run | 26 | 1.51 | 1 | 0 | 0 | 0 | 29 | 31 | 2.25 |
| MA-debate | ma_run2 | 23 | 1.45 | 1 | 2 | 1 | 2 | 28 | 35 | 2.24 |
| MA-debate | ma_run3 | 28 | 1.55 | 2 | 2 | 0 | 1 | 28 | 32 | 2.31 |
| MA-debate (fixed r2) | ma_run | 26 | 1.51 | 3 | 1 | 1 | 1 | 29 | 31 | 2.18 |
| MA-debate (fixed r2) | ma_run2 | 23 | 1.45 | 1 | 1 | 1 | 1 | 29 | 35 | 2.18 |
| MA-debate (fixed r2) | ma_run3 | 28 | 1.55 | 1 | 4 | 1 | 3 | 27 | 31 | 2.24 |
- MA-debate vs MA-coop (majority): Top-1 0 / 0 (p 1.000), Top-5 2 / 0 (p 0.500)
- MA-debate (fixed r2) vs MA-coop (majority): Top-1 0 / 1 (p 1.000), Top-5 1 / 1 (p 1.000)

### Table 4.8 (thesis MA-debate: same outcome 37, always 25, never 12, unstable 14) and Table 4.9 (thesis MA-debate: always-SA 89% / 96%, never-SA 21% / 23%, unstable-SA 31% / 48%)
| debate | same outcome | always | never | unstable | Top-1 / Top-5 on SA-always | SA-never | SA-unstable |
|---|---|---|---|---|---|---|---|
| MA-debate | 37 | 25 | 12 | 14 | 89% / 96% (n=24) | 21% / 23% (n=13) | 31% / 48% (n=14) |
| MA-debate (fixed r2) | 36 | 25 | 11 | 15 | 90% / 96% (n=24) | 21% / 26% (n=13) | 29% / 43% (n=14) |
Top-1 difference MA-debate minus SA by project (points; thesis: Cli +10, Time +11, Compress +8, Closure +4, Jsoup -7, Chart -17, others 0):
- MA-debate: Chart -17 (n=2), Cli +10 (n=7), Closure +4 (n=18), Compress +8 (n=4), Csv +0 (n=1), Gson +0 (n=3), JacksonCore -0 (n=4), Jsoup -7 (n=5), Lang +0 (n=3), Math +0 (n=1), Time +11 (n=3)
- MA-debate (fixed r2): Chart -17 (n=2), Cli +14 (n=7), Closure +4 (n=18), Compress +17 (n=4), Csv +0 (n=1), Gson -11 (n=3), JacksonCore -0 (n=4), Jsoup -13 (n=5), Lang +0 (n=3), Math +0 (n=1), Time +11 (n=3)

### Table 4.10, 37 bugs unsolved without code in all three runs (37 bugs; thesis MA-debate 46.8 / 57.7 / 0.515; vs SA Top-1 4/1 p .375, Top-5 5/3 p .727; vs SA-budget Top-5 3/6 p .508)
| configuration | Top-1 | Top-5 | MRR | vs SA Top-1 | vs SA Top-5 | vs SA-budget Top-5 |
|---|---|---|---|---|---|---|
| SA | 45.0% | 55.9% | 0.500 | - | - | - |
| SA-budget | 45.9% | 70.3% | 0.568 | - | - | - |
| MA-coop | 49.5% | 55.0% | 0.521 | 4 / 1 (p 0.375) | 5 / 5 (p 1.000) | 3 / 8 (p 0.227) |
| MA-debate | 46.8% | 57.7% | 0.515 | 4 / 1 (p 0.375) | 5 / 3 (p 0.727) | 3 / 6 (p 0.508) |
| MA-debate (fixed r2) | 47.7% | 55.9% | 0.512 | 4 / 2 (p 0.688) | 4 / 4 (p 1.000) | 3 / 8 (p 0.227) |

### 46 bugs without the five pilot bugs (46 bugs; thesis MA-debate 55.1 / 63.8; vs SA Top-1 4/1 p .375; vs SA-budget Top-5 2/6 p .289)
| configuration | Top-1 | Top-5 | MRR | vs SA Top-1 | vs SA Top-5 | vs SA-budget Top-5 |
|---|---|---|---|---|---|---|
| SA | 55.1% | 62.3% | 0.583 | - | - | - |
| SA-budget | 54.3% | 76.1% | 0.638 | - | - | - |
| MA-coop | 56.5% | 61.6% | 0.588 | 4 / 1 (p 0.375) | 5 / 4 (p 1.000) | 2 / 8 (p 0.109) |
| MA-debate | 55.1% | 63.8% | 0.587 | 4 / 1 (p 0.375) | 5 / 2 (p 0.453) | 2 / 6 (p 0.289) |
| MA-debate (fixed r2) | 55.1% | 62.3% | 0.581 | 4 / 2 (p 0.688) | 4 / 3 (p 1.000) | 2 / 8 (p 0.109) |

### Section 4.11 projects, MA-debate minus SA, Top-1 mean over runs (thesis: +2.6 overall, +0.8 macro, leave-one-out +1.5 to +3.6, cluster bootstrap [-2.2, +5.8]; bootstrap: projects resampled, 10,000, seed 12345)
- MA-coop: overall +3.9, macro +2.3, leave-one-out +1.5 to +5.1, cluster bootstrap [-1.8, +10.5]
- MA-debate: overall +2.6, macro +0.8, leave-one-out +1.5 to +3.6, cluster bootstrap [-2.2, +5.8]
- MA-debate (fixed r2): overall +2.6, macro +0.4, leave-one-out +0.8 to +4.3, cluster bootstrap [-4.9, +8.1]

### Table 4.11, SBFL (Ochiai) on 27 bugs (thesis MA-debate 49.4 / 54.3 / 0.516; vs SBFL Top-1 9/2 p .065, Top-5 8/4 p .388; union with Ochiai Top-5 19, Top-1 16)
- MA-coop: Top-1 48.1%, Top-5 53.1%, MRR 0.504; vs SBFL Top-1 9 / 2 (p 0.065), Top-5 8 / 5 (p 0.581); majority alone Top-5 14, Top-1 14; union with Ochiai Top-5 19, Top-1 16
- MA-debate: Top-1 49.4%, Top-5 54.3%, MRR 0.516; vs SBFL Top-1 9 / 2 (p 0.065), Top-5 8 / 4 (p 0.388); majority alone Top-5 15, Top-1 14; union with Ochiai Top-5 19, Top-1 16
- MA-debate (fixed r2): Top-1 49.4%, Top-5 55.6%, MRR 0.521; vs SBFL Top-1 9 / 2 (p 0.065), Top-5 8 / 4 (p 0.388); majority alone Top-5 15, Top-1 14; union with Ochiai Top-5 19, Top-1 16
(The hybrid "MA-debate filled up to five places with Ochiai" (69.1%) needs the Ochiai method lists and is not recomputed here.)

### Table 4.12 agreement (most frequent first method; correct / bugs; thesis MA-debate 3 of 3: 21/30, 2 of 3: 9/15, 1 of 3: 1/6; SA+MA-debate 6 of 6: 17/23, 5 of 6: 7/9, 4 of 6: 1/3, 3 of 6: 1/13, 2 of 6: 1/2, 1 of 6: 0/1)
- MA-debate: 3 of 3: 21/30, 2 of 3: 9/15, 1 of 3: 1/6
- SA + MA-debate: 6 of 6: 17/23, 5 of 6: 7/9, 4 of 6: 1/3, 3 of 6: 1/13, 2 of 6: 1/2, 1 of 6: 0/1
- MA-debate (fixed r2): 3 of 3: 23/34, 2 of 3: 6/13, 1 of 3: 0/4
- SA + MA-debate (fixed r2): 6 of 6: 18/24, 5 of 6: 5/10, 4 of 6: 3/5, 3 of 6: 2/9, 2 of 6: 1/2, 1 of 6: 0/1

### Fig. 4.2 / 4.7 and Table 4.16, rows that depend on the debate (bugs, mean over runs; thesis Gemini: named by any agent 36.7, Critic correct new 5.3, final top 5 32.7, rank 1 28.3; gpt-oss 51: 14 / 24 / 16; mixed: 15 / 35 / 24; replication: 24.3 / 63.0 / 43.0)
| team | named by any agent | Critic proposed a correct new method | final top 5 | rank 1 |
|---|---|---|---|---|
| MA-debate | 36.7 | 4.0 | 32.7 | 28.3 |
| MA-debate (fixed r2) | 36.7 | 4.3 | 32.3 | 28.3 |
| gpt-oss team (51) MA-debate | 31.0 | 7.0 | 24.0 | 16.0 |
| gpt-oss team (51) MA-debate (fixed r2) | 29.0 | 3.0 | 25.0 | 19.0 |
| mixed team MA-debate | 36.0 | 8.0 | 35.0 | 24.0 |
| mixed team MA-debate (fixed r2) | 36.0 | 7.0 | 33.0 | 24.0 |
| rep MA-debate | 69.7 | 12.0 | 63.0 | 43.0 |
| rep MA-debate (fixed r2) | 69.3 | 10.7 | 59.3 | 41.0 |

### Fig. 4.8 per-run Top-1 (bugs) and the pooled sign test of Section 4.15 (thesis: team after the debate 16 gained / 7 lost, p = 0.093)
- SA: hard_run1 27, hard_run2 27, hard_run3 27
- MA-coop: ma_run 29, ma_run2 29, ma_run3 29
- MA-debate: ma_run 29, ma_run2 28, ma_run3 28
- MA-debate (fixed r2): ma_run 29, ma_run2 29, ma_run3 27
- rep SA: ext_gptoss_sa_run1 41, ext_gptoss_sa_run2 37, ext_gptoss_sa_run3 39
- rep MA-coop: ext_gptoss_ma_run1 43, ext_gptoss_ma_run2 43, ext_gptoss_ma_run3 43
- rep MA-debate: ext_gptoss_ma_run1 42, ext_gptoss_ma_run2 42, ext_gptoss_ma_run3 45
- rep MA-debate (fixed r2): ext_gptoss_ma_run1 43, ext_gptoss_ma_run2 43, ext_gptoss_ma_run3 37
- SA-budget: budget 27
- pooled MA-debate + rep MA-debate vs SA: 16 gained / 7 lost, exact sign test p = 0.093
- pooled MA-debate (fixed r2) + rep MA-debate (fixed r2) vs SA: 11 gained / 9 lost, exact sign test p = 0.824
- pooled MA-coop + rep MA-coop vs SA: 11 gained / 4 lost, exact sign test p = 0.118
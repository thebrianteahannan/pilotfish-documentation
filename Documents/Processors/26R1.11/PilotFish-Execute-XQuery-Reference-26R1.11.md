---
title: "PilotFish Execute XQuery Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **executes an XQuery script** against the transaction XML data using the Saxon processor. The query result replaces the transaction stream, with configurable output serialization (XML, JSON, text, HTML, or adaptive).

![At a glance (plain English)](../../_shared/overview-images/overview-execute-xquery.png){ width=95% }

- **Loads** an XQuery script from a configured file path.
- **Executes** against the transaction data stream as the source document.
- **Uses** Saxon `XQueryCompiler` and `XQueryEvaluator`.
- **Supports** XML, JSON, text, HTML, and adaptive output methods.

\newpage

# Purpose

Deep dive into **Execute XQuery** (`XQueryProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-xquery-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.xquery.XQueryProcessor` |
| Type string | `Execute XQuery` |
| Categories | `MISC` |

---

# 1. Conceptual model

```text
Transaction XML + XQuery script file
        |
        v
  Execute XQuery Processor
        |
        +-- compile XQuery
        +-- evaluate against XML source
        +-- serialize to configured output method
        |
        v
  Query result -> setDataStream
```

---

# 2. High-level behavior (`processData`)

1. Read configured **XQuery output** method and **XQuery File** path.
2. Read script file content into string.
3. Compile XQuery via `SaxonUtil.PROCESSOR.newXQueryCompiler().compile()`.
4. Load evaluator, set transaction data stream as XML source.
5. Create `Serializer` with configured output method (xml/json/text/html/adaptive).
6. Run evaluator to serializer.
7. `data.setDataStream(new StringInputStream(output))`.
8. Return `data`.

---

# 3. Configuration reference


## XQuery output

| Property | Value |
|----------|-------|
| **UI label** | XQuery output |
| **Tag** | `output` |
| **Type** | Multiple choice |
| **Default** | xml |
| **Required** | no |

Output serialization method: xml, json, text, html, adaptive.

## XQuery File

| Property | Value |
|----------|-------|
| **UI label** | XQuery File |
| **Tag** | `XQueryFile` |
| **Type** | File |
| **Default** | empty |
| **Required** | yes |

Path to the XQuery script file.


## Inherited AbstractProcessor options

| Tag | Label | Default | Description |
|-----|-------|---------|-------------|
| `ExecuteProcessor` | Conditional Execution | `true` | When false (or expression evaluates false), the processor is skipped entirely. Supports PilotFish enhanced expressions. |

---

# 4. Transaction attributes

None written by this processor.

---

# 5. Known quirks and caveats

**Saxon-dependent** -- uses `SaxonUtil.PROCESSOR`; Saxon must be on the classpath.

**File read each time** -- script file read on every invocation (not cached).

**Output method as QName** -- set via `new QName("method")` on the serializer.

**Static OUTPUT_METHODS list** -- populated in static initializer block.



---

# 6. Operational recommendations

| Goal | Guidance |
|------|----------|
| Complex queries | Use XQuery 3.1 features for advanced XML transformations |
| JSON output | Select `json` output method for REST API response generation |
| Performance | Consider caching compiled XQuery for high-throughput routes |


---

# 7. Source index

| Topic | Path |
|-------|------|
| Execute XQuery | `com/pilotfish/eip/modules/xquery/XQueryProcessor.java` |
| Module JAR | `xcs-modules-xquery-1.0.1.jar` |

*Deep-dive -- Execute XQuery Processor -- 26R1.11 -- August 2026.*

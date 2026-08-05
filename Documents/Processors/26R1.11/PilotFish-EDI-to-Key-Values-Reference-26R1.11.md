---
title: "PilotFish EDI to Key Values Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **converts raw EDI text** into key-value pairs, output as either plain text or structured XML. Each EDI segment element becomes a key (segment + element number) with its value.

![At a glance (plain English)](../../_shared/overview-images/overview-edi-to-key-values.png){ width=95% }

- **Parses** raw EDI using delimiters extracted from the ISA segment.
- **Outputs** plain text (key=value) or XML format.
- **XML mode** uses Saxon push API with optional CDATA wrapping and UUID attributes.
- **Detects** delimiters from ISA positions 3 (element) and 105 (segment).

\newpage

# Purpose

Deep dive into **EDI to Key Values** (`EDIKeyValueProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-transform-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.transform.edi.EDIKeyValueProcessor` |
| Type string | `EDI to Key Values` |
| Categories | `EDI` |

---

# 1. Conceptual model

```text
Raw EDI text
        |
        v
  EDI to Key Values Processor
        |
        +-- parse segments and elements
        +-- plain text -> ISA_01=00\nISA_02=...
        +-- XML        -> <XCSData><edi key="ISA_01">00</edi>...</XCSData>
        |
        v
  Key-value output -> setDataStream
```

---

# 2. High-level behavior (`processData`)

1. Read entire EDI stream into byte array.
2. Extract element delimiter from byte[3], segment delimiter from byte[105].
3. Split EDI into segments by segment delimiter; split each segment by element delimiter.
4. Build list of `EDIKeyValue` objects (segment name, element value, segment number, element number).
5. If **Emit XML** is true: use Saxon push API to build XML with `<edi>` elements,
   optional CDATA wrapping, and optional UUID per element.
6. If **Emit XML** is false: write plain text with configurable separator.
7. Set result as transaction data stream.

---

# 3. Configuration reference


## Key-Value Separator

| Property | Value |
|----------|-------|
| **UI label** | Key-Value Separator |
| **Tag** | `plainTextSeparator` |
| **Type** | String |
| **Default** | = |
| **Required** | no |

Separator between key and value in plain text mode.

## Emit XML

| Property | Value |
|----------|-------|
| **UI label** | Emit XML |
| **Tag** | `emitXML` |
| **Type** | Boolean |
| **Default** | false |
| **Required** | no |

Output XML instead of plain text.

## Wrap values in CDATA for XML

| Property | Value |
|----------|-------|
| **UI label** | Wrap values in CDATA for XML |
| **Tag** | `cdataValues` |
| **Type** | Boolean |
| **Default** | true |
| **Required** | no |

Wrap values in CDATA sections in XML mode.

## Add UUID to XML

| Property | Value |
|----------|-------|
| **UI label** | Add UUID to XML |
| **Tag** | `includeUUID` |
| **Type** | Boolean |
| **Default** | false |
| **Required** | no |

Add a unique UUID attribute to each XML element.


## Inherited AbstractProcessor options

| Tag | Label | Default | Description |
|-----|-------|---------|-------------|
| `ExecuteProcessor` | Conditional Execution | `true` | When false (or expression evaluates false), the processor is skipped entirely. Supports PilotFish enhanced expressions. |

---

# 4. Transaction attributes

None written by this processor.

---

# 5. Known quirks and caveats

**Hardcoded delimiter positions** -- element at byte 3, segment at byte 105 (standard ISA layout).

**Metacharacter escaping** -- segment/element delimiters are regex-escaped for splitting.

**CR/LF filtering** -- segments containing only CR or LF are skipped.

**Saxon push API** -- XML output uses `SaxonUtil.PROCESSOR` for streaming XML generation.



---

# 6. Operational recommendations

| Goal | Guidance |
|------|----------|
| EDI analysis | Use XML mode for downstream XSLT or XPath processing of EDI content |
| Flat file output | Plain text mode useful for simple EDI-to-CSV conversions |
| Traceability | Enable UUID for unique identification of each parsed element |


---

# 7. Source index

| Topic | Path |
|-------|------|
| EDI to Key Values | `com/pilotfish/eip/modules/transform/edi/EDIKeyValueProcessor.java` |
| Module JAR | `xcs-modules-transform-1.0.1.jar` |

*Deep-dive -- EDI to Key Values Processor -- 26R1.11 -- August 2026.*

---
title: "PilotFish AL3 Delimiting Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step takes a fixed-width AL3 file that has no line delimiters and inserts line breaks between records so the data becomes human-readable and processable by downstream AL3 tools.

![At a glance (plain English)](../../_shared/overview-images/overview-al3-delimiting.png){ width=95% }

- **Reads** continuous fixed-width AL3 data.
- **Identifies** record boundaries using record-type codes and lengths.
- **Inserts** line delimiters (CRLF or LF) between records.
- **Supports** lenient mode (uses in-file lengths) or strict mode (requires Data Dictionary).

\newpage

# Purpose

Deep dive into **AL3 Delimiting** (`AL3DelimitingProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-transform-1.0.1.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.transform.al3.AL3DelimitingProcessor` |
| Processor type string | `AL3 Delimiting` |
| Categories | `ACORD, INSURANCE` |

---

# 1. High-level behavior (`processData`)

1. Read the `Lenient` boolean and `Delimiter` choice from configuration.
2. Read input line-by-line (accounts for pre-existing line breaks).
3. For each line, iterate through records by offset:
   a. Extract 4-char record type starting at offset.
   b. Extract 3-char length field at offset+4.
   c. In lenient mode: parse length from file content.
   d. In strict mode: look up record type in Data Dictionary for expected length.
4. Append each record followed by the chosen delimiter.
5. If strict mode and record type not found in dictionary -> EIPException.
6. If lenient mode and length is not numeric -> EIPException.
7. Set transaction data stream to the delimited output.
8. IOException: log error and suppressed exceptions.

---

# 2. Configuration reference

## 3.1 Lenient Parsing

| Property | Value |
|----------|-------|
| **UI label** | Lenient Parsing |
| **Tag** | `Lenient` |
| **Type** | Boolean |
| **Default** | `false` |
| **Tooltip** | If selected, the parsing will be done leniently. This means that the group lengths specified in the file will be prioritized over the group lengths in the Data Dictionary. |

## 3.2 Data Dictionary

| Property | Value |
|----------|-------|
| **UI label** | Data Dictionary |
| **Tag** | `DataDictionary` |
| **Type** | Path |
| **Default** | empty |
| **Required** | yes (when Lenient = false) |
| **Tooltip** | The location of the AL3 Data Dictionary file. This is only used when doing strict parsing. |
| **Visible when** | Lenient = false |

## 3.3 Delimiter

| Property | Value |
|----------|-------|
| **UI label** | (dropdown) |
| **Tag** | `Delimiter` |
| **Type** | Multiple choice |
| **Choices** | `Carriage Return + Newline`, `Newline` |
| **Default** | `Carriage Return + Newline` |
| **Tooltip** | Select the type of delimiter to use to parse the AL3 file |

## 3.4 Inherited AbstractProcessor options

| Tag | Label | Type | Default |
|-----|-------|------|---------|
| `ExecuteProcessor` | Conditional Execution | Boolean | `true` |

---

# 3. Transaction attributes

None written by this processor.

---

# 4. Known quirks and caveats

1. **Record type is first 4 chars** -- non-conforming data will produce incorrect splits.
2. **Length field is chars 5-7** -- must be numeric in lenient mode.
3. **Data Dictionary must match file** -- missing record types in strict mode cause immediate failure.
4. **Pre-existing line breaks** -- input that already has some line breaks is processed line-by-line first.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Unknown AL3 structure | Use lenient mode with in-file lengths |
| Strict validation | Provide matching Data Dictionary file |
| After decompression | Place after AL3 Decompression, before AL3 Transformation |

---

# 6. Source index (this WAR)

| Topic | Path |
|-------|------|
| AL3 Delimiting | `com/pilotfish/eip/modules/transform/al3/AL3DelimitingProcessor.java` |
| Module JAR | `xcs-modules-transform-1.0.1.jar` |

---

*Deep-dive documentation -- AL3 Delimiting Processor -- 26R1.11 -- August 2026.*

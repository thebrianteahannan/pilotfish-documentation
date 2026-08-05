---
title: "PilotFish Record Extension Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Record Extension is a processing step in PilotFish integration routes. It is part of the **eip.war.hs.26R1.11** WAR.

![At a glance (plain English)](../../_shared/overview-images/overview-record-extension.png){ width=95% }

\newpage

# Purpose

Deep dive into **Record Extension** processor in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.3.jar` |
| Implementation class | `com.pilotfish.eip.modules.other.RecordExtenderProcessor` |
| Type string | `Record Extension` |
| Categories | `ENCODING`, `FORMAT_CONVERSION` |

---

# 1. High-level behavior (`processData`)

1. Read delimiter, record type start/end indices, and record lengths table.
2. Replace `\\n` and `\\r` literal escape sequences in delimiter.
3. Read full transaction data into byte array.
4. Split data on delimiter; for each record:
   a. Extract record type from substring `[start-1, end)`.
   b. Match type against the lengths table (case-insensitive).
   c. Pad with spaces to the configured length if record is shorter.
5. Set padded output as the new transaction stream.

---

# 2. Configuration reference

## 2.1 Record Delimiter

| **Tag** | `RECORD_DELIMITER_TAG` | **Default** | `\\n` |

## 2.2 Record Type Start

| **Tag** | `RECORD_LENGTH_START_TAG` | **Default** | `1` (1-indexed) |

## 2.3 Record Type End

| **Tag** | `RECORD_LENGTH_END_TAG` | **Default** | `2` |

## 2.4 Record Lengths

| **Tag** | `RECORD_TABLE_TAG` | **Type** | Table (Record Name / Record Length) |

## 2.5 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 3. Known quirks and caveats

1. **1-indexed start** -- Record Type Start is 1-based; code subtracts 1 internally.
2. **Padding only** -- records longer than target are not truncated.
3. **Case-insensitive match** -- record type matching uses `equalsIgnoreCase`.
4. **Trailing delimiter** -- if data does not end with delimiter, one is appended.

---

# 4. Source index

| Topic | Path |
|-------|------|
| Record Extension Processor | `com/pilotfish/eip/modules/other/RecordExtenderProcessor.java` |

*Deep-dive -- Record Extension Processor -- 26R1.11 -- August 2026.*

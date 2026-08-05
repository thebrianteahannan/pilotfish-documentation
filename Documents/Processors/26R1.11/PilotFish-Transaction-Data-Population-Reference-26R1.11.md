---
title: "PilotFish Transaction Data Population Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Overwrites the existing Transaction Data contents with the specified data.

![At a glance (plain English)](../../_shared/overview-images/overview-transaction-data-population.png){ width=95% }

- **Resolve Transaction Contents value (supports expression resolution).**
- **Read Input Type (Text or Binary).**
- **If Text: create ReaderInputStream from StringReader with configured Encoding.**
- **If Binary: cast contents to byte[] and wrap in ByteArrayInputStream.**

\newpage

# Purpose

Deep dive into **Transaction Data Population** (`TransactionDataPopulationProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.other.TransactionDataPopulationProcessor` |
| Type string | `Transaction Data Population` |
| Categories | `PILOT_FISH, MISC` |

---

# 1. High-level behavior (`processData`)

1. Resolve Transaction Contents value (supports expression resolution).
2. Read Input Type (Text or Binary).
3. If Text: create ReaderInputStream from StringReader with configured Encoding.
4. If Binary: cast contents to byte[] and wrap in ByteArrayInputStream.
5. Set transaction data stream to the new content stream.
6. Return modified transaction.

---

# 2. Configuration reference

## 2.1 Transaction Contents

| Property | Value |
|----------|-------|
| **UI label** | Transaction Contents |
| **Tag** | `Contents` |
| **Type** | String |
| **Default** | `empty` |
| **Nuance** | Text or expression that replaces current transaction data (required) |

## 2.2 Input Type

| Property | Value |
|----------|-------|
| **UI label** | Input Type |
| **Tag** | `InputType` |
| **Type** | Multiple Choice |
| **Default** | `Text` |
| **Nuance** | Text or Binary -- determines how contents are handled |

## 2.3 Encoding

| Property | Value |
|----------|-------|
| **UI label** | Encoding |
| **Tag** | `Encoding` |
| **Type** | String (visible when Text) |
| **Default** | `UTF-8` |
| **Nuance** | Character encoding for text input |

## Inherited AbstractProcessor options

| Property | Value |
|----------|-------|
| **UI label** | Conditional Execution |
| **Tag** | `ExecuteProcessor` |
| **Type** | Boolean (expression-capable) |
| **Default** | `true` |
| **Tab** | Conditional Execution |
| **Nuance** | When false (or expression resolves false), processor is skipped entirely. Supports enhanced expression toggle for complex conditions. |

---

# 3. Transaction attributes

None written.

---

# 4. Known quirks and caveats

1. Binary mode expects the configuration manager to return a byte[] -- primarily for expression-resolved binary content.
2. Text mode uses ReaderInputStream (Apache Commons IO) for proper encoding handling.
3. Previous transaction stream is NOT explicitly closed.
4. Required field: if Contents resolves to null/empty, stream will be empty.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Use case | Inject static or expression-derived content into the transaction |
| Expressions | Use PilotFish expressions (attributes, XPath) in the Contents field |
| Encoding | Match encoding to downstream processor expectations |

---

# 6. Source index

| Topic | Path |
|-------|------|
| Transaction Data Population processor | `com/pilotfish/eip/modules/other/TransactionDataPopulationProcessor.java` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |
| AbstractProcessor | `com/pilotfish/eip/extend/AbstractProcessor.java` |

*Deep-dive -- Transaction Data Population Processor -- 26R1.11 -- August 2026.*
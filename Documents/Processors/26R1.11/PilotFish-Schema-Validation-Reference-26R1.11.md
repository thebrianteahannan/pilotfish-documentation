---
title: "PilotFish Schema Validation Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Schema Validation is a processing step in PilotFish integration routes. It is part of the **eip.war.hs.26R1.11** WAR.

![At a glance (plain English)](../../_shared/overview-images/overview-schema-validation.png){ width=95% }

\newpage

# Purpose

Deep dive into **Schema Validation** processor in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.3.jar` |
| Implementation class | `com.pilotfish.eip.modules.other.SchemaValidationProcessor` |
| Type string | `Schema Validation` |
| Categories | `XML`, `VALIDATION` |

---

# 1. High-level behavior (`processData`)

1. Resolve schema file path; load or retrieve from cache.
2. Copy transaction stream to cache for re-read.
3. Parse cached XML into a DOM `Document` (namespace-aware).
4. Validate document against schema using `Validator` with custom `ErrorHandler`.
5. Build `<ValidationResults>` XML containing source schema, message counts, and per-message details (level, column, line, message).
6. If **Save results to Transaction Data** is true, replace the transaction stream with the validation results XML.
7. Otherwise, store results in attribute `validationResults` and restore the original stream.

---

# 2. Configuration reference

## 2.1 Schema File

| **Tag** | `SchemaFile` | **Type** | File path |
| **Tooltip** | Absolute or relative path to schema file for validation |

## 2.2 Save results to Transaction Data

| **Tag** | `TAG_SET_RESULTS_TO_TX_DATA` | **Default** | `false` |

## 2.3 Cache Schemas

| **Tag** | `CacheSchemas` | **Default** | `false` |
| **Tooltip** | Determines if schemas are cached in memory once loaded |

## 2.4 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 3. Transaction attributes

| Attribute key | Direction | Type |
|---------------|-----------|------|
| `validationResults` | Written | `String` (XML) |

---

# 4. Known quirks and caveats

1. **Schema cache is static** -- shared across all instances; stale schemas require server restart.
2. **Custom resource resolver** -- resolves imported/included schemas relative to parent schema directory.
3. **Non-fatal errors collected** -- validation does not throw on errors; all are collected and reported.
4. **Stream replacement** -- when saving to transaction data, the original XML is lost.

---

# 5. Source index

| Topic | Path |
|-------|------|
| Schema Validation | `com/pilotfish/eip/modules/other/SchemaValidationProcessor.java` |

*Deep-dive -- Schema Validation Processor -- 26R1.11 -- August 2026.*

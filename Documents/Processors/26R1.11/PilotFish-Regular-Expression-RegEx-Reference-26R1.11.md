---
title: "PilotFish Regular Expression (RegEx) Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Regular Expression (RegEx) is a processing step in PilotFish integration routes. It is part of the **eip.war.hs.26R1.11** WAR.

![At a glance (plain English)](../../_shared/overview-images/overview-regular-expression-regex.png){ width=95% }

\newpage

# Purpose

Deep dive into **Regular Expression (RegEx)** processor in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.3.jar` |
| Implementation class | `com.pilotfish.eip.modules.other.RegExProcessor` |
| Type string | `Regular Expression (RegEx)` |

---

# 1. High-level behavior (`processData`)

1. Read encoding setting and regex table.
2. Convert transaction stream to byte array, then to String using configured encoding.
3. For each table row, apply `String.replaceAll(regex, replacement)` in order.
4. Post-process: if option is "Replace all \\n with newlines", replace literal `\\n` sequences with actual newline characters using a custom `replaceAll` method (works right-to-left).
5. Convert result back to bytes and set as transaction stream.

---

# 2. Configuration reference

## 2.1 Use System Default Encoding

| **Tag** | `UseDefaultEncoding` | **Default** | `false` |

## 2.2 Encoding

| **Tag** | `Encoding` | **Default** | `UTF-8` | **Visible when** | UseDefaultEncoding = false |

## 2.3 Terms and Replacements

| **Tag** | `REGEX_TABLE_TAG` | **Type** | Table (RegEx / Replacement) |

Supports expression resolution in table values via `convertInputToMetaObject(string, data)`.

## 2.4 Post Regex Operation

| **Tag** | `PostProcessOptions` | **Choices** | `None`, `Replace all \\n with newlines` | **Default** | `Replace all \\n with newlines` |

## 2.5 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 3. Known quirks and caveats

1. **Order matters** -- replacements are applied sequentially; earlier replacements affect later ones.
2. **Java regex** -- uses `String.replaceAll()` which takes Java regex syntax.
3. **Post-process default** -- the `Replace all \\n with newlines` post-process is the default.
4. **Test button** -- UI includes a "Test RegEx" button for in-console testing.
5. **Right-to-left replacement** -- custom `replaceAll` method processes from end to start.

---

# 4. Source index

| Topic | Path |
|-------|------|
| RegEx Processor | `com/pilotfish/eip/modules/other/RegExProcessor.java` |

*Deep-dive -- Regular Expression (RegEx) Processor -- 26R1.11 -- August 2026.*

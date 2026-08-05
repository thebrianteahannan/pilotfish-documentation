---
title: "PilotFish XML Normalization Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Attempts to normalize a non-compliant XML document.

![At a glance (plain English)](../../_shared/overview-images/overview-xml-normalization.png){ width=95% }

- **Read entire stream into byte array (cloneAndCloseFileInputStream).**
- **Convert to String.**
- **If encoding is UTF-8: apply hardcoded regex replacements:**
- **- Smart quotes -> straight quotes**

\newpage

# Purpose

Deep dive into **XML Normalization** (`XMLNormalizationProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.other.XMLNormalizationProcessor` |
| Type string | `XML Normalization` |
| Categories | `XML` |

---

# 1. High-level behavior (`processData`)

1. Read entire stream into byte array (cloneAndCloseFileInputStream).
2. Convert to String.
3. If encoding is UTF-8: apply hardcoded regex replacements:
   - Smart quotes -> straight quotes
   - Smart apostrophes -> straight apostrophe
   - En/em dashes -> hyphen
   - Non-ASCII -> space
4. Walk the document character-by-character, tracking tag structure.
5. Escape unescaped special characters (<, >, &, ', ") found outside proper tag context.
6. Perform accumulated replacements via reverse-index StringBuilder.
7. Replace transaction stream with normalized bytes.

---

# 2. Configuration reference

## 2.1 XML Encoding Type

| Property | Value |
|----------|-------|
| **UI label** | XML Encoding Type |
| **Tag** | `XMLEncoding` |
| **Type** | String |
| **Default** | `UTF-8` |
| **Nuance** | Output XML character encoding (only UTF-8 currently fully supported) |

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

1. Only UTF-8 encoding triggers the normalization logic.
2. Uses complex character-by-character state machine to detect tag boundaries.
3. Smart quote/dash replacement is hardcoded (Unicode ranges).
4. Non-ASCII characters are replaced with spaces.
5. Does NOT parse XML -- works on raw string, may produce unexpected results on edge cases.
6. Inner classes XMLHeaderTag, XMLClosingTag, ProcessingInternalTags, ReplaceClose handle tag detection.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Use case | Clean up non-compliant XML from legacy systems before parsing |
| Limitations | Not a full XML parser -- may not handle all malformed documents |
| Pre-processing | Use before XML parsers that reject malformed input |

---

# 6. Source index

| Topic | Path |
|-------|------|
| XML Normalization processor | `com/pilotfish/eip/modules/other/XMLNormalizationProcessor.java` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |
| AbstractProcessor | `com/pilotfish/eip/extend/AbstractProcessor.java` |

*Deep-dive -- XML Normalization Processor -- 26R1.11 -- August 2026.*
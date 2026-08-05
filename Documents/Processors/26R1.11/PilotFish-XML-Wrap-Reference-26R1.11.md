---
title: "PilotFish XML Wrap Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Wraps incoming data to defined XML tags and CDATA if needed.

![At a glance (plain English)](../../_shared/overview-images/overview-xml-wrap.png){ width=95% }

- **Read transaction stream as UTF-8 string.**
- **Build output: <{tag}>{content}</{tag}>.**
- **If Use CDATA=true: wrap content with <![CDATA[ ... ]]>.**
- **Replace transaction stream with wrapped string.**

\newpage

# Purpose

Deep dive into **XML Wrap** (`XMLWrapProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.other.XMLWrapProcessor` |
| Type string | `XML Wrap` |
| Categories | `XML` |

---

# 1. High-level behavior (`processData`)

1. Read transaction stream as UTF-8 string.
2. Build output: <{tag}>{content}</{tag}>.
3. If Use CDATA=true: wrap content with <![CDATA[ ... ]]>.
4. Replace transaction stream with wrapped string.
5. Close original input stream in finally block.

---

# 2. Configuration reference

## 2.1 Root Element Name

| Property | Value |
|----------|-------|
| **UI label** | Root Element Name |
| **Tag** | `ROOT_ELEMENT_NAME_TAG` |
| **Type** | String |
| **Default** | `XCSData` |
| **Nuance** | Name of the wrapping XML element (without brackets) -- required |

## 2.2 Use CDATA

| Property | Value |
|----------|-------|
| **UI label** | Use CDATA |
| **Tag** | `USE_CDATA_TAG` |
| **Type** | Boolean |
| **Default** | `false` |
| **Nuance** | Wrap content in CDATA section |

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

1. Input is read as UTF-8 regardless of actual encoding.
2. No XML declaration is added -- output starts with the root element.
3. If input contains the CDATA end sequence ']]>', CDATA wrapping will produce invalid XML.
4. Root element name supports expression resolution.
5. Original input stream is closed even on error (finally block).

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Use case | Wrap non-XML content (text, CSV, etc.) in an XML envelope for downstream processing |
| CDATA | Enable CDATA for content that may contain XML special characters |
| Nested XML | For XML content, leave CDATA off to produce valid nested XML |

---

# 6. Source index

| Topic | Path |
|-------|------|
| XML Wrap processor | `com/pilotfish/eip/modules/other/XMLWrapProcessor.java` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |
| AbstractProcessor | `com/pilotfish/eip/extend/AbstractProcessor.java` |

*Deep-dive -- XML Wrap Processor -- 26R1.11 -- August 2026.*
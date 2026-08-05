---
title: "PilotFish XPath Value Retrieval Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Replaces transaction with a literal element value given an XPath expression (text-based).

![At a glance (plain English)](../../_shared/overview-images/overview-xpath-value-retrieval.png){ width=95% }

- **Check XPath1Compatibility mode.**
- **If XPath 2.0 mode (default):**
- **a. Create SaxonXPathEvaluator with encoding options.**
- **b. Add namespaces from Namespaces table.**

\newpage

# Purpose

Deep dive into **XPath Value Retrieval** (`XPathValueProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.other.XPathValueProcessor` |
| Type string | `XPath Value Retrieval` |
| Categories | `XPATH` |

---

# 1. High-level behavior (`processData`)

1. Check XPath1Compatibility mode.
2. If XPath 2.0 mode (default):
   a. Create SaxonXPathEvaluator with encoding options.
   b. Add namespaces from Namespaces table.
   c. If Treat as XML: evaluate and serialize result to cache stream.
   d. Else: evaluate to string, wrap in StringInputStream.
3. If XPath 1.0 compatibility mode:
   a. Parse with DOMParser (Xerces).
   b. Create Jaxen DOMXPath with deprecated Namespace.
   c. Select nodes.
   d. If Treat as XML: transform single node to cache.
   e. Else: build string from all matching node children.
4. Replace transaction stream with result.

---

# 2. Configuration reference

## 2.1 XPath Expression

| Property | Value |
|----------|-------|
| **UI label** | XPath Expression |
| **Tag** | `ForkingXPath` |
| **Type** | String |
| **Default** | `empty` |
| **Nuance** | The XPath expression to evaluate (required) |

## 2.2 Treat as XML

| Property | Value |
|----------|-------|
| **UI label** | Treat as XML |
| **Tag** | `TreatAsXML` |
| **Type** | Boolean |
| **Default** | `false` |
| **Nuance** | Return matched node as XML vs. literal text value |

## 2.3 Override Encoding

| Property | Value |
|----------|-------|
| **UI label** | Override Encoding |
| **Tag** | `OverrideCharEncoding` |
| **Type** | Boolean |
| **Default** | `false (default varies)` |
| **Nuance** | Override source XML encoding in output |

## 2.4 Character Encoding

| Property | Value |
|----------|-------|
| **UI label** | Character Encoding |
| **Tag** | `CharEncoding` |
| **Type** | String (visible when Override=true) |
| **Default** | `UTF-8` |
| **Nuance** | Output character encoding |

## 2.5 Namespaces

| Property | Value |
|----------|-------|
| **UI label** | Namespaces |
| **Tag** | `Namespaces` |
| **Type** | Table (Prefix, URI) |
| **Default** | `empty` |
| **Nuance** | Namespace prefix/URI definitions (XPath 2.0 mode) |

## 2.6 Namespace (deprecated)

| Property | Value |
|----------|-------|
| **UI label** | Namespace (deprecated) |
| **Tag** | `Namespace` |
| **Type** | String |
| **Default** | `empty` |
| **Nuance** | Single namespace URI for XPath 1.0 mode |

## 2.7 Restrict to XPath 1.0

| Property | Value |
|----------|-------|
| **UI label** | Restrict to XPath 1.0 |
| **Tag** | `XPath1Compatibility` |
| **Type** | Boolean |
| **Default** | `false` |
| **Nuance** | Use legacy Jaxen XPath 1.0 engine |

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

1. Default mode uses Saxon for XPath 2.0+ support.
2. XPath 1.0 mode uses Jaxen with 'default' prefix for the single namespace.
3. Treat as XML in XPath 1.0 mode requires exactly one matching node.
4. Empty XPath expression throws EIPException immediately.
5. Character encoding override affects the output XML declaration.
6. Compatibility tab houses the XPath 1.0 restriction option.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| XPath 2.0 | Prefer default mode for richer XPath expression support |
| Single values | Leave Treat as XML=false for extracting text values |
| Subtrees | Enable Treat as XML to extract XML fragments from larger documents |

---

# 6. Source index

| Topic | Path |
|-------|------|
| XPath Value Retrieval processor | `com/pilotfish/eip/modules/other/XPathValueProcessor.java` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |
| AbstractProcessor | `com/pilotfish/eip/extend/AbstractProcessor.java` |

*Deep-dive -- XPath Value Retrieval Processor -- 26R1.11 -- August 2026.*
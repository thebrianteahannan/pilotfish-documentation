---
title: "PilotFish XPath (Un)Escaping Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Retrieves a node from an XPath expression and either converts all its child nodes into an escaped string or unescapes its text content into child nodes.

![At a glance (plain English)](../../_shared/overview-images/overview-xpath-unescaping.png){ width=95% }

- **Parse transaction as XML DOM.**
- **Compile XPath expression (with namespace support from Namespaces table).**
- **Evaluate XPath to get matching NodeList.**
- **For each matching node:**

\newpage

# Purpose

Deep dive into **XPath (Un)Escaping** (`XPathEscapingProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.other.XPathEscapingProcessor` |
| Type string | `XPath (Un)Escaping` |
| Categories | `XPATH` |

---

# 1. High-level behavior (`processData`)

1. Parse transaction as XML DOM.
2. Compile XPath expression (with namespace support from Namespaces table).
3. Evaluate XPath to get matching NodeList.
4. For each matching node:
   a. ESCAPE mode: serialize all child nodes to string -> set as text content (clears children).
   b. UNESCAPE mode: get text content -> parse as XML (wrapped in <Wrapper>) -> import child nodes back.
5. Serialize modified document to EIP cache.
6. Replace transaction stream.

---

# 2. Configuration reference

## 2.1 XPath

| Property | Value |
|----------|-------|
| **UI label** | XPath |
| **Tag** | `XPath` |
| **Type** | String |
| **Default** | `empty` |
| **Nuance** | XPath expression to target (required) |

## 2.2 Direction

| Property | Value |
|----------|-------|
| **UI label** | Direction |
| **Tag** | `Direction` |
| **Type** | Multiple Choice |
| **Default** | `Escape` |
| **Nuance** | Escape or Unescape |

## 2.3 Namespaces

| Property | Value |
|----------|-------|
| **UI label** | Namespaces |
| **Tag** | `Namespaces` |
| **Type** | Table (Prefix, URI) |
| **Default** | `empty` |
| **Nuance** | Namespace prefix/URI mappings for XPath |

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

1. Unescape wraps content in <Wrapper> for parsing -- XML declaration in escaped content is converted to comment.
2. Escape mode serializes child nodes including all descendants.
3. Namespace-aware document parsing is always enabled.
4. XPath must match element nodes (not attributes or text nodes).
5. DOMUtil.nodeToString used for serialization -- output format may vary.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Use case - Escape | Convert XML subtree to escaped string for embedding in another element |
| Use case - Unescape | Restore previously escaped XML content back to proper DOM nodes |
| Namespaces | Define all namespace prefixes used in the XPath expression |

---

# 6. Source index

| Topic | Path |
|-------|------|
| XPath (Un)Escaping processor | `com/pilotfish/eip/modules/other/XPathEscapingProcessor.java` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |
| AbstractProcessor | `com/pilotfish/eip/extend/AbstractProcessor.java` |

*Deep-dive -- XPath (Un)Escaping Processor -- 26R1.11 -- August 2026.*
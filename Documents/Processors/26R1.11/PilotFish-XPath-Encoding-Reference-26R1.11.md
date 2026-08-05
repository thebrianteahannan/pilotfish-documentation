---
title: "PilotFish XPath Encoding Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Encodes or decodes XPath expression contents.

![At a glance (plain English)](../../_shared/overview-images/overview-xpath-encoding.png){ width=95% }

- **Parse transaction as namespace-aware XML DOM.**
- **Split XPath Expressions by comma into individual expressions.**
- **Build namespace context from Namespaces table.**
- **For each XPath expression:**

\newpage

# Purpose

Deep dive into **XPath Encoding** (`XPathEncodingProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.other.XPathEncodingProcessor` |
| Type string | `XPath Encoding` |
| Categories | `XPATH` |

---

# 1. High-level behavior (`processData`)

1. Parse transaction as namespace-aware XML DOM.
2. Split XPath Expressions by comma into individual expressions.
3. Build namespace context from Namespaces table.
4. For each XPath expression:
   a. Compile and evaluate to NodeList.
   b. For each node:
      - ENCODE: serialize children to string, apply method (Base64/Escaping/CData), set as text.
      - DECODE: get text content, reverse method, parse as XML, import nodes.
5. Serialize modified document to EIP cache.
6. Replace transaction stream.

---

# 2. Configuration reference

## 2.1 XPath Expressions

| Property | Value |
|----------|-------|
| **UI label** | XPath Expressions |
| **Tag** | `XPathExpressions` |
| **Type** | List (comma-separated) |
| **Default** | `/*[1]` |
| **Nuance** | XPath expressions to encode/decode |

## 2.2 Namespaces

| Property | Value |
|----------|-------|
| **UI label** | Namespaces |
| **Tag** | `Namespaces` |
| **Type** | Table (Prefix, URI) |
| **Default** | `empty` |
| **Nuance** | Namespace prefix/URI mappings |

## 2.3 Encoding Direction

| Property | Value |
|----------|-------|
| **UI label** | Encoding Direction |
| **Tag** | `EncodingDirection` |
| **Type** | Multiple Choice |
| **Default** | `Encode` |
| **Nuance** | Encode or Decode |

## 2.4 Encoding Method

| Property | Value |
|----------|-------|
| **UI label** | Encoding Method |
| **Tag** | `EncodingMethod` |
| **Type** | Multiple Choice |
| **Default** | `Base64` |
| **Nuance** | Base64, Escaping, or CData |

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

1. Multiple XPath expressions are comma-separated in a single field.
2. Base64 encoding/decoding uses PilotFish Base64Utils.
3. CData encoding wraps with <![CDATA[...]]> as text -- may not produce valid XML if nested.
4. Escaping mode uses XML entity escaping (via text content setting).
5. Decode wraps in <Wrapper> element for re-parsing.
6. XML declaration in decoded content is converted to XML comment.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Base64 | Use for binary data embedded in XML elements |
| Escaping | Use for XML content that must be stored as escaped text |
| Multiple paths | Separate XPath expressions with commas to process multiple nodes |

---

# 6. Source index

| Topic | Path |
|-------|------|
| XPath Encoding processor | `com/pilotfish/eip/modules/other/XPathEncodingProcessor.java` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |
| AbstractProcessor | `com/pilotfish/eip/extend/AbstractProcessor.java` |

*Deep-dive -- XPath Encoding Processor -- 26R1.11 -- August 2026.*
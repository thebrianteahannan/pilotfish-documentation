---
title: "PilotFish XPath Insertion Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Inserts transaction attributes as text nodes into specified XPath locations.

![At a glance (plain English)](../../_shared/overview-images/overview-xpath-insertion.png){ width=95% }

- **Evaluate XPath Expressions table to get matching node list.**
- **For each (node, attributeName) pair:**
- **a. Determine scope (Transaction or Process).**
- **b. Retrieve attribute value from transaction attributes or process instance.**

\newpage

# Purpose

Deep dive into **XPath Insertion** (`XPathInsertionProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.other.XPathInsertionProcessor` |
| Type string | `XPath Insertion` |
| Categories | `XPATH, ATTRIBUTES` |

---

# 1. High-level behavior (`processData`)

1. Evaluate XPath Expressions table to get matching node list.
2. For each (node, attributeName) pair:
   a. Determine scope (Transaction or Process).
   b. Retrieve attribute value from transaction attributes or process instance.
   c. If attribute not found: throw EIPException.
   d. Create <data id="{name}">{value}</data> element.
   e. Append as child of the matched XPath node.
3. Serialize modified document to output.
4. Replace transaction stream.

---

# 2. Configuration reference

## 2.1 Attribute Scope

| Property | Value |
|----------|-------|
| **UI label** | Attribute Scope |
| **Tag** | `AttributeScope` |
| **Type** | Multiple Choice |
| **Default** | `Transaction` |
| **Nuance** | Transaction or Process scope for attribute lookup |

## 2.2 XPath Expressions

| Property | Value |
|----------|-------|
| **UI label** | XPath Expressions |
| **Tag** | `XPathExpressions` |
| **Type** | Table (Attribute, XPath) |
| **Default** | `empty` |
| **Nuance** | Maps attribute names to XPath insertion points |

## 2.3 Namespaces

| Property | Value |
|----------|-------|
| **UI label** | Namespaces |
| **Tag** | `Namespaces` |
| **Type** | Table (Prefix, URI) |
| **Default** | `empty` |
| **Nuance** | Namespace definitions for XPath |

## 2.4 Namespace (deprecated)

| Property | Value |
|----------|-------|
| **UI label** | Namespace (deprecated) |
| **Tag** | `Namespace` |
| **Type** | String |
| **Default** | `empty` |
| **Nuance** | Legacy single namespace field |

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

Reads transaction or process attributes specified in the table.

---

# 4. Known quirks and caveats

1. Inserted elements are always named 'data' with 'id' attribute -- not configurable.
2. If no XPath matches, a warning is logged but no exception is thrown.
3. Process scope requires com.pilotfish.eip.process.ProcessInstanceId attribute to be set.
4. Missing attribute throws EIPException -- ensure attributes exist upstream.
5. Deprecated Namespace field maintained for backward compatibility.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Use case | Enrich XML documents with runtime attribute values |
| Process scope | Use with Process Orchestration for cross-route data sharing |
| XPath targeting | Ensure XPath resolves to element nodes (not text or attribute nodes) |

---

# 6. Source index

| Topic | Path |
|-------|------|
| XPath Insertion processor | `com/pilotfish/eip/modules/other/XPathInsertionProcessor.java` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |
| AbstractProcessor | `com/pilotfish/eip/extend/AbstractProcessor.java` |

*Deep-dive -- XPath Insertion Processor -- 26R1.11 -- August 2026.*
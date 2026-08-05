---
title: "PilotFish Attributes to XML Content Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **injects all transaction attributes into the XML document body** as an `<Attributes>` element at a specified XPath location -- each attribute becomes an `<Attribute name="...">value</Attribute>` child.

![At a glance (plain English)](../../_shared/overview-images/overview-attributes-to-xml-content.png){ width=95% }

- **Parses** the transaction body as XML.
- **Evaluates** a target XPath to locate the insertion point.
- **Appends** `<Attributes>` containing all transaction attributes.
- **Serializes** the modified DOM back to the transaction stream.

\newpage

# Purpose

Deep dive into **Attributes to XML Content** (`AttributesToXMLProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.other.AttributesToXMLProcessor` |
| Processor type string | `Attributes to XML Content` |
| Categories | `ATTRIBUTES, XML` |

---

# 1. High-level behavior (`processData`)

1. Parse transaction data as namespace-aware XML DOM.
2. Read Namespaces table and build SimpleNamespaceContext.
3. Compile Target XPath expression with namespace context.
4. Evaluate XPath to find target Node.
5. Create `<Attributes>` element.
6. For each attribute in transaction:
   a. Create `<Attribute name="...">` element.
   b. Set text content to `String.valueOf(attributeValue)`.
   c. Append to Attributes element.
7. Append Attributes element to target node.
8. Serialize modified DOM to cache via Transformer.
9. Set transaction data stream to serialized result.
10. EIPExceptions thrown on parse, XPath compile, evaluate, or serialize failures.

---

# 2. Configuration reference

## 3.1 Target XPath

| Property | Value |
|----------|-------|
| **UI label** | Target XPath |
| **Tag** | `TargetPath` |
| **Type** | String |
| **Default** | `/*[1]` |
| **Required** | yes |
| **Tooltip** | Target XPath to place <Attributes> in |

## 3.2 Namespaces

| Property | Value |
|----------|-------|
| **UI label** | Namespaces |
| **Tag** | `Namespaces` |
| **Type** | Table (Prefix, URI) |
| **Default** | empty |
| **Tooltip** | The namespaces and their prefixes used by the XPath expression |

## 3.3 Inherited AbstractProcessor options

| Tag | Label | Type | Default |
|-----|-------|------|---------|
| `ExecuteProcessor` | Conditional Execution | Boolean | `true` |

---

# 3. Transaction attributes

Reads all attributes; does not write new ones.

---

# 4. Known quirks and caveats

1. **All attributes included** -- every transaction attribute is serialized (no filtering).
2. **Default XPath `/*[1]`** -- appends to document root element.
3. **Namespace-aware** -- XPath must use declared prefixes for namespaced docs.
4. **Attribute values stringified** -- complex objects become toString() representation.
5. **Existing Attributes element** -- no deduplication; a second run adds another block.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Audit trail | Embed route metadata into outbound XML |
| Debugging | Inspect all attributes at a point in the route |
| Selective export | Use Attribute Removal first to limit what is embedded |

---

# 6. Source index (this WAR)

| Topic | Path |
|-------|------|
| Attributes to XML Content | `com/pilotfish/eip/modules/other/AttributesToXMLProcessor.java` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |

---

*Deep-dive documentation -- Attributes to XML Content Processor -- 26R1.11 -- August 2026.*

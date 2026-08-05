---
title: "PilotFish Namespace XML Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **removes XML namespace prefixes** from elements and attributes, simplifying namespace-heavy XML for downstream processing. You can remove namespaces from just the root element or recursively from all elements.

![At a glance (plain English)](../../_shared/overview-images/overview-namespace-xml.png){ width=95% }

- **Strips** `xmlns:*` declarations from element attributes.
- **Removes** namespace prefixes from element and attribute names (e.g. `soap:Envelope` -> `Envelope`).
- **Optionally** recurses into all child elements.
- **Serializes** the cleaned XML back to the data stream.

\newpage

# Purpose

Deep dive into **Namespace XML** (`NamespaceOutputProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.7.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.other.NamespaceOutputProcessor` |
| Type string | `Namespace XML` |
| Help ID | `console.processor.namespace_XML` |
| Categories | `XML`, `ATTRIBUTES` |

---

# 1. High-level behavior (`processData`)

1. Parse XML from `data.getDataStream()` via `DocumentBuilder`.
2. Get document root element.
3. If root tag equals `"DataStream"` -> throw `EIPException` (invalid root).
4. Call `removeNamespacesFromElement(root, emptyList, removeAll)`:
   - Find `xmlns:*` attributes -> remove them from element.
   - Collect namespace prefixes.
   - Call `removeNSPrefix(element, namespaces)`:
     - For each prefix: if element name contains `prefix:`, create new element without prefix, clone children.
     - Remove prefix from attribute names similarly.
   - If **Remove all namespaces** = true: recurse into child elements.
5. Transform cleaned DOM to EIP cache via `Transformer`.
6. `data.setDataStream(cache.getInputStream())`.

---

# 2. Configuration reference

## 2.1 Remove all namespaces

| Property | Value |
|----------|-------|
| **Tag** | `RemoveAllNamespaces` |
| **Type** | Boolean |
| **Default** | `false` |

When `false`, only the root element's namespaces and prefixes are removed. When `true`, all descendant elements are processed recursively.

## 2.2 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 3. Transaction attributes

None written by this processor.

---

# 4. Known quirks and caveats

1. **Root = "DataStream" rejected** -- throws an exception if the root tag is `DataStream` (likely a guard against non-XML input).
2. **Non-namespace-aware parser** -- uses `DocumentBuilderFactory` without `setNamespaceAware(true)`; namespace handling is manual string-based.
3. **Element replacement** -- creates new elements without prefixes and replaces in the DOM tree via `parentNode.replaceChild`.
4. **Attribute renaming** -- removes prefixed attributes and adds unprefixed versions.
5. **Recursive only when enabled** -- `RemoveAllNamespaces=false` only strips the root element.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| SOAP simplification | Remove SOAP namespace prefixes before XSLT transformation |
| General cleanup | Set RemoveAllNamespaces=true for fully prefix-free XML |
| Testing | Verify output structure; some XPaths may break without prefixes |

---

# 6. Source index

| Topic | Path |
|-------|------|
| Namespace XML processor | `com/pilotfish/eip/modules/other/NamespaceOutputProcessor.java` |

*Deep-dive -- Namespace XML Processor -- 26R1.11 -- August 2026.*

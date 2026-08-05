---
title: "PilotFish Attribute Concatenation Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **builds an XML document** from transaction attribute values, wrapping each specified attribute in a named tag inside an `<XCSData>` root element -- replacing the transaction body.

![At a glance (plain English)](../../_shared/overview-images/overview-attribute-concatenation.png){ width=95% }

- **Reads** specified attribute values from the transaction.
- **Wraps** each value in a configured XML tag name.
- **Produces** `<XCSData><TagName>value</TagName>...</XCSData>` output.
- **Replaces** the transaction data stream with the constructed XML.

\newpage

# Purpose

Deep dive into **Attribute Concatenation** (`AttributeConcatenationProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.other.AttributeConcatenationProcessor` |
| Processor type string | `Attribute Concatenation` |
| Categories | `ATTRIBUTES, PILOT_FISH` |

---

# 1. High-level behavior (`processData`)

1. Create StringBuilder starting with `<XCSData>`.
2. Iterate the Tags table (Tag Name -> Attribute Name pairs).
3. For each pair:
   a. Get attribute value via `data.getAttributes().getAttribute(attributeName)`.
   b. Strip XML declaration (`<?...?>`) from value if present.
   c. Wrap in `<TagName>value</TagName>`.
4. Close with `</XCSData>`.
5. Set transaction data stream to the built XML bytes.
6. On exception -> wrap in EIPException.

---

# 2. Configuration reference

## 3.1 Namespace

| Property | Value |
|----------|-------|
| **UI label** | Namespace |
| **Tag** | `Namespace` |
| **Type** | String |
| **Default** | empty |
| **Tooltip** | The namespace for the document that is to be evaluated. |

## 3.2 Tags

| Property | Value |
|----------|-------|
| **UI label** | Tags |
| **Tag** | `Tags` |
| **Type** | Table (Tag Name, Attribute Name) |
| **Default** | empty |
| **Tooltip** | A table of tag names and corresponding attribute values |

## 3.3 Inherited AbstractProcessor options

| Tag | Label | Type | Default |
|-----|-------|------|---------|
| `ExecuteProcessor` | Conditional Execution | Boolean | `true` |

---

# 3. Transaction attributes

None written. Reads attributes specified in the Tags table.

---

# 4. Known quirks and caveats

1. **Replaces data stream** -- original transaction body is discarded.
2. **XML declaration stripped** -- removes `<?xml ...?>` from attribute values before wrapping.
3. **Null attributes** -- stored as string "null" in output.
4. **No namespace use** -- Namespace config exists but is not used in processData.
5. **No XML escaping** -- attribute values are inserted raw (may produce invalid XML if they contain `<` or `&`).

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Compose from attributes | Map attributes collected earlier into a single XML document |
| Safe XML | Ensure attribute values are pre-escaped or use XSLT instead |
| Downstream transform | Feed output to XSLT processor for final formatting |

---

# 6. Source index (this WAR)

| Topic | Path |
|-------|------|
| Attribute Concatenation | `com/pilotfish/eip/modules/other/AttributeConcatenationProcessor.java` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |

---

*Deep-dive documentation -- Attribute Concatenation Processor -- 26R1.11 -- August 2026.*

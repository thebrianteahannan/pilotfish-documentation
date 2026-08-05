---
title: "PilotFish Attribute Assertion Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **validates that required transaction attributes exist** (and optionally have specific values) and that the document is valid XML -- throwing an error if any assertion fails.

![At a glance (plain English)](../../_shared/overview-images/overview-attribute-assertion.png){ width=95% }

- **Checks** that named attributes exist on the transaction.
- **Validates** attribute values match expected values if specified.
- **Optionally verifies** the transaction body parses as valid XML.
- **Throws** EIPException on any assertion failure.

\newpage

# Purpose

Deep dive into **Attribute Assertion** (`AttributeAssertionProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.other.AttributeAssertionProcessor` |
| Processor type string | `Attribute Assertion` |
| Categories | `ATTRIBUTES, PILOT_FISH` |

---

# 1. High-level behavior (`processData`)

1. If `DocumentIsXML` is true:
   a. Read transaction bytes.
   b. Parse with DOMParser.
   c. On parse failure -> throw EIPException ("Document failed assertion").
   d. Restore bytes to stream.
2. Iterate RequiredAttributes table:
   a. For each pair (name, value):
   b. If attribute does not exist -> throw EIPException.
   c. If value = `{non-empty}` and attribute toString() is empty -> throw.
   d. If value is non-empty and attribute does not equal value -> throw.
3. Return data unchanged.

---

# 2. Configuration reference

## 3.1 Required Attributes

| Property | Value |
|----------|-------|
| **UI label** | Required Attributes |
| **Tag** | `RequiredAttributes` |
| **Type** | Table (Attribute, Value) |
| **Default** | empty |
| **Tooltip** | A table of the attributes which are required. Values may be blank to indicate that they must only exist. |

**Value column semantics:**
- Empty: attribute must exist (any value including empty)
- `{non-empty}`: attribute must exist AND have non-zero-length string
- Any other value: attribute must exist AND equal this value exactly

## 3.2 Document must be XML

| Property | Value |
|----------|-------|
| **UI label** | Document must be XML |
| **Tag** | `DocumentIsXML` |
| **Type** | Boolean |
| **Default** | `false` |
| **Tooltip** | Ensures that the document parses as valid XML. |

## 3.3 Inherited AbstractProcessor options

| Tag | Label | Type | Default |
|-----|-------|------|---------|
| `ExecuteProcessor` | Conditional Execution | Boolean | `true` |

---

# 3. Transaction attributes

None written. Reads attributes for validation only.

---

# 4. Known quirks and caveats

1. **{non-empty} is a magic value** -- literal string triggers length check.
2. **XML validation reads full stream** -- copies bytes to validate, then restores.
3. **DOMParser used** -- full DOM parse (heavyweight for large docs).
4. **Assertion order** -- XML check runs first, then attributes in table order.
5. **Error messages include attribute name** -- useful for debugging.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Input validation | Place early in processor chain |
| Required fields | Use {non-empty} for fields that must have content |
| Schema validation | For complex XML validation, prefer Schema Validation processor |

---

# 6. Source index (this WAR)

| Topic | Path |
|-------|------|
| Attribute Assertion | `com/pilotfish/eip/modules/other/AttributeAssertionProcessor.java` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |

---

*Deep-dive documentation -- Attribute Assertion Processor -- 26R1.11 -- August 2026.*

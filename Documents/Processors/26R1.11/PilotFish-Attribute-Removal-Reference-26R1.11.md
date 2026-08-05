---
title: "PilotFish Attribute Removal Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **removes specified transaction attributes** (and/or global attributes) from the transaction -- useful for cleanup, security, or preventing attribute leakage between routes.

![At a glance (plain English)](../../_shared/overview-images/overview-attribute-removal.png){ width=95% }

- **Deletes** named transaction-level attributes.
- **Deletes** named global attributes by bucket and key.
- **Does not modify** the transaction data stream.
- **Useful** for security cleanup before transport.

\newpage

# Purpose

Deep dive into **Attribute Removal** (`AttributeRemovalProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.other.AttributeRemovalProcessor` |
| Processor type string | `Attribute Removal` |
| Categories | `ATTRIBUTES, PILOT_FISH` |

---

# 1. High-level behavior (`processData`)

1. Read TargetAttributes table from config.
2. For each row, call `data.getAttributes().removeAttribute(name)`.
3. Read GlobalAttributes table from config.
4. For each row, call `TransactionAttributes.removeGlobalAttribute(bucket, attributeName)`.
5. Return data unchanged.

---

# 2. Configuration reference

## 3.1 Transaction Attributes

| Property | Value |
|----------|-------|
| **UI label** | Transaction Attributes |
| **Tag** | `TargetAttributes` |
| **Type** | Table (Attribute, Comments) |
| **Default** | empty |
| **Tooltip** | A table of the attributes which are to be removed. |

## 3.2 Global Attributes

| Property | Value |
|----------|-------|
| **UI label** | Global Attributes |
| **Tag** | `GlobalAttributes` |
| **Type** | Table (Bucket, Attribute) |
| **Default** | empty |
| **Tooltip** | A table of the global attributes which are to be removed. |

## 3.3 Inherited AbstractProcessor options

| Tag | Label | Type | Default |
|-----|-------|------|---------|
| `ExecuteProcessor` | Conditional Execution | Boolean | `true` |

---

# 3. Transaction attributes

Removes attributes; does not write new ones.

---

# 4. Known quirks and caveats

1. **Silent on missing** -- removing a non-existent attribute does not error.
2. **Comments column** -- the Value column in Transaction Attributes table is for documentation only.
3. **Global removal is static** -- affects all transactions sharing the global bucket.
4. **No data stream change** -- body passes through unmodified.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Security | Remove sensitive attributes before external transport |
| Cleanup | Strip internal-only attributes after they are consumed |
| Global state | Use cautiously -- global removal affects other routes |

---

# 6. Source index (this WAR)

| Topic | Path |
|-------|------|
| Attribute Removal | `com/pilotfish/eip/modules/other/AttributeRemovalProcessor.java` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |

---

*Deep-dive documentation -- Attribute Removal Processor -- 26R1.11 -- August 2026.*

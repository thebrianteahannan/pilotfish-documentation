---
title: "PilotFish Properties to Attributes Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Properties to Attributes is a processing step in PilotFish integration routes. It is part of the **eip.war.hs.26R1.11** WAR.

![At a glance (plain English)](../../_shared/overview-images/overview-properties-to-attributes.png){ width=95% }

\newpage

# Purpose

Deep dive into **Properties to Attributes** processor in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.3.jar` |
| Implementation class | `com.pilotfish.eip.modules.other.PropertiesToAttributesProcessor` |
| Type string | `Properties to Attributes` |

---

# 1. High-level behavior (`processData`)

1. Resolve the **Property File** path via `manager.getFile()`.
2. Load with `java.util.Properties.load(FileReader)`.
3. For each key in the properties file, set a transaction attribute: `prefix + "." + key` = value.
4. Return `data` unchanged (stream not modified).

---

# 2. Configuration reference

## 2.1 Property File

| Property | Value |
|----------|-------|
| **Tag** | `PropertyFile` |
| **Type** | Path |
| **Tooltip** | The file path to the properties file to load |

## 2.2 Attribute Prefix

| Property | Value |
|----------|-------|
| **Tag** | `AttributePrefix` |
| **Type** | String |
| **Default** | `com.pilotfish.properties` |
| **Tooltip** | The prefix for created transaction attributes |

## 2.3 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 3. Transaction attributes

| Attribute key | Type | Notes |
|---------------|------|-------|
| `{prefix}.{propertyKey}` | `String` | One attribute per property entry |

---

# 4. Known quirks and caveats

1. **All values as strings** -- `String.valueOf()` is used for both keys and values.
2. **File required** -- throws `EIPException` if file cannot be loaded.
3. **Stream unchanged** -- transaction data passes through.

---

# 5. Source index

| Topic | Path |
|-------|------|
| Properties to Attributes | `com/pilotfish/eip/modules/other/PropertiesToAttributesProcessor.java` |

*Deep-dive -- Properties to Attributes Processor -- 26R1.11 -- August 2026.*

---
title: "PilotFish Static Attribute Map Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Static Attribute Map is a processing step in PilotFish integration routes. It is part of the **eip.war.hs.26R1.11** WAR.

![At a glance (plain English)](../../_shared/overview-images/overview-static-attribute-map.png){ width=95% }

\newpage

# Purpose

Deep dive into **Static Attribute Map** processor in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-internal-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.internal.StaticAttributeMapProcessor` |
| Type string | `Static Attribute Map` |
| Categories | `ATTRIBUTES` |

---

# 1. High-level behavior (`processData`)

1. Resolve **Key Name** and **Attribute Name** with expression parsing.
2. If **Mode** is Store (trigger = true): read the attribute value from the transaction and put it into the static map under the key.
3. If **Mode** is Retrieve (trigger = false): get the value from the static map, set it as the transaction attribute, and remove it from the map.

---

# 2. Configuration reference

## 2.1 Key Name

| **Tag** | `SAM_KEY_VALUE_TAG` | **Default** | empty |

## 2.2 Attribute Name

| **Tag** | `SAM_ATTRIBUTE_VALUE_TAG` | **Default** | `com.pilotfish.eip.synchronousResponseTicket` |

## 2.3 Mode

| **Tag** | `SAM_MODE_TRIGGER_TAG` | **Type** | Trigger (Store / Retrieve) | **Default** | Store |

## 2.4 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 3. Known quirks and caveats

1. **Static map** -- `MAPPED_ATTRIBUTES` is a static `TreeMap`; shared across all routes and transactions.
2. **Remove on retrieve** -- value is removed from the map after retrieval (one-time use).
3. **No thread safety** -- the static map is not synchronized.
4. **Expression support** -- key and attribute names support `getParsedStringValue`.

---

# 4. Source index

| Topic | Path |
|-------|------|
| Static Attribute Map | `com/pilotfish/eip/modules/internal/StaticAttributeMapProcessor.java` |

*Deep-dive -- Static Attribute Map Processor -- 26R1.11 -- August 2026.*

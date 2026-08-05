---
title: "PilotFish Store Attribute Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Store Attribute is a processing step in PilotFish integration routes. It is part of the **eip.war.hs.26R1.11** WAR.

![At a glance (plain English)](../../_shared/overview-images/overview-store-attribute.png){ width=95% }

\newpage

# Purpose

Deep dive into **Store Attribute** processor in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.3.jar` |
| Implementation class | `com.pilotfish.eip.modules.other.StoreAttributeProcessor` |
| Type string | `Store Attribute` |

---

# 1. High-level behavior (`processData`)

1. If **Memory->Attribute** is true (retrieve mode):
   a. Acquire read lock.
   b. Check if key exists in static map and timeout has not expired (0 = no timeout).
   c. If valid, set the stored value as a transaction attribute.
   d. Also set the **Attribute Default Value** as the attribute (fallback).
2. If storing (**Attribute->Memory** mode):
   a. Acquire write lock.
   b. Read the attribute value from the transaction.
   c. Store it in the static map with the current timestamp.

---

# 2. Configuration reference

## 2.1 Attribute Name

| **Tag** | `ATTRIBUTE_NAME` | **Default** | `com.pilotfish.eip.modules.StoreAttributeProcessor.ATTR_NAME` |

## 2.2 Attribute Default Value

| **Tag** | `ATTRIBUTE_VALUE` | **Default** | `DefaultValue` |

## 2.3 Attribute->Memory

| **Tag** | `ATTR_2_MEM` | **Default** | `true` |

## 2.4 Memory->Attribute

| **Tag** | `MEM_2_ATTR` | **Default** | `true` |

## 2.5 Timeout (seconds)

| **Tag** | `TIMEOUT` | **Default** | `0` (forever) |

## 2.6 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 3. Known quirks and caveats

1. **Both flags true by default** -- both store and retrieve are enabled simultaneously, which may overwrite.
2. **ReentrantReadWriteLock** -- properly thread-safe unlike Static Attribute Map.
3. **Timeout** -- 0 means no expiration; measured in seconds from storage time.
4. **Static map** -- `attrMap` is shared across all routes (JVM-wide).
5. **Default always set** -- in retrieve mode, the default value is always set as the attribute regardless of map lookup.

---

# 4. Source index

| Topic | Path |
|-------|------|
| Store Attribute Processor | `com/pilotfish/eip/modules/other/StoreAttributeProcessor.java` |

*Deep-dive -- Store Attribute Processor -- 26R1.11 -- August 2026.*

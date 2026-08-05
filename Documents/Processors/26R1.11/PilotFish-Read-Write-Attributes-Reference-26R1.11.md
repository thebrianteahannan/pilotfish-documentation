---
title: "PilotFish Read/Write Attributes Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Read/Write Attributes is a processing step in PilotFish integration routes. It is part of the **eip.war.hs.26R1.11** WAR.

![At a glance (plain English)](../../_shared/overview-images/overview-read-write-attributes.png){ width=95% }

\newpage

# Purpose

Deep dive into **Read/Write Attributes** processor in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.3.jar` |
| Implementation class | `com.pilotfish.eip.modules.other.ReadWriteAttributeProcessor` |
| Type string | `Read/Write Attributes` |
| Categories | `ATTRIBUTES` |

---

# 1. High-level behavior (`processData`)

1. Resolve **Operation** (Read or Write), **Directory**, and **Filename**.
2. **Write**: iterate all transaction attributes; filter to Serializable types; write count + key/value pairs via `ObjectOutputStream`.
3. **Read**: open file via `ObjectInputStream`; read count, then key/value pairs; set each as a transaction attribute. If **Overwrite** is false, skip attributes that already exist.
4. If **Continue on Error** is true, log errors but still throw (error is logged before re-throw).

---

# 2. Configuration reference

## 2.1 Operation

| **Tag** | `Operation` | **Choices** | Write Attributes, Read Attributes | **Default** | Write Attributes |

## 2.2 Directory Path

| **Tag** | `Directory` | **Type** | Path |

## 2.3 Attributes Filename

| **Tag** | `Filename` | **Default** | `transaction.attributes` |

## 2.4 Overwrite Restored Attributes

| **Tag** | `Overwrite` | **Default** | `false` | **Visible when** | Operation = Read |

## 2.5 Continue on Error

| **Tag** | `Continue` | **Default** | `true` |

## 2.6 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 3. Known quirks and caveats

1. **Serializable only** -- non-serializable attributes are skipped on write with an error log.
2. **Java serialization** -- file format is Java ObjectStream; not human-readable.
3. **Directory creation** -- on Write, missing directories are created via `mkdirs()`.
4. **Continue on Error** -- the error is still thrown despite the flag; it only controls logging.

---

# 4. Source index

| Topic | Path |
|-------|------|
| Read/Write Attributes | `com/pilotfish/eip/modules/other/ReadWriteAttributeProcessor.java` |

*Deep-dive -- Read/Write Attributes Processor -- 26R1.11 -- August 2026.*

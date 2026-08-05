---
title: "PilotFish Peek Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Peek is a processing step in PilotFish integration routes. It is part of the **eip.war.hs.26R1.11** WAR.

![At a glance (plain English)](../../_shared/overview-images/overview-peek.png){ width=95% }

\newpage

# Purpose

Deep dive into **Peek** processor (`PeekProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-internal-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.internal.PeekProcessor` |
| Type string | `Peek` |
| Categories | `ATTRIBUTES` |

---

# 1. High-level behavior (`processData`)

1. Read attribute name, encoding type, and peek length from configuration.
2. Wrap the data stream in a `PushbackInputStream` with buffer size = peek length.
3. Read exactly `len` bytes from the stream.
4. Convert to `String` using the configured encoding.
5. **Unread** the bytes back into the stream so downstream processors see the full data.
6. Set the peeked string as a transaction attribute under the configured name.

---

# 2. Configuration reference

## 2.1 Transaction Attribute Name

| Property | Value |
|----------|-------|
| **Tag** | `AttributeName` |
| **Type** | String |
| **Default** | empty |

## 2.2 Peek Length

| Property | Value |
|----------|-------|
| **Tag** | `PeekLength` |
| **Type** | Integer |
| **Default** | `1` |
| **Range** | 1 -- 8192 |
| **Tooltip** | Number of bytes to load from transaction data |

## 2.3 Encoding Type

| Property | Value |
|----------|-------|
| **Tag** | `PeekCharset` |
| **Type** | Multiple choice |
| **Choices** | UTF-8, US-ASCII, ISO-8859-1, UTF-16BE, UTF-16LE, UTF-16 |
| **Default** | `UTF-8` |

## 2.4 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 3. Transaction attributes

| Attribute key | Type | Notes |
|---------------|------|-------|
| (configured name) | `String` | First N bytes of the transaction data as a string |

---

# 4. Known quirks and caveats

1. **Non-destructive** -- bytes are pushed back; stream remains intact for downstream.
2. **Max 8192 bytes** -- hard upper limit in configuration.
3. **Short reads** -- if stream has fewer bytes than requested, result may contain trailing nulls.
4. **Encoding mismatch** -- wrong charset can produce garbled attribute values.

---

# 5. Source index

| Topic | Path |
|-------|------|
| Peek Processor | `com/pilotfish/eip/modules/internal/PeekProcessor.java` |

*Deep-dive -- Peek Processor -- 26R1.11 -- August 2026.*

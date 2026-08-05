---
title: "PilotFish SHA1 Hashing Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

SHA1 Hashing is a processing step in PilotFish integration routes. It is part of the **eip.war.hs.26R1.11** WAR.

![At a glance (plain English)](../../_shared/overview-images/overview-sha1-hashing.png){ width=95% }

\newpage

# Purpose

Deep dive into **SHA1 Hashing** processor in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.3.jar` |
| Implementation class | `com.pilotfish.eip.modules.other.SHA1HashingProcessor` |
| Type string | `SHA1 Hashing` |
| Categories | `ENCRYPTION`, `ATTRIBUTES` |

---

# 1. High-level behavior (`processData`)

1. Copy transaction stream to cache, then read all bytes.
2. Compute SHA-1 digest via `MessageDigest`.
3. Encode digest as hex string via `Hex.encodeHex()`.
4. Set hex hash as attribute under configured **Hash Attribute Name**.
5. Set byte count as attribute under configured **Size Attribute Name**.
6. Restore the stream from cache for downstream processors.

---

# 2. Configuration reference

## 2.1 Hash Attribute Name

| **Tag** | `AttributeName` | **Default** | `com.pilotfish.sha1.hash` |

## 2.2 Size Attribute Name

| **Tag** | `SizeAttributeName` | **Default** | `com.pilotfish.sha1.size` |

## 2.3 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 3. Transaction attributes

| Attribute key | Type | Example |
|---------------|------|---------|
| `com.pilotfish.sha1.hash` | `String` (hex) | `da39a3ee5e6b4b0d3255bfef95601890afd80709` |
| `com.pilotfish.sha1.size` | `int` | `1024` |

---

# 4. Known quirks and caveats

1. **SHA-1** -- cryptographically broken; use for integrity checks, not security.
2. **Full data in memory** -- entire stream is read to byte array.
3. **Stream preserved** -- cache ensures downstream processors get the full stream.

---

# 5. Source index

| Topic | Path |
|-------|------|
| SHA1 Hashing Processor | `com/pilotfish/eip/modules/other/SHA1HashingProcessor.java` |

*Deep-dive -- SHA1 Hashing Processor -- 26R1.11 -- August 2026.*

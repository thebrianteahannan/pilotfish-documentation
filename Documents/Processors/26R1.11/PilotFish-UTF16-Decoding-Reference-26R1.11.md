---
title: "PilotFish UTF16 Decoding Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Converts an incoming data stream from UTF-16 to ASCII.

![At a glance (plain English)](../../_shared/overview-images/overview-utf16-decoding.png){ width=95% }

- **Clone input stream (handles FileInputStream by caching).**
- **Read all bytes from the stream.**
- **Decode bytes using UTF-16LE (Little Endian) charset.**
- **Wrap resulting Java String in StringInputStream.**

\newpage

# Purpose

Deep dive into **UTF16 Decoding** (`UTF16DecodingProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.other.UTF16DecodingProcessor` |
| Type string | `UTF16 Decoding` |
| Categories | `FORMAT_CONVERSION` |

---

# 1. High-level behavior (`processData`)

1. Clone input stream (handles FileInputStream by caching).
2. Read all bytes from the stream.
3. Decode bytes using UTF-16LE (Little Endian) charset.
4. Wrap resulting Java String in StringInputStream.
5. Set transaction data stream to the StringInputStream.

---

# 2. Configuration reference

No user-configurable options for this processor.

## Inherited AbstractProcessor options

| Property | Value |
|----------|-------|
| **UI label** | Conditional Execution |
| **Tag** | `ExecuteProcessor` |
| **Type** | Boolean (expression-capable) |
| **Default** | `true` |
| **Tab** | Conditional Execution |
| **Nuance** | When false (or expression resolves false), processor is skipped entirely. Supports enhanced expression toggle for complex conditions. |

---

# 3. Transaction attributes

None written.

---

# 4. Known quirks and caveats

1. No user-configurable options beyond ExecuteProcessor.
2. Always uses UTF-16LE (Little Endian) -- not configurable, no BOM detection.
3. Output charset depends on StringInputStream implementation (typically platform default).
4. Entire stream loaded into memory as byte[] then as String.
5. Despite the name 'to ASCII', output is whatever StringInputStream produces (likely UTF-8).

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Input format | Source must be UTF-16 Little Endian encoded |
| BOM handling | If input has BOM, it may appear as garbled first character |
| Chaining | Follow with Stream Normalizer if specific output encoding is needed |

---

# 6. Source index

| Topic | Path |
|-------|------|
| UTF16 Decoding processor | `com/pilotfish/eip/modules/other/UTF16DecodingProcessor.java` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |
| AbstractProcessor | `com/pilotfish/eip/extend/AbstractProcessor.java` |

*Deep-dive -- UTF16 Decoding Processor -- 26R1.11 -- August 2026.*
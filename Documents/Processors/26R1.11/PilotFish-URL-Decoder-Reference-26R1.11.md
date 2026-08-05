---
title: "PilotFish URL Decoder Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Decodes URL-encoded content.

![At a glance (plain English)](../../_shared/overview-images/overview-url-decoder.png){ width=95% }

- **Create default EIP cache for output.**
- **Read input stream in 1024-byte chunks.**
- **Convert chunk to String (UTF-8).**
- **Check if chunk ends with partial % sequence (within last 2 chars).**

\newpage

# Purpose

Deep dive into **URL Decoder** (`URLDecoderProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.other.URLDecoderProcessor` |
| Type string | `URL Decoder` |
| Categories | `ENCODING, WEB` |

---

# 1. High-level behavior (`processData`)

1. Create default EIP cache for output.
2. Read input stream in 1024-byte chunks.
3. Convert chunk to String (UTF-8).
4. Check if chunk ends with partial % sequence (within last 2 chars).
5. If partial: read additional bytes to complete the escape sequence.
6. URLDecoder.decode() the chunk string.
7. Write decoded bytes to output cache.
8. After all chunks: flush, close, replace transaction stream with cache.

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
2. Always uses UTF-8 for both input reading and URLDecoder.
3. Partial percent-sequence handling reads extra bytes to avoid split-boundary corruption.
4. 1024-byte fixed buffer size -- not configurable.
5. Handles standard URL encoding (%XX sequences and + as space).

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Use case | Decode form-encoded or URL-encoded payloads received from HTTP listeners |
| Encoding | Input must be UTF-8 encoded URL-encoded text |
| Chaining | Place after HTTP listeners that deliver URL-encoded bodies |

---

# 6. Source index

| Topic | Path |
|-------|------|
| URL Decoder processor | `com/pilotfish/eip/modules/other/URLDecoderProcessor.java` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |
| AbstractProcessor | `com/pilotfish/eip/extend/AbstractProcessor.java` |

*Deep-dive -- URL Decoder Processor -- 26R1.11 -- August 2026.*
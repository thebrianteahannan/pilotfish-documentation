---
title: "PilotFish Character Encoding Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **converts the transaction body from a specified character encoding to UTF-8** -- you tell it what encoding the data is in, and it outputs UTF-8.

![At a glance (plain English)](../../_shared/overview-images/overview-character-encoding.png){ width=95% }

- **Reads** transaction data using the configured source encoding.
- **Writes** output as UTF-8.
- **Single configuration** -- just the source encoding name.
- **Replaces** the transaction body with the re-encoded content.

\newpage

# Purpose

Deep dive into **Character Encoding** (`EncodingConversionProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.other.EncodingConversionProcessor` |
| Processor type string | `Character Encoding` |
| Categories | `FORMAT_CONVERSION, ENCODING` |

---

# 1. High-level behavior (`processData`)

1. Obtain default EIP cache.
2. Create InputStreamReader with configured encoding name.
3. Create OutputStreamWriter with UTF-8 on cache output.
4. Copy character data in 1024-char chunks.
5. Flush and close both streams.
6. Set transaction data stream to cache input.
7. On IOException or any Throwable -> EIPException.

---

# 2. Configuration reference

## 3.1 Character Encoding

| Property | Value |
|----------|-------|
| **UI label** | Character Encoding |
| **Tag** | `IncomingCharacterEncoding` |
| **Type** | String |
| **Default** | `ISO-8859-1` |
| **Tooltip** | The incoming character encoding. |

## 3.2 Inherited AbstractProcessor options

| Tag | Label | Type | Default |
|-----|-------|------|---------|
| `ExecuteProcessor` | Conditional Execution | Boolean | `true` |

---

# 3. Transaction attributes

None written by this processor.

---

# 4. Known quirks and caveats

1. **Output is always UTF-8** -- no option to choose target encoding.
2. **Invalid encoding name** -- produces UnsupportedEncodingException wrapped as EIPException.
3. **1024-char buffer** -- efficient for most payloads.
4. **All Throwables caught** -- even RuntimeExceptions wrapped gracefully.
5. **vs. Automatic Encoding** -- this requires you to know the source; Automatic detects it.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Known encoding | Use this processor when source encoding is certain |
| Unknown encoding | Use Automatic Character Encoding instead |
| Common values | ISO-8859-1, Windows-1252, Shift_JIS, EUC-KR, etc. |

---

# 6. Source index (this WAR)

| Topic | Path |
|-------|------|
| Character Encoding | `com/pilotfish/eip/modules/other/EncodingConversionProcessor.java` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |

---

*Deep-dive documentation -- Character Encoding Processor -- 26R1.11 -- August 2026.*

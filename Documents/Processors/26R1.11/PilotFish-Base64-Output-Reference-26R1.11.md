---
title: "PilotFish Base64 (Output) Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **encodes the transaction body to Base64** -- converting binary or text data into a Base64 text representation, optionally with line separation every 76 characters.

![At a glance (plain English)](../../_shared/overview-images/overview-base64-output.png){ width=95% }

- **Reads** the entire transaction stream as raw bytes.
- **Encodes** to Base64 via PilotFish Base64Utils.
- **Optionally** inserts line breaks every 76 characters (MIME style).
- **Replaces** the transaction body with the encoded text.

\newpage

# Purpose

Deep dive into **Base64 (Output)** (`Base64OutputProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.other.Base64OutputProcessor` |
| Processor type string | `Base64 (Output)` |
| Categories | `FORMAT_CONVERSION, ENCODING` |

---

# 1. High-level behavior (`processData`)

1. Clone and close any FileInputStream.
2. Read `IsLineSeparated` boolean from config.
3. Read all bytes from data stream.
4. Encode to Base64 via Base64Utils.encodeToBase64(bytes, isLineSeparated).
5. Set transaction data stream to encoded byte array.
6. On IOException -> throw EIPException.

---

# 2. Configuration reference

## 3.1 Line Separated

| Property | Value |
|----------|-------|
| **UI label** | Line Separated |
| **Tag** | `IsLineSeparated` |
| **Type** | Boolean |
| **Default** | `false` |
| **Tab** | BASIC |
| **Tooltip** | Separates lines every 76 characters. |

## 3.2 Inherited AbstractProcessor options

| Tag | Label | Type | Default |
|-----|-------|------|---------|
| `ExecuteProcessor` | Conditional Execution | Boolean | `true` |

---

# 3. Transaction attributes

None written by this processor.

---

# 4. Known quirks and caveats

1. **MIME compliance** -- enable Line Separated for email/MIME-compliant Base64.
2. **Full byte array** -- entire stream loaded into memory.
3. **Config title mismatch** -- descriptor title says "XPath Evaluator" (copy-paste artifact in source).
4. **Paired with Base64 (Input)** -- use Input to decode back.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Binary in XML | Encode binary before embedding in XML CDATA |
| Email attachments | Enable line separation for MIME compliance |
| Web transport | Most modern APIs accept non-line-separated Base64 |

---

# 6. Source index (this WAR)

| Topic | Path |
|-------|------|
| Base64 (Output) | `com/pilotfish/eip/modules/other/Base64OutputProcessor.java` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |

---

*Deep-dive documentation -- Base64 (Output) Processor -- 26R1.11 -- August 2026.*

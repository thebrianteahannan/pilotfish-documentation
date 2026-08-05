---
title: "PilotFish Base64 (Input) Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **decodes Base64-encoded data** in the transaction body back to its original binary/ASCII form.

![At a glance (plain English)](../../_shared/overview-images/overview-base64-input.png){ width=95% }

- **Reads** the entire transaction stream as Base64-encoded bytes.
- **Decodes** using PilotFish Base64Utils.
- **Replaces** the transaction body with the decoded bytes.
- **No configuration** beyond conditional execution.

\newpage

# Purpose

Deep dive into **Base64 (Input)** (`Base64InputProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.other.Base64InputProcessor` |
| Processor type string | `Base64 (Input)` |
| Categories | `FORMAT_CONVERSION, ENCODING` |

---

# 1. High-level behavior (`processData`)

1. Clone and close any FileInputStream (converts to cache-backed stream).
2. Read all bytes from the data stream via DataUtil.readBytes.
3. Decode bytes from Base64 via Base64Utils.decodeFromBase64.
4. Set transaction data stream to decoded byte array.
5. On IOException -> throw EIPException.

---

# 2. Configuration reference

## 3.1 Inherited AbstractProcessor options

| Tag | Label | Type | Default |
|-----|-------|------|---------|
| `ExecuteProcessor` | Conditional Execution | Boolean | `true` |

No additional configuration items.

---

# 3. Transaction attributes

None written by this processor.

---

# 4. Known quirks and caveats

1. **Full byte array in memory** -- entire stream is read into a byte[].
2. **FileInputStream special handling** -- clones to cache before reading.
3. **Paired with Base64 (Output)** -- use Output to encode, Input to decode.
4. **No line-separation awareness** -- Base64Utils handles both formats.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Decode inbound | Place after listener for Base64-encoded payloads |
| Binary data | Use to recover binary from Base64 text encoding |
| Large payloads | Monitor memory due to full-byte-array processing |

---

# 6. Source index (this WAR)

| Topic | Path |
|-------|------|
| Base64 (Input) | `com/pilotfish/eip/modules/other/Base64InputProcessor.java` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |

---

*Deep-dive documentation -- Base64 (Input) Processor -- 26R1.11 -- August 2026.*

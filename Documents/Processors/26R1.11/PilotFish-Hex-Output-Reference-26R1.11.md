---
title: "PilotFish Hex (Output) Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **converts the transaction data stream to an uppercase hexadecimal string** -- each byte becomes two hex characters. Useful for debugging binary payloads or preparing data for systems that expect hex-encoded input.

![At a glance (plain English)](../../_shared/overview-images/overview-hex-output.png){ width=95% }

- **Reads** the entire data stream into a byte array.
- **Converts** each byte to a two-character uppercase hex string (`%02X`).
- **Replaces** the data stream with the hex string.

\newpage

# Purpose

Deep dive into **Hex (Output)** (`HexadecimalOutputProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-serialcomm-1.0.0.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.serialcomm.HexadecimalOutputProcessor` |
| Type string | `Hex (Output)` |
| Categories | `FORMAT_CONVERSION` |

---

# 1. High-level behavior (`processData`)

1. Read `data.getDataStream()` -> `IOUtils.toByteArray(...)` -> `byte[] dataBytes`.
2. For each byte: `String.format("%02X", b)` -> append to `StringBuilder`.
3. `data.setDataStream(new StringInputStream(sb.toString()))`.
4. On `IOException`: throw `EIPException("Failed to convert transaction data to bytes")`.

---

# 2. Configuration reference

This processor has **no module-specific options**.

## 2.1 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 3. Transaction attributes

None written by this processor.

---

# 4. Known quirks and caveats

1. **Full in-memory** -- entire payload buffered as byte array then as string (2x memory).
2. **Output doubles size** -- each byte becomes two characters.
3. **Uppercase only** -- format is `%02X` (e.g. `4F` not `4f`).
4. **No reverse processor** -- there is no built-in "Hex Input" processor in this WAR.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Debug binary | Insert temporarily to inspect serial/binary payloads |
| Hex encoding for APIs | Pair with string manipulation for 0x prefixing if needed |
| Large data | Be cautious with payloads > 50 MB due to doubling |

---

# 6. Source index

| Topic | Path |
|-------|------|
| Hex Output processor | `com/pilotfish/eip/modules/serialcomm/HexadecimalOutputProcessor.java` |
| Module JAR | `xcs-modules-serialcomm-1.0.0.jar` |

*Deep-dive -- Hex (Output) Processor -- 26R1.11 -- August 2026.*

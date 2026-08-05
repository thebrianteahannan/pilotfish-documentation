---
title: "PilotFish AL3 Decompression Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **decompresses** AL3 insurance data that was compressed using Repetitive Character Compression -- expanding compact 3-byte tokens back into the original repeated characters so the data can be processed by the AL3 Transformer.

![At a glance (plain English)](../../_shared/overview-images/overview-al3-decompression.png){ width=95% }

- **Reads** each byte of the transaction stream.
- **Detects** the compression control byte (0xFA).
- **Expands** each 3-byte token into the original repeated characters.
- **Outputs** the fully decompressed text.

\newpage

# Purpose

Deep dive into **AL3 Decompression** (`AL3DecompressionProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-transform-1.0.1.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.transform.al3.AL3DecompressionProcessor` |
| Processor type string | `AL3 Decompression` |
| Categories | `ACORD, INSURANCE` |

---

# 1. High-level behavior (`processData`)

1. Read the input stream byte-by-byte.
2. Convert each byte to uppercase hex.
3. When hex equals "FA" (the EBCDIC key character / compression marker):
   a. Read next 3 bytes as a segment.
   b. First 2 bytes = hex count (number of repetitions).
   c. Third byte = the character to repeat.
   d. Append repeated characters to output.
4. Non-marker bytes are appended directly as characters.
5. On any exception, log error via EIPLogManager2 (does not rethrow).
6. Wrap decompressed StringBuilder into a ReaderInputStream and set on data.

---

# 2. Configuration reference

## 3.1 Inherited AbstractProcessor options

| Tag | Label | Type | Default | Nuances |
|-----|-------|------|---------|---------|
| `ExecuteProcessor` | Conditional Execution | Boolean | `true` | Standard skip logic |

No additional configuration items -- decompression is fully automatic.

---

# 3. Transaction attributes

None written by this processor.

---

# 4. Known quirks and caveats

1. **Errors are logged, not thrown** -- if decompression fails mid-stream, partial output is returned.
2. **Static utility method** -- `decompressStream` is public static; can be called from other modules.
3. **Segment length fixed at 3** -- exactly 2 hex digits + 1 character byte.
4. **ReaderInputStream wrapping** -- output uses default charset of the reader.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Standard AL3 pipeline | Place before AL3 Transformer or AL3 Delimiting |
| Compressed inbound files | Use as first processor after listener |
| Error handling | Monitor logs since failures are swallowed |

---

# 6. Source index (this WAR)

| Topic | Path |
|-------|------|
| AL3 Decompression | `com/pilotfish/eip/modules/transform/al3/AL3DecompressionProcessor.java` |
| Module JAR | `xcs-modules-transform-1.0.1.jar` |

---

*Deep-dive documentation -- AL3 Decompression Processor -- 26R1.11 -- August 2026.*

---
title: "PilotFish AL3 Compression Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **compresses** AL3 (ACORD Level 3) insurance data using the standard Repetitive Character Compression algorithm -- replacing runs of 5+ identical characters with a compact 3-byte token.

![At a glance (plain English)](../../_shared/overview-images/overview-al3-compression.png){ width=95% }

- **Reads** each line of the transaction data as UTF-8 text.
- **Detects** runs of 5 or more identical characters.
- **Replaces** each run with a compression control byte (0xFA) + hex count + character.
- **Writes** compressed output back to the transaction stream.

\newpage

# Purpose

Deep dive into **AL3 Compression** (`AL3CompressionProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-transform-1.0.1.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.transform.al3.AL3CompressionProcessor` |
| Processor type string | `AL3 Compression` |
| Categories | `ACORD, INSURANCE` |

---

# 1. High-level behavior (`processData`)

1. Obtain default EIP cache and open output stream.
2. Read input line-by-line via BufferedReader (UTF-8).
3. Track current character and repeat count.
4. When a run of >= 5 identical chars is detected, emit compression token(s).
5. Runs exceeding 230 characters are split into multiple tokens (max repeat = 230).
6. Each compression token: byte 0xFA + 2-char uppercase hex count + the repeated character.
7. Non-repeating characters (< 5 runs) are written verbatim.
8. Newlines are preserved between lines.
9. Replace transaction data stream with compressed cache input stream.
10. On IOException, throw EIPException.

---

# 2. Configuration reference

## 3.1 Inherited AbstractProcessor options

| Tag | Label | Type | Default | Nuances |
|-----|-------|------|---------|---------|
| `ExecuteProcessor` | Conditional Execution | Boolean | `true` | Standard skip logic |

No additional configuration items -- compression parameters are fixed by the AL3 spec.

---

# 3. Transaction attributes

None written by this processor.

---

# 4. Known quirks and caveats

1. **Compression threshold is 5** -- runs of 4 identical chars are NOT compressed.
2. **Max repeat per token is 230** -- longer runs emit multiple tokens.
3. **Control byte 0xFA** -- if source data legitimately contains byte 250, it will be misinterpreted on decompression.
4. **Line-based processing** -- inter-line runs are not compressed across newline boundaries.
5. **UTF-8 assumed** -- non-UTF-8 input may produce garbled output.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Standard AL3 pipeline | Place after AL3 Delimiting, before transport |
| Round-trip safety | Always pair with AL3 Decompression on the receiving side |
| Non-AL3 data | Do not use -- the 0xFA control byte is AL3-specific |

---

# 6. Source index (this WAR)

| Topic | Path |
|-------|------|
| AL3 Compression | `com/pilotfish/eip/modules/transform/al3/AL3CompressionProcessor.java` |
| Module JAR | `xcs-modules-transform-1.0.1.jar` |

---

*Deep-dive documentation -- AL3 Compression Processor -- 26R1.11 -- August 2026.*

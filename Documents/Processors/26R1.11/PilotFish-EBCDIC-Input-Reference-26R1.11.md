---
title: "PilotFish EBCDIC (Input) Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **converts** the transaction data stream from **EBCDIC (CP500)** encoding to **ASCII**. Use it when receiving data from mainframe systems that use EBCDIC character encoding.

![At a glance (plain English)](../../_shared/overview-images/overview-ebcdic-input.png){ width=95% }

- **Converts** EBCDIC US (CP500) encoded bytes to ASCII.
- **Uses** `EncodingUtil.convertEbcdic2Ascii()` utility.
- **Clones** FileInputStream via inherited helper before conversion.
- **No configuration options** beyond inherited ExecuteProcessor.

\newpage

# Purpose

Deep dive into **EBCDIC (Input)** (`EbcdicInputProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.other.EbcdicInputProcessor` |
| Type string | `EBCDIC (Input)` |
| Categories | `FORMAT_CONVERSION` |

---

# 1. Conceptual model

```text
EBCDIC (CP500) data stream
        |
        v
  EBCDIC (Input) Processor
        |
        +-- EncodingUtil.convertEbcdic2Ascii()
        |
        v
  ASCII data stream
```

---

# 2. High-level behavior (`processData`)

1. Clone and close FileInputStream if applicable (inherited `cloneAndCloseFileInputStream`).
2. Pass stream to `EncodingUtil.convertEbcdic2Ascii()`.
3. `data.setDataStream(result)`.
4. Return `data`.

---

# 3. Configuration reference


No module-specific options. Only inherited AbstractProcessor options.


## Inherited AbstractProcessor options

| Tag | Label | Default | Description |
|-----|-------|---------|-------------|
| `ExecuteProcessor` | Conditional Execution | `true` | When false (or expression evaluates false), the processor is skipped entirely. Supports PilotFish enhanced expressions. |

---

# 4. Transaction attributes

None written by this processor.

---

# 5. Known quirks and caveats

**No encoding selection** -- hardcoded to CP500 -> ASCII conversion.

**IOException handling** -- wraps IOException in EIPException with message.

**FileInputStream special case** -- clones to cache first to avoid stream issues.



---

# 6. Operational recommendations

| Goal | Guidance |
|------|----------|
| Mainframe integration | Place early in route before any text-based processing |
| Bidirectional | Pair with EBCDIC (Output) for round-trip mainframe communication |


---

# 7. Source index

| Topic | Path |
|-------|------|
| EBCDIC (Input) | `com/pilotfish/eip/modules/other/EbcdicInputProcessor.java` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |

*Deep-dive -- EBCDIC (Input) Processor -- 26R1.11 -- August 2026.*

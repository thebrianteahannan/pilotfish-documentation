---
title: "PilotFish EBCDIC (Output) Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **converts** the transaction data stream from **ASCII** to **EBCDIC US (CP500)** encoding. Use it when sending data to mainframe systems.

![At a glance (plain English)](../../_shared/overview-images/overview-ebcdic-output.png){ width=95% }

- **Converts** ASCII bytes to EBCDIC US (CP500) encoding.
- **Uses** `EncodingUtil.convertAscii2Ebcdic()` utility.
- **Clones** FileInputStream via inherited helper before conversion.
- **No configuration options** beyond inherited ExecuteProcessor.

\newpage

# Purpose

Deep dive into **EBCDIC (Output)** (`EbcdicOutputProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.other.EbcdicOutputProcessor` |
| Type string | `EBCDIC (Output)` |
| Categories | `FORMAT_CONVERSION` |

---

# 1. Conceptual model

```text
ASCII data stream
        |
        v
  EBCDIC (Output) Processor
        |
        +-- EncodingUtil.convertAscii2Ebcdic()
        |
        v
  EBCDIC (CP500) data stream
```

---

# 2. High-level behavior (`processData`)

1. Clone and close FileInputStream if applicable.
2. Pass stream to `EncodingUtil.convertAscii2Ebcdic()`.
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

**No encoding selection** -- hardcoded to ASCII -> CP500 conversion.

**Mirror of EBCDIC (Input)** -- same pattern, reverse direction.



---

# 6. Operational recommendations

| Goal | Guidance |
|------|----------|
| Mainframe output | Place late in route, just before transport to mainframe |
| Bidirectional | Pair with EBCDIC (Input) for round-trip mainframe communication |


---

# 7. Source index

| Topic | Path |
|-------|------|
| EBCDIC (Output) | `com/pilotfish/eip/modules/other/EbcdicOutputProcessor.java` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |

*Deep-dive -- EBCDIC (Output) Processor -- 26R1.11 -- August 2026.*

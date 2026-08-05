---
title: "PilotFish Automatic Character Encoding Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **auto-detects the character encoding** of the transaction data using the Mozilla Universal Charset Detector library and converts it to UTF-8.

![At a glance (plain English)](../../_shared/overview-images/overview-automatic-character-encoding.png){ width=95% }

- **Detects** encoding automatically (ICU/Mozilla algorithm).
- **Converts** from detected encoding to UTF-8.
- **Falls back** to UTF-8 if detection is inconclusive.
- **No configuration required** beyond conditional execution.

\newpage

# Purpose

Deep dive into **Automatic Character Encoding** (`AutomaticEncodingProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.other.AutomaticEncodingProcessor` |
| Processor type string | `Automatic Character Encoding` |
| Categories | `ENCODING` |

---

# 1. High-level behavior (`processData`)

1. Obtain default EIP cache.
2. Read transaction bytes into cache while feeding to UniversalDetector.
3. After all bytes read, call `detector.dataEnd()`.
4. Get detected charset; if null, default to UTF-8.
5. Reset detector.
6. Open second cache.
7. Read from first cache using detected encoding (InputStreamReader).
8. Write to second cache as UTF-8 (OutputStreamWriter).
9. Set transaction data stream to second cache.
10. On failure in detection phase -> EIPException.
11. On failure in conversion phase -> EIPException with encoding name.

---

# 2. Configuration reference

## 3.1 Inherited AbstractProcessor options

| Tag | Label | Type | Default | Nuances |
|-----|-------|------|---------|---------|
| `ExecuteProcessor` | Conditional Execution | Boolean | `true` | Standard skip logic |

No additional configuration items.

---

# 3. Transaction attributes

None written by this processor.

---

# 4. Known quirks and caveats

1. **Detection not guaranteed** -- small or ambiguous text may default to UTF-8.
2. **Two-pass processing** -- data is read twice (once for detection, once for conversion).
3. **Debug logging** -- logs when falling back to UTF-8.
4. **No source encoding config** -- fully automatic; use Character Encoding processor for explicit encoding.
5. **Mozilla juniversalchardet** -- detection accuracy depends on the library's statistical models.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Unknown encodings | Use when source encoding is truly unknown |
| Known encoding | Prefer Character Encoding processor for explicit conversion |
| Small payloads | Detection may be unreliable for < 100 bytes |

---

# 6. Source index (this WAR)

| Topic | Path |
|-------|------|
| Automatic Character Encoding | `com/pilotfish/eip/modules/other/AutomaticEncodingProcessor.java` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |

---

*Deep-dive documentation -- Automatic Character Encoding Processor -- 26R1.11 -- August 2026.*

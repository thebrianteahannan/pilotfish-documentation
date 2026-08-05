---
title: "PilotFish Byte Order Mark (BOM) Removal Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **strips the Byte Order Mark (BOM)** from the beginning of the transaction data -- supporting UTF-8, UTF-16 BE/LE, and UTF-32 BE/LE BOMs.

![At a glance (plain English)](../../_shared/overview-images/overview-bom-removal.png){ width=95% }

- **Detects** BOM for UTF-8, UTF-16 BE, UTF-16 LE, UTF-32 BE, UTF-32 LE.
- **Removes** the BOM bytes from the stream start.
- **Passes** data through unchanged if no BOM is present.
- **No configuration** beyond conditional execution.

\newpage

# Purpose

Deep dive into **Byte Order Mark (BOM) Removal** (`BOMRemovalProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-stream-1.0.1.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.stream.BOMRemovalProcessor` |
| Processor type string | `Byte Order Mark (BOM) Removal` |
| Categories | `ENCODING, MISC` |

---

# 1. High-level behavior (`processData`)

1. Check available bytes in data stream.
2. Obtain sized cache from EIPCacheManager.
3. Wrap data stream in BOMInputStream (Apache Commons IO) with all 5 BOM types, exclude=false.
4. Copy stream to cache via DataUtil.copyAndClose.
5. Set transaction data stream to cache input stream.
6. On exception -> throw EIPException.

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

1. **All BOM types handled** -- UTF-8 (3 bytes), UTF-16 (2 bytes), UTF-32 (4 bytes).
2. **Apache Commons IO BOMInputStream** -- well-tested library implementation.
3. **No BOM = passthrough** -- safe to use unconditionally.
4. **Sized cache** -- pre-allocates based on available() (may be 0 for some streams).
5. **Cannot add BOM** -- removal only.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Windows files | Many Windows editors add UTF-8 BOM; use this to strip |
| XML parsing | BOM before `<?xml` can cause parse errors; remove first |
| Universal | Safe to apply to all text pipelines as a precaution |

---

# 6. Source index (this WAR)

| Topic | Path |
|-------|------|
| Byte Order Mark (BOM) Removal | `com/pilotfish/eip/modules/stream/BOMRemovalProcessor.java` |
| Module JAR | `xcs-modules-stream-1.0.1.jar` |

---

*Deep-dive documentation -- Byte Order Mark (BOM) Removal Processor -- 26R1.11 -- August 2026.*

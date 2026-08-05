---
title: "PilotFish GZIP Decompression Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **decompresses a GZIP-compressed data stream** back to its original form, replacing the transaction body with the uncompressed bytes.

![At a glance (plain English)](../../_shared/overview-images/overview-gzip-decompression.png){ width=95% }

- **Wraps** the incoming stream in a `GZIPInputStream`.
- **Handles** `FileInputStream` specially via `cloneAndCloseFileInputStream`.
- **No configuration options** beyond the inherited conditional execution toggle.

\newpage

# Purpose

Deep dive into **GZIP Decompression** (`GZIPDecompressionProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-archive-1.0.0.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.archive.GZIPDecompressionProcessor` |
| Type string | `GZIP Decompression` |
| Help ID | `console.processor.gzip_decompression` |
| Categories | `COMPRESSION` |

---

# 1. Conceptual model

```text
GZIP-compressed data stream
        |
        v
  GZIP Decompression Processor
        |
        +-- cloneAndCloseFileInputStream (if FileInputStream)
        +-- new GZIPInputStream(stream)
        +-- data.setDataStream(decompressed)
        |
        v
  Route continues with plain data
```

---

# 2. High-level behavior (`processData`)

1. Get `data.getDataStream()`.
2. If the stream is a `FileInputStream`, clone it to an EIP cache via `cloneAndCloseFileInputStream` (inherited from `AbstractProcessor`) -- this avoids holding file handles open during decompression.
3. Wrap result in `new GZIPInputStream(...)`.
4. `data.setDataStream(gzipStream)`.
5. On error: throw `EIPException("Unable to decompress data: ...")`.

---

# 3. Configuration reference

This processor has **no module-specific options**.

## 3.1 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 4. Transaction attributes

None written by this processor.

---

# 5. Known quirks and caveats

1. **Lazy decompression** -- `GZIPInputStream` reads on demand; actual decompression happens downstream.
2. **FileInputStream special case** -- avoids holding native file descriptor during lazy read.
3. **Not a streaming pair** -- compression buffers everything; decompression wraps lazily.
4. **Invalid GZIP -> immediate exception** -- header validation happens at `GZIPInputStream` construction.

---

# 6. Operational recommendations

| Goal | Guidance |
|------|----------|
| HTTP responses | Place after HTTP transport that receives Content-Encoding: gzip |
| File pickup | Pair with Directory Listener for .gz files |
| Error handling | Non-GZIP input fails fast; use conditional execution to guard |

---

# 7. Source index

| Topic | Path |
|-------|------|
| GZIP Decompression processor | `com/pilotfish/eip/modules/archive/GZIPDecompressionProcessor.java` |
| AbstractProcessor (clone helper) | `com/pilotfish/eip/extend/AbstractProcessor.java` |
| Module JAR | `xcs-modules-archive-1.0.0.jar` |

*Deep-dive -- GZIP Decompression Processor -- 26R1.11 -- August 2026.*

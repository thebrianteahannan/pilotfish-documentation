---
title: "PilotFish GZIP Compression Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **compresses the transaction data stream** using the standard GZIP algorithm. The output replaces the original stream with GZIP-compressed bytes.

![At a glance (plain English)](../../_shared/overview-images/overview-gzip-compression.png){ width=95% }

- **Reads** the entire data stream into a `ByteArrayOutputStream`.
- **Wraps** the output in a `GZIPOutputStream` and calls `finish()`.
- **Replaces** the transaction stream with the compressed bytes.
- **No configuration options** beyond the inherited conditional execution toggle.

\newpage

# Purpose

Deep dive into **GZIP Compression** (`GZIPCompressionProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-archive-1.0.0.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.archive.GZIPCompressionProcessor` |
| Type string | `GZIP Compression` |
| Help ID | `console.processor.gzip_compression` |
| Categories | `COMPRESSION` |

---

# 1. Conceptual model

```text
Uncompressed data stream
        |
        v
  GZIP Compression Processor
        |
        +-- DataUtil.copy(in, GZIPOutputStream)
        +-- GZIPOutputStream.finish()
        +-- data.setDataStream(compressed bytes)
        |
        v
  Route continues with GZIP stream
```

---

# 2. High-level behavior (`processData`)

1. Get `data.getDataStream()` -> `InputStream in`.
2. Create `ByteArrayOutputStream cache`.
3. Wrap cache in `GZIPOutputStream out`.
4. `DataUtil.copy(in, out)` -- copies all bytes through GZIP.
5. `out.finish()` -- flushes GZIP trailer.
6. `data.setDataStream(new ByteArrayInputStream(cache.toByteArray()))`.
7. In `finally` block: close `in`; log warning on close failure.
8. On any error: throw `EIPException("Unable to compress transaction data: ...")`.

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

1. **Full in-memory buffer** -- entire stream buffered in `ByteArrayOutputStream`; watch heap for large payloads.
2. **Input stream always closed** -- upstream must not reuse the handle.
3. **Single-member GZIP** -- produces a single GZIP member (standard for HTTP Content-Encoding).
4. **Pair with GZIP Decompression** on the receiving side.

---

# 6. Operational recommendations

| Goal | Guidance |
|------|----------|
| HTTP compression | Place before HTTP transport for Content-Encoding: gzip |
| Large files | Monitor JVM heap; consider streaming alternatives for GB-scale data |
| Chaining | GZIP -> Base64 for email-safe compressed payloads |

---

# 7. Source index

| Topic | Path |
|-------|------|
| GZIP Compression processor | `com/pilotfish/eip/modules/archive/GZIPCompressionProcessor.java` |
| Module JAR | `xcs-modules-archive-1.0.0.jar` |

*Deep-dive -- GZIP Compression Processor -- 26R1.11 -- August 2026.*

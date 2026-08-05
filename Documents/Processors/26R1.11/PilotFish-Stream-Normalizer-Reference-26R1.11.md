---
title: "PilotFish Stream Normalizer Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Performs character encoding normalization on a raw data stream.

![At a glance (plain English)](../../_shared/overview-images/overview-stream-normalizer.png){ width=95% }

- **Read configured Buffer Size (default 512 chars).**
- **Open InputStreamReader over transaction stream using configured Character Encodi**...
- **Read into char[] buffer in a loop, writing to a file-backed EIP cache Writer.**
- **Close reader and writer.**

\newpage

# Purpose

Deep dive into **Stream Normalizer** (`StreamNormalizerProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-stream-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.stream.StreamNormalizerProcessor` |
| Type string | `Stream Normalizer` |
| Categories | `ENCODING` |

---

# 1. High-level behavior (`processData`)

1. Read configured Buffer Size (default 512 chars).
2. Open InputStreamReader over transaction stream using configured Character Encoding.
3. Read into char[] buffer in a loop, writing to a file-backed EIP cache Writer.
4. Close reader and writer.
5. Replace transaction data stream with cache InputStream.
6. On any error, throw EIPException wrapping the cause.

---

# 2. Configuration reference

## 2.1 Buffer Size

| Property | Value |
|----------|-------|
| **UI label** | Buffer Size |
| **Tag** | `BufferSize` |
| **Type** | Integer |
| **Default** | `512` |
| **Nuance** | Read buffer size in characters (min 1, max 1048576) |

## 2.2 Character Encoding

| Property | Value |
|----------|-------|
| **UI label** | Character Encoding |
| **Tag** | `CharacterEncoding` |
| **Type** | String |
| **Default** | `UTF-8` |
| **Nuance** | Java charset name for decoding the input byte stream |

## Inherited AbstractProcessor options

| Property | Value |
|----------|-------|
| **UI label** | Conditional Execution |
| **Tag** | `ExecuteProcessor` |
| **Type** | Boolean (expression-capable) |
| **Default** | `true` |
| **Tab** | Conditional Execution |
| **Nuance** | When false (or expression resolves false), processor is skipped entirely. Supports enhanced expression toggle for complex conditions. |

---

# 3. Transaction attributes

None written by this processor.

---

# 4. Known quirks and caveats

1. Prior stream is not explicitly closed before reading -- relies on InputStreamReader wrapping it.
2. Uses file-backed cache (getFileCache), suitable for large streams.
3. Buffer size is in characters, not bytes -- multi-byte encodings may allocate fewer bytes per read.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Large payloads | File cache handles arbitrarily large data without OOM |
| Encoding mismatch | Ensure upstream charset matches; incorrect charset silently garbles data |
| Performance | Increase buffer size for high-throughput routes |

---

# 6. Source index

| Topic | Path |
|-------|------|
| Stream Normalizer processor | `com/pilotfish/eip/modules/stream/StreamNormalizerProcessor.java` |
| Module JAR | `xcs-modules-stream-1.0.1.jar` |
| AbstractProcessor | `com/pilotfish/eip/extend/AbstractProcessor.java` |

*Deep-dive -- Stream Normalizer Processor -- 26R1.11 -- August 2026.*
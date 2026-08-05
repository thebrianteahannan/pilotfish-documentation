---
title: "PilotFish Decompression (ZIP) Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **decompresses a ZIP archive** and concatenates all file entries into a single output stream. Supports password-protected ZIP files via zip4j.

![At a glance (plain English)](../../_shared/overview-images/overview-decompression-zip.png){ width=95% }

- **Reads** the ZIP archive from the transaction data stream.
- **Concatenates** all non-directory entries into one output byte array.
- **Supports** password-protected ZIPs via zip4j when a password is configured.
- **Replaces** the transaction stream with the decompressed content.

\newpage

# Purpose

Deep dive into **Decompression (ZIP)** (`UnzipProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-archive-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.archive.UnzipProcessor` |
| Type string | `Decompression (ZIP)` |
| Categories | `COMPRESSION` |

---

# 1. Conceptual model

```text
ZIP archive stream
        |
        v
  Decompression (ZIP) Processor
        |
        +-- no password -> java.util.zip.ZipInputStream
        +-- password    -> zip4j ZipFile (temp file on disk)
        |
        +-- concatenate all entries
        |
        v
  Decompressed bytes -> setDataStream
```

---

# 2. High-level behavior (`processData`)

1. Read **ZIP File Password**; decide plain vs encrypted path.
2. **Plain path**: create `ZipInputStream`, iterate entries, read all bytes into `ByteArrayOutputStream`, set as stream.
3. **Encrypted path**: copy stream to EIP file cache (temp file), create zip4j `ZipFile`,
   set password if encrypted, iterate `FileHeaders` (skip directories),
   read each entry into output buffer, delete temp file, set as stream.
4. Return `data`. Streams and temp files cleaned up in finally blocks.

---

# 3. Configuration reference


## ZIP File Password

| Property | Value |
|----------|-------|
| **UI label** | ZIP File Password |
| **Tag** | `ZipPassword` |
| **Type** | Password |
| **Default** | empty |
| **Required** | no |

Password for encrypted ZIP archives. When empty, standard java.util.zip is used.


## Inherited AbstractProcessor options

| Tag | Label | Default | Description |
|-----|-------|---------|-------------|
| `ExecuteProcessor` | Conditional Execution | `true` | When false (or expression evaluates false), the processor is skipped entirely. Supports PilotFish enhanced expressions. |

---

# 4. Transaction attributes

None written by this processor.

---

# 5. Known quirks and caveats

**All entries concatenated** -- multi-file ZIPs produce a single merged stream with no delimiters.

**Encrypted path uses temp file** -- zip4j requires a File object; data written to EIP file cache first.

**Byte-by-byte read** -- `zin.read()` one byte at a time (slow for large archives).

**Temp file cleanup** -- deleted in finally block; on crash, orphan temp files may remain.

**cloneAndCloseFileInputStream** -- inherited helper clones FileInputStream to cache before reading.



---

# 6. Operational recommendations

| Goal | Guidance |
|------|----------|
| Single-file archives | Best suited for ZIPs containing exactly one file |
| Multi-file archives | Use UnzipForkingModule to fork each entry into a separate transaction |
| Large archives | Monitor memory; entire decompressed content buffered in ByteArrayOutputStream |


---

# 7. Source index

| Topic | Path |
|-------|------|
| Decompression (ZIP) | `com/pilotfish/eip/modules/archive/UnzipProcessor.java` |
| Module JAR | `xcs-modules-archive-1.0.1.jar` |

*Deep-dive -- Decompression (ZIP) Processor -- 26R1.11 -- August 2026.*

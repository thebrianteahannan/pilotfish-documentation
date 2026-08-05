---
title: "PilotFish Compression (ZIP) Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **compresses** the transaction data stream into a ZIP archive containing a single entry. You specify the filename (and optional extension) for the entry inside the archive. An optional password enables ZIP-standard encryption.

![At a glance (plain English)](../../_shared/overview-images/overview-compression-zip.png){ width=95% }

- **Wraps** the current data stream into a single-entry ZIP file.
- **Names** the archive entry from configured File Name + Extension fields.
- **Encrypts** with ZIP-standard encryption when a password is provided (via zip4j).
- **Replaces** the transaction stream with the compressed bytes.

\newpage

# Purpose

Deep dive into **Compression (ZIP)** (`ZipProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-archive-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.archive.ZipProcessor` |
| Type string | `Compression (ZIP)` |
| Categories | `COMPRESSION` |

---

# 1. Conceptual model

```text
Transaction Data Stream
        |
        v
  Compression (ZIP) Processor
        |
        +-- no password -> java.util.zip.ZipOutputStream
        +-- password    -> zip4j ZipOutputStream (ZIP_STANDARD encryption)
        |
        v
  ZIP archive bytes -> setDataStream
```

---

# 2. High-level behavior (`processData`)

1. Read configured **ZIP File Password**; decide encrypted vs plain path.
2. Create `ByteArrayOutputStream` as target buffer.
3. **Plain path**: create `java.util.zip.ZipOutputStream`, put a `ZipEntry` named from
   File Name (+ "." + File Extension if non-empty), copy data stream, close entry.
4. **Encrypted path**: create zip4j `ZipOutputStream` with password char array;
   set `CompressionMethod.DEFLATE`, `CompressionLevel.NORMAL`, `EncryptionMethod.ZIP_STANDARD`;
   put next entry, copy data, close entry.
5. `data.setDataStream(new ByteArrayInputStream(bos.toByteArray()))`.
6. Return `data`. Streams closed in finally block.

---

# 3. Configuration reference


## File Name In Archive

| Property | Value |
|----------|-------|
| **UI label** | File Name In Archive |
| **Tag** | `fileNameTag` |
| **Type** | String |
| **Default** | empty |
| **Required** | yes |

Name of the single file inside the ZIP (without extension).

## File Extension In Archive

| Property | Value |
|----------|-------|
| **UI label** | File Extension In Archive |
| **Tag** | `fileExtensionTag` |
| **Type** | String |
| **Default** | empty |
| **Required** | no |

If non-empty, appended as `.{ext}` to the archive entry name.

## ZIP File Password

| Property | Value |
|----------|-------|
| **UI label** | ZIP File Password |
| **Tag** | `ZipPassword` |
| **Type** | Password |
| **Default** | empty |
| **Required** | no |

When set, enables zip4j encrypted output with ZIP_STANDARD encryption.


## Inherited AbstractProcessor options

| Tag | Label | Default | Description |
|-----|-------|---------|-------------|
| `ExecuteProcessor` | Conditional Execution | `true` | When false (or expression evaluates false), the processor is skipped entirely. Supports PilotFish enhanced expressions. |

---

# 4. Transaction attributes

None written by this processor.

---

# 5. Known quirks and caveats

**Entire stream buffered** -- both paths use `ByteArrayOutputStream`, so very large payloads consume heap.

**Single entry only** -- always produces a one-file archive.

**Encryption method is fixed** -- always `ZIP_STANDARD`; AES not selectable.

**Empty password treated as no password** -- `StringUtil.isEmpty` check.



---

# 6. Operational recommendations

| Goal | Guidance |
|------|----------|
| Large files | Monitor heap; consider streaming alternatives for multi-GB payloads |
| Security | ZIP_STANDARD encryption is weak; use transport-level TLS for sensitive data |
| Multi-file archives | Use ZIPArchiveCompressionProcessor instead |


---

# 7. Source index

| Topic | Path |
|-------|------|
| Compression (ZIP) | `com/pilotfish/eip/modules/archive/ZipProcessor.java` |
| Module JAR | `xcs-modules-archive-1.0.1.jar` |

*Deep-dive -- Compression (ZIP) Processor -- 26R1.11 -- August 2026.*

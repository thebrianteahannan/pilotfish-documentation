---
title: "PilotFish ZIP Archive Compression Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Compresses data in a ZIP file. Input is an XML file with XCSData root tag, and File tags for file content. File requires name and encoding attributes.

![At a glance (plain English)](../../_shared/overview-images/overview-zip-archive-compression.png){ width=95% }

- **Parse transaction stream as SAX XML.**
- **On startDocument: create ZipOutputStream (encrypted via zip4j if password set, s**...
- **For each <File path=... name=... encoding=...> at level 2:**
- **a. Write character content to temp file.**

\newpage

# Purpose

Deep dive into **ZIP Archive Compression** (`ZIPArchiveCompressionProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-archive-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.archive.ZIPArchiveCompressionProcessor` |
| Type string | `ZIP Archive Compression` |
| Categories | `COMPRESSION` |

---

# 1. High-level behavior (`processData`)

1. Parse transaction stream as SAX XML.
2. On startDocument: create ZipOutputStream (encrypted via zip4j if password set, standard java.util.zip otherwise).
3. For each <File path=... name=... encoding=...> at level 2:
   a. Write character content to temp file.
   b. On endElement: if encoding=base64, decode temp file.
   c. Add ZIP entry (path+name), copy temp bytes, close entry.
   d. Delete temp file.
4. On endDocument: close ZIP stream, set transaction to cache.

Password-protected ZIPs use zip4j with DEFLATE/NORMAL/ZIP_STANDARD encryption.

---

# 2. Configuration reference

## 2.1 ZIP File Password

| Property | Value |
|----------|-------|
| **UI label** | ZIP File Password |
| **Tag** | `ZipPassword` |
| **Type** | Password |
| **Default** | `empty` |
| **Nuance** | Password for encrypted ZIP creation (optional -- leave empty for no encryption) |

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

None written.

---

# 4. Known quirks and caveats

1. Input MUST be XCSData XML format (same as TAR Compression).
2. Password triggers zip4j library with ZIP_STANDARD encryption method.
3. No password = standard java.util.zip.ZipOutputStream.
4. Compression is always DEFLATE/NORMAL when encrypted.
5. Base64 decoding uses PilotFish Base64Utils.decodeFromBase64 (stream version).
6. Temp file names may fail with special characters in entry names.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Input format | Use XCSData XML structure with <File> elements |
| Encryption | Set password for AES-encrypted archives; leave empty for standard ZIP |
| Pairing | Use with ZIP Archive Decompression for round-trip workflows |

---

# 6. Source index

| Topic | Path |
|-------|------|
| ZIP Archive Compression processor | `com/pilotfish/eip/modules/archive/ZIPArchiveCompressionProcessor.java` |
| Module JAR | `xcs-modules-archive-1.0.1.jar` |
| AbstractProcessor | `com/pilotfish/eip/extend/AbstractProcessor.java` |

*Deep-dive -- ZIP Archive Compression Processor -- 26R1.11 -- August 2026.*
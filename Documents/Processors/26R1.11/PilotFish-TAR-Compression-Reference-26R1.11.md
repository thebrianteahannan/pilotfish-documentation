---
title: "PilotFish TAR Compression Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Compresses data in a TAR file. Input is an XML file with XCSData root tag, and File tags for file content. File requires name and encoding attributes.

![At a glance (plain English)](../../_shared/overview-images/overview-tar-compression.png){ width=95% }

- **Parse transaction stream as SAX XML.**
- **On startDocument: create TarOutputStream backed by file cache.**
- **For each <File path="..." name="..." encoding="..."> at level 2:**
- **a. Create temp file, write character content to it.**

\newpage

# Purpose

Deep dive into **TAR Compression** (`TARCompressionProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-archive-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.archive.TARCompressionProcessor` |
| Type string | `TAR Compression` |
| Categories | `COMPRESSION` |

---

# 1. High-level behavior (`processData`)

1. Parse transaction stream as SAX XML.
2. On startDocument: create TarOutputStream backed by file cache.
3. For each <File path="..." name="..." encoding="..."> at level 2:
   a. Create temp file, write character content to it.
   b. On endElement: if encoding=base64, decode temp file to new temp.
   c. Set TarEntry size from temp file length.
   d. Write entry to TAR stream, copy file bytes, close entry.
   e. Delete temp file.
4. On endDocument: close TAR stream, set transaction to cache InputStream.

---

# 2. Configuration reference

No user-configurable options for this processor.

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

1. Input MUST be well-formed XML with <XCSData><File .../></XCSData> structure.
2. File path + name are concatenated for the TAR entry name.
3. Base64 decoding uses 4-byte chunks (legacy behavior).
4. Temp files use entry name as prefix -- may fail on very long names or special chars.
5. No compression level config -- TAR is archive-only (no deflate).

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Input format | Ensure upstream produces XCSData XML -- use ZIP Decompression output as template |
| Large files | Temp files are used per entry; ensure sufficient disk space |
| Encoding | Set encoding attribute to 'base64' for binary, omit or '' for text |

---

# 6. Source index

| Topic | Path |
|-------|------|
| TAR Compression processor | `com/pilotfish/eip/modules/archive/TARCompressionProcessor.java` |
| Module JAR | `xcs-modules-archive-1.0.1.jar` |
| AbstractProcessor | `com/pilotfish/eip/extend/AbstractProcessor.java` |

*Deep-dive -- TAR Compression Processor -- 26R1.11 -- August 2026.*
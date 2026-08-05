---
title: "PilotFish ZIP Archive Decompression Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Decompresses data in a ZIP archive containing multiple files.

![At a glance (plain English)](../../_shared/overview-images/overview-zip-archive-decompression.png){ width=95% }

- **If password is set: delegate to processEncryptedData (zip4j library).**
- **Otherwise: open standard ZipInputStream over transaction data.**
- **Write <XCSData> root element.**
- **For each ZipEntry:**

\newpage

# Purpose

Deep dive into **ZIP Archive Decompression** (`ZIPArchiveDecompressionProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-archive-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.archive.ZIPArchiveDecompressionProcessor` |
| Type string | `ZIP Archive Decompression` |
| Categories | `COMPRESSION` |

---

# 1. High-level behavior (`processData`)

1. If password is set: delegate to processEncryptedData (zip4j library).
2. Otherwise: open standard ZipInputStream over transaction data.
3. Write <XCSData> root element.
4. For each ZipEntry:
   a. If directory: track path.
   b. If file: determine MIME type, choose encoding.
   c. If ForceBase64 or binary: Base64-encode entry bytes.
   d. If XML: copy raw.
   e. Else: wrap in CDATA.
5. Write </XCSData>, close, replace transaction stream.

Encrypted path: write stream to temp file, open with ZipFile, iterate FileHeaders.

---

# 2. Configuration reference

## 2.1 Always Encode to Base64

| Property | Value |
|----------|-------|
| **UI label** | Always Encode to Base64 |
| **Tag** | `ForceBase64Encoding` |
| **Type** | Boolean |
| **Default** | `false` |
| **Nuance** | Force all entries to Base64 encoding regardless of type |

## 2.2 ZIP File Password

| Property | Value |
|----------|-------|
| **UI label** | ZIP File Password |
| **Tag** | `ZipPassword` |
| **Type** | Password |
| **Default** | `empty` |
| **Nuance** | Password for encrypted ZIP files |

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

None explicitly set (unlike TAR which sets archiveFileCount).

---

# 4. Known quirks and caveats

1. Password triggers zip4j path -- requires temp file materialization of entire ZIP.
2. Standard path uses java.util.zip.ZipInputStream (streaming).
3. Output XML uses same XCSData format as TAR Decompression.
4. Encrypted path uses Base64OutputStream (Apache Commons Codec) vs Base64Utils for standard.
5. MIME type detection uses MimetypesFileTypeMap -- may misclassify.
6. Directory path tracking only appends (no hierarchical pop).

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Encrypted ZIPs | Provide password; processor handles both standard and encrypted |
| Downstream | Output XML can be processed by XPath or TAR/ZIP Compression for repackaging |
| Memory | Standard path streams directly; encrypted path needs full temp file |

---

# 6. Source index

| Topic | Path |
|-------|------|
| ZIP Archive Decompression processor | `com/pilotfish/eip/modules/archive/ZIPArchiveDecompressionProcessor.java` |
| Module JAR | `xcs-modules-archive-1.0.1.jar` |
| AbstractProcessor | `com/pilotfish/eip/extend/AbstractProcessor.java` |

*Deep-dive -- ZIP Archive Decompression Processor -- 26R1.11 -- August 2026.*
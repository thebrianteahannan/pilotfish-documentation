---
title: "PilotFish ZIP Decompress To Directory Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Decompresses ZIP archive to a directory.

![At a glance (plain English)](../../_shared/overview-images/overview-zip-decompress-to-directory.png){ width=95% }

- **If password set: delegate to encrypted handler (zip4j).**
- **Resolve Target Directory; create if needed.**
- **If Source Is File: load external ZIP file from path; else use transaction stream**...
- **Open ZipInputStream.**

\newpage

# Purpose

Deep dive into **ZIP Decompress To Directory** (`ZIPArchiveDecompressToDirProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-archive-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.archive.ZIPArchiveDecompressToDirProcessor` |
| Type string | `ZIP Decompress To Directory` |
| Categories | `COMPRESSION` |

---

# 1. High-level behavior (`processData`)

1. If password set: delegate to encrypted handler (zip4j).
2. Resolve Target Directory; create if needed.
3. If Source Is File: load external ZIP file from path; else use transaction stream.
4. Open ZipInputStream.
5. For each entry:
   a. Directory: create on disk, record in XML.
   b. File: extract to target path, record in XML with name/path/size.
6. Build summary XML document: <XCSData><File .../><Directory .../><ZipFileData .../></XCSData>.
7. Set transaction attributes: entrycount, filecount, directorycount, (externalzipfile if applicable).
8. Serialize XML to transaction stream.

---

# 2. Configuration reference

## 2.1 Target Directory

| Property | Value |
|----------|-------|
| **UI label** | Target Directory |
| **Tag** | `TargetDirectory` |
| **Type** | Path |
| **Default** | `empty` |
| **Nuance** | Directory where ZIP contents are extracted (required) |

## 2.2 Source Is File

| Property | Value |
|----------|-------|
| **UI label** | Source Is File |
| **Tag** | `LoadExternalZipFile` |
| **Type** | Boolean |
| **Default** | `false` |
| **Nuance** | Use an external file instead of transaction data as ZIP source |

## 2.3 Source File

| Property | Value |
|----------|-------|
| **UI label** | Source File |
| **Tag** | `ExternalZipFileName` |
| **Type** | Path (visible when Source Is File=true) |
| **Default** | `empty` |
| **Nuance** | Path to external ZIP file |

## 2.4 ZIP File Password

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

Sets: com.pilotfish.eip.zip.entrycount, com.pilotfish.eip.zip.filecount, com.pilotfish.eip.zip.directorycount, com.pilotfish.eip.zip.externalzipfile (if external)

---

# 4. Known quirks and caveats

1. Creates target directory if it does not exist (Files.createDirectories).
2. Output XML includes ZipFileData summary element with counts.
3. External ZIP file must exist and not be a directory.
4. Encrypted path uses zip4j extractFile per entry.
5. Empty or corrupted ZIP throws EIPException immediately.
6. File paths use platform file separator -- output XML reflects OS paths.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| File extraction | Use when you need files on disk rather than in-memory XML |
| Automation | Combine with Directory Listener to process extracted files |
| External source | Enable Source Is File for ZIP files already on disk |

---

# 6. Source index

| Topic | Path |
|-------|------|
| ZIP Decompress To Directory processor | `com/pilotfish/eip/modules/archive/ZIPArchiveDecompressToDirProcessor.java` |
| Module JAR | `xcs-modules-archive-1.0.1.jar` |
| AbstractProcessor | `com/pilotfish/eip/extend/AbstractProcessor.java` |

*Deep-dive -- ZIP Decompress To Directory Processor -- 26R1.11 -- August 2026.*
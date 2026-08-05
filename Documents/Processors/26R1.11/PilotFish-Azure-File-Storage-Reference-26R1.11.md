---
title: "PilotFish Azure File Storage Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **performs operations against Azure File Storage** (file shares) -- uploading transaction data to a file, downloading a file into the transaction, or deleting a file.

![At a glance (plain English)](../../_shared/overview-images/overview-azure-file-storage.png){ width=95% }

- **Supports** Upload, Download, and Delete operations on Azure File Shares.
- **Creates** directories automatically on upload if configured.
- **Configurable** overwrite protection.
- **Uses** Azure Storage Account connection string authentication.

\newpage

# Purpose

Deep dive into **Azure File Storage** (`AzureFileStorageProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-azure-1.0.1.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.modules.azure.storage.AzureFileStorageProcessor` |
| Processor type string | `Azure File Storage` |
| Categories | `AZURE, FILESYSTEM, WEB, SPECIAL_PROTOCOL` |

---

# 1. High-level behavior (`processData`)

1. Read operation, file share, directory, filename, and flags from config.
2. Connect to Azure Storage Account.
3. Get file client -> share -> root directory -> sub-directory -> file reference.
4. **Download**: download to ByteArrayOutputStream, set as data stream.
5. **Upload**: optionally create directory; check overwrite; read bytes; upload.
6. **Delete**: call `cloudFile.delete()`.
7. Log operation at debug level.
8. On StorageException/IOException/URISyntaxException -> EIPException.

---

# 2. Configuration reference

## 3.1 Azure Storage Account (shared)

Provided by `AzureStorageConfiguration.getAccountConfiguration()`.

## 3.2 File Operation

| Property | Value |
|----------|-------|
| **UI label** | File Operation |
| **Tag** | `FileOperation` |
| **Type** | Multiple choice |
| **Choices** | `Upload`, `Download`, `Delete` |
| **Default** | first (Upload) |

## 3.3 File Share Reference

| Property | Value |
|----------|-------|
| **UI label** | File Share Reference |
| **Tag** | `FileShare` |
| **Type** | String |
| **Required** | yes |

## 3.4 File Directory

| Property | Value |
|----------|-------|
| **UI label** | File Directory |
| **Tag** | `FileDirectory` |
| **Type** | String |
| **Default** | empty (root) |

## 3.5 File Name

| Property | Value |
|----------|-------|
| **UI label** | File Name |
| **Tag** | `FileName` |
| **Type** | String |
| **Required** | yes |

## 3.6 Create Directory If Not Exists (Advanced)

| Property | Value |
|----------|-------|
| **Tag** | `CreateDirectory` |
| **Type** | Boolean |
| **Default** | `true` |
| **Visible when** | Operation = Upload |

## 3.7 Upload Overwrite Enabled (Advanced)

| Property | Value |
|----------|-------|
| **Tag** | `UploadOverwrite` |
| **Type** | Boolean |
| **Default** | `true` |
| **Visible when** | Operation = Upload |

## 3.8 Inherited AbstractProcessor options

| Tag | Label | Type | Default |
|-----|-------|------|---------|
| `ExecuteProcessor` | Conditional Execution | Boolean | `true` |

---

# 3. Transaction attributes

None written by this processor.

---

# 4. Known quirks and caveats

1. **SMB-based** -- Azure File Storage uses SMB protocol; differs from Blob Storage.
2. **Single-level directory** -- only one directory level from root is referenced.
3. **Overwrite check** -- calls `cloudFile.exists()` before upload.
4. **Empty directory = root** -- empty string uses share root.
5. **Full bytes in memory** -- upload reads all bytes via IOUtils.toByteArray.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| SMB replacement | Use for legacy systems that need file-share semantics |
| Nested directories | May need to chain directory references for deep paths |
| Large files | Watch memory usage |

---

# 6. Source index (this WAR)

| Topic | Path |
|-------|------|
| Azure File Storage | `com/pilotfish/modules/azure/storage/AzureFileStorageProcessor.java` |
| Module JAR | `xcs-modules-azure-1.0.1.jar` |

---

*Deep-dive documentation -- Azure File Storage Processor -- 26R1.11 -- August 2026.*

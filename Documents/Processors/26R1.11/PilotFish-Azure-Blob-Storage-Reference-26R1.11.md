---
title: "PilotFish Azure Blob Storage Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **performs operations against Azure Blob Storage** -- uploading transaction data to a blob, downloading a blob into the transaction, or deleting a blob.

![At a glance (plain English)](../../_shared/overview-images/overview-azure-blob-storage.png){ width=95% }

- **Supports** Upload, Download, and Delete operations.
- **Handles** Append, Block, and Page blob types.
- **Configurable** overwrite protection and auto-directory creation.
- **Uses** Azure Storage Account connection string authentication.

\newpage

# Purpose

Deep dive into **Azure Blob Storage** (`AzureBlobStorageProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-azure-1.0.1.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.modules.azure.storage.AzureBlobStorageProcessor` |
| Processor type string | `Azure Blob Storage` |
| Categories | `AZURE, WEB, SPECIAL_PROTOCOL, FILESYSTEM` |

---

# 1. High-level behavior (`processData`)

1. Read operation, blob type, container, directory, and blob name from config.
2. Connect to Azure Storage Account via AzureStorageConfiguration.
3. Get blob client -> container -> directory -> blob reference (typed).
4. **Download**: download blob bytes to ByteArrayOutputStream, set as data stream.
5. **Upload**: check overwrite protection; read transaction bytes; upload to blob.
6. **Delete**: call `cloudBlob.delete()`.
7. Log operation at debug level.
8. On StorageException/IOException/URISyntaxException -> EIPException.

---

# 2. Configuration reference

## 3.1 Azure Storage Account (shared)

Provided by `AzureStorageConfiguration.getAccountConfiguration()` -- connection string fields.

## 3.2 Blob Operation

| Property | Value |
|----------|-------|
| **UI label** | Blob Operation |
| **Tag** | `BlobOperation` |
| **Type** | Multiple choice |
| **Choices** | `Upload`, `Download`, `Delete` |
| **Default** | first (Upload) |
| **Tooltip** | Operation to perform on the file |

## 3.3 Blob Type

| Property | Value |
|----------|-------|
| **UI label** | Blob Type |
| **Tag** | `BlobType` |
| **Type** | Multiple choice |
| **Choices** | `Append`, `Block`, `Page` |
| **Default** | `Block` |
| **Tooltip** | The type of Blob on Azure Storage |

## 3.4 Blob Container

| Property | Value |
|----------|-------|
| **UI label** | Blob Container |
| **Tag** | `BlobContainer` |
| **Type** | String |
| **Required** | yes |

## 3.5 Blob Directory

| Property | Value |
|----------|-------|
| **UI label** | Blob Directory |
| **Tag** | `BlobDirectory` |
| **Type** | String |
| **Default** | empty (root) |

## 3.6 Blob Name

| Property | Value |
|----------|-------|
| **UI label** | Blob Name |
| **Tag** | `BlobName` |
| **Type** | String |
| **Required** | yes |

## 3.7 Create Directory If Not Exists (Advanced)

| Property | Value |
|----------|-------|
| **Tag** | `CreateDirectory` |
| **Type** | Boolean |
| **Default** | `true` |
| **Visible when** | Operation = Upload |

## 3.8 Upload Overwrite Enabled (Advanced)

| Property | Value |
|----------|-------|
| **Tag** | `UploadOverwrite` |
| **Type** | Boolean |
| **Default** | `true` |
| **Visible when** | Operation = Upload |

## 3.9 Inherited AbstractProcessor options

| Tag | Label | Type | Default |
|-----|-------|------|---------|
| `ExecuteProcessor` | Conditional Execution | Boolean | `true` |

---

# 3. Transaction attributes

None written by this processor.

---

# 4. Known quirks and caveats

1. **Classic SDK** -- uses `com.microsoft.azure.storage` (not the newer azure-storage-blob v12).
2. **Upload reads all bytes** -- full byte array in memory (IOUtils.toByteArray).
3. **Overwrite check** -- calls `cloudBlob.exists()` before upload when disabled.
4. **Directory is virtual** -- Azure blob directories are prefix-based, not real folders.
5. **Page blobs** -- data size must be multiple of 512 bytes.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Large files | Monitor memory; consider streaming alternatives for multi-GB blobs |
| Idempotency | Disable overwrite protection carefully |
| Modern SDK | This uses legacy SDK; functionality is equivalent |

---

# 6. Source index (this WAR)

| Topic | Path |
|-------|------|
| Azure Blob Storage | `com/pilotfish/modules/azure/storage/AzureBlobStorageProcessor.java` |
| Module JAR | `xcs-modules-azure-1.0.1.jar` |

---

*Deep-dive documentation -- Azure Blob Storage Processor -- 26R1.11 -- August 2026.*

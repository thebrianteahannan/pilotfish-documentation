---
title: "PilotFish Google Cloud Storage Transport -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Think of this as a **Google Cloud Storage outbox**. The finished transaction is written as a blob into a GCS bucket folder/file name you choose. If the blob already exists you can overwrite it or create a timestamped unique name.

![At a glance (plain English)](../../_shared/overview-images/overview-google-cloud-storage-transport.png){ width=95% }

- **Writes** transaction bytes into a GCS bucket path.
- **Authenticates** with a JSON service-account key file.
- **Supports** Create New (timestamp suffix) or Overwrite.
- **Publishes** blob name / bucket / content-type / encoding attributes.

\newpage

# Purpose

Deep dive into the **Google Cloud Storage** transport: path construction, conflict renaming, content metadata, attributes, and JSON-key auth via `GoogleCloudUtil`.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-gce-1.0.2.jar` |
| Core JAR | `xcs-core-1.2.6.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.googlecloud.GoogleCloudStorageTransport` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../GoogleCloudStorageTransport.java` |
| Transport type string | `Google Cloud Storage` |
| Description | `Write files to Google Cloud Storage` |

| Category | `(from module; filesystem/cloud style)` |

> Derived from WAR bytecode (CFR). Narrative follows executable logic in `executeTransport` / `sendData`.

---

# 1. Conceptual model

```text
JSON key -> Storage client
        |
        v
 path = TargetDirectory/ + FileName [+ .Ext]
        |
        v
 exists && Create New -> append _yyyyMMddHHmmss before ext
        |
        v
 storage.create(BlobInfo, bytes)
        |
        v
 set googlecloud.* attributes
```


---

# 2. High-level behavior

From `GoogleCloudStorageTransport.executeTransport`:

1. `GoogleCloudUtil.getStorage(manager, loader, data)` using **JSON Key File**.
2. Normalize **Target Directory**: empty -> bucket root; else ensure trailing `/`.
3. Build path = dir + FileName [+ `.` + FileExtension].
4. `storage.get(BlobId)` for existing blob.
5. If exists and **If file exists** = `Create New`: rename via FilenameUtils path/base + `_yyyyMMddHHmmss` + `.` + ext.
6. Build `BlobInfo` with optional Content Type / Content Encoding.
7. `storage.create(blobInfo, IOUtils.toByteArray(stream))` -- full body buffered.
8. Set attributes from created blob.
9. IOException -> `EIPException("Unable to write to Google Cloud Storage")`.


---

# 3. Configuration reference

## 3.1 Module-specific options

| UI label | Tag | Type | Default | Tab | Required | Nuances |
|----------|-----|------|---------|-----|----------|---------|
| Bucket Name | `BucketName` | String | `""` | Basic | Yes | GCS bucket |
| Target Directory | `TargetDirectory` | String | `""` | Basic | No | Prefix; `/` auto-appended |
| Target File Name | `FileName` | String | `""` | Basic | Yes | Base name |
| Target File Extension | `FileExtension` | String | `""` | Basic | No | Dotted when non-empty |
| Content Type | `ContentType` | String | `""` | Advanced | No | MIME type |
| Content Encoding | `ContentEncoding` | String | `UTF-8` | Advanced | No | Applied when non-empty (default non-empty) |
| If file exists | `IfExists` | Choice | `Create New` (index 0) | Advanced | No | `Create New`, `Overwrite` |
| JSON Key File | `JsonKey` | Path | `""` | Credentials | Yes | Service account JSON; tooltip has typo "Gooadgle" |



## Inherited AbstractTransport lifecycle

From `AbstractTransport.sendData`:

1. `checkRequiredData(data)`
2. `executeTransport(data)`
3. On any exception: `setTransactionStateError()` then wrap as `EIPException("Error executing transport", e)`
4. On success: `setTransactionStateComplete()`

`supportsBatchSynchronization()` defaults to `false`. Redis (EvalXML) overrides `sendData` and does not re-wrap through the AbstractTransport path in the same way (see Redis section).


---

# 4. Runtime algorithms

### Create New stamp

Format constant `yyyyMMddHHmmss` via `SimpleDateFormat` (not millisecond precision -- collisions possible under burst).

Path rebuild:

```text
FilenameUtils.getPath(filePath) + getBaseName + "_" + stamp + "." + getExtension
```

If extension was empty, `"." + ""` can produce a trailing `.` on the new name.

### Overwrite

No special branch -- `storage.create` writes the blob (GCS create replaces content for same name).


---

# 5. Transaction attributes

Registered (type String) and set after create:

| Attribute key | Meaning |
|---------------|---------|
| `com.pilotfish.googlecloud.blobName` | Created blob name/path |
| `com.pilotfish.googlecloud.bucketName` | Bucket |
| `com.pilotfish.googlecloud.blobContentType` | Content type |
| `com.pilotfish.googlecloud.blobContentEncoding` | Content encoding |


---

# 6. Worked example

Bucket `pf-outbound`, Target Directory `claims`, File Name `batch`, Extension `xml`, If file exists Create New:

First write -> `claims/batch.xml`. Concurrent second write within same second may collide; otherwise becomes `claims/batch_20260804193055.xml`.


---

# 7. Known quirks and caveats

1. **Full body buffering** via `toByteArray` -- watch heap for large files.
2. **Content Encoding default UTF-8** is always applied unless cleared -- may be incorrect for binary/gzip blobs.
3. **Timestamp collisions** in Create New under multi-thread / same-second load.
4. Tooltip typo "Gooadgle Cloud Storage" in JSON Key File help text.
5. No Append mode (unlike S3 transport).


---

# 8. Operational recommendations

| Goal | Guidance |
|------|----------|
| Unique objects | Create New + include transaction id in FileName |
| Binary uploads | Clear or set Content Encoding appropriately; set Content Type |
| Auth | Restrict JSON key IAM to needed bucket write roles |
| Traceability | Read `com.pilotfish.googlecloud.blobName` after transport |

---

# 9. Source index (this WAR)

| Topic | Path under `war-pipeline/decompiled/eip-26R1.11/` |
|-------|---------------------------------------------------|
| GCS transport | `com/pilotfish/eip/modules/googlecloud/GoogleCloudStorageTransport.java` |
| GCS util | `com/pilotfish/eip/modules/googlecloud/GoogleCloudUtil.java` |
| Module JAR | `war-pipeline/jars/eip-26R1.11/xcs-modules-gce-1.0.2.jar` |

---

# 10. Pipeline provenance

```text
PilotFish WARs/eip.war.hs.26R1.11
  -> xcs-modules-gce-1.0.2.jar
  -> CFR decompile
  -> Documents/Transports/26R1.11/PilotFish-Google-Cloud-Storage-Transport-Reference-26R1.11.(md|pdf)
```

*Deep-dive documentation from WAR decompile -- Google Cloud Storage Transport -- 26R1.11 -- August 2026.*

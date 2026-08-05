---
title: "Google Cloud Storage Listener -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This listener **polls a Google Cloud Storage bucket** for blob objects, reads their bytes, and starts PilotFish transactions. You can scan a prefix, optionally include sub-folders, or fetch one specific object path. After pickup it can delete the blob or move it to another bucket/folder inside GCS.

![At a glance (plain English)](../../_shared/overview-images/overview-google-cloud-storage-listener.png){ width=95% }

- **Polls** GCS on **Polling Interval** (seconds).
- **Authenticates** with a JSON service account key file.
- **Caps** transactions per cycle via **Max Transactions Per Run**.
- **Post-process** Delete or Move within Google Cloud Storage.

\newpage

# Purpose

Deep dive into **Google Cloud Storage** listener: bucket listing, prefix/sub-folder filtering, full-path mode, and GCS-native post-process.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-gce-1.0.2.jar` |
| Core JAR | `xcs-core-1.2.6.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.googlecloud.GoogleCloudStorageListener` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../GoogleCloudStorageListener.java` |
| Listener type string | `Google Cloud Storage` |
| Description | `A listener that retrieves data from Google Cloud Storage` |


---

# 1. High-level behavior

1. **Engage:** `scheduleAtFixedRate(doListening, 1s, PollingInterval)`.
2. **Each poll:** increment `pollingCycleID`; `GoogleCloudUtil.getStorage()` from JSON key.
3. **Full path mode:** get blob by bucket + **File Path**; dispatch; `postProcessBlob`.
4. **Directory mode:** `storage.list(bucket)`; stream filter by prefix/sub-folder; `limit(MaximumCombinedTransactions)`; per blob get content, dispatch, post-process.
5. **Disengage:** shutdown executor.

```text
doListening()
  ++pollingCycleID
  storage = GoogleCloudUtil.getStorage(JsonKey)
  [UseFullFilePath?] useFullFilePath / pollDirectory
    dispatchListeners(bytes, attrs)
    postProcessBlob (delete | move | noop)
```

---

# 2. Configuration reference

## 2.1 Basic

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| Polling Interval | `PollingInterval` | `30` | Seconds |
| Bucket Name | `BucketName` | `""` | Required |
| Polling Directory | `PollingDirectory` | `""` | Optional prefix filter |
| Include Sub-Folders | `IncludeSubFolders` | false | When false, only direct children of prefix |
| Specify Full File Path | `UseFullFilePath` | false | Single blob per poll |
| File Path | `FullPathToFile` | `""` | Blob name when full path enabled |
| Max Transactions Per Run | `MaximumCombinedTransactions` | `250` | Advanced tab |

## 2.2 Credentials

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| JSON Key File | `JsonKey` | `""` | Service account key path (required) |

## 2.3 Post-process

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| Post-Process Action | `PostProcess` | *(unconfigured)* | Do Nothing / Delete / Move |
| Move to Bucket | `MoveBucket` | `""` | Blank = same bucket |
| Move to Directory | `MoveDir` | `""` | Target folder in bucket |

## 2.4 Scheduling

Inherited scheduler configuration.

---

# 3. Runtime algorithms

### Directory filter

When **Polling Directory** set, blob name must `startsWith` prefix. Without **Include Sub-Folders**, name after removing prefix must not contain `/` (direct children only). Empty prefix scans whole bucket with same sub-folder rule.

### Post-process Move

Deletes source blob, creates new blob at `{MoveDir}/{filename}` in **Move to Bucket** (or source bucket), preserving content type and encoding.

### Full path double increment

`useFullFilePath()` increments `pollingCycleID` again (already incremented in `doListening`) -- cycle ID jumps by 2 in that mode.

---

# 4. Transaction attributes

| Attribute | Type | Meaning |
|-----------|------|---------|
| `com.pilotfish.googlecloud.blobName` | String | Full blob path/name |
| `com.pilotfish.googlecloud.bucketName` | String | Bucket name |
| `com.pilotfish.googlecloud.blobContentType` | String | Content-Type |
| `com.pilotfish.googlecloud.blobContentEncoding` | String | Content-Encoding |
| `com.pilotfish.PollingCycleID` | Integer | Poll cycle counter |

---

# 5. Worked example

Bucket `data-in`, prefix `incoming/`, **Include Sub-Folders** false, **Max Transactions Per Run** = 100:

```text
incoming/file1.csv   -> picked up
incoming/sub/x.csv   -> skipped (sub-folder)
other/file2.csv      -> skipped (wrong prefix)
```

**Post-Process Action** = Move, **Move to Directory** = `archive/` -> blob recreated under `archive/file1.csv`, original deleted.

---

# 6. Known quirks

1. **No file name/extension filters** -- all blobs matching prefix pass.
2. **Full path mode double-increments** polling cycle ID.
3. **Post-process runs after dispatch** in same thread (delete/move immediately after notify).
4. **List uses default list options** -- no explicit delimiter; may include many objects per poll.
5. Move path always uses `{folder}/{filename}` even when MoveDir empty (root + filename).

---

# 7. Operational recommendations

| Goal | Settings |
|------|----------|
| Flat inbox folder | Polling Directory + Include Sub-Folders false |
| Recursive pickup | Include Sub-Folders true |
| Archive in GCS | Post-Process Move + Move to Directory |
| Single known file | Specify Full File Path |
| Limit burst size | Maximum Combined Transactions |

---

# 8. Inherited AbstractListener options

Same base set as other listeners: Initialize on trigger only (`IS_TRIGGERABLE_LISTENER`), CLI (`CLIAllowed`), Restart on error, FIFO queue, throttling (None/Timed/Concurrent), inactivity monitor, scheduling tabs. See Directory Listener reference for dependency details.

---

# 9. Source index

| Topic | Path |
|-------|------|
| GoogleCloudStorageListener | `com/pilotfish/eip/modules/googlecloud/GoogleCloudStorageListener.java` |
| GoogleCloudUtil | `com/pilotfish/eip/modules/googlecloud/GoogleCloudUtil.java` |

*Deep-dive documentation from WAR decompile -- 26R1.11 -- August 2026.*

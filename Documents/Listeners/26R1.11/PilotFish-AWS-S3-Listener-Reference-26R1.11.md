---
title: "AWS S3 Listener -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Think of this as a **remote folder watcher for Amazon S3**. On a timer it lists objects under a bucket prefix, downloads matches, and starts a PilotFish transaction for each one (or combines them). After pickup it can delete the object, copy it to a local folder, or leave it.

![At a glance (plain English)](../../_shared/overview-images/overview-aws-s3-listener.png){ width=95% }

- **Polls** an S3 bucket prefix on a schedule (similar to Directory / FTP listeners).
- **Filters** by name, extension, folder path regex, and file age.
- **Supports** single-key mode, sub-folder scan, combine-files, and tokenized splitting.
- **Cleans up** S3 objects after download when Delete or Move is configured.

\newpage

# Purpose

Deep dive into the **AWS S3** listener in **`eip.war.hs.26R1.11`**: S3 listing, acceptance filters, get/delete/move, combine mode, tokenizers, and AWS credential wiring.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-aws-s3-1.0.3.jar` |
| Core JAR | `xcs-core-1.2.6.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.awss3.AwsS3Listener` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../AwsS3Listener.java` |
| Listener type string | `AWS S3` |
| Description | `Monitors the specified AWS S3 bucket for new files.` |
| Help ID | `console.listener.aws` |

---

# 1. High-level behavior

1. **Engage:** single-thread scheduler runs `doListening()` every **Polling interval** (seconds), initial delay 1s.
2. **Each poll:** build `S3Client` from `AwsS3Credentials` / `AwsCredentialsHelper`, then list or get objects.
3. **Directory mode:** increment `pollingCycleID`, list with prefix, apply `accept()`, cap at **Max Transactions Per Run**.
4. **Full path mode:** when **Specify full file path** = Enabled, `getObject` on **Path to file/folder** only.
5. **Per object:** `getObject`; if post-process is not Keep, **delete immediately** after opening stream; copy bytes to cache; dispatch (or append to combine cache).
6. **Disengage:** scheduler stops; client closed each poll in `finally`.

```text
doListening()
  s3Client = AwsS3Credentials.getAmazonClient()
  [UseFullFilePath?] processFile(single key)
  else getBucketContent(prefix) -> handleFiles()
    for each key: processFile -> sendFile / CombineFilesCache
  s3Client.close()
```

---

# 2. Configuration reference

## 2.1 Basic

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| Bucket Name | `BUCKET_NAME` | `""` | Required |
| Polling interval | `PollingInterval` | `30` | Seconds |
| Polling directory | `PollingDirectory` | `""` | Prefix within bucket |
| File/folder name restriction | `FileNameRestriction` | `""` | Substring or full regex on base name |
| File extension restriction | `FileExtensionRestriction` | `""` | Comma-separated list |
| Specify full file path | `UseFullFilePath` | Disabled | Enabled / Disabled |
| Path to file/folder | `FullPathToFile` | `""` | Object key when full path enabled |

## 2.2 Post-process tab

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| Postprocess operation | `PostProcessOperation` | *(unconfigured)* | Delete / Move / Keep |
| Target directory | `TargetDirectory` | `""` | Local path for Move (writeability checked) |

## 2.3 Advanced

| Label | Tag | Default | Nuances |
|-------|-----|---------|---------|
| Max Transactions Per Run | `SerializedTransactionsTag` | `250` | Range 1-1000; listing stops at cap |
| Include sub-folders | `SubFolderIterationTag` | false | When false, rejects keys with `/` in relative path |
| Full folder path restriction | `FullFolderPathRestrictionsTag` | `""` | Regex must match full key |
| Combine files into one stream | `CombineFiles` | false | Single transaction for all matches in cycle |
| Number of header lines | `HeaderLines` | `0` | Skip duplicate headers when combining |
| Include Metadata as Attributes | `INCLUDE_S3_METADATA` | false | Prefix `aws.s3.metadata.raw.*` |
| Tokenizers | `Tokenizers` | `""` | `NEWLINE`, custom delimiter, or `LENGTH n` |

## 2.4 Criteria tab

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| Min seconds since file modified | `MinSecondsSinceFileModified` | `10` | Skips recently modified objects |
| Min days since file modified | `MinDaysSinceFileModified` | `-1` | Disabled when -1 |
| Max days since file modified | `MaxDaysSinceFileModified` | `-1` | Disabled when -1 |

## 2.5 Credentials

From `AwsCredentialsHelper.getCredentialDescriptor()` via `AwsS3Credentials`: region (`RegionSelection`), access keys, instance profile, etc.

## 2.6 Scheduling tab

Inherited scheduler configuration.

---

# 3. Runtime algorithms

### Listing (`getBucketContent`)

Uses legacy `ListObjects` (v1-style) with optional marker pagination. Prefix = **Polling directory**. Stops when accepted keys reach **Max Transactions Per Run** or listing completes.

### Acceptance (`accept`)

1. Reject keys ending with `/` (folder placeholders).
2. If **Include sub-folders** false, reject when relative path contains `/`.
3. **File name restriction:** base name must contain substring **or** match as full regex.
4. **Full folder path restriction:** key must match regex (when set).
5. **Extension restriction:** extension in comma list (lowercased).
6. **Min seconds since modified:** reject if lastModified within N seconds.
7. **Min/Max days since modified:** age window when not `-1`.

### Post-process timing

When post-process is Delete or Move, `deleteObject` runs **immediately after** `getObject` succeeds, **before** stream is copied to cache and **before** route runs. Move copies bytes to local **Target directory** after cache fill.

### Tokenizers (`sendTransactions`)

When **Tokenizers** set: reads entire cache to memory, splits by newline/delimiter or fixed `LENGTH n`, emits multiple `notifyListeners` with `com.pilotfish.BatchId` / `com.pilotfish.BatchSize`. Otherwise single `dispatchListeners`.

---

# 4. Transaction attributes

| Attribute | Type | Meaning |
|-----------|------|---------|
| `com.pilotfish.awss3.BucketName` | String | Registered as bucket name; **runtime sets object key** (see quirks) |
| `com.pilotfish.FileName` | String | Base name without extension |
| `com.pilotfish.FileExtension` | String | Extension |
| `com.pilotfish.FileSize` | Integer | Content length from GetObjectResponse |
| `com.pilotfish.PollingCycleID` | Integer | Incremented each directory poll with matches |
| `com.pilotfish.PollingCycleSize` | Integer | Count of objects in listing batch |
| `com.pilotfish.RelativeSourceFolderPath` | String | Key relative to polling prefix |
| `aws.s3.metadata.raw.{key}` | String | User metadata when Include Metadata enabled |
| `com.pilotfish.BatchId` / `com.pilotfish.BatchSize` | Integer | When tokenizers used |

---

# 5. Worked example

Bucket `inbound`, prefix `orders/`, **Max Transactions Per Run** = 2, three matching keys:

```text
orders/a.xml
orders/b.xml
orders/sub/c.xml
```

Poll 1: processes `a.xml` and `b.xml` (order from S3 listing). Poll 2 picks up `c.xml` if still present. With **Combine files** enabled, all three append into one stream (header lines skipped after first file).

---

# 6. Known quirks

1. **`com.pilotfish.awss3.BucketName` attribute stores the object key**, not the bucket name (`createTransactionAttributes` bug).
2. **Delete runs before route completes** -- failed routes still lose the S3 object when Delete/Move configured.
3. **Move target is local filesystem**, not another S3 prefix.
4. Uses **ListObjects v1** API (marker pagination), not ListObjectsV2.
5. **RelativeSourceFolderPath** registered as Integer type in descriptor but set as String at runtime.
6. **Immediate save** enabled on descriptor.

---

# 7. Operational recommendations

| Goal | Settings |
|------|----------|
| Exactly-once handoff | Keep + route-level archive; or external idempotency |
| Large batches | Raise Max Transactions Per Run; watch memory with tokenizers |
| Stabilize pickup | Increase Min seconds since file modified |
| Multi-file EDI/CSV | Combine files + Header lines |
| Sub-folder layouts | Include sub-folders + Full folder path restriction regex |

---

# 8. Inherited AbstractListener options

Same base set as other listeners: Initialize on trigger only (`IS_TRIGGERABLE_LISTENER`), CLI (`CLIAllowed`), Restart on error, FIFO queue, throttling (None/Timed/Concurrent), inactivity monitor, scheduling tabs. See Directory Listener reference for dependency details.

---

# 9. Source index

| Topic | Path |
|-------|------|
| AwsS3Listener | `com/pilotfish/eip/modules/awss3/AwsS3Listener.java` |
| AwsS3Credentials | `com/pilotfish/eip/modules/awss3/AwsS3Credentials.java` |

*Deep-dive documentation from WAR decompile -- 26R1.11 -- August 2026.*

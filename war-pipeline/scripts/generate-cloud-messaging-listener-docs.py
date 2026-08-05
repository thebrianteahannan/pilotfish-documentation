#!/usr/bin/env python3
"""Generate deep-dive MD + PDF for cloud/messaging listeners (26R1.11)."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "Documents" / "Listeners" / "26R1.11"
VERSION = "26R1.11"
DATE = "August 4, 2026"
WAR = "eip.war.hs.26R1.11"
CORE = "xcs-core-1.2.6.jar"
DECOMP = f"war-pipeline/decompiled/eip-{VERSION}"

BASE = """---
title: "{title} -- Complete Reference ({VERSION} WAR)"
author: "Derived from decompiled {WAR}"
date: "{DATE}"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

{plain}

![At a glance (plain English)](../../_shared/overview-images/{overview}.png){{ width=95% }}

{bullets}

\\newpage

# Purpose

{purpose}

| Provenance | Value |
|------------|-------|
| WAR | `{WAR}` |
| Module JAR | `{jar}` |
| Core JAR | `{CORE}` |
| Decompiler | CFR 0.152 |
| Implementation class | `{fqcn}` |
| Decompiled path | `{DECOMP}/.../{java_file}` |
| Listener type string | `{type_str}` |
| Description | `{desc}` |
{help_row}

---

# 1. High-level behavior

{behavior}

---

# 2. Configuration reference

{config}

---

# 3. Runtime algorithms

{algorithms}

---

# 4. Transaction attributes

{attrs}

---

# 5. Worked example

{example}

---

# 6. Known quirks

{quirks}

---

# 7. Operational recommendations

{ops}

---

# 8. Inherited AbstractListener options

Same base set as other listeners: Initialize on trigger only (`IS_TRIGGERABLE_LISTENER`), CLI (`CLIAllowed`), Restart on error, FIFO queue, throttling (None/Timed/Concurrent), inactivity monitor, scheduling tabs. See Directory Listener reference for dependency details.

---

# 9. Source index

{sources}

*Deep-dive documentation from WAR decompile -- {VERSION} -- August 2026.*
"""

DOCS = [
    {
        "file": "PilotFish-AWS-S3-Listener-Reference-26R1.11",
        "overview": "overview-aws-s3-listener",
        "jar": "xcs-modules-aws-s3-1.0.3.jar",
        "fqcn": "com.pilotfish.eip.modules.awss3.AwsS3Listener",
        "java_file": "AwsS3Listener.java",
        "type_str": "AWS S3",
        "desc": "Monitors the specified AWS S3 bucket for new files.",
        "help_row": "| Help ID | `console.listener.aws` |",
        "plain": "Think of this as a **remote folder watcher for Amazon S3**. On a timer it lists objects under a bucket prefix, downloads matches, and starts a PilotFish transaction for each one (or combines them). After pickup it can delete the object, copy it to a local folder, or leave it.",
        "bullets": """- **Polls** an S3 bucket prefix on a schedule (similar to Directory / FTP listeners).
- **Filters** by name, extension, folder path regex, and file age.
- **Supports** single-key mode, sub-folder scan, combine-files, and tokenized splitting.
- **Cleans up** S3 objects after download when Delete or Move is configured.""",
        "purpose": "Deep dive into the **AWS S3** listener in **`eip.war.hs.26R1.11`**: S3 listing, acceptance filters, get/delete/move, combine mode, tokenizers, and AWS credential wiring.",
        "behavior": """1. **Engage:** single-thread scheduler runs `doListening()` every **Polling interval** (seconds), initial delay 1s.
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
```""",
        "config": """## 2.1 Basic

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

Inherited scheduler configuration.""",
        "algorithms": """### Listing (`getBucketContent`)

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

When **Tokenizers** set: reads entire cache to memory, splits by newline/delimiter or fixed `LENGTH n`, emits multiple `notifyListeners` with `com.pilotfish.BatchId` / `com.pilotfish.BatchSize`. Otherwise single `dispatchListeners`.""",
        "attrs": """| Attribute | Type | Meaning |
|-----------|------|---------|
| `com.pilotfish.awss3.BucketName` | String | Registered as bucket name; **runtime sets object key** (see quirks) |
| `com.pilotfish.FileName` | String | Base name without extension |
| `com.pilotfish.FileExtension` | String | Extension |
| `com.pilotfish.FileSize` | Integer | Content length from GetObjectResponse |
| `com.pilotfish.PollingCycleID` | Integer | Incremented each directory poll with matches |
| `com.pilotfish.PollingCycleSize` | Integer | Count of objects in listing batch |
| `com.pilotfish.RelativeSourceFolderPath` | String | Key relative to polling prefix |
| `aws.s3.metadata.raw.{key}` | String | User metadata when Include Metadata enabled |
| `com.pilotfish.BatchId` / `com.pilotfish.BatchSize` | Integer | When tokenizers used |""",
        "example": """Bucket `inbound`, prefix `orders/`, **Max Transactions Per Run** = 2, three matching keys:

```text
orders/a.xml
orders/b.xml
orders/sub/c.xml
```

Poll 1: processes `a.xml` and `b.xml` (order from S3 listing). Poll 2 picks up `c.xml` if still present. With **Combine files** enabled, all three append into one stream (header lines skipped after first file).""",
        "quirks": """1. **`com.pilotfish.awss3.BucketName` attribute stores the object key**, not the bucket name (`createTransactionAttributes` bug).
2. **Delete runs before route completes** -- failed routes still lose the S3 object when Delete/Move configured.
3. **Move target is local filesystem**, not another S3 prefix.
4. Uses **ListObjects v1** API (marker pagination), not ListObjectsV2.
5. **RelativeSourceFolderPath** registered as Integer type in descriptor but set as String at runtime.
6. **Immediate save** enabled on descriptor.""",
        "ops": """| Goal | Settings |
|------|----------|
| Exactly-once handoff | Keep + route-level archive; or external idempotency |
| Large batches | Raise Max Transactions Per Run; watch memory with tokenizers |
| Stabilize pickup | Increase Min seconds since file modified |
| Multi-file EDI/CSV | Combine files + Header lines |
| Sub-folder layouts | Include sub-folders + Full folder path restriction regex |""",
        "sources": """| Topic | Path |
|-------|------|
| AwsS3Listener | `com/pilotfish/eip/modules/awss3/AwsS3Listener.java` |
| AwsS3Credentials | `com/pilotfish/eip/modules/awss3/AwsS3Credentials.java` |""",
    },
    {
        "file": "PilotFish-AWS-SQS-Listener-Reference-26R1.11",
        "overview": "overview-aws-sqs-listener",
        "jar": "xcs-modules-aws-sqs-1.0.4.jar",
        "fqcn": "com.pilotfish.eip.modules.aws.sqs.AwsSQSListener",
        "java_file": "AwsSQSListener.java",
        "type_str": "AWS SQS",
        "desc": "Polls the defined SQS queue and retrieves messages",
        "help_row": "",
        "plain": "This listener **pulls messages from an Amazon SQS queue** and turns each one into a PilotFish transaction. Version 2 (default) uses a JMS consumer that pushes messages as they arrive; Version 1 polls the SQS SDK on a timer. Optional synchronous acknowledge waits for your route to finish before deleting the message.",
        "bullets": """- **Two implementations:** V1 SDK poll vs V2 JMS 1.1 (default 2.0).
- **V1** supports batch receive (1-10) and delete-after-dispatch toggle.
- **V2** supports sync ack, text encoding, and periodic reconnect.
- **AWS credentials** and region from shared AwsCredentialsHelper.""",
        "purpose": "Deep dive into **AWS SQS** listener: version selection, queue resolution, message handling, sync ack, and attribute mapping.",
        "behavior": """1. **startListening:** reads **Listener Version**; constructs `AwsSQSListenerV1` or `AwsSQSListenerV2`, then calls delegate `startListening()` and `engageListener()`.
2. **V1 engage:** scheduled `doListening` every **Polling interval** (seconds).
3. **V1 doListening:** `ReceiveMessage` (up to **NumMessages**), map attributes, `notifyListeners`; optional `DeleteMessage` when **Dequeue messages after processing** true.
4. **V2 engage:** scheduled reconnect check every **Polling interval**; initial `getConnection()` builds JMS session/consumer with auto-ack or client-ack.
5. **V2 onMessage:** decode Text/Bytes/Stream message; sync ack path calls `dispatchForSynchronousResponseTransactionData` then `message.acknowledge()`.
6. **stopListening / closeConnections:** delegate cleanup; V2 closes consumer, session, connection, SqsClient.

```text
startListening -> pick V1 or V2
V1: scheduleAtFixedRate -> receiveMessage -> handleMessage [-> delete]
V2: scheduleAtFixedRate -> reconnect if needed; onMessage -> notify or syncAck
```""",
        "config": """## 2.1 Core

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| Listener Version | `SqsVersion` | `2.0` | `1.0` or `2.0`; legacy configs default to 1.0 on read |
| Queue Configuration Type | `QueueConfig` | Queue Name | Queue Name or Queue URL (V1 URL label) |
| Queue String | `QueueName` | `""` | Queue name or URL |
| Polling interval | `PollingInterval` | `30` | V1: poll period; V2: reconnect interval |

## 2.2 V1 only

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| Number of messages per cycle | `NumMessages` | `1` | 1-10 |
| Dequeue messages after processing | `DeleteAfterProcessing` | false | Deletes after dispatch, not after route success |

## 2.3 V2 only (Advanced)

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| Synchronous Acknowledge | `SyncAck` | false | CLIENT_ACK mode; ack after sync response |
| Synchronous Ack Timeout | `Timeout` | `600` | Seconds |
| Text Message Encoding | `Encoding` | `UTF-8` | For TextMessage bodies |
| Rebuild Connection | `RebuildConnection` | false | Close and reopen on each reconnect tick |

## 2.4 Credentials & scheduling

`AwsCredentialsHelper.getCredentialDescriptor()` (region, keys, etc.) plus inherited scheduler tabs.""",
        "algorithms": """### Queue URL resolution (V1)

When **Queue Configuration Type** = `Queue URL (V1.0 Only)`, **Queue String** is used directly. Otherwise `GetQueueUrl` by name.

### V2 JMS ack modes

`SyncAck` true -> `Session.CLIENT_ACKNOWLEDGE` (ack mode 2); false -> `AUTO_ACKNOWLEDGE` (1). Sync path throws if synchronous response times out.

### Message body decoding (V2)

- **TextMessage:** text encoded with **Encoding** charset.
- **BytesMessage:** raw bytes by body length.
- **StreamMessage:** first `readObject()` cast to `byte[]`.
- Unknown types -> EIPException.

### Attribute mapping

- V1: `messageId` + each SQS message attribute as `com.pilotfish.aws.sqs.attributes.{name}`.
- V2: JMS message ID, correlation ID, and JMS properties under same prefix.""",
        "attrs": """| Attribute | Type | Meaning |
|-----------|------|---------|
| `com.pilotfish.aws.sqs.attributes.messageId` | String | SQS / JMS message ID |
| `com.pilotfish.aws.sqs.attributes.correlationID` | String | V2 JMS correlation ID when present |
| `com.pilotfish.aws.sqs.attributes.{name}` | varies | Message attributes (V1) or JMS properties (V2) |""",
        "example": """**V2**, queue `orders-in`, SyncAck enabled, Timeout 120s:

1. Message arrives via JMS consumer -> route runs synchronously.
2. Route returns successfully -> `message.acknowledge()` -> message removed from queue.
3. If sync response null/timeout -> EIPException; message may become visible again per queue visibility timeout.

**V1**, NumMessages=5, DeleteAfterProcessing=false:

Each poll receives up to 5 messages; all dispatched; messages remain in queue until visibility timeout unless delete enabled.""",
        "quirks": """1. **V1 delete is after notifyListeners**, not after route completion.
2. **POLL_MODE not applicable** -- only V1/V2 SQS paths exist.
3. Configs without `SqsVersion` element default to **1.0** on load (`readConfiguration`).
4. **V2 default for new configs is 2.0** in UI descriptor.
5. V1 `isListening()` always returns false; V2 tracks `connected` flag.
6. **Immediate save** enabled.""",
        "ops": """| Goal | Settings |
|------|----------|
| Modern push consumer | Listener Version 2.0 |
| Legacy/simple poll | Version 1.0 + NumMessages |
| Process-then-delete | V2 SyncAck + Synchronous Response Transport |
| Long idle connections | Rebuild Connection on interval |
| Non-UTF-8 text | Encoding (V2) |""",
        "sources": """| Topic | Path |
|-------|------|
| AwsSQSListener | `com/pilotfish/eip/modules/aws/sqs/AwsSQSListener.java` |
| AwsSQSListenerV1 | `com/pilotfish/eip/modules/aws/sqs/AwsSQSListenerV1.java` |
| AwsSQSListenerV2 | `com/pilotfish/eip/modules/aws/sqs/AwsSQSListenerV2.java` |""",
    },
    {
        "file": "PilotFish-Google-Cloud-Storage-Listener-Reference-26R1.11",
        "overview": "overview-google-cloud-storage-listener",
        "jar": "xcs-modules-gce-1.0.2.jar",
        "fqcn": "com.pilotfish.eip.modules.googlecloud.GoogleCloudStorageListener",
        "java_file": "GoogleCloudStorageListener.java",
        "type_str": "Google Cloud Storage",
        "desc": "A listener that retrieves data from Google Cloud Storage",
        "help_row": "",
        "plain": "This listener **polls a Google Cloud Storage bucket** for blob objects, reads their bytes, and starts PilotFish transactions. You can scan a prefix, optionally include sub-folders, or fetch one specific object path. After pickup it can delete the blob or move it to another bucket/folder inside GCS.",
        "bullets": """- **Polls** GCS on **Polling Interval** (seconds).
- **Authenticates** with a JSON service account key file.
- **Caps** transactions per cycle via **Max Transactions Per Run**.
- **Post-process** Delete or Move within Google Cloud Storage.""",
        "purpose": "Deep dive into **Google Cloud Storage** listener: bucket listing, prefix/sub-folder filtering, full-path mode, and GCS-native post-process.",
        "behavior": """1. **Engage:** `scheduleAtFixedRate(doListening, 1s, PollingInterval)`.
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
```""",
        "config": """## 2.1 Basic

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

Inherited scheduler configuration.""",
        "algorithms": """### Directory filter

When **Polling Directory** set, blob name must `startsWith` prefix. Without **Include Sub-Folders**, name after removing prefix must not contain `/` (direct children only). Empty prefix scans whole bucket with same sub-folder rule.

### Post-process Move

Deletes source blob, creates new blob at `{MoveDir}/{filename}` in **Move to Bucket** (or source bucket), preserving content type and encoding.

### Full path double increment

`useFullFilePath()` increments `pollingCycleID` again (already incremented in `doListening`) -- cycle ID jumps by 2 in that mode.""",
        "attrs": """| Attribute | Type | Meaning |
|-----------|------|---------|
| `com.pilotfish.googlecloud.blobName` | String | Full blob path/name |
| `com.pilotfish.googlecloud.bucketName` | String | Bucket name |
| `com.pilotfish.googlecloud.blobContentType` | String | Content-Type |
| `com.pilotfish.googlecloud.blobContentEncoding` | String | Content-Encoding |
| `com.pilotfish.PollingCycleID` | Integer | Poll cycle counter |""",
        "example": """Bucket `data-in`, prefix `incoming/`, **Include Sub-Folders** false, **Max Transactions Per Run** = 100:

```text
incoming/file1.csv   -> picked up
incoming/sub/x.csv   -> skipped (sub-folder)
other/file2.csv      -> skipped (wrong prefix)
```

**Post-Process Action** = Move, **Move to Directory** = `archive/` -> blob recreated under `archive/file1.csv`, original deleted.""",
        "quirks": """1. **No file name/extension filters** -- all blobs matching prefix pass.
2. **Full path mode double-increments** polling cycle ID.
3. **Post-process runs after dispatch** in same thread (delete/move immediately after notify).
4. **List uses default list options** -- no explicit delimiter; may include many objects per poll.
5. Move path always uses `{folder}/{filename}` even when MoveDir empty (root + filename).""",
        "ops": """| Goal | Settings |
|------|----------|
| Flat inbox folder | Polling Directory + Include Sub-Folders false |
| Recursive pickup | Include Sub-Folders true |
| Archive in GCS | Post-Process Move + Move to Directory |
| Single known file | Specify Full File Path |
| Limit burst size | Maximum Combined Transactions |""",
        "sources": """| Topic | Path |
|-------|------|
| GoogleCloudStorageListener | `com/pilotfish/eip/modules/googlecloud/GoogleCloudStorageListener.java` |
| GoogleCloudUtil | `com/pilotfish/eip/modules/googlecloud/GoogleCloudUtil.java` |""",
    },
    {
        "file": "PilotFish-Hadoop-HDFS-Listener-Reference-26R1.11",
        "overview": "overview-hadoop-hdfs-listener",
        "jar": "xcs-modules-hadoop-1.1.3.jar",
        "fqcn": "com.pilotfish.eip.modules.hadoop.HDFSListener",
        "java_file": "HDFSListener.java",
        "type_str": "Hadoop HDFS",
        "desc": "A listener to pick up files from the Hadoop HDFS filesystem",
        "help_row": "",
        "plain": "This listener **polls a directory on a Hadoop HDFS cluster**, reads matching files into cache, and starts PilotFish transactions. It connects to the NameNode host/port, lists one polling directory (non-recursive), and can delete or move files on HDFS after reading them.",
        "bullets": """- **Polls** HDFS on **Polling interval** (seconds).
- **Filters** by file name substring/regex and extension list.
- **Post-process** Delete, Move (HDFS path), or Keep on cluster.
- **No sub-folder recursion** -- single directory listing only.""",
        "purpose": "Deep dive into **Hadoop HDFS** listener: NameNode connection, path filter, read/post-process ordering, and attributes.",
        "behavior": """1. **Engage:** scheduled `doListening` every **Polling interval**.
2. **Each poll:** `Configuration` with `fs.default.name = Host:Port`; URI = `{fs.default.name}{PollingDirectory}`.
3. **List** directory with `AcceptablePathFilter` (name + extension).
4. **Per file:** open stream, copy to sized cache, **post-process (delete/move)**, then `dispatchListeners`.
5. Missing polling directory -> error notification, no files processed.

```text
doListening()
  fs = FileSystem.get(config)
  listStatus(pollingDir, pathFilter)
  for each file:
    copy to cache
    delete | rename on HDFS
    dispatchListeners
```""",
        "config": """## 2.1 Connection / filesystem

| Label | Tag | Default | Tab | Notes |
|-------|-----|---------|-----|-------|
| Host | `Host` | `""` | Connection | NameNode host |
| Port | `Port` | `9000` | Connection | NameNode port |
| Polling interval | `PollingInterval` | `30` | Filesystem | Seconds |
| Polling directory | `PollingDirectory` | `""` | Filesystem | HDFS path from root |
| File name restriction | `FileNameRestriction` | `""` | Filesystem | Substring or regex |
| File extension restriction | `FileExtensionRestriction` | `""` | Filesystem | Comma-separated |

## 2.2 Post-process

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| Postprocess operation | `PostProcessOperation` | Delete | Delete / Move / Keep |
| Target directory | `TargetDirectory` | `""` | HDFS move destination |

## 2.3 Inherited base + scheduling

Adds `super.getConfigurationDescriptor()` (base listener options) plus scheduler tabs.""",
        "algorithms": """### AcceptablePathFilter

Empty name and extension restrictions -> accept all. Name must contain restriction substring or match regex (`find()`). Extension must be in comma-split list when restrictions present.

### Post-process before dispatch

Unlike FTP/S3 listeners that often post-process after cache, HDFS **deletes or renames before** `dispatchListeners`. Route failure still loses file when Delete/Move selected.

### Move

Creates target directory with `mkdirs` if missing; `rename` to `{TargetDirectory}/{fileName}`.""",
        "attrs": """| Attribute | Type | Meaning |
|-----------|------|---------|
| `com.pilotfish.SourceFile` | String | Full HDFS path string |
| `com.pilotfish.FileName` | String | Base name |
| `com.pilotfish.FileExtension` | String | Extension |
| `com.pilotfish.FileSize` | Long | File length |
| `com.pilotfish.RelativeSourceFolderPath` | String | Path after fs.default.name prefix |
| `com.pilotfish.hadoop.host` | String | Configured Host |
| `com.pilotfish.hadoop.port` | String | Configured Port |""",
        "example": """Host `nn1`, Port `9000`, polling dir `/data/inbound`, extensions `csv,txt`:

```text
/data/inbound/a.csv  -> match
/data/inbound/b.log   -> skip (extension)
/data/inbound/sub/x.csv -> not listed (no recursion)
```

With **Postprocess operation** = Move, **Target directory** `/data/archive`, file `a.csv` renamed before route runs.""",
        "quirks": """1. **Post-process before dispatch** -- route errors cannot retry from same file.
2. **No sub-folder scanning** -- only immediate children of polling directory.
3. **No Max Transactions Per Run** quota -- all matches in one listing processed.
4. Uses legacy `fs.default.name` Hadoop configuration key.
5. **Immediate save** enabled.""",
        "ops": """| Goal | Settings |
|------|----------|
| Reliable handoff | Keep + route copies to permanent store |
| Archive on HDFS | Move + Target directory on same cluster |
| Filter batches | File name / extension restrictions |
| Missing dir detection | Monitor listener errors for directory not found |""",
        "sources": """| Topic | Path |
|-------|------|
| HDFSListener | `com/pilotfish/eip/modules/hadoop/HDFSListener.java` |""",
    },
    {
        "file": "PilotFish-Kafka-Listener-Reference-26R1.11",
        "overview": "overview-kafka-listener",
        "jar": "xcs-modules-kafka-1.0.3.jar",
        "fqcn": "com.pilotfish.eip.modules.kafka.KafkaListener",
        "java_file": "KafkaListener.java",
        "type_str": "Kafka",
        "desc": "Starts transactions from messages consumed from a Kafka server",
        "help_row": "",
        "plain": "This listener **subscribes to Kafka topics** and starts a PilotFish transaction for each consumed record. A dedicated background thread polls the Kafka consumer continuously; offsets commit according to Kafka auto-commit settings unless you override via additional configs.",
        "bullets": """- **Long-running consumer thread** (not timer-based file polling).
- **ByteArray** deserializers for key and value.
- **Maps** offset, partition, topic, timestamp to transaction attributes.
- **Additional Configurations** table passes arbitrary consumer properties.""",
        "purpose": "Deep dive into **Kafka** listener: consumer property wiring, poll loop, shutdown, and offset/commit behavior.",
        "behavior": """1. **startListening:** validate config; build `Properties`; start `KafkaConsumerRunner` on NTM thread.
2. **Runner:** `subscribe(topics)`; loop `poll(PollingInterval ms)` until shutdown.
3. **Per record:** build attributes; `notifyListeners(record.value())`.
4. **stopListening:** set closed flag; `consumer.wakeup()`; runner closes consumer in `finally`.

```text
startListening -> new KafkaConsumerRunner -> thread.start
run: subscribe -> while !closed: poll -> for record: notifyListeners
stopListening -> shutdown -> wakeup
```""",
        "config": """## 2.1 Consumer

| Label | Tag | Default | Kafka property |
|-------|-----|---------|----------------|
| Server URLs | `ServerUrls` | `""` | `bootstrap.servers` (comma-joined list) |
| Topic Names | `TopicNames` | `""` | subscribe list |
| Group ID | `GroupId` | `""` | `group.id` (required) |
| Polling Interval (ms) | `PollingInterval` | `100` | poll timeout when no data |
| Session Timeout (ms) | `SessionTimeout` | `10000` | `session.timeout.ms` |
| Heartbeat Interval (ms) | `HeartbeatInterval` | `3000` | see quirks (`heartbest.interval.ms`) |
| Auto-commit Transactions | `AutoCommit` | true | `enable.auto.commit` |
| Auto-commit Interval (ms) | `AutoCommitInterval` | `5000` | `auto.commit.interval.ms` |

## 2.2 Advanced

| Label | Tag | Default | Kafka property |
|-------|-----|---------|----------------|
| Minimum Fetch Size | `MinFetchBytes` | `1` | `fetch.min.bytes` |
| Maximum Fetch Size | `MaxFetchBytes` | `1048576` | `max.partition.fetch.bytes` |
| Additional Configurations | `AdditionalConfig` | `""` | key/value table merged into Properties |""",
        "algorithms": """### Property build

Always sets `ByteArrayDeserializer` for key and value. Additional table pairs override/extend built-ins.

### Poll loop

Single-threaded consumer; each non-empty poll may deliver multiple records, each becoming its own transaction via async `notifyListeners`.

### Shutdown

`WakeupException` swallowed when closed flag set; consumer closed in `finally`.""",
        "attrs": """| Attribute | Type | Meaning |
|-----------|------|---------|
| `com.pilotfish.kafka.offset` | Long | Record offset |
| `com.pilotfish.kafka.partition` | Integer | Partition number |
| `com.pilotfish.kafka.topic` | String | Topic name |
| `com.pilotfish.kafka.timestamp` | String | `Date(record.timestamp()).toString()` |""",
        "example": """Topics `orders`, Group `pf-consumer`, AutoCommit false (manual offset control via Additional Config if needed):

Consumer poll returns 3 records -> 3 concurrent route transactions (subject to engine throttling). Offsets commit per Kafka client when auto-commit true.""",
        "quirks": """1. **Typo in property name:** `heartbest.interval.ms` instead of `heartbeat.interval.ms` -- heartbeat interval from UI may not apply unless set in Additional Configurations.
2. **No explicit commit after route success** -- relies on Kafka auto-commit semantics.
3. **Value treated as byte[]** -- routes should expect binary or decode in processors.
4. **Polling Interval** is poll **timeout**, not engage interval (no scheduled executor engage path).
5. No engage/disengage lifecycle -- uses start/stop listening only.""",
        "ops": """| Goal | Settings |
|------|----------|
| At-least-once | AutoCommit true; idempotent routes |
| Manual offset control | AutoCommit false + add consumer configs |
| Large messages | Raise Max Fetch Size |
| Fix heartbeat | Set `heartbeat.interval.ms` in Additional Configurations |
| Secure cluster | Add SASL/SSL props via Additional Configurations |""",
        "sources": """| Topic | Path |
|-------|------|
| KafkaListener | `com/pilotfish/eip/modules/kafka/KafkaListener.java` |
| KafkaConstants | `com/pilotfish/eip/modules/kafka/KafkaConstants.java` |""",
    },
    {
        "file": "PilotFish-RabbitMQ-Listener-Reference-26R1.11",
        "overview": "overview-rabbitmq-listener",
        "jar": "xcs-modules-rabbitmq-1.0.1.jar",
        "fqcn": "com.pilotfish.eip.modules.messaging.rabbitmq.RabbitMQListener",
        "java_file": "RabbitMQListener.java",
        "type_str": "RabbitMQ",
        "desc": "Listens to RabbitMQ Queue for incoming messages.",
        "help_row": "| Help ID | `console.listener.rabbitmq` |",
        "plain": "This listener **consumes messages from RabbitMQ** in point-to-point queue mode or publish/subscribe topic mode. Messages arrive via push delivery; you can acknowledge immediately or wait for your route to finish (synchronous acknowledge) before ACK/NACK. Connection recovery and prefetch tuning are supported.",
        "bullets": """- **Modes:** Queue (point-to-point) or Topic (pub/sub with routing pattern).
- **Push consumer** with optional sync ACK and response codes.
- **Declare tab** controls durability, TTL, DLX, and queue limits.
- **Reconnect** watchdog every 5 minutes if consumer drops.""",
        "purpose": "Deep dive into **RabbitMQ** listener: connection methods, consume modes, sync ack response codes, shutdown/restart logic, and header attributes.",
        "behavior": """1. **startListening:** parse connection (URI or Host/Port list); build `RabbitMQConnectionProperties`; start 5-minute re-init watchdog.
2. **initializeListener:** connect; declare queue/exchange; `basicConsume` with `this` as Consumer.
3. **handleDelivery:** map AMQP properties to attributes; sync ack -> thread pool dispatches sync route and ACK/NACK based on `com.pilotfish.rabbitmq.ResponseCode`; async -> **basicAck then notifyListeners**.
4. **Shutdown signals:** soft errors trigger re-init; sync ack timeout path can cancel consumer and optionally restart after delay.
5. **stopListening:** cancel consumer, return connection to pool, shutdown executors.

```text
startListening -> initializeListener -> basicConsume
handleDelivery -> [syncAck? threadPool sync route : ack + notify]
watchdog (5 min) -> re-initialize if !rmqListening
```""",
        "config": """## 2.1 Connection (RabbitMQUtils)

URI or Host and Port list, credentials, virtual host, SSL -- see `RabbitMQUtils.getConnectionDescriptor()`.

## 2.2 Consume

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| Mode | `PointToPointMode` | Queue (Point-to-Point) | Also Topic mode; **Polling mode listed but unsupported in code** |
| Queue | `Queue` | `""` | Queue name |
| Exchange | `Exchange` | `""` | Topic mode; defaults to `amq.topic` when empty |
| Topic Pattern | `TopicPattern` | `#` | Topic mode binding |

## 2.3 Declare

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| Durable | `Durable` | false | Queue durability |
| Exclusive | `Exclusive` | false | |
| Auto-Delete | `AutoDelete` | false | |
| Message TTL | `MessageTTL` | `0` | ms; x-message-ttl |
| Auto Expire | `AutoExpire` | `0` | x-expires |
| Max Length | `MaxLength` | `0` | x-max-length |
| Dead Letter Exchange | `DeadLetterExchange` | `""` | x-dead-letter-exchange |

## 2.4 Advanced

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| Synchronous Acknowledge | `SyncAck` | false | |
| Timeout | `Timeout` | `600` | Sync route seconds |
| Max Concurrent Messages | `MaxConcurrentSyncAckMessages` | `5` | Thread pool for sync ack |
| Shutdown Timeout | `SyncShutdownTimeout` | `-1` | ACK/NACK gap before shutdown |
| Restart After Shutdown Delay | `SyncShutdownRestart` | `-1` | Auto restart delay |
| Prefetch Count | `PrefetchCount` | `0` | 0 = unlimited |
| Automatic Recovery | `AutomaticRecovery` | false | |
| Recovery Interval | `AutomaticRecoveryInterval` | `5` | seconds |
| Heartbeat | `Heartbeat` | true | |
| Heartbeat Interval | `HeartbeatInterval` | `60` | seconds |
| Requeue Delay | `RequeueDelaySeconds` | `0` | Before NACK requeue |""",
        "algorithms": """### Sync ack response codes

Route (via sync response transport) should set `com.pilotfish.rabbitmq.ResponseCode`:

| Code | Action |
|------|--------|
| `ACK` | basicAck |
| `NACK_TIMEOUT` | basicReject requeue true |
| `NACK_DLQ` | basicReject requeue false |
| `NACK_REQUEUE` | optional delay then basicReject requeue true |
| other / null response | reject requeue or ack per branch |

### Async mode

`basicAck` **before** `notifyListeners` -- message removed even if route fails.

### Topic mode

Declares topic exchange (unless blank -> `amq.topic`), binds queue with **Topic Pattern**, consumes from queue.""",
        "attrs": """| Attribute | Meaning |
|-----------|---------|
| `com.pilotfish.rabbitmq.ContentEncoding` | AMQP content encoding |
| `com.pilotfish.rabbitmq.ContentType` | Content type |
| `com.pilotfish.rabbitmq.CorrelationId` | Correlation ID |
| `com.pilotfish.rabbitmq.MessageId` | Message ID |
| `com.pilotfish.rabbitmq.RoutingKey` | Routing key |
| `com.pilotfish.rabbitmq.Exchange` | Exchange |
| `com.pilotfish.rabbitmq.DeliveryTag` | Delivery tag |
| `com.pilotfish.rabbitmq.Headers` | Headers map |
| `com.pilotfish.rabbitmq.headers.{key}` | Individual header |
| (+ DeliveryMode, Expiration, Priority, ReplyTo, Timestamp, Type, UserId, AppId) | |""",
        "example": """Queue `orders`, SyncAck on, Timeout 300s, ResponseCode from route:

1. Message delivered -> thread pool runs sync route.
2. Route sets ResponseCode `ACK` -> basicAck.
3. If route hangs past Timeout -> null response -> basicReject requeue.

Async mode: message acked immediately, then route runs -- use only when loss acceptable.""",
        "quirks": """1. **`Queue (Point-to-Point; Polling)` mode throws** -- not implemented in `initializeListener`.
2. **Async mode ACK before route** -- no automatic rollback.
3. **Max Length tooltip duplicates Auto Expire text** in descriptor (cosmetic).
4. Default **ConnectionMethod** to URI when missing from saved config.
5. Sync shutdown can stop entire listener and optionally restart after delay.""",
        "ops": """| Goal | Settings |
|------|----------|
| Reliable processing | SyncAck + ResponseCode from sync transport |
| High throughput | Async mode + Prefetch Count |
| Poison messages | NACK_DLQ + Dead Letter Exchange |
| Unstable network | Automatic Recovery + watchdog |
| Pub/sub | Topic mode + Topic Pattern |""",
        "sources": """| Topic | Path |
|-------|------|
| RabbitMQListener | `com/pilotfish/eip/modules/messaging/rabbitmq/RabbitMQListener.java` |
| RabbitMQUtils | `com/pilotfish/eip/modules/messaging/rabbitmq/RabbitMQUtils.java` |""",
    },
    {
        "file": "PilotFish-MQTT-Listener-Reference-26R1.11",
        "overview": "overview-mqtt-listener",
        "jar": "xcs-modules-mqtt-1.0.1.jar",
        "fqcn": "com.pilotfish.eip.modules.messaging.MQTTListener",
        "java_file": "MQTTListener.java",
        "type_str": "MQTT",
        "desc": "Listens for MQ messages using the MQTT protocol",
        "help_row": "",
        "plain": "This listener **connects to an MQTT broker**, subscribes to one or more topics, and starts a PilotFish transaction whenever a message arrives. A background poll only checks broker connectivity and reconnects if needed; message delivery is push-based via the MQTT client callback.",
        "bullets": """- **Eclipse Paho** async client with per-topic QoS table.
- **Optional SSL**, username/password, Last Will, and persistence modes.
- **Topic name** stored on a configurable transaction attribute (default `topicReceived`).
- **Polling interval** is reconnect health check, not message poll.""",
        "purpose": "Deep dive into **MQTT** listener: connect options, subscribe flow, message callback, and MQTTConfiguration tabs.",
        "behavior": """1. **engageListener:** schedule `doListening` at **Polling interval**; call `connectMqttClient()`.
2. **connectMqttClient:** build `MqttConnectOptions` from `MQTTConfiguration`; create `MqttAsyncClient`; connect; callback = listener.
3. **connectComplete:** `handleSubscribe()` -- subscribe all topics with configured QoS levels.
4. **messageArrived:** set topic attribute; `notifyListeners(payload)`.
5. **doListening:** if disconnected, attempt `reconnect()`.
6. **disengageListener:** disconnect client.

```text
engageListener -> connect + schedule health check
connectComplete -> subscribe(topics[], qos[])
messageArrived -> notifyListeners
doListening -> reconnect if needed
```""",
        "config": """From `MQTTConfiguration.getMqttConfigurationDescriptor()` plus listener-specific items:

| Label | Tag | Default | Tab | Notes |
|-------|-----|---------|-----|-------|
| MQTT Broker | `MqttBroker` | `tcp://127.0.0.1:1883` | Connection | Required |
| Topic(s) | `MqttTopic` | | Connection | Table: Topic + QoS |
| Client ID | `ClientId` | `""` | Connection | Required |
| Connection Timeout Interval | `ConnectionTimeout` | `30` | Connection | seconds |
| Enable Keep Alive | `EnableKeepAlive` | false | Connection | |
| Keep Alive Interval | `KeepAliveInterval` | `60` | Connection | when enabled |
| Max Inflight Messages | `MaxInflight` | `10` | Connection | |
| MQTT Version | `MqttVersion` | v3.1.1 | Connection | v3.1 / v3.1.1 |
| Is Clean Session | `CleanSession` | false | Persistence | |
| Persistence Type | `PersistenceType` | Memory Persistence | Persistence | when not clean session |
| File Persistence Location | `FilePersistenceDir` | `""` | Persistence | File Persistence mode |
| Polling interval | `PollingInterval` | `30` | Basic | Reconnect check |
| Topic Received Attribute | `TopicReceived` | `topicReceived` | Connection | Attribute name for topic |

**Security tab:** Username, Password, Use SSL + keystore/truststore fields.

**Last Will and Testament tab:** Enable LWT, topic, message, QoS, retained flag.""",
        "algorithms": """### QoS mapping

`At Most Once Delivery` -> 0; `At Least Once Delivery` -> 1; `Exactly Once Delivery` -> 2.

### Persistence

When **Clean Session** false, uses Memory or File persistence so subscriptions survive reconnects (Paho behavior).

### SSL

Builds SSLContext from configured keystore/truststore when **Use SSL** enabled.

### Automatic reconnect

Paho `setAutomaticReconnect(false)` -- reconnect only via scheduled `doListening`.""",
        "attrs": """| Attribute | Type | Meaning |
|-----------|------|---------|
| `{TopicReceived}` (default `topicReceived`) | String | MQTT topic message arrived on |""",
        "example": """Broker `ssl://broker.example:8883`, topics `plant/+/telemetry` QoS 1, Client ID `pf-line1`, Topic Received Attribute `mqttTopic`:

When message arrives on `plant/A/telemetry`, attribute `mqttTopic` = that string; payload bytes become transaction input.""",
        "quirks": """1. **Paho automatic reconnect disabled** -- relies on polling interval reconnect.
2. **No sync ack / response path** -- fire-and-forget dispatch.
3. **Persistence only when Clean Session false**.
4. SSL uses `SSLContext.getDefault()` then re-inits with custom key/trust managers.
5. LWT configured on connect options when enabled.""",
        "ops": """| Goal | Settings |
|------|----------|
| Stable subscriptions | Clean Session false + File Persistence |
| TLS | Use SSL + truststore/keystore |
| Sensitive telemetry | QoS 1 or 2 per topic |
| Broker watchdog | Lower Polling interval for faster reconnect |
| Identify source topic | Topic Received Attribute |""",
        "sources": """| Topic | Path |
|-------|------|
| MQTTListener | `com/pilotfish/eip/modules/messaging/MQTTListener.java` |
| MQTTConfiguration | `com/pilotfish/eip/modules/messaging/MQTTConfiguration.java` |""",
    },
    {
        "file": "PilotFish-AS2-Listener-Reference-26R1.11",
        "overview": "overview-as2-listener",
        "jar": "xcs-modules-as2-1.0.2.jar",
        "fqcn": "com.pilotfish.eip.modules.as2.As2Listener",
        "java_file": "As2Listener.java",
        "type_str": "AS2",
        "desc": "Listen for AS2 messages received via HTTP Post at the specified URL",
        "help_row": "",
        "plain": "This listener **receives AS2 EDI payloads over HTTP POST** at a configured path on the eiPlatform server. It decrypts and verifies incoming MIME messages using your keystore and partner certificate, exposes AS2 headers as transaction attributes, and returns an MDN message ID to the sender. It registers on the shared HttpPostServlet.",
        "bullets": """- **HTTP POST endpoint** at **Request Path** (leading `/` added if missing).
- **Decrypt** with private key from keystore; **verify signature** with partner cert (optional).
- **Decompress** zlib-compressed SMIME when present.
- **Optional Require SSL** rejects non-HTTPS with HTTP 405.""",
        "purpose": "Deep dive into **AS2** listener: HttpPostServlet integration, crypto pipeline, headers/MDN handling, and synchronous HTTP response headers.",
        "behavior": """1. **Registration:** `ServletDependencyRegistry` ties listener to `HttpPostServlet`.
2. **POST at Request Path:** copy HTTP headers to attributes (`com.pilotfish.as2.header.*`).
3. **Require SSL:** if enabled and request not secure -> HTTP 405.
4. **Load keystore** -> private key + cert for decryption alias.
5. **Optional partner cert** for signature verification when **Verify Signature** enabled.
6. **Parse MIME body**; build AS2Message/MDN; decrypt, verify, decompress as needed.
7. **notifyListeners** with payload bytes; return MDN message ID string as POST response body.
8. **Synchronous mode:** merge configured HTTP response headers + route-provided headers via `setResponseHeaders`.

```text
HttpPostServlet -> postReceived(event)
  [RequireSSL?] reject plain HTTP
  load keys/certs -> MimeBodyPart
  decrypt -> verify -> decompress
  notifyListeners(payload)
  return MDN message ID stream
```""",
        "config": """## 2.1 Basic

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| Request Path | `RequestPath` | `""` | HTTP path (required); `/` prepended if omitted |

## 2.2 Advanced

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| Require SSL | `RequireSSL` | false | Rejects non-HTTPS |

## 2.3 Keystore

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| KeyStore Path | `KeyStoreFilePath` | `""` | Certificate keystore file |
| KeyStore Type | `KeyStoreFileType` | *(first SSL type)* | JKS/PKCS12 etc. |
| KeyStore Password | `KeyStoreFilePassword` | `""` | |
| Decryption Key Alias | `PrivateKeyAlias` | `""` | Private key for decrypt |
| Decryption Key Password | `PrivateKeyPassword` | `""` | Defaults to keystore password when empty |

## 2.4 Signature

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| Verify Signature | `Signature` | false | |
| Signature Certificate | `PublicKeyFile` | `""` | Partner signing cert (when verify enabled) |

## 2.5 Inherited synchronous HTTP options

From base configuration when **Synchronous** enabled: HTTP response headers table (`HTTPHeaders`) and route-driven response header ThreadLocal.""",
        "algorithms": """### Crypto pipeline order

1. Build MimeBodyPart from raw POST body + Internet headers.
2. If encrypted and keystore configured -> decrypt with private key.
3. If signed and partner cert configured -> verify signature.
4. If content type is compressed -> SMIME decompress via BouncyCastle ZlibExpander.

### MDN response

Generates MDN message ID via `AS2MessageMDN.generateMessageID()`; stored on attribute keyed by MDN tab name; returned as StringInputStream response to servlet.

### Partnership placeholders

AS2-To / AS2-From headers populate placeholder partnership on AS2Message.""",
        "attrs": """| Attribute | Meaning |
|-----------|---------|
| `com.pilotfish.as2.header.{HeaderName}` | Each incoming HTTP header |
| `com.pilotfish.as2.header.{MDN}` | Generated MDN message ID (key uses ConfigurationTab.MDN constant) |""",
        "example": """Request Path `as2/inbound`, Require SSL true, Verify Signature true:

Partner POSTs encrypted/signed payload to `https://host/as2/inbound`. Listener decrypts with **PrivateKeyAlias**, verifies with **Signature Certificate**, dispatches EDI payload to route, returns MDN ID in HTTP response body.""",
        "quirks": """1. **`postReceived(InputStream)` returns null** -- only HttpPostEvent overload processes AS2.
2. **requestAsyncMDN** flag hard-coded false in decompile.
3. Compressed path duplicates header enumeration into attrs twice.
4. Empty private key password falls back to keystore password.
5. Missing keystore still attempts parse; decrypt skipped when not encrypted.
6. Uses Helger as2lib + BouncyCastle SMIME utilities.""",
        "ops": """| Goal | Settings |
|------|----------|
| Production B2B | Require SSL + Verify Signature + partner cert |
| Encrypted-only partners | Keystore with decryption alias |
| Sync MDN/custom HTTP | Synchronous listener + HTTP Headers table |
| Debug partner issues | Log `com.pilotfish.as2.header.*` attributes |""",
        "sources": """| Topic | Path |
|-------|------|
| As2Listener | `com/pilotfish/eip/modules/as2/As2Listener.java` |
| As2Constants | `com/pilotfish/eip/modules/as2/As2Constants.java` |
| HttpPostServlet | `com/pilotfish/eip/modules/http/HttpPostServlet.java` |""",
    },
]


def normalize(text: str) -> str:
    for a, b in {
        "\u2013": "-", "\u2014": "--", "\u201c": '"', "\u201d": '"',
        "\u2018": "'", "\u2019": "'", "\u2192": "->", "\u00d7": "x", "\u2260": "!=",
    }.items():
        text = text.replace(a, b)
    return text


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    created = []
    for doc in DOCS:
        title = doc["file"].replace(f"-Reference-{VERSION}", "").replace("PilotFish-", "").replace("-", " ")
        md = BASE.format(
            VERSION=VERSION,
            WAR=WAR,
            DATE=DATE,
            CORE=CORE,
            DECOMP=DECOMP,
            title=title,
            plain=doc["plain"],
            overview=doc["overview"],
            bullets=doc["bullets"],
            purpose=doc["purpose"],
            jar=doc["jar"],
            fqcn=doc["fqcn"],
            java_file=doc["java_file"],
            type_str=doc["type_str"],
            desc=doc["desc"],
            help_row=doc["help_row"],
            behavior=doc["behavior"],
            config=doc["config"],
            algorithms=doc["algorithms"],
            attrs=doc["attrs"],
            example=doc["example"],
            quirks=doc["quirks"],
            ops=doc["ops"],
            sources=doc["sources"],
        )
        md_path = OUT_DIR / f"{doc['file']}.md"
        pdf_path = OUT_DIR / f"{doc['file']}.pdf"
        md_path.write_text(normalize(md), encoding="utf-8")
        resource_path = f"{ROOT / 'Documents'}:{ROOT / 'Documents' / '_shared' / 'overview-images'}"
        subprocess.run(
            [
                "pandoc", str(md_path), "-o", str(pdf_path),
                "--pdf-engine=xelatex", "-V", "geometry:margin=1in",
                f"--resource-path={resource_path}",
            ],
            check=True,
        )
        created.append((md_path, pdf_path))
        print(f"Wrote {md_path}")
        print(f"Wrote {pdf_path}")
    return created


if __name__ == "__main__":
    main()

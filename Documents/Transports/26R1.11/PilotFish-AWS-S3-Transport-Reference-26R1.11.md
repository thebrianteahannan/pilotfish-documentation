---
title: "PilotFish AWS S3 Transport -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Think of this as an **Amazon S3 drop box** at the end of a route. When a transaction finishes, this transport uploads the message body as an object to a bucket/key you configure -- and can append to an existing object, invent a unique key, or overwrite.

![At a glance (plain English)](../../_shared/overview-images/overview-aws-s3-transport.png){ width=95% }

- **Uploads** transaction bytes with `PutObject` to a configured bucket and key.
- **Handles** existing keys via Append, Create New (numeric suffix), or Overwrite.
- **Attaches** custom metadata, optional AES256 SSE, and optional Content-MD5.
- **Replaces** the transaction stream with a short success / failure status string.

\newpage

# Purpose

This document is a **deep dive** into the **AWS S3** transport as shipped in **`eip.war.hs.26R1.11`**: credential wiring, conflict modes, PutObject options, and stream handling.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-aws-s3-1.0.3.jar` |
| Core JAR | `xcs-core-1.2.6.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.awss3.AwsS3Transport` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../AwsS3Transport.java` |
| Transport type string | `AWS S3` |
| Description | `Saves data to the Amazon Simple Storage Service` |
| Help ID | `console.transport.aws` |
| Category | `WEB / WEB_SERVICE / SPECIAL_PROTOCOL` |

> Derived from WAR bytecode (CFR). Narrative follows executable logic in `executeTransport` / `sendData`.

---

# 1. Conceptual model

AWS S3 is an **object-store sink**. It is not a local filesystem write; Append/Create New first
**list the entire bucket** (no prefix filter) to decide key conflict behavior before uploading.

```text
TransactionData.dataStream
        |
        v
 Build S3Client (AwsS3Credentials + region)
        |
        v
 AppendToFile?
   Append -> list keys; if exists, SequenceInputStream(existing + new)
   Create New -> list keys; createUniqueName then put
   Overwrite -> put as-is
        |
        v
 PutObject (+ metadata / SSE / Content-MD5)
        |
        v
 Replace stream with status text
```


---

# 2. High-level behavior

From decompiled `AwsS3Transport.executeTransport`:

1. Resolve **Bucket Name** and **Key Name** (transaction-aware via manager).
2. Open `S3Client` from `AwsS3Credentials.getAmazonClient(manager, data)` (try-with-resources).
3. Branch on **If file exists** (`AppendToFile`):
   - `Append` -> `appendToFile`
   - `Create New` -> `createNewFile`
   - `Overwrite` -> `sendNewFile` (direct put)
   - else -> `IllegalArgumentException`
4. `writeResults` builds `PutObjectRequest` with optional user metadata and SSE-AES256.
5. If **Send Content-MD5**: copy payload through EIP cache to a temp file, compute `Md5Utils.md5AsBase64`, send `RequestBody.fromFile`.
6. Else send `RequestBody.fromInputStream(stream, stream.available())`.
7. On AWS service / client exceptions -> `EIPException` with detailed status text.
8. On success, replace data stream with `ByteArrayInputStream("File loaded successfully")`.


---

# 3. Configuration reference

## 3.1 Module-specific options

| UI label | Tag | Type | Default | Tab | Required | Nuances |
|----------|-----|------|---------|-----|----------|---------|
| Bucket Name | `BUCKET_NAME` | String | `""` | Basic | Yes | Destination bucket |
| Key Name | `KEY_NAME` | String | `""` | Basic | Yes | Object key (full path within bucket) |
| If file exists | `AppendToFile` | Choice | **Overwrite** (index 2) | Basic | Yes | `Append`, `Create New`, `Overwrite` |
| Custom Metadata | `CUSTOM_METADATA` | Table | empty | Basic | No | Key/Value pairs; values OGNL-resolved |
| SSE Algorithm | `SSE_ENCRYPTION` | Boolean | `false` | Basic | No | When true sets `ServerSideEncryption.AES256` |
| Send Content-MD5 | `Send_Content_MD5` | Boolean | `false` | Basic | No | Required for some Object Lock / locked buckets |


## Inherited AWS credentials (`AwsCredentialsHelper`)

Shared Credentials tab used by AWS SNS / SQS (and via `AwsS3Credentials` for S3):

| Label | Tag | Default | Tab | Nuances |
|-------|-----|---------|-----|---------|
| Region | `RegionSelection` | `us-east-1` | Credentials | Passed to `Region.of(...)` |
| Use Credentials from | `USE_CREDENTIALS_FROM` | `Console` | Credentials | `Console` / `AWS File` / `Environment` / `No Credentials` |
| Access Key Id | `ACCESS_KEY_ID` | `""` | Credentials | Visible when Console |
| Secret Key | `SECRET_KEY` | `""` | Credentials | Visible when Console |
| Session Token | `SessionToken` | `""` | Credentials | Optional STS; blank -> basic credentials |
| AWS File Path | `CREDENTIAL_FILE` | `""` | Credentials | Visible when AWS File |
| Profile Name | `PROFILE_NAME` | `default` | Credentials | Visible when AWS File |

Credential resolution: Console -> `StaticCredentialsProvider`; AWS File -> `ProfileCredentialsProvider`; Environment -> `EnvironmentVariableCredentialsProvider`; No Credentials -> `DefaultCredentialsProvider` (despite tooltip about public buckets).



## Inherited AbstractTransport lifecycle

From `AbstractTransport.sendData`:

1. `checkRequiredData(data)`
2. `executeTransport(data)`
3. On any exception: `setTransactionStateError()` then wrap as `EIPException("Error executing transport", e)`
4. On success: `setTransactionStateComplete()`

`supportsBatchSynchronization()` defaults to `false`. Redis (EvalXML) overrides `sendData` and does not re-wrap through the AbstractTransport path in the same way (see Redis section).


---

# 4. Runtime algorithms

### Append

1. `listObjects(bucket)` with **no prefix** -- loads all keys into a list.
2. If key exists: `getObject` then `SequenceInputStream(existing, newStream)` into `writeResults`.
3. If missing: write new stream only.
4. IOException while streaming existing object is logged as error; may leave incomplete behavior.

### Create New / `createUniqueName`

- If key free -> use as-is.
- If key has an extension (last `.` index > 0): base + `_1` / `_2`... + extension while conflict.
- If no extension: append `_1`, `_2`, ...
- First loop iteration when an extension exists briefly rebuilds the same name (`tempName + substring(dot)`), then increments -- works but wastes one membership check.

### Content-MD5 path

Uses `stream.available()` to size the cache, then rewrites the transaction stream from cache so callers see the cached copy. Temp file deleted in `finally` (`delete` + `deleteOnExit`).

### Request body size without MD5

`RequestBody.fromInputStream(stream, stream.available())` -- if `available()` under-reports, upload length may be wrong for some `InputStream` types.


---

# 5. Transaction attributes

## 5.1 Written

| Attribute | Notes |
|-----------|-------|
| *(none registered)* | Success/failure status returned via **data stream** replacement |

## 5.2 Consumed

None required. OGNL/transaction tokens may appear in bucket/key/metadata fields via ConfigurationManager.


---

# 6. Worked example

Configuration:

- Bucket: `claims-outbound`
- Key: `daily/claims.xml`
- If file exists: **Create New**
- SSE Algorithm: enabled

Behavior:

1. Transport lists objects in `claims-outbound`.
2. If `daily/claims.xml` exists, uploads as `daily/claims_1.xml` (then `_2`, ...).
3. PutObject sets AES256 SSE; stream becomes `File loaded successfully`.


---

# 7. Known quirks and caveats

1. **Default conflict mode is Overwrite** (choice index 2), not Create New.
2. **Full-bucket listing** on Append/Create New -- expensive on large buckets; no prefix scoping.
3. **Append is client-side concatenate + PutObject**, not S3 multipart append / Compose.
4. **Status stream replacement** overwrites payload with a human string -- downstream transports must not expect original bytes.
5. **listObjects** is the v1 list API (not paginated `listObjectsV2` in this decompile) -- buckets with >1000 keys may not see all keys for conflict checks.
6. Client closed every transaction via try-with-resources (no reuse).


---

# 8. Operational recommendations

| Goal | Guidance |
|------|----------|
| Idempotent unique objects | Use Create New or include `{TrID}`-style tokens in Key Name |
| Object Lock buckets | Enable Send Content-MD5 |
| Encryption at rest | Enable SSE Algorithm (AES256) |
| Large buckets | Prefer Overwrite with unique key tokens -- avoid Append/Create New listing |
| Metadata for downstream | Populate Custom Metadata key/value table |

---

# 9. Source index (this WAR)

| Topic | Path under `war-pipeline/decompiled/eip-26R1.11/` |
|-------|---------------------------------------------------|
| AWS S3 transport | `com/pilotfish/eip/modules/awss3/AwsS3Transport.java` |
| S3 credentials wrapper | `com/pilotfish/eip/modules/awss3/AwsS3Credentials.java` |
| Shared AWS credentials | `com/pilotfish/eip/modules/aws/core/AwsCredentialsHelper.java` |
| Abstract transport base | `com/pilotfish/eip/extend/AbstractTransport.java` |
| Module JAR | `war-pipeline/jars/eip-26R1.11/xcs-modules-aws-s3-1.0.3.jar` |

---

# 10. Pipeline provenance

```text
PilotFish WARs/eip.war.hs.26R1.11
  -> xcs-modules-aws-s3-1.0.3.jar
  -> CFR decompile
  -> Documents/Transports/26R1.11/PilotFish-AWS-S3-Transport-Reference-26R1.11.(md|pdf)
```

*Deep-dive documentation from WAR decompile -- AWS S3 Transport -- 26R1.11 -- August 2026.*

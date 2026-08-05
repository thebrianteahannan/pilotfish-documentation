#!/usr/bin/env python3
"""Generate deep-dive MD + overview PNGs + PDF for 9 cloud/messaging transports (26R1.11)."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "Documents" / "Transports" / "26R1.11"
IMG_DIR = ROOT / "Documents" / "_shared" / "overview-images"
VERSION = "26R1.11"
DATE = "August 4, 2026"
WAR = "eip.war.hs.26R1.11"
CORE = "xcs-core-1.2.6.jar"
DECOMP = f"war-pipeline/decompiled/eip-{VERSION}"

AWS_CREDS = """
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
"""

ABSTRACT = """
## Inherited AbstractTransport lifecycle

From `AbstractTransport.sendData`:

1. `checkRequiredData(data)`
2. `executeTransport(data)`
3. On any exception: `setTransactionStateError()` then wrap as `EIPException("Error executing transport", e)`
4. On success: `setTransactionStateComplete()`

`supportsBatchSynchronization()` defaults to `false`.
"""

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
| Transport type string | `{type_str}` |
| Description | `{desc}` |
{help_row}
| Category | `{category}` |

> Derived from WAR bytecode (CFR). Narrative follows executable logic in `executeTransport` / `sendData`.

---

# 1. Conceptual model

{concept}

---

# 2. High-level behavior

{behavior}

---

# 3. Configuration reference

{config}

{abstract}

---

# 4. Runtime algorithms

{algorithms}

---

# 5. Transaction attributes

{attrs}

---

# 6. Worked example

{example}

---

# 7. Known quirks and caveats

{quirks}

---

# 8. Operational recommendations

{ops}

---

# 9. Source index (this WAR)

{sources}

---

# 10. Pipeline provenance

```text
PilotFish WARs/{WAR}
  -> {jar}
  -> CFR decompile
  -> Documents/Transports/{VERSION}/PilotFish-{slug}-Reference-{VERSION}.(md|pdf)
```

*Deep-dive documentation from WAR decompile -- {type_str} Transport -- {VERSION} -- August 2026.*
"""


DIAGRAMS = [
    {
        "slug": "overview-aws-s3-transport",
        "title": "AWS S3 Transport -- what it does",
        "left": "Route transaction\npayload bytes",
        "center_title": "AWS S3\nTransport",
        "center_bullets": ["Build S3 client", "Append / Create / Overwrite", "PutObject + metadata"],
        "right_title": "S3 object\nin bucket/key",
        "right_bullets": ["Optional AES256 SSE", "Optional Content-MD5"],
        "note": "Conflict handling lists bucket objects before write",
    },
    {
        "slug": "overview-aws-sns-transport",
        "title": "AWS SNS Transport -- what it does",
        "left": "Route transaction\n(UTF-8 body)",
        "center_title": "AWS SNS\nTransport",
        "center_bullets": ["Init SNS client once", "Publish to Topic ARN", "Optional subject"],
        "right_title": "SNS topic\nsubscribers",
        "right_bullets": ["Stream replaced with", "MessageId XML"],
        "note": "Client kept until systemShutdown or publish failure",
    },
    {
        "slug": "overview-aws-sqs-transport",
        "title": "AWS SQS Transport -- what it does",
        "left": "Route transaction\n(UTF-8 body)",
        "center_title": "AWS SQS\nTransport",
        "center_bullets": ["Resolve queue URL", "Attach string attrs", "SendMessage"],
        "right_title": "SQS queue\nmessage",
        "right_bullets": ["Name or URL mode", "String attributes only"],
        "note": "New SqsClient built per transaction",
    },
    {
        "slug": "overview-google-cloud-storage-transport",
        "title": "Google Cloud Storage Transport -- what it does",
        "left": "Route transaction\npayload bytes",
        "center_title": "GCS\nTransport",
        "center_bullets": ["Auth via JSON key", "Build blob path", "Create / rename on conflict"],
        "right_title": "GCS blob\nin bucket",
        "right_bullets": ["Content-Type/Encoding", "Blob attrs published"],
        "note": "Create New appends yyyyMMddHHmmss before extension",
    },
    {
        "slug": "overview-hadoop-hdfs-transport",
        "title": "Hadoop HDFS Transport -- what it does",
        "left": "Route transaction\npayload bytes",
        "center_title": "HDFS\nTransport",
        "center_bullets": ["Connect host:port", "mkdirs target dir", "Create / overwrite file"],
        "right_title": "HDFS path\nfile written",
        "right_bullets": ["Unique timestamp name", "when Create New"],
        "note": "Uses legacy fs.default.name Hadoop config key",
    },
    {
        "slug": "overview-kafka-transport",
        "title": "Kafka Transport -- what it does",
        "left": "Route transaction\npayload bytes",
        "center_title": "Kafka\nTransport",
        "center_bullets": ["Build producer props", "ProducerRecord(topic, bytes)", "send + flush + close"],
        "right_title": "Kafka topic\nmessage",
        "right_bullets": ["acks / retries / compression", "Extra configs table"],
        "note": "New KafkaProducer created and closed every transaction",
    },
    {
        "slug": "overview-rabbitmq-transport",
        "title": "RabbitMQ Transport -- what it does",
        "left": "Route transaction\npayload bytes",
        "center_title": "RabbitMQ\nTransport",
        "center_bullets": ["Pool connection", "Optional declare", "basicPublish"],
        "right_title": "Queue or topic\nexchange",
        "right_bullets": ["AMQP properties", "Optional sync ACK ticket"],
        "note": "URI or Host/Port connection; pooled connections",
    },
    {
        "slug": "overview-mqtt-transport",
        "title": "MQTT Transport -- what it does",
        "left": "Route transaction\npayload bytes",
        "center_title": "MQTT\nTransport",
        "center_bullets": ["Connect to broker", "Cache payload", "Publish to topic table"],
        "right_title": "MQTT topics\n(per-row QoS)",
        "right_bullets": ["Same body to each topic", "Disconnect in finally"],
        "note": "Shares MQTTConfiguration with MQTT Listener",
    },
    {
        "slug": "overview-redis-transport",
        "title": "Redis Transport -- what it does",
        "left": "Transaction stream\n(Redis-XML)",
        "center_title": "Redis\nTransport",
        "center_bullets": ["Optional XSD validate", "Evaluate Redis-XML", "Run Redis commands"],
        "right_title": "Result stream +\noptional trigger",
        "right_bullets": ["Response Listener", "when hasOutput"],
        "note": "EvalXML transport -- XML body drives Redis commands",
    },
]


DOCS = [
    {
        "file": f"PilotFish-AWS-S3-Transport-Reference-{VERSION}",
        "slug": "AWS-S3-Transport",
        "overview": "overview-aws-s3-transport",
        "title": "PilotFish AWS S3 Transport",
        "plain": (
            "Think of this as an **Amazon S3 drop box** at the end of a route. When a transaction finishes, "
            "this transport uploads the message body as an object to a bucket/key you configure -- and can "
            "append to an existing object, invent a unique key, or overwrite."
        ),
        "bullets": """- **Uploads** transaction bytes with `PutObject` to a configured bucket and key.
- **Handles** existing keys via Append, Create New (numeric suffix), or Overwrite.
- **Attaches** custom metadata, optional AES256 SSE, and optional Content-MD5.
- **Replaces** the transaction stream with a short success / failure status string.""",
        "purpose": (
            "This document is a **deep dive** into the **AWS S3** transport as shipped in "
            f"**`{WAR}`**: credential wiring, conflict modes, PutObject options, and stream handling."
        ),
        "jar": "xcs-modules-aws-s3-1.0.3.jar",
        "fqcn": "com.pilotfish.eip.modules.awss3.AwsS3Transport",
        "java_file": "AwsS3Transport.java",
        "type_str": "AWS S3",
        "desc": "Saves data to the Amazon Simple Storage Service",
        "help_row": "| Help ID | `console.transport.aws` |",
        "category": "WEB / WEB_SERVICE / SPECIAL_PROTOCOL",
        "concept": """AWS S3 is an **object-store sink**. It is not a local filesystem write; Append/Create New first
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
""",
        "behavior": """From decompiled `AwsS3Transport.executeTransport`:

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
""",
        "config": """## 3.1 Module-specific options

| UI label | Tag | Type | Default | Tab | Required | Nuances |
|----------|-----|------|---------|-----|----------|---------|
| Bucket Name | `BUCKET_NAME` | String | `""` | Basic | Yes | Destination bucket |
| Key Name | `KEY_NAME` | String | `""` | Basic | Yes | Object key (full path within bucket) |
| If file exists | `AppendToFile` | Choice | **Overwrite** (index 2) | Basic | Yes | `Append`, `Create New`, `Overwrite` |
| Custom Metadata | `CUSTOM_METADATA` | Table | empty | Basic | No | Key/Value pairs; values OGNL-resolved |
| SSE Algorithm | `SSE_ENCRYPTION` | Boolean | `false` | Basic | No | When true sets `ServerSideEncryption.AES256` |
| Send Content-MD5 | `Send_Content_MD5` | Boolean | `false` | Basic | No | Required for some Object Lock / locked buckets |

"""
        + AWS_CREDS,
        "algorithms": """### Append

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
""",
        "attrs": """## 5.1 Written

| Attribute | Notes |
|-----------|-------|
| *(none registered)* | Success/failure status returned via **data stream** replacement |

## 5.2 Consumed

None required. OGNL/transaction tokens may appear in bucket/key/metadata fields via ConfigurationManager.
""",
        "example": """Configuration:

- Bucket: `claims-outbound`
- Key: `daily/claims.xml`
- If file exists: **Create New**
- SSE Algorithm: enabled

Behavior:

1. Transport lists objects in `claims-outbound`.
2. If `daily/claims.xml` exists, uploads as `daily/claims_1.xml` (then `_2`, ...).
3. PutObject sets AES256 SSE; stream becomes `File loaded successfully`.
""",
        "quirks": """1. **Default conflict mode is Overwrite** (choice index 2), not Create New.
2. **Full-bucket listing** on Append/Create New -- expensive on large buckets; no prefix scoping.
3. **Append is client-side concatenate + PutObject**, not S3 multipart append / Compose.
4. **Status stream replacement** overwrites payload with a human string -- downstream transports must not expect original bytes.
5. **listObjects** is the v1 list API (not paginated `listObjectsV2` in this decompile) -- buckets with >1000 keys may not see all keys for conflict checks.
6. Client closed every transaction via try-with-resources (no reuse).
""",
        "ops": """| Goal | Guidance |
|------|----------|
| Idempotent unique objects | Use Create New or include `{TrID}`-style tokens in Key Name |
| Object Lock buckets | Enable Send Content-MD5 |
| Encryption at rest | Enable SSE Algorithm (AES256) |
| Large buckets | Prefer Overwrite with unique key tokens -- avoid Append/Create New listing |
| Metadata for downstream | Populate Custom Metadata key/value table |""",
        "sources": """| Topic | Path under `war-pipeline/decompiled/eip-26R1.11/` |
|-------|---------------------------------------------------|
| AWS S3 transport | `com/pilotfish/eip/modules/awss3/AwsS3Transport.java` |
| S3 credentials wrapper | `com/pilotfish/eip/modules/awss3/AwsS3Credentials.java` |
| Shared AWS credentials | `com/pilotfish/eip/modules/aws/core/AwsCredentialsHelper.java` |
| Abstract transport base | `com/pilotfish/eip/extend/AbstractTransport.java` |
| Module JAR | `war-pipeline/jars/eip-26R1.11/xcs-modules-aws-s3-1.0.3.jar` |""",
    },
    {
        "file": f"PilotFish-AWS-SNS-Transport-Reference-{VERSION}",
        "slug": "AWS-SNS-Transport",
        "overview": "overview-aws-sns-transport",
        "title": "PilotFish AWS SNS Transport",
        "plain": (
            "Think of this as a **megaphone into Amazon SNS**. The finished transaction body becomes an SNS "
            "Publish message to a Topic ARN, optionally with an email Subject line. Subscribers (email, SQS, Lambda, etc.) receive it."
        ),
        "bullets": """- **Publishes** the UTF-8 transaction body to a configured SNS Topic ARN.
- **Optionally** sets Message Subject (email endpoints / JSON envelope).
- **Reuses** one SNS client (lazy init) until shutdown or failure.
- **Returns** `<MessageId>...</MessageId>` as the new transaction stream.""",
        "purpose": (
            "Deep dive into the **AWS SNS** transport: client lifecycle, publish request construction, "
            "credential/region wiring, and response stream rewriting."
        ),
        "jar": "xcs-modules-aws-sns-1.0.2.jar",
        "fqcn": "com.pilotfish.eip.modules.aws.sns.AwsSnsTransport",
        "java_file": "AwsSnsTransport.java",
        "type_str": "AWS SNS",
        "desc": "Sends events to an AWS SNS Topic",
        "help_row": "",
        "category": "WEB / WEB_SERVICE / SPECIAL_PROTOCOL",
        "concept": """```text
Transaction stream (UTF-8)
        |
        v
 initializeSnsClient (once)
        |
        v
 PublishRequest(topicArn, message [, subject])
        |
        v
 snsClient.publish
        |
        v
 Stream = <MessageId>id</MessageId>
```
""",
        "behavior": """From `AwsSnsTransport.executeTransport`:

1. `initializeSnsClient(data)` -- double-checked locking; builds `SnsClient` with credentials + `RegionSelection`.
2. Null client -> `EIPException("SNS Client was null")`.
3. Read entire stream via `IoUtils.toUtf8String(data.getDataStream())` as message body.
4. Set topic ARN from `SNS_TOPIC_ARN_TAG`.
5. If **Message Subject** non-empty, set `subject` on PublishRequest.
6. `publish`; replace stream with `StringInputStream("<MessageId>" + messageId + "</MessageId>")`.
7. On `EIPException` or `IOException`: `shutdownSnsClient()` then wrap failure.
8. `systemShutdown()` also closes client and clears `initialized`.
""",
        "config": """## 3.1 Module-specific options

| UI label | Tag | Type | Default | Required | Nuances |
|----------|-----|------|---------|----------|---------|
| Topic ARN | `SNS_TOPIC_ARN_TAG` | String | `""` | Yes | Full SNS Topic ARN |
| Message Subject | `SNS_SUBJECT_TAG` | String | `""` | No | Email subject; also in JSON to other endpoints |

"""
        + AWS_CREDS,
        "algorithms": """### Client reuse

Unlike S3/SQS transports in this WAR, SNS keeps a volatile `initialized` flag and a long-lived `SnsClient`.
Credentials/region used on **first** successful init are sticky until `shutdownSnsClient` (error path or system shutdown).

### Subject gating

Empty/null subject (via `StringUtil.isEmpty`) omits the subject field entirely.
""",
        "attrs": """No registered transaction attributes. Publish result MessageId is returned only via rewritten data stream XML.
""",
        "example": """Topic ARN `arn:aws:sns:us-east-1:123456789012:claim-alerts`, Subject `Claim ready`:

1. Body UTF-8 string published to the topic.
2. Email subscribers see subject "Claim ready".
3. Downstream stages read `<MessageId>...</MessageId>` from the stream.
""",
        "quirks": """1. **Sticky credentials** -- region/keys changes after first publish may not take effect until restart/error shutdown.
2. **Entire body loaded as UTF-8 string** -- not suitable for large binary payloads (SNS message size limits apply).
3. **Stream consumed** into string; original bytes not preserved.
4. Failure path shuts down client so next transaction re-inits.
""",
        "ops": """| Goal | Guidance |
|------|----------|
| Fan-out notify | Point Topic ARN at SNS topic with SQS/email/Lambda subs |
| Email readability | Set Message Subject |
| Ops recycle | Rely on eiPlatform systemShutdown or force error to rebuild client |
| Region match | RegionSelection must match topic ARN region |""",
        "sources": """| Topic | Path under `war-pipeline/decompiled/eip-26R1.11/` |
|-------|---------------------------------------------------|
| AWS SNS transport | `com/pilotfish/eip/modules/aws/sns/AwsSnsTransport.java` |
| Shared AWS credentials | `com/pilotfish/eip/modules/aws/core/AwsCredentialsHelper.java` |
| Abstract transport base | `com/pilotfish/eip/extend/AbstractTransport.java` |
| Module JAR | `war-pipeline/jars/eip-26R1.11/xcs-modules-aws-sns-1.0.2.jar` |""",
    },
    {
        "file": f"PilotFish-AWS-SQS-Transport-Reference-{VERSION}",
        "slug": "AWS-SQS-Transport",
        "overview": "overview-aws-sqs-transport",
        "title": "PilotFish AWS SQS Transport",
        "plain": (
            "Think of this as a **postage stamp onto an Amazon SQS queue**. The route's finished message body "
            "is sent as an SQS message (optionally with string message attributes) to a queue you name or address by URL."
        ),
        "bullets": """- **Sends** UTF-8 transaction body via `SendMessage`.
- **Resolves** queue by **Queue Name** (GetQueueUrl) or direct **Queue URL**.
- **Attaches** optional string message attributes from a key/value table.
- **Builds** a fresh `SqsClient` per transaction.""",
        "purpose": (
            "Deep dive into the **AWS SQS** transport: queue config modes, attribute mapping, credential wiring, "
            "and send path."
        ),
        "jar": "xcs-modules-aws-sqs-1.0.4.jar",
        "fqcn": "com.pilotfish.eip.modules.aws.sqs.AwsSQSTransport",
        "java_file": "AwsSQSTransport.java",
        "type_str": "AWS SQS",
        "desc": "Pushes the transaction data to the designated SQS queue.",
        "help_row": "",
        "category": "WEB / WEB_SERVICE / SPECIAL_PROTOCOL",
        "concept": """```text
UTF-8 body + optional Message Attributes
        |
        v
 SqsClient (credentials + region)
        |
        v
 QueueConfig = Name? GetQueueUrl : use URL
        |
        v
 SendMessage(queueUrl, body, attrs)
```
""",
        "behavior": """From `AwsSQSTransport.executeTransport`:

1. Read body with `IOUtils.toString(stream, UTF_8)`.
2. Parse **Message Attributes** table into pairs.
3. Resolve AWS credentials + `RegionSelection`; build `SqsClient` from shared builder.
4. If **Queue Configuration Type** = `Queue URL` -> use Queue String as URL.
5. Else `getQueueUrl(queueName)` then use returned URL.
6. Build `SendMessageRequest` with body; if attributes non-empty, map each to `MessageAttributeValue` with `dataType=String`.
7. `sendMessage`; client closed via try-with-resources.
""",
        "config": """## 3.1 Module-specific options

| UI label | Tag | Type | Default | Required | Nuances |
|----------|-----|------|---------|----------|---------|
| Queue Configuration Type | `QueueConfig` | Choice | `Queue Name` | Yes | `Queue Name` or `Queue URL` |
| Queue String | `QueueName` | String | `""` | Yes | Name **or** URL depending on mode |
| Message Attributes | `AttributesTag` | Table | empty | No | All values sent as SQS String type |

Descriptor sets `immediateSave=true`.

Constants from `AbstractSQSConfiguration`: `QUEUE_CONFIG_NAME` = `Queue Name`, `QUEUE_CONFIG_URL` = `Queue URL`.

"""
        + AWS_CREDS,
        "algorithms": """### Attribute mapping

Every table pair becomes:

```text
MessageAttributeValue.builder().dataType("String").stringValue(pair.getValue())
```

Names/values are **not** passed through `ConfigurationManager.getValueFor` in this transport (unlike S3 metadata) -- tokens may not expand unless already resolved in stored config.

### FIFO queues

No MessageGroupId / MessageDeduplicationId fields exist in this module -- FIFO queues need additional producer config outside these options (or Additional tooling). Raw SendMessage to FIFO without group id will fail at AWS.
""",
        "attrs": """No transaction attributes written. Message attributes are **outbound SQS metadata**, not PilotFish attributes.
""",
        "example": """Queue Configuration Type = Queue Name, Queue String = `claim-inbound`, attribute `source=eiPlatform`:

1. GetQueueUrl for `claim-inbound` in selected region.
2. SendMessage with UTF-8 body and String attribute `source=eiPlatform`.
""",
        "quirks": """1. **Per-tx client** -- higher latency/churn than SNS's reused client.
2. **String attributes only** -- no Binary / Number data types.
3. **Attribute table values** appear not OGNL-expanded at send time.
4. Decompiled try-with-resources initializes client as null then assigns -- normal close still occurs.
5. No delaySeconds / messageSystemAttributes configuration.
""",
        "ops": """| Goal | Guidance |
|------|----------|
| Standard queues | Queue Name mode + matching Region |
| Cross-account / full URL | Queue URL mode |
| Correlation headers | Message Attributes table |
| FIFO | Not first-class here -- prefer name tokens in body or customize |""",
        "sources": """| Topic | Path under `war-pipeline/decompiled/eip-26R1.11/` |
|-------|---------------------------------------------------|
| AWS SQS transport | `com/pilotfish/eip/modules/aws/sqs/AwsSQSTransport.java` |
| SQS config constants | `com/pilotfish/eip/modules/aws/sqs/AbstractSQSConfiguration.java` |
| Shared AWS credentials | `com/pilotfish/eip/modules/aws/core/AwsCredentialsHelper.java` |
| Module JAR | `war-pipeline/jars/eip-26R1.11/xcs-modules-aws-sqs-1.0.4.jar` |""",
    },
    {
        "file": f"PilotFish-Google-Cloud-Storage-Transport-Reference-{VERSION}",
        "slug": "Google-Cloud-Storage-Transport",
        "overview": "overview-google-cloud-storage-transport",
        "title": "PilotFish Google Cloud Storage Transport",
        "plain": (
            "Think of this as a **Google Cloud Storage outbox**. The finished transaction is written as a blob "
            "into a GCS bucket folder/file name you choose. If the blob already exists you can overwrite it or "
            "create a timestamped unique name."
        ),
        "bullets": """- **Writes** transaction bytes into a GCS bucket path.
- **Authenticates** with a JSON service-account key file.
- **Supports** Create New (timestamp suffix) or Overwrite.
- **Publishes** blob name / bucket / content-type / encoding attributes.""",
        "purpose": (
            "Deep dive into the **Google Cloud Storage** transport: path construction, conflict renaming, "
            "content metadata, attributes, and JSON-key auth via `GoogleCloudUtil`."
        ),
        "jar": "xcs-modules-gce-1.0.2.jar",
        "fqcn": "com.pilotfish.eip.modules.googlecloud.GoogleCloudStorageTransport",
        "java_file": "GoogleCloudStorageTransport.java",
        "type_str": "Google Cloud Storage",
        "desc": "Write files to Google Cloud Storage",
        "help_row": "",
        "category": "(from module; filesystem/cloud style)",
        "concept": """```text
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
""",
        "behavior": """From `GoogleCloudStorageTransport.executeTransport`:

1. `GoogleCloudUtil.getStorage(manager, loader, data)` using **JSON Key File**.
2. Normalize **Target Directory**: empty -> bucket root; else ensure trailing `/`.
3. Build path = dir + FileName [+ `.` + FileExtension].
4. `storage.get(BlobId)` for existing blob.
5. If exists and **If file exists** = `Create New`: rename via FilenameUtils path/base + `_yyyyMMddHHmmss` + `.` + ext.
6. Build `BlobInfo` with optional Content Type / Content Encoding.
7. `storage.create(blobInfo, IOUtils.toByteArray(stream))` -- full body buffered.
8. Set attributes from created blob.
9. IOException -> `EIPException("Unable to write to Google Cloud Storage")`.
""",
        "config": """## 3.1 Module-specific options

| UI label | Tag | Type | Default | Tab | Required | Nuances |
|----------|-----|------|---------|-----|----------|---------|
| Bucket Name | `BucketName` | String | `""` | Basic | Yes | GCS bucket |
| Target Directory | `TargetDirectory` | String | `""` | Basic | No | Prefix; `/` auto-appended |
| Target File Name | `FileName` | String | `""` | Basic | Yes | Base name |
| Target File Extension | `FileExtension` | String | `""` | Basic | No | Dotted when non-empty |
| Content Type | `ContentType` | String | `""` | Advanced | No | MIME type |
| Content Encoding | `ContentEncoding` | String | `UTF-8` | Advanced | No | Applied when non-empty (default non-empty) |
| If file exists | `IfExists` | Choice | `Create New` (index 0) | Advanced | No | `Create New`, `Overwrite` |
| JSON Key File | `JsonKey` | Path | `""` | Credentials | Yes | Service account JSON; tooltip has typo \"Gooadgle\" |
""",
        "algorithms": """### Create New stamp

Format constant `yyyyMMddHHmmss` via `SimpleDateFormat` (not millisecond precision -- collisions possible under burst).

Path rebuild:

```text
FilenameUtils.getPath(filePath) + getBaseName + "_" + stamp + "." + getExtension
```

If extension was empty, `"." + ""` can produce a trailing `.` on the new name.

### Overwrite

No special branch -- `storage.create` writes the blob (GCS create replaces content for same name).
""",
        "attrs": """Registered (type String) and set after create:

| Attribute key | Meaning |
|---------------|---------|
| `com.pilotfish.googlecloud.blobName` | Created blob name/path |
| `com.pilotfish.googlecloud.bucketName` | Bucket |
| `com.pilotfish.googlecloud.blobContentType` | Content type |
| `com.pilotfish.googlecloud.blobContentEncoding` | Content encoding |
""",
        "example": """Bucket `pf-outbound`, Target Directory `claims`, File Name `batch`, Extension `xml`, If file exists Create New:

First write -> `claims/batch.xml`. Concurrent second write within same second may collide; otherwise becomes `claims/batch_20260804193055.xml`.
""",
        "quirks": """1. **Full body buffering** via `toByteArray` -- watch heap for large files.
2. **Content Encoding default UTF-8** is always applied unless cleared -- may be incorrect for binary/gzip blobs.
3. **Timestamp collisions** in Create New under multi-thread / same-second load.
4. Tooltip typo \"Gooadgle Cloud Storage\" in JSON Key File help text.
5. No Append mode (unlike S3 transport).
""",
        "ops": """| Goal | Guidance |
|------|----------|
| Unique objects | Create New + include transaction id in FileName |
| Binary uploads | Clear or set Content Encoding appropriately; set Content Type |
| Auth | Restrict JSON key IAM to needed bucket write roles |
| Traceability | Read `com.pilotfish.googlecloud.blobName` after transport |""",
        "sources": """| Topic | Path under `war-pipeline/decompiled/eip-26R1.11/` |
|-------|---------------------------------------------------|
| GCS transport | `com/pilotfish/eip/modules/googlecloud/GoogleCloudStorageTransport.java` |
| GCS util | `com/pilotfish/eip/modules/googlecloud/GoogleCloudUtil.java` |
| Module JAR | `war-pipeline/jars/eip-26R1.11/xcs-modules-gce-1.0.2.jar` |""",
    },
    {
        "file": f"PilotFish-Hadoop-HDFS-Transport-Reference-{VERSION}",
        "slug": "Hadoop-HDFS-Transport",
        "overview": "overview-hadoop-hdfs-transport",
        "title": "PilotFish Hadoop HDFS Transport",
        "plain": (
            "Think of this as a **writer into a Hadoop HDFS filesystem**. When the route finishes, the payload "
            "is written as a file under a directory on the NameNode you point at -- creating the directory if needed, "
            "and either overwriting or creating a timestamp-unique name."
        ),
        "bullets": """- **Connects** to Hadoop via Host + Port (`fs.default.name`).
- **Creates** target directory with `mkdirs` when missing.
- **Writes** all transaction bytes to an HDFS path.
- **Create New** appends `_yyyyMMdd_HHmmssSSS` before the extension.""",
        "purpose": (
            "Deep dive into the **Hadoop HDFS** transport: URI construction, conflict naming, create/overwrite "
            "behavior, and Hadoop Configuration setup."
        ),
        "jar": "xcs-modules-hadoop-1.1.3.jar",
        "fqcn": "com.pilotfish.eip.modules.hadoop.HDFSTransport",
        "java_file": "HDFSTransport.java",
        "type_str": "Hadoop HDFS",
        "desc": "A transport for writing to the Hadoop HDFS Filesystem",
        "help_row": "| Help ID | `console.transport.hadoop_hdfs` |",
        "category": "HADOOP / WEB / SPECIAL_PROTOCOL / FILESYSTEM",
        "concept": """```text
Host:Port -> Configuration(fs.default.name)
        |
        v
 mkdirs(TargetDirectory) if needed
        |
        v
 Create New & exists? rename with timestamp
 else fs.create(path, overwrite=true)
        |
        v
 write(all bytes)
```
""",
        "behavior": """From `HDFSTransport.executeTransport`:

1. Read Host / Port; set `configuration.set(\"fs.default.name\", host + \":\" + port)`.
2. Build file name; append `.` + FileExtension when extension non-empty.
3. Build URIs: `hostPort + targetDir` and `hostPort + targetDir + \"/\" + fileName`.
4. `FileSystem.get(configuration)`; if dir missing -> `mkdirs`; if path exists but not directory -> EIPException.
5. Read all bytes with `DataUtil.readBytes`.
6. `getOutputStream`:
   - If file exists and Create New -> `createUniqueFilePath` then `fs.create(newPath)`.
   - Else `fs.create(filePath, true)` (overwrite flag true).
7. Write bytes; IOException -> EIPException.
""",
        "config": """## 3.1 Module-specific options

| UI label | Tag | Type | Default | Tab | Required | Nuances |
|----------|-----|------|---------|-----|----------|---------|
| Host | `Host` | String | `""` | Connection | Yes | Used in `fs.default.name` as `host:port` -- often needs `hdfs://nn` scheme in Host |
| Port | `Port` | String | `9000` | Connection | Yes | Concatenated after Host |
| Target directory | `TargetDirectory` | String | `""` | Filesystem | Yes | Path from FS root; prefixed to Host:Port for URI |
| Target file name | `FileName` | String | `""` | Filesystem | Yes | Base name |
| Target file extension | `FileExtension` | String | `""` | Filesystem | No | Optional `.ext` |
| If file exists | `AppendToFile` | Choice | `Create New` | Filesystem | Yes | `Create New`, `Overwrite` only (no Append despite tag name) |
""",
        "algorithms": """### Unique path

ThreadLocal `SimpleDateFormat(\"_yyyyMMdd_HHmmssSSS\")` -- note leading underscore is **inside** the formatted stamp, so names look like `file_20260804_193055123.xml`.

Rebuild: `fullPath + \"/\" + baseName + stamp + \".\" + ext`.

### Overwrite

Always `fs.create(path, true)` when not taking the Create New branch -- truncates/replaces.

### Host URI quirk

Code does `URI.create(hostPortString + targetDir)` where `hostPortString` is `Host:Port`. Successful connections typically require Host to include the HDFS URI scheme/authority expected by the cluster.
""",
        "attrs": """No registered PilotFish attributes. Target path is not mirrored to `com.pilotfish.TargetFile`.
""",
        "example": """Host `hdfs://namenode`, Port `8020`, Target directory `/data/out`, File name `claims`, Extension `xml`, Create New:

Writes `/data/out/claims.xml`, or `/data/out/claims_20260804_193055001.xml` if present.
""",
        "quirks": """1. **Tag name AppendToFile** but choices are Create New / Overwrite only -- no append stream.
2. **Legacy config key** `fs.default.name` (deprecated in newer Hadoop; still set here).
3. **Tooltip** on FileName mentions \"Append to existing file\" incorrectly.
4. **Full buffer** of payload in memory before write.
5. Extension-less Create New may produce `name_stamp.` with trailing dot from `\".\" + ext`.
""",
        "ops": """| Goal | Guidance |
|------|----------|
| Unique drops | Create New (millisecond stamp) |
| Fixed sink file | Overwrite |
| Cluster auth | Ensure JVM/Hadoop site XML / Kerberos outside this module |
| Directory safety | Confirm Target directory is a directory before go-live |""",
        "sources": """| Topic | Path under `war-pipeline/decompiled/eip-26R1.11/` |
|-------|---------------------------------------------------|
| HDFS transport | `com/pilotfish/eip/modules/hadoop/HDFSTransport.java` |
| Module JAR | `war-pipeline/jars/eip-26R1.11/xcs-modules-hadoop-1.1.3.jar` |""",
    },
    {
        "file": f"PilotFish-Kafka-Transport-Reference-{VERSION}",
        "slug": "Kafka-Transport",
        "overview": "overview-kafka-transport",
        "title": "PilotFish Kafka Transport",
        "plain": (
            "Think of this as a **publisher onto an Apache Kafka topic**. The finished transaction bytes become "
            "a Kafka record value on the topic you name, using broker URLs and acknowledgement / retry settings "
            "you choose."
        ),
        "bullets": """- **Produces** one `ProducerRecord(topic, payloadBytes)` per transaction.
- **Configures** acks (None/Leader/All), retries, buffer.memory, compression.
- **Allows** extra producer properties via Advanced table.
- **Creates and closes** a `KafkaProducer` every transaction.""",
        "purpose": (
            "Deep dive into the **Kafka** transport: producer property mapping, acknowledgement modes, "
            "compression, additional configs, and per-transaction producer lifecycle."
        ),
        "jar": "xcs-modules-kafka-1.0.3.jar",
        "fqcn": "com.pilotfish.eip.modules.kafka.KafkaTransport",
        "java_file": "KafkaTransport.java",
        "type_str": "Kafka",
        "desc": "Sends data to a Kafka server",
        "help_row": "",
        "category": "QUEUE",
        "concept": """```text
buildProperties(data)
        |
        v
 new KafkaProducer(props)
        |
        v
 send(ProducerRecord(topic, bytes))
        |
        v
 flush(); close()
```
""",
        "behavior": """From `KafkaTransport.executeTransport`:

1. `buildProperties(data)` from Server URLs, ack mode, retries, buffer, compression, additional table.
2. Construct `KafkaProducer`.
3. Read all bytes from transaction stream.
4. `ProducerRecord(topicName, payload)` -- **no key / partition / headers**.
5. `producer.send(record)` (async fire; errors may surface on flush/close depending on acks).
6. `finally`: `flush()` then `close()`.
7. Exceptions -> `EIPException(\"Error writing to Kafka server\")`.
""",
        "config": """## 3.1 Module-specific options

| UI label | Tag | Type | Default | Tab | Nuances |
|----------|-----|------|---------|-----|---------|
| Server URLs | `ServerUrls` | List | `""` | Basic | Joined with `,` into `bootstrap.servers` |
| Topic Name | `TopicNames` | String | `""` | Basic | Single topic publish target |
| Acknowledgement Method | `AcknowledgementMethod` | Choice | `None` | Basic | Maps to `acks`: None=0, Leader=1, All=-1 |
| Number of Retries | `Retries` | Integer | `0` | Basic | `retries` |
| Record Buffer Size | `BufferMemory` | Integer | `33554432` (0x2000000) | Advanced | `buffer.memory` |
| Compression Type | `CompressionType` | Choice | `None` | Advanced | lowercased into `compression.type` (`none`,`gzip`,`snappy`,`lz4`) |
| Additional Configurations | `AdditionalConfig` | Table | empty | Advanced | Arbitrary producer key/value overrides |
""",
        "algorithms": """### Serializer hard-coding

Always:

- `key.serializer` = `ByteArraySerializer`
- `value.serializer` = `ByteArraySerializer`

### Ack mapping

| UI | `acks` property |
|----|-----------------|
| All | `-1` |
| Leader | `1` |
| None / default | `0` |

### Additional configs

Applied after base props -- table can override earlier keys (including serializers/acks) if misconfigured.
""",
        "attrs": """No PilotFish attributes registered. Record has no key; metadata from Kafka send Future is not captured.
""",
        "example": """Server URLs `broker1:9092`, `broker2:9092`; Topic `claims`; Acknowledgement All; Retries 3; Compression Snappy:

Produces durable publish with `acks=-1`, `compression.type=snappy`, then closes producer.
""",
        "quirks": """1. **New producer every transaction** -- expensive; no connection pooling/reuse in this class.
2. **Tooltip says \"consume from\"** on Server URLs (copy/paste from listener wording).
3. **No key** -- partitioning is Kafka default for null keys.
4. **`send` Future not checked** before flush -- with acks=0, losses are silent.
5. Compression choice `None` becomes string `none` (valid Kafka value).
""",
        "ops": """| Goal | Guidance |
|------|----------|
| Durability | Acknowledgement = All + Retries > 0 |
| Throughput | Prefer fewer larger messages; accept producer churn cost |
| Security/SASL | Add via Additional Configurations (`security.protocol`, etc.) |
| Idempotence | Set `enable.idempotence=true` in Additional Configurations if needed |""",
        "sources": """| Topic | Path under `war-pipeline/decompiled/eip-26R1.11/` |
|-------|---------------------------------------------------|
| Kafka transport | `com/pilotfish/eip/modules/kafka/KafkaTransport.java` |
| Module JAR | `war-pipeline/jars/eip-26R1.11/xcs-modules-kafka-1.0.3.jar` |""",
    },
    {
        "file": f"PilotFish-RabbitMQ-Transport-Reference-{VERSION}",
        "slug": "RabbitMQ-Transport",
        "overview": "overview-rabbitmq-transport",
        "title": "PilotFish RabbitMQ Transport",
        "plain": (
            "Think of this as a **publisher into RabbitMQ**. The finished transaction becomes an AMQP message "
            "sent with a routing key to a queue (point-to-point) or topic exchange (publish/subscribe), with "
            "optional queue declaration and rich AMQP properties."
        ),
        "bullets": """- **Connects** via URI or Host/Port list (connection pool).
- **Publishes** with routing key + exchange; Queue or Topic mode.
- **Optionally declares** queue/exchange with TTL, expire, max-length, DLX.
- **Can complete** a synchronous response ticket after publish.""",
        "purpose": (
            "Deep dive into the **RabbitMQ** transport: connection descriptors, declare arguments, AMQP "
            "property mapping, sync-ack ticket handling, and pooling."
        ),
        "jar": "xcs-modules-rabbitmq-1.0.1.jar",
        "fqcn": "com.pilotfish.eip.modules.messaging.rabbitmq.RabbitMQTransport",
        "java_file": "RabbitMQTransport.java",
        "type_str": "RabbitMQ",
        "desc": "Publishes messages to a RabbitMQ exchange.",
        "help_row": "| Help ID | `console.transport.rabbitmq` |",
        "category": "QUEUE / WEB",
        "concept": """```text
ConnectionMethod URI | Host and Port
        |
        v
 borrow pooled Connection -> Channel
        |
        v
 [Declare?] queueDeclare / exchangeDeclare
        |
        v
 build AMQP.BasicProperties (headers + props)
        |
        v
 basicPublish(exchange, routingKey, props, bytes)
        |
        v
 [SyncAck?] return SynchronousResponseTicket
```
""",
        "behavior": """From `RabbitMQTransport.executeTransport`:

1. Read exchange, routing key (`Queue` tag), mode, declare flag, sync-ack flag.
2. Build `RabbitMQConnectionProperties` from URI **or** HostsAndPorts + user/pass/vhost/SSL.
3. `RabbitMQUtils.getConnection` (borrow from keyed pool, max 16 / key, overridable via `RABBIT_MQ_MAX_CONNECTIONS`).
4. Create channel; if Declare:
   - Queue mode + empty exchange -> `queueDeclare(routingKey, durable, exclusive, autoDelete, args)`.
   - Topic mode: null exchange becomes `amq.topic`; else `exchangeDeclare(exchange, \"topic\", ...)`.
5. Map Properties-tab fields into `AMQP.BasicProperties.Builder` when non-empty.
6. Merge headers from attribute map `com.pilotfish.rabbitmq.Headers` plus Headers table.
7. `basicPublish(exchange, queue, props, DataUtil.readBytes(stream))`.
8. If Sync ACK: require attribute `com.pilotfish.eip.synchronousResponseTicket` and `SynchronousResponseBroker.returnTicket`.
9. Return connection to pool (invalidate on error).
10. Legacy configs missing ConnectionMethod default to URI on `readConfiguration`.
""",
        "config": """## 3.1 Connection (`RabbitMQUtils.getConnectionDescriptor`)

| UI label | Tag | Default | Tab | Nuances |
|----------|-----|---------|-----|---------|
| Connection Method | `ConnectionMethod` | `""` (empty choice listed) | Connection | `URI` or `Host and Port`; required |
| URI | `URI` | `amqp://localhost` | Connection | When method=URI |
| Host and Port | `HostsAndPorts` | `localhost:5672` | Connection | List; when Host and Port |
| Virtual Host | `VirtualHost` | `/` | Connection | Host/Port mode |
| Username | `UserName` | `""` | Connection | Host/Port mode |
| Password | `Password` | `""` | Connection | Host/Port mode |
| Use SSL? | `SSLEnabled` | false | Connection | Host/Port mode; `factory.useSslProtocol()` |

## 3.2 Publish tab

| UI label | Tag | Default | Required | Nuances |
|----------|-----|---------|----------|---------|
| Routing Key | `Queue` | `""` | Yes | Used as routing key **and** queue name when declaring in Queue mode |
| Exchange | `Exchange` | `""` | No | Empty + Queue mode -> declare queue named as routing key |
| Mode | `PointToPointMode` | `Queue (Point-to-Point)` | No | Or `Topic (Publish/Subscribe)` |

## 3.3 Properties tab (AMQP BasicProperties)

| UI label | Tag | Default |
|----------|-----|---------|
| ContentEncoding | `com.pilotfish.rabbitmq.ContentEncoding` | `""` |
| ContentType | `com.pilotfish.rabbitmq.ContentType` | `""` |
| CorrelationId | `com.pilotfish.rabbitmq.CorrelationId` | `""` |
| DeliveryMode | `com.pilotfish.rabbitmq.DeliveryMode` | `""` |
| Expiration | `com.pilotfish.rabbitmq.Expiration` | `""` |
| MessageId | `com.pilotfish.rabbitmq.MessageId` | `""` |
| Priority | `com.pilotfish.rabbitmq.Priority` | `""` |
| ReplyTo | `com.pilotfish.rabbitmq.ReplyTo` | `""` |
| Timestamp | `com.pilotfish.rabbitmq.Timestamp` | `""` (parsed as `java.sql.Date.valueOf`) |
| Type | `com.pilotfish.rabbitmq.Type` | `""` |
| UserId | `com.pilotfish.rabbitmq.UserId` | `""` |
| AppId | `com.pilotfish.rabbitmq.AppId` | `""` |
| Headers | `com.pilotfish.rabbitmq.Headers` | empty table |

## 3.4 Advanced declare / sync

| UI label | Tag | Default | Nuances |
|----------|-----|---------|---------|
| Synchronous Acknowledge | `SyncAck` | false | Completes sync ticket after publish |
| Declare | `Declare` | true | Gates durable/exclusive/auto-delete/TTL/expire/max/DLX fields |
| Durable | `Durable` | false | Survive broker restart |
| Exclusive | `Exclusive` | false | Queue exclusive to connection |
| Auto-Delete | `AutoDelete` | false | Delete when unused |
| Message TTL | `MessageTTL` | `0` | `x-message-ttl` when > 0 (ms) |
| Auto Expire | `AutoExpire` | `0` | `x-expires` when > 0 (ms) |
| Max Length | `MaxLength` | `0` | `x-max-length` when > 0; **tooltip text incorrectly describes expire** |
| Dead Letter Exchange | `DeadLetterExchange` | `""` | `x-dead-letter-exchange` |
""",
        "algorithms": """### Queue vs Topic declare

- Queue mode only declares when exchange string is exactly `\"\"`.
- Topic mode: if exchange is null -> force `amq.topic` **without declare**; if non-null -> `exchangeDeclare(..., \"topic\", durable, autoDelete, exclusive, arguments)`.

### Sync ACK

Requires prior listener/route setup that stores `SynchronousResponseTicket` on the transaction. Missing/invalid ticket throws EIPException after publish attempt path.

### Connection pool

`GenericKeyedObjectPool` keyed by `RabbitMQConnectionProperties`, default max 16 per key.
""",
        "attrs": """## Consumed / related

| Attribute | Usage |
|-----------|-------|
| `com.pilotfish.rabbitmq.Headers` | Optional Map merged into AMQP headers |
| `com.pilotfish.eip.synchronousResponseTicket` | Required when SyncAck enabled |

Config tags under `com.pilotfish.rabbitmq.*` set outbound AMQP properties (not necessarily transaction attributes).
""",
        "example": """Mode Queue, Routing Key `claims.in`, Exchange blank, Declare true, Durable true:

Declares durable queue `claims.in` and publishes payload with that routing key on default exchange semantics (`basicPublish(\"\", queue, ...)` when exchange empty).
""",
        "quirks": """1. **UserId bug** -- decompiled call uses property name `\"com.pilotfish.rabbitmq.UserId, txData\"` (comma included) -- UserId config may never apply.
2. **Max Length tooltip** copies Auto Expire wording (wrong).
3. Inner channel errors are logged and connection invalidated but **may not rethrow** before outer catch depending on control flow -- verify error propagation in tests.
4. Timestamp expects `yyyy-mm-dd` (`Date.valueOf`), not full AMQP timestamps.
5. DeliveryMode / Priority parsed via `getIntValue` when non-empty strings.
6. Legacy interfaces without ConnectionMethod get URI forced on read.
""",
        "ops": """| Goal | Guidance |
|------|----------|
| Simple queue drop | Queue mode, empty Exchange, Declare true |
| Fan-out topic | Topic mode + named topic exchange |
| High availability | Host and Port list of mirror nodes |
| Sync HTTP listener pairing | SyncAck + SynchronousResponseTicket on tx |
| Pool sizing | `-DRABBIT_MQ_MAX_CONNECTIONS=N` |""",
        "sources": """| Topic | Path under `war-pipeline/decompiled/eip-26R1.11/` |
|-------|---------------------------------------------------|
| RabbitMQ transport | `com/pilotfish/eip/modules/messaging/rabbitmq/RabbitMQTransport.java` |
| Connection utils | `com/pilotfish/eip/modules/messaging/rabbitmq/RabbitMQUtils.java` |
| Connection props | `com/pilotfish/eip/modules/messaging/rabbitmq/RabbitMQConnectionProperties.java` |
| Module JAR | `war-pipeline/jars/eip-26R1.11/xcs-modules-rabbitmq-1.0.1.jar` |""",
    },
    {
        "file": f"PilotFish-MQTT-Transport-Reference-{VERSION}",
        "slug": "MQTT-Transport",
        "overview": "overview-mqtt-transport",
        "title": "PilotFish MQTT Transport",
        "plain": (
            "Think of this as an **MQTT publisher**. The finished transaction is connected to a broker as an "
            "MQTT client and published to one or more topics, each with its own Quality of Service setting."
        ),
        "bullets": """- **Connects** with shared MQTTConfiguration (TLS, LWT, keep-alive, persistence).
- **Caches** the payload then publishes the **same bytes** to every Topic table row.
- **Sets QoS per topic** from the table's QoS column.
- **Disconnects** the client in `finally` (connect-per-transaction).""",
        "purpose": (
            "Deep dive into the **MQTT** transport: shared MQTTConfiguration options, persistence/LWT/SSL, "
            "multi-topic publish loop, and client lifecycle."
        ),
        "jar": "xcs-modules-mqtt-1.0.1.jar",
        "fqcn": "com.pilotfish.eip.modules.messaging.MQTTTransport",
        "java_file": "MQTTTransport.java",
        "type_str": "MQTT",
        "desc": "Send messages to an MQTT topic",
        "help_row": "",
        "category": "(messaging)",
        "concept": """```text
buildConnectOptions(manager, data)
        |
        v
 MqttClient(broker, clientId, persistence?)
        |
        v
 connect -> cache stream -> MqttMessage(bytes)
        |
        v
 for each Topic table row: setQos; publish(name)
        |
        v
 disconnect
```
""",
        "behavior": """From `MQTTTransport.executeTransport`:

1. `MQTTConfiguration.buildConnectOptions` (may throw security/keystore exceptions wrapped as EIPException).
2. Read broker + clientId; if clean session is false, attach Memory or File persistence.
3. Construct `MqttClient`, `connect(options)`.
4. Copy transaction stream into EIP default cache; reset stream; build `MqttMessage` from cached bytes.
5. Parse Topic(s) table; for each pair: `message.setQos(qosFrom(value))` then `publish(topicName, message)`.
6. On failure -> EIPException `Failed to connect to MQTT Broker`.
7. `finally`: `disconnect` (errors logged, not rethrown).
""",
        "config": """## 3.1 Shared MQTTConfiguration (also used by MQTT Listener)

### Connection

| UI label | Tag | Default | Nuances |
|----------|-----|---------|---------|
| MQTT Broker | `MqttBroker` | `tcp://127.0.0.1:1883` | Required |
| Topic(s) | `MqttTopic` | QoS0 default cell | Table Topic + QoS dropdown |
| Client ID | `ClientId` | `""` | Required unique id |
| Connection Timeout Interval | `ConnectionTimeout` | `30` | Seconds |
| Enable Keep Alive | `EnableKeepAlive` | false | When true shows interval |
| Keep Alive Interval | `KeepAliveInterval` | `60` | Seconds; 0 when keep-alive disabled |
| Max Inflight Messages | `MaxInflight` | `10` | |
| MQTT Version | `MqttVersion` | `v3.1.1` | Or `v3.1` |

QoS choices: `At Most Once Delivery` (0), `At Least Once Delivery` (1), `Exactly Once Delivery` (2).

### Persistence

| UI label | Tag | Default | Nuances |
|----------|-----|---------|---------|
| Is Clean Session | `CleanSession` | false | When true, persistence widgets hidden |
| Persistence Type | `PersistenceType` | Memory Persistence | Memory or File |
| File Persistence Location | `FilePersistenceDir` | `""` | When File Persistence |

### Last Will and Testament

Enabled via `LastWillTestamentEnabled`; topic/message/QoS/retain fields appear when true.

### Security

Username/Password; Use SSL opens KeyStore/TrustStore type, algorithm, file, password fields.
""",
        "algorithms": """### Multi-topic publish

The **same** `MqttMessage` instance is reused; each iteration only changes QoS then publishes. Retained flag is not set on the data message in transport code (only LWT retained option exists on connect options).

### Persistence gating

File/Memory persistence objects are only constructed when `!options.isCleanSession()`.
""",
        "attrs": """No PilotFish attributes registered by the transport.
""",
        "example": """Broker `tcp://mqtt:1883`, Client ID `pf-out-1`, Topics table: `plant/line1` / At Least Once, `plant/alerts` / Exactly Once:

Connects once, publishes identical payload to both topics with QoS 1 then QoS 2, disconnects.
""",
        "quirks": """1. **Connect per transaction** -- no client pooling.
2. **`mqttClient.close()` not called** -- only disconnect.
3. Automatic reconnect forced **false** in connect options builder.
4. Failed QoS string mapping returns `-1` from `getQosFromConfigString`.
5. SSL path uses `SSLContext.getDefault()` then `init(...)` -- unusual; verify against target JVM.
""",
        "ops": """| Goal | Guidance |
|------|----------|
| Multi-topic fanout | Multiple Topic table rows |
| Durable sessions | Clean Session false + File Persistence path |
| TLS brokers | Use SSL + trust/key stores |
| Unique clients | Distinct Client ID per concurrent transport instance |""",
        "sources": """| Topic | Path under `war-pipeline/decompiled/eip-26R1.11/` |
|-------|---------------------------------------------------|
| MQTT transport | `com/pilotfish/eip/modules/messaging/MQTTTransport.java` |
| Shared MQTT config | `com/pilotfish/eip/modules/messaging/MQTTConfiguration.java` |
| Module JAR | `war-pipeline/jars/eip-26R1.11/xcs-modules-mqtt-1.0.1.jar` |""",
    },
    {
        "file": f"PilotFish-Redis-Transport-Reference-{VERSION}",
        "slug": "Redis-Transport",
        "overview": "overview-redis-transport",
        "title": "PilotFish Redis Transport",
        "plain": (
            "Think of this as a **Redis command runner driven by Redis-XML**. Instead of dumping raw bytes to "
            "Redis, the transaction body is a Redis-XML document that the transport validates (optional), "
            "evaluates against your Redis server, and optionally forwards results to a Programmable listener."
        ),
        "bullets": """- **Parses** Redis-XML from the transaction stream (EvalXML transport pattern).
- **Connects** to Redis host/port/db with optional password and SSL.
- **Supports** XSD validation (`redis_schema.xsd`) and evaluation logging.
- **May trigger** a Response Listener when evaluation produces output.""",
        "purpose": (
            "Deep dive into the **Redis** transport (`RedisXmlTransport`): EvalXML sendData lifecycle, "
            "RedisModuleUtil connection options, evaluation builder wiring, and response listener triggering."
        ),
        "jar": "xcs-modules-redis-1.0.2.jar",
        "fqcn": "com.pilotfish.eip.modules.redis.RedisXmlTransport",
        "java_file": "RedisXmlTransport.java",
        "type_str": "Redis",
        "desc": "Parse the Redis XML and execute the commands against a Redis system.",
        "help_row": "",
        "category": "(EvalXML / Redis)",
        "concept": """Extends `AbstractEvalXmlTransport` (not plain AbstractTransport execute-only path).

```text
sendData (AbstractEvalXmlTransport)
  checkRequiredData
  getContents(stream) -> Cache
  [ValidateXml?] validateSchema
  evaluateXml -> RedisXmlEvaluationBuilder + RedisModuleUtil.configureBuilder
  [hasOutput && ResponseListener?] TriggerableListenerUtils.trigger(...)
  setTransactionStateComplete
```
""",
        "behavior": """### AbstractEvalXmlTransport.sendData

1. Read ValidateXml + Response Listener name.
2. `hasOutput` ThreadLocal starts `true`.
3. Cache XML contents from transaction; optional schema validate.
4. Call `RedisXmlTransport.evaluateXml`.
5. If `hasOutput` and Response Listener non-empty -> trigger Programmable listener with resulting stream + attributes.
6. If no output -> DEBUG log only (still completes successfully unless exception).
7. IOException loading contents -> error state + EIPException.

### RedisXmlTransport.evaluateXml

1. New `RedisXmlEvaluationBuilder` via factory.
2. `RedisModuleUtil.configureBuilder` sets host/port/db/password/ssl/evalLogging.
3. `evaluator.evaluate(InputSource)` -> set data stream to result.
4. Capture `builder.hasOutput()` into ThreadLocal.
5. Exceptions -> `EIPException(\"Error parsing and evaluating Redis XML contents\")`.

`executeTransport` only calls `super.executeTransport` (empty AbstractTransport stub) -- **real work is in overridden sendData**.
""",
        "config": """## 3.1 EvalXML base (AbstractEvalXmlTransport + EvalXmlModuleUtil)

| UI label | Tag | Default | Notes |
|----------|-----|---------|-------|
| Validate XML | `ValidateXml` | false | Uses module XSD |
| Cache Schema | `CacheSchema` | (util) | Typically paired with validation |
| Evaluation Logging | `EvaluationLogging` | false | Passed to Redis builder |
| Cache Type | `CacheType` | Default Cache | Content caching strategy |
| Response Listener | `ResponseListener` | `""` | Programmable listener receiving evaluation output |

Schema path: `com/pilotfish/eip/modules/redis/redis_schema.xsd`.

`supportsValidation()` / `supportsEvalLogging()` both return true.

## 3.2 RedisModuleUtil options

| UI label | Tag | Default | Required | Nuances |
|----------|-----|---------|----------|---------|
| Redis Host | `RedisHost` | `""` | Yes | Connection host/URL |
| Redis Port | `RedisPort` | `6379` | Yes | Stored string; `Integer.parseInt` in configureBuilder |
| Database Number | `DatabaseNum` | `0` | Yes | Tooltip 0-15 |
| Password | `RedisPassword` | `""` | No | Blank if none |
| Use SSL | `UseRedisSSL` | false | No | SSL connection |
""",
        "algorithms": """### Port parsing

`Integer.parseInt(manager.getStringValue(\"RedisPort\", data))` -- non-numeric port fails at evaluation time.

### Output gating

If Redis-XML produces no output (`hasOutput` false), Response Listener is **not** triggered, but transaction still completes successfully.
""",
        "attrs": """No module-registered design-time attributes. Output is the evaluation result stream; Response Listener receives a clone/path via `TriggerableListenerUtils.trigger`.
""",
        "example": """Transaction body is Redis-XML defining SET/GET commands; Host `redis.local`, DB `0`, Validate XML true, Response Listener `RedisResults`:

1. Transport validates XML against redis_schema.xsd.
2. Executes commands on Redis.
3. If builder reports output, triggers Programmable listener `RedisResults` with the result stream.
""",
        "quirks": """1. **Not a byte dump transport** -- invalid Redis-XML fails; raw payloads must be wrapped as Redis-XML.
2. **sendData override** bypasses AbstractTransport.executeTransport error wrapping pattern partially (manages state itself).
3. Invalid RedisPort throws during configure/evaluate, not at config completeness time.
4. Related listener uses nearly identical RedisModuleUtil options.
""",
        "ops": """| Goal | Guidance |
|------|----------|
| Secure Redis | SSL + password |
| Strict docs | Validate XML enabled |
| Capture results | Set Response Listener Programmable target |
| Debug | Temporary Evaluation Logging |""",
        "sources": """| Topic | Path under `war-pipeline/decompiled/eip-26R1.11/` |
|-------|---------------------------------------------------|
| Redis transport | `com/pilotfish/eip/modules/redis/RedisXmlTransport.java` |
| Redis module util | `com/pilotfish/eip/modules/redis/RedisModuleUtil.java` |
| EvalXML transport base | `com/pilotfish/eip/evalxml/modules/AbstractEvalXmlTransport.java` |
| Module JAR | `war-pipeline/jars/eip-26R1.11/xcs-modules-redis-1.0.2.jar` |""",
    },
]


def normalize(text: str) -> str:
    for a, b in {
        "\u2013": "-",
        "\u2014": "--",
        "\u201c": '"',
        "\u201d": '"',
        "\u2018": "'",
        "\u2019": "'",
        "\u2192": "->",
        "\u00d7": "x",
        "\u2260": "!=",
    }.items():
        text = text.replace(a, b)
    return text


def font(size, bold=False):
    paths = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
        if bold
        else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/Library/Fonts/Arial.ttf",
    ]
    for p in paths:
        try:
            return ImageFont.truetype(p, size)
        except OSError:
            continue
    return ImageFont.load_default()


def rounded_rect(draw, xy, fill, outline="#2C3E50", width=2, radius=12):
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)


def arrow(draw, x1, y1, x2, y2):
    draw.line([(x1, y1), (x2 - 12, y2)], fill="#2C3E50", width=3)
    draw.polygon([(x2, y2), (x2 - 14, y2 - 7), (x2 - 14, y2 + 7)], fill="#2C3E50")


def draw_box(draw, box, title, color, bullets=None, title_font=None, body_font=None):
    rounded_rect(draw, box, color)
    x0, y0, x1, y1 = box
    cx = (x0 + x1) // 2
    draw.multiline_text(
        (cx, y0 + 14), title, fill="#1A5276", font=title_font, anchor="ma", align="center"
    )
    if bullets:
        text = "\n".join(f"* {b}" for b in bullets)
        draw.multiline_text(
            (cx, (y0 + y1) // 2 + 10),
            text,
            fill="#2C3E50",
            font=body_font,
            anchor="mm",
            align="center",
            spacing=6,
        )


def render_diagram(d):
    W, H = 1000, 320
    img = Image.new("RGB", (W, H), "white")
    draw = ImageDraw.Draw(img)
    tf = font(16, bold=True)
    bf = font(13)
    nf = font(11)
    title_font = font(18, bold=True)
    draw.text((W // 2, 18), d["title"], fill="#1A5276", font=title_font, anchor="ma")
    draw_box(draw, (30, 70, 250, 250), d["left"], "#D6EAF8", title_font=tf, body_font=bf)
    draw_box(
        draw,
        (360, 55, 640, 265),
        d["center_title"],
        "#D5F5E3",
        d["center_bullets"],
        tf,
        bf,
    )
    draw_box(
        draw,
        (730, 70, 970, 250),
        d["right_title"],
        "#FCF3CF",
        d["right_bullets"],
        tf,
        bf,
    )
    arrow(draw, 255, 160, 355, 160)
    arrow(draw, 645, 160, 725, 160)
    draw.text((W // 2, H - 22), d["note"], fill="#566573", font=nf, anchor="ma")
    out = IMG_DIR / f"{d['slug']}.png"
    img.save(out)
    print(f"Wrote {out}")
    return out


def build_pdf(md_path: Path, pdf_path: Path) -> None:
    resource_path = f"{ROOT / 'Documents'}:{ROOT / 'Documents' / '_shared' / 'overview-images'}"
    subprocess.run(
        [
            "pandoc",
            str(md_path),
            "-o",
            str(pdf_path),
            "--pdf-engine=xelatex",
            "-V",
            "geometry:margin=1in",
            f"--resource-path={resource_path}",
        ],
        check=True,
    )


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    IMG_DIR.mkdir(parents=True, exist_ok=True)

    for d in DIAGRAMS:
        render_diagram(d)

    created = []
    failures = []
    for doc in DOCS:
        try:
            md = BASE.format(
                VERSION=VERSION,
                WAR=WAR,
                DATE=DATE,
                CORE=CORE,
                DECOMP=DECOMP,
                title=doc["title"],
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
                category=doc["category"],
                concept=doc["concept"],
                behavior=doc["behavior"],
                config=doc["config"],
                abstract=ABSTRACT,
                algorithms=doc["algorithms"],
                attrs=doc["attrs"],
                example=doc["example"],
                quirks=doc["quirks"],
                ops=doc["ops"],
                sources=doc["sources"],
                slug=doc["slug"],
            )
            md = normalize(md)
            md_path = OUT_DIR / f"{doc['file']}.md"
            pdf_path = OUT_DIR / f"{doc['file']}.pdf"
            md_path.write_text(md, encoding="utf-8")
            build_pdf(md_path, pdf_path)
            created.append((md_path, pdf_path))
            print(f"Wrote {md_path}")
            print(f"Wrote {pdf_path}")
        except Exception as e:
            failures.append((doc["file"], str(e)))
            print(f"FAILED {doc['file']}: {e}", file=sys.stderr)

    print("\n=== SUMMARY ===")
    print(f"OK: {len(created)}")
    print(f"FAIL: {len(failures)}")
    for f, err in failures:
        print(f"  - {f}: {err}")
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())

---
title: "PilotFish AWS SQS Transport -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Think of this as a **postage stamp onto an Amazon SQS queue**. The route's finished message body is sent as an SQS message (optionally with string message attributes) to a queue you name or address by URL.

![At a glance (plain English)](../../_shared/overview-images/overview-aws-sqs-transport.png){ width=95% }

- **Sends** UTF-8 transaction body via `SendMessage`.
- **Resolves** queue by **Queue Name** (GetQueueUrl) or direct **Queue URL**.
- **Attaches** optional string message attributes from a key/value table.
- **Builds** a fresh `SqsClient` per transaction.

\newpage

# Purpose

Deep dive into the **AWS SQS** transport: queue config modes, attribute mapping, credential wiring, and send path.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-aws-sqs-1.0.4.jar` |
| Core JAR | `xcs-core-1.2.6.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.aws.sqs.AwsSQSTransport` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../AwsSQSTransport.java` |
| Transport type string | `AWS SQS` |
| Description | `Pushes the transaction data to the designated SQS queue.` |

| Category | `WEB / WEB_SERVICE / SPECIAL_PROTOCOL` |

> Derived from WAR bytecode (CFR). Narrative follows executable logic in `executeTransport` / `sendData`.

---

# 1. Conceptual model

```text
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


---

# 2. High-level behavior

From `AwsSQSTransport.executeTransport`:

1. Read body with `IOUtils.toString(stream, UTF_8)`.
2. Parse **Message Attributes** table into pairs.
3. Resolve AWS credentials + `RegionSelection`; build `SqsClient` from shared builder.
4. If **Queue Configuration Type** = `Queue URL` -> use Queue String as URL.
5. Else `getQueueUrl(queueName)` then use returned URL.
6. Build `SendMessageRequest` with body; if attributes non-empty, map each to `MessageAttributeValue` with `dataType=String`.
7. `sendMessage`; client closed via try-with-resources.


---

# 3. Configuration reference

## 3.1 Module-specific options

| UI label | Tag | Type | Default | Required | Nuances |
|----------|-----|------|---------|----------|---------|
| Queue Configuration Type | `QueueConfig` | Choice | `Queue Name` | Yes | `Queue Name` or `Queue URL` |
| Queue String | `QueueName` | String | `""` | Yes | Name **or** URL depending on mode |
| Message Attributes | `AttributesTag` | Table | empty | No | All values sent as SQS String type |

Descriptor sets `immediateSave=true`.

Constants from `AbstractSQSConfiguration`: `QUEUE_CONFIG_NAME` = `Queue Name`, `QUEUE_CONFIG_URL` = `Queue URL`.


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

### Attribute mapping

Every table pair becomes:

```text
MessageAttributeValue.builder().dataType("String").stringValue(pair.getValue())
```

Names/values are **not** passed through `ConfigurationManager.getValueFor` in this transport (unlike S3 metadata) -- tokens may not expand unless already resolved in stored config.

### FIFO queues

No MessageGroupId / MessageDeduplicationId fields exist in this module -- FIFO queues need additional producer config outside these options (or Additional tooling). Raw SendMessage to FIFO without group id will fail at AWS.


---

# 5. Transaction attributes

No transaction attributes written. Message attributes are **outbound SQS metadata**, not PilotFish attributes.


---

# 6. Worked example

Queue Configuration Type = Queue Name, Queue String = `claim-inbound`, attribute `source=eiPlatform`:

1. GetQueueUrl for `claim-inbound` in selected region.
2. SendMessage with UTF-8 body and String attribute `source=eiPlatform`.


---

# 7. Known quirks and caveats

1. **Per-tx client** -- higher latency/churn than SNS's reused client.
2. **String attributes only** -- no Binary / Number data types.
3. **Attribute table values** appear not OGNL-expanded at send time.
4. Decompiled try-with-resources initializes client as null then assigns -- normal close still occurs.
5. No delaySeconds / messageSystemAttributes configuration.


---

# 8. Operational recommendations

| Goal | Guidance |
|------|----------|
| Standard queues | Queue Name mode + matching Region |
| Cross-account / full URL | Queue URL mode |
| Correlation headers | Message Attributes table |
| FIFO | Not first-class here -- prefer name tokens in body or customize |

---

# 9. Source index (this WAR)

| Topic | Path under `war-pipeline/decompiled/eip-26R1.11/` |
|-------|---------------------------------------------------|
| AWS SQS transport | `com/pilotfish/eip/modules/aws/sqs/AwsSQSTransport.java` |
| SQS config constants | `com/pilotfish/eip/modules/aws/sqs/AbstractSQSConfiguration.java` |
| Shared AWS credentials | `com/pilotfish/eip/modules/aws/core/AwsCredentialsHelper.java` |
| Module JAR | `war-pipeline/jars/eip-26R1.11/xcs-modules-aws-sqs-1.0.4.jar` |

---

# 10. Pipeline provenance

```text
PilotFish WARs/eip.war.hs.26R1.11
  -> xcs-modules-aws-sqs-1.0.4.jar
  -> CFR decompile
  -> Documents/Transports/26R1.11/PilotFish-AWS-SQS-Transport-Reference-26R1.11.(md|pdf)
```

*Deep-dive documentation from WAR decompile -- AWS SQS Transport -- 26R1.11 -- August 2026.*

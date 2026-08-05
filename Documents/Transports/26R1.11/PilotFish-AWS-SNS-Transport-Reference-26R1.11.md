---
title: "PilotFish AWS SNS Transport -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Think of this as a **megaphone into Amazon SNS**. The finished transaction body becomes an SNS Publish message to a Topic ARN, optionally with an email Subject line. Subscribers (email, SQS, Lambda, etc.) receive it.

![At a glance (plain English)](../../_shared/overview-images/overview-aws-sns-transport.png){ width=95% }

- **Publishes** the UTF-8 transaction body to a configured SNS Topic ARN.
- **Optionally** sets Message Subject (email endpoints / JSON envelope).
- **Reuses** one SNS client (lazy init) until shutdown or failure.
- **Returns** `<MessageId>...</MessageId>` as the new transaction stream.

\newpage

# Purpose

Deep dive into the **AWS SNS** transport: client lifecycle, publish request construction, credential/region wiring, and response stream rewriting.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-aws-sns-1.0.2.jar` |
| Core JAR | `xcs-core-1.2.6.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.aws.sns.AwsSnsTransport` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../AwsSnsTransport.java` |
| Transport type string | `AWS SNS` |
| Description | `Sends events to an AWS SNS Topic` |

| Category | `WEB / WEB_SERVICE / SPECIAL_PROTOCOL` |

> Derived from WAR bytecode (CFR). Narrative follows executable logic in `executeTransport` / `sendData`.

---

# 1. Conceptual model

```text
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


---

# 2. High-level behavior

From `AwsSnsTransport.executeTransport`:

1. `initializeSnsClient(data)` -- double-checked locking; builds `SnsClient` with credentials + `RegionSelection`.
2. Null client -> `EIPException("SNS Client was null")`.
3. Read entire stream via `IoUtils.toUtf8String(data.getDataStream())` as message body.
4. Set topic ARN from `SNS_TOPIC_ARN_TAG`.
5. If **Message Subject** non-empty, set `subject` on PublishRequest.
6. `publish`; replace stream with `StringInputStream("<MessageId>" + messageId + "</MessageId>")`.
7. On `EIPException` or `IOException`: `shutdownSnsClient()` then wrap failure.
8. `systemShutdown()` also closes client and clears `initialized`.


---

# 3. Configuration reference

## 3.1 Module-specific options

| UI label | Tag | Type | Default | Required | Nuances |
|----------|-----|------|---------|----------|---------|
| Topic ARN | `SNS_TOPIC_ARN_TAG` | String | `""` | Yes | Full SNS Topic ARN |
| Message Subject | `SNS_SUBJECT_TAG` | String | `""` | No | Email subject; also in JSON to other endpoints |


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

### Client reuse

Unlike S3/SQS transports in this WAR, SNS keeps a volatile `initialized` flag and a long-lived `SnsClient`.
Credentials/region used on **first** successful init are sticky until `shutdownSnsClient` (error path or system shutdown).

### Subject gating

Empty/null subject (via `StringUtil.isEmpty`) omits the subject field entirely.


---

# 5. Transaction attributes

No registered transaction attributes. Publish result MessageId is returned only via rewritten data stream XML.


---

# 6. Worked example

Topic ARN `arn:aws:sns:us-east-1:123456789012:claim-alerts`, Subject `Claim ready`:

1. Body UTF-8 string published to the topic.
2. Email subscribers see subject "Claim ready".
3. Downstream stages read `<MessageId>...</MessageId>` from the stream.


---

# 7. Known quirks and caveats

1. **Sticky credentials** -- region/keys changes after first publish may not take effect until restart/error shutdown.
2. **Entire body loaded as UTF-8 string** -- not suitable for large binary payloads (SNS message size limits apply).
3. **Stream consumed** into string; original bytes not preserved.
4. Failure path shuts down client so next transaction re-inits.


---

# 8. Operational recommendations

| Goal | Guidance |
|------|----------|
| Fan-out notify | Point Topic ARN at SNS topic with SQS/email/Lambda subs |
| Email readability | Set Message Subject |
| Ops recycle | Rely on eiPlatform systemShutdown or force error to rebuild client |
| Region match | RegionSelection must match topic ARN region |

---

# 9. Source index (this WAR)

| Topic | Path under `war-pipeline/decompiled/eip-26R1.11/` |
|-------|---------------------------------------------------|
| AWS SNS transport | `com/pilotfish/eip/modules/aws/sns/AwsSnsTransport.java` |
| Shared AWS credentials | `com/pilotfish/eip/modules/aws/core/AwsCredentialsHelper.java` |
| Abstract transport base | `com/pilotfish/eip/extend/AbstractTransport.java` |
| Module JAR | `war-pipeline/jars/eip-26R1.11/xcs-modules-aws-sns-1.0.2.jar` |

---

# 10. Pipeline provenance

```text
PilotFish WARs/eip.war.hs.26R1.11
  -> xcs-modules-aws-sns-1.0.2.jar
  -> CFR decompile
  -> Documents/Transports/26R1.11/PilotFish-AWS-SNS-Transport-Reference-26R1.11.(md|pdf)
```

*Deep-dive documentation from WAR decompile -- AWS SNS Transport -- 26R1.11 -- August 2026.*

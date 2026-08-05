---
title: "PilotFish AWS STS Role Token Retrieval Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **assumes an AWS IAM role** via the Security Token Service (STS) and stores the temporary credentials (access key, secret key, session token) as transaction attributes for use by downstream AWS modules.

![At a glance (plain English)](../../_shared/overview-images/overview-aws-sts-role-token-retrieval.png){ width=95% }

- **Connects** to AWS STS using configured credentials and region.
- **Assumes** the specified IAM role with a session name.
- **Stores** temporary access key, secret key, session token, and expiration as attributes.
- **Enables** downstream processors/transports to use role-based credentials.

\newpage

# Purpose

Deep dive into **AWS STS Role Token Retrieval** (`AwsSTSTokenRetrievalProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-aws-1.0.1.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.aws.sts.AwsSTSTokenRetrievalProcessor` |
| Processor type string | `AWS STS Role Token Retrieval` |
| Categories | `AWS, CLOUD` |

---

# 1. High-level behavior (`processData`)

1. Obtain AWS credentials provider via AwsCredentialsHelper.
2. Read region, Role ARN, Role Session Name, and Duration from config.
3. Build StsClient with region and credentials.
4. Create AssumeRoleRequest with duration, ARN, and session name.
5. Call `stsClient.assumeRole(request)`.
6. Extract accessKeyId, secretAccessKey, sessionToken, and expiration from response.
7. Store all four values as transaction attributes.
8. Close STS client (try-with-resources).

---

# 2. Configuration reference

## 3.1 AWS Credentials (shared)

Provided by `AwsCredentialsHelper.getCredentialDescriptor()` -- includes Access Key, Secret Key, Region Selection, and credential source options.

## 3.2 Role ARN

| Property | Value |
|----------|-------|
| **UI label** | Role ARN |
| **Tag** | `RoleArn` |
| **Type** | String |
| **Default** | empty |
| **Required** | yes |
| **Tooltip** | The ARN of the Role the retrieved token is assigned. |

## 3.3 Role Session Name

| Property | Value |
|----------|-------|
| **UI label** | Role Session Name |
| **Tag** | `RoleSessionName` |
| **Type** | String |
| **Default** | empty |
| **Required** | yes |
| **Tooltip** | The name of the session tied to the generated credentials. |

## 3.4 Token Duration (Seconds)

| Property | Value |
|----------|-------|
| **UI label** | Token Duration (Seconds) |
| **Tag** | `TokenDurationSeconds` |
| **Type** | Integer |
| **Default** | `3600` |
| **Required** | yes |
| **Tooltip** | The duration, in seconds, that the credentials should remain valid |

## 3.5 Inherited AbstractProcessor options

| Tag | Label | Type | Default |
|-----|-------|------|---------|
| `ExecuteProcessor` | Conditional Execution | Boolean | `true` |

---

# 3. Transaction attributes

| Attribute key | Type | Example |
|---------------|------|---------|
| `com.pilotfish.aws.sts.AccessKey` | String | `ASIA...` |
| `com.pilotfish.aws.sts.SecretKey` | String | (secret) |
| `com.pilotfish.aws.sts.SessionToken` | String | (token) |
| `com.pilotfish.aws.sts.ExpirationEpochMillis` | long | `1722801600000` |

---

# 4. Known quirks and caveats

1. **Duration limits** -- AWS enforces 900-43200 second range depending on role trust policy.
2. **Credentials are transient** -- stored only in transaction attributes, not persisted.
3. **Region required** -- uses `RegionSelection` tag from shared AWS credential config.
4. **No data stream change** -- transaction body is unmodified.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Cross-account access | Use before AWS S3/SQS processors that need assumed role |
| Token refresh | Set duration appropriate to route execution time |
| Least privilege | Use minimal-permission roles in ARN |

---

# 6. Source index (this WAR)

| Topic | Path |
|-------|------|
| AWS STS Role Token Retrieval | `com/pilotfish/eip/modules/aws/sts/AwsSTSTokenRetrievalProcessor.java` |
| Module JAR | `xcs-modules-aws-1.0.1.jar` |

---

*Deep-dive documentation -- AWS STS Role Token Retrieval Processor -- 26R1.11 -- August 2026.*

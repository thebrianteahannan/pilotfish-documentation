---
title: "PilotFish AWS Secret Retrieval Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **retrieves a secret** from AWS Secrets Manager and stores each key-value pair from the secret's JSON payload as a transaction attribute with the prefix `aws.secret.`.

![At a glance (plain English)](../../_shared/overview-images/overview-aws-secret-retrieval.png){ width=95% }

- **Connects** to AWS Secrets Manager using configured credentials.
- **Retrieves** the named secret by ID.
- **Parses** the secret value as JSON key-value pairs.
- **Stores** each pair as `aws.secret.<key>` transaction attributes.

\newpage

# Purpose

Deep dive into **AWS Secret Retrieval** (`AwsSecretRetrievalProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-aws-1.0.1.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.aws.secrets.AwsSecretRetrievalProcessor` |
| Processor type string | `AWS Secret Retrieval` |
| Categories | `AWS, CLOUD` |

---

# 1. High-level behavior (`processData`)

1. Obtain AWS credentials provider via AwsCredentialsHelper.
2. Read region and Secret Name from config.
3. Build SecretsManagerClient with region and credentials.
4. Create GetSecretValueRequest with the secret ID.
5. Call `secretsManagerClient.getSecretValue(request)`.
6. Extract secretString from response.
7. If null -> throw EIPException.
8. Parse JSON string into HashMap using Jackson ObjectMapper.
9. For each key in the map, set attribute `aws.secret.<key>` = value.
10. Close SecretsManagerClient in finally block.

---

# 2. Configuration reference

## 3.1 AWS Credentials (shared)

Provided by `AwsCredentialsHelper.getCredentialDescriptor()`.

## 3.2 Secret Name

| Property | Value |
|----------|-------|
| **UI label** | Secret Name |
| **Tag** | `SecretID` |
| **Type** | String |
| **Default** | empty |
| **Required** | yes |
| **Tooltip** | ID of the secret to retrieve |

## 3.3 Inherited AbstractProcessor options

| Tag | Label | Type | Default |
|-----|-------|------|---------|
| `ExecuteProcessor` | Conditional Execution | Boolean | `true` |

---

# 3. Transaction attributes

| Attribute key | Type | Example |
|---------------|------|---------|
| `aws.secret.<key>` | Object (from JSON) | varies per secret |

---

# 4. Known quirks and caveats

1. **JSON only** -- secretString must be valid JSON object; binary secrets not supported.
2. **Flat map** -- nested JSON objects stored as toString() representation.
3. **Prefix is fixed** -- `aws.secret.` cannot be customized.
4. **No data stream change** -- transaction body is unmodified.
5. **Client closed in finally** -- connection cleanup guaranteed.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Database credentials | Store DB user/pass in Secrets Manager, retrieve here |
| Downstream use | Reference attributes via `aws.secret.username` etc. |
| Rotation | Secrets Manager handles rotation; processor always gets current |

---

# 6. Source index (this WAR)

| Topic | Path |
|-------|------|
| AWS Secret Retrieval | `com/pilotfish/eip/modules/aws/secrets/AwsSecretRetrievalProcessor.java` |
| Module JAR | `xcs-modules-aws-1.0.1.jar` |

---

*Deep-dive documentation -- AWS Secret Retrieval Processor -- 26R1.11 -- August 2026.*

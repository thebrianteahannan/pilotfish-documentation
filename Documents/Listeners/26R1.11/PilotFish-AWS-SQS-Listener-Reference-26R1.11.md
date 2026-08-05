---
title: "AWS SQS Listener -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This listener **pulls messages from an Amazon SQS queue** and turns each one into a PilotFish transaction. Version 2 (default) uses a JMS consumer that pushes messages as they arrive; Version 1 polls the SQS SDK on a timer. Optional synchronous acknowledge waits for your route to finish before deleting the message.

![At a glance (plain English)](../../_shared/overview-images/overview-aws-sqs-listener.png){ width=95% }

- **Two implementations:** V1 SDK poll vs V2 JMS 1.1 (default 2.0).
- **V1** supports batch receive (1-10) and delete-after-dispatch toggle.
- **V2** supports sync ack, text encoding, and periodic reconnect.
- **AWS credentials** and region from shared AwsCredentialsHelper.

\newpage

# Purpose

Deep dive into **AWS SQS** listener: version selection, queue resolution, message handling, sync ack, and attribute mapping.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-aws-sqs-1.0.4.jar` |
| Core JAR | `xcs-core-1.2.6.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.aws.sqs.AwsSQSListener` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../AwsSQSListener.java` |
| Listener type string | `AWS SQS` |
| Description | `Polls the defined SQS queue and retrieves messages` |


---

# 1. High-level behavior

1. **startListening:** reads **Listener Version**; constructs `AwsSQSListenerV1` or `AwsSQSListenerV2`, then calls delegate `startListening()` and `engageListener()`.
2. **V1 engage:** scheduled `doListening` every **Polling interval** (seconds).
3. **V1 doListening:** `ReceiveMessage` (up to **NumMessages**), map attributes, `notifyListeners`; optional `DeleteMessage` when **Dequeue messages after processing** true.
4. **V2 engage:** scheduled reconnect check every **Polling interval**; initial `getConnection()` builds JMS session/consumer with auto-ack or client-ack.
5. **V2 onMessage:** decode Text/Bytes/Stream message; sync ack path calls `dispatchForSynchronousResponseTransactionData` then `message.acknowledge()`.
6. **stopListening / closeConnections:** delegate cleanup; V2 closes consumer, session, connection, SqsClient.

```text
startListening -> pick V1 or V2
V1: scheduleAtFixedRate -> receiveMessage -> handleMessage [-> delete]
V2: scheduleAtFixedRate -> reconnect if needed; onMessage -> notify or syncAck
```

---

# 2. Configuration reference

## 2.1 Core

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

`AwsCredentialsHelper.getCredentialDescriptor()` (region, keys, etc.) plus inherited scheduler tabs.

---

# 3. Runtime algorithms

### Queue URL resolution (V1)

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
- V2: JMS message ID, correlation ID, and JMS properties under same prefix.

---

# 4. Transaction attributes

| Attribute | Type | Meaning |
|-----------|------|---------|
| `com.pilotfish.aws.sqs.attributes.messageId` | String | SQS / JMS message ID |
| `com.pilotfish.aws.sqs.attributes.correlationID` | String | V2 JMS correlation ID when present |
| `com.pilotfish.aws.sqs.attributes.{name}` | varies | Message attributes (V1) or JMS properties (V2) |

---

# 5. Worked example

**V2**, queue `orders-in`, SyncAck enabled, Timeout 120s:

1. Message arrives via JMS consumer -> route runs synchronously.
2. Route returns successfully -> `message.acknowledge()` -> message removed from queue.
3. If sync response null/timeout -> EIPException; message may become visible again per queue visibility timeout.

**V1**, NumMessages=5, DeleteAfterProcessing=false:

Each poll receives up to 5 messages; all dispatched; messages remain in queue until visibility timeout unless delete enabled.

---

# 6. Known quirks

1. **V1 delete is after notifyListeners**, not after route completion.
2. **POLL_MODE not applicable** -- only V1/V2 SQS paths exist.
3. Configs without `SqsVersion` element default to **1.0** on load (`readConfiguration`).
4. **V2 default for new configs is 2.0** in UI descriptor.
5. V1 `isListening()` always returns false; V2 tracks `connected` flag.
6. **Immediate save** enabled.

---

# 7. Operational recommendations

| Goal | Settings |
|------|----------|
| Modern push consumer | Listener Version 2.0 |
| Legacy/simple poll | Version 1.0 + NumMessages |
| Process-then-delete | V2 SyncAck + Synchronous Response Transport |
| Long idle connections | Rebuild Connection on interval |
| Non-UTF-8 text | Encoding (V2) |

---

# 8. Inherited AbstractListener options

Same base set as other listeners: Initialize on trigger only (`IS_TRIGGERABLE_LISTENER`), CLI (`CLIAllowed`), Restart on error, FIFO queue, throttling (None/Timed/Concurrent), inactivity monitor, scheduling tabs. See Directory Listener reference for dependency details.

---

# 9. Source index

| Topic | Path |
|-------|------|
| AwsSQSListener | `com/pilotfish/eip/modules/aws/sqs/AwsSQSListener.java` |
| AwsSQSListenerV1 | `com/pilotfish/eip/modules/aws/sqs/AwsSQSListenerV1.java` |
| AwsSQSListenerV2 | `com/pilotfish/eip/modules/aws/sqs/AwsSQSListenerV2.java` |

*Deep-dive documentation from WAR decompile -- 26R1.11 -- August 2026.*

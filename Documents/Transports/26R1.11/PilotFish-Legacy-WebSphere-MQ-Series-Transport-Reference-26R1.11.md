---
title: "PilotFish Legacy WebSphere MQ Series Transport -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This **legacy WebSphere MQ** transport **puts** the transaction bytes onto an IBM MQ Series queue. It opens a queue manager connection for the put, optionally splits the payload into multiple messages with a tokenizer, and can stamp a correlation ID from a transaction attribute.

![At a glance (plain English)](../../_shared/overview-images/overview-legacy-websphere-mq-series-transport.png){ width=95% }

- **Connects** using host, channel, port, queue manager, and queue name (`com.ibm.mq` client API).
- **Puts** one message, or many if a message tokenizer is set.
- **Optionally** reads correlation ID from attribute `com.pilotfish.eip.modules.MQTransport.CorrelID`.
- **Can** participate in batch synchronization when marked batch sensitive.

\newpage

# Purpose

Deep dive into **Legacy - WebSphere MQ Series Transport** (`com.pilotfish.eip.modules.MQTransport`) in **`eip.war.hs.26R1.11`**. Class is `@Deprecated`. Distinct from `com.pilotfish.eip.modules.messaging.MQTransport`.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-messaging-1.0.1.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.MQTransport` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../modules/MQTransport.java` |
| Transport type string | `Legacy - WebSphere MQ Series Transport` |
| Description | `Puts a message on an WebSphere MQ Series Queue.` |
| Help ID | (none on class) |
| Annotation | `@Deprecated` |

---

# 1. Conceptual model

```text
sendData (synchronized)
  cache-copy transaction stream
  executeTransport (synchronized)
    initConnections (MQEnvironment + MQQueueManager + accessQueue MQPMO_OUTPUT=16)
    read all bytes
    [no delimiter] single MQMessage.put
    [delimiter] split string by token; put each piece (+ remainder)
    closeConnections
```

---

# 2. High-level behavior

## 2.1 Custom `sendData`

Overrides `AbstractTransport.sendData` (still synchronized):

1. `checkRequiredData`
2. Copy stream into EIP default cache; replace data stream with cache input
3. `executeTransport`
4. Error -> `setTransactionStateError` + `EIPException("Error executing transport", e)`
5. Success -> `setTransactionStateComplete`

## 2.2 `executeTransport`

1. `initConnections(txData)` -- sets static `MQEnvironment.hostname/channel/port`, transport property `"MQSeries"`, opens queue manager and queue with open option `16` (output).
2. Read all bytes from stream.
3. If **Message Tokenizer** empty: one `MQMessage`, optional correl ID, `queue.put` with default `MQPutMessageOptions`.
4. Else: treat payload as `String`; if delimiter is `{ENDLINE}` (ignore case) use `\n`; repeatedly take substrings before each delimiter occurrence and put; put remainder if non-empty. Message format applied on delimited pieces only when format field non-empty (`string` -> `"MQSTR   "`).
5. Throwable -> `EIPException("Could not PUT message to MQ queue: ...")`.
6. `closeConnections()` only on the success path after the try/catch (if put throws after init, close may not run -- see quirks).

`supportsBatchSynchronization()` returns the configured **Is batch sensitive?** boolean.

---

# 3. Configuration reference

## 3.1 Module-specific options

| UI label | Tag | Type | Default | Tab | Required | Nuances |
|----------|-----|------|---------|-----|----------|---------|
| Queue Manager | `QueueManager` | String | `""` | (default) | Yes | MQQueueManager name |
| Queue Name | `Queue` | String | `""` | (default) | Yes | Queue to open for put |
| Host | `Host` | String | `""` | (default) | Yes | `MQEnvironment.hostname` |
| Channel | `Channel` | String | `""` | (default) | Yes | `MQEnvironment.channel` |
| Port | `Port` | Integer | `1414` | (default) | Yes | `MQEnvironment.port` |
| Poll Attribute for Correlation ID? | `UseCorrelID` | Boolean | `false` | Advanced | No | Reads attribute key below |
| Message Type (Format) | `MQ_MESSAGE_TYPE` | String | `""` | Advanced | No | Applied mainly on tokenized puts; `string` -> MQSTR padded |
| Message Tokenizer | `MQ_DELIMITER_TAG` | String | `""` | Advanced | No | Empty = single message; `{ENDLINE}` => newline |
| Is batch sensitive? | `BatchSensitive` | Boolean | `false` | Advanced | No | Gates `supportsBatchSynchronization()` |

Correlation attribute key (runtime): `com.pilotfish.eip.modules.MQTransport.CorrelID` (String -> `getBytes()` for `correlationId`).

## 3.2 Inherited AbstractTransport

Base class complete/error semantics preserved via custom `sendData`. Batch sync **can** be true (unlike most transports).

---

# 4. Transaction attributes

| Attribute key | Direction | Usage |
|---------------|-----------|-------|
| `com.pilotfish.eip.modules.MQTransport.CorrelID` | Consumed | When UseCorrelID true; cast to String |

No attributes written.

---

# 5. Worked example -- tokenized puts

Message Tokenizer `{ENDLINE}`; payload:

```text
line-one
line-two
line-three
```

Three MQ messages put (delimiter path); each may receive correl ID if enabled. Single-message path would put one message with embedded newlines.

---

# 6. Known quirks and caveats

1. **`@Deprecated`** -- prefer modern MQ module when available.
2. **Static MQEnvironment** -- host/channel/port mutations are process-global; concurrent MQ modules can interfere.
3. **Init failures logged, not thrown** in `initConnections` -- later NPE/`put` may fail with secondary errors.
4. **closeConnections on failure** -- `closeConnections()` sits after the catch that rethrows; failed puts may leave queue/manager open.
5. **Message format** mostly skipped for the non-delimited (single message) path.
6. **UTF-16 unaware** -- `new String(data)` / `getBytes()` use platform default charset for tokenization.
7. **Debug logs full message body** as String.
8. openOptions hard-coded `16` (output).

---

# 7. Operational recommendations

| Goal | Guidance |
|------|----------|
| Simple put | Leave tokenizer empty; configure QMgr/Queue/Host/Channel/Port |
| Multi-message files | Use `{ENDLINE}` or an explicit delimiter string |
| Correlated replies | Set attribute before transport; enable UseCorrelID |
| Batch routes | Enable Is batch sensitive when orchestration requires sequential batch members |
| Concurrency | Avoid parallel instances fighting over MQEnvironment statics |

---

# 8. Source index

| Topic | Path under `war-pipeline/decompiled/eip-26R1.11/` |
|-------|---------------------------------------------------|
| Legacy MQ transport | `com/pilotfish/eip/modules/MQTransport.java` |
| AbstractTransport | `com/pilotfish/eip/extend/AbstractTransport.java` |
| Module JAR | `war-pipeline/jars/eip-26R1.11/xcs-modules-messaging-1.0.1.jar` |

---

# 9. Pipeline provenance

```text
PilotFish WARs/eip.war.hs.26R1.11
  -> xcs-modules-messaging-1.0.1.jar
  -> CFR decompile
  -> Documents/Transports/26R1.11/PilotFish-Legacy-WebSphere-MQ-Series-Transport-Reference-26R1.11.(md|pdf)
```

*Deep-dive documentation from WAR decompile -- Legacy WebSphere MQ Series Transport -- 26R1.11 -- August 2026.*

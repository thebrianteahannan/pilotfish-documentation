---
title: "PilotFish MSMQ Transport -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

The **MSMQ** transport sends the transaction payload to a **Microsoft Message Queuing** queue on Windows. It opens a DIRECT-format queue path, builds an MSMQ message with a configurable label, and calls send.

![At a glance (plain English)](../../_shared/overview-images/overview-msmq-transport.png){ width=95% }

- **Windows-only** via `ionic.Msmq` native client bindings.
- **Builds** queue path as `DIRECT=OS|TCP:host\queue`.
- **Interprets** payload bytes as **UTF-16LE** text for the message body.
- **Serializes** with a shared lock used by the MSMQ listener.

\newpage

# Purpose

Deep dive into **MSMQ Transport** (`com.pilotfish.eip.modules.MSMQTransport`) in **`eip.war.hs.26R1.11`**. Class is `@Deprecated`. Distinct from `com.pilotfish.eip.modules.messaging.MSMQTransport`.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-messaging-1.0.1.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.MSMQTransport` |
| Related lock | `MSMQListener.LOCK` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../modules/MSMQTransport.java` |
| Transport type string | `MSMQ Transport` |
| Description | `Sends messages to an MSMQ queue. (Microsoft Windows Support Only)` |
| Annotation | `@Deprecated` |
| Graphical config | `supportsGraphicalConfiguration()` = true |

---

# 1. Conceptual model

```text
sendData (synchronized)
  cache-copy stream
  executeTransport (synchronized)
    sync(MSMQListener.LOCK)
      initConnection -> new Queue(DIRECT=...)
      read bytes -> String(UTF-16LE)
      new Message(body, label, "L:none")
      Msmq.send(msg)
      closeConnection
```

---

# 2. High-level behavior

## 2.1 Custom `sendData`

Same pattern as legacy MQ transport:

1. `checkRequiredData`
2. Cache-copy stream
3. `executeTransport`
4. Throwable -> error state + `EIPException`
5. Else complete

## 2.2 `executeTransport`

Declared **without** `throws EIPException`. Entire send body is inside `try/catch (Throwable)` that **logs errors only** (`Could not Send message to MSMQ queue`) and does **not** rethrow. Therefore `sendData` typically marks the transaction **complete** even when send fails.

Uses `synchronized (MSMQListener.LOCK)` around open/send/close so listener and transport do not use MSMQ concurrently through that lock.

## 2.3 Queue path (`getQueueFullName`)

- Host empty => `.`
- If first host character is digit `1`-`9` => address type `TCP`, else `OS`
- Path: `"DIRECT=" + type + ":" + host + queueName` (queue name concatenated directly after host; standard MSMQ paths include leading `\` in queue config such as `\private$\YourQueueName`)

---

# 3. Configuration reference

## 3.1 Module-specific options

| UI label | Tag | Type | Default | Tab | Required | Nuances |
|----------|-----|------|---------|-----|----------|---------|
| MSMQ HostName | `HostName` | String | `""` | (default) | No | Empty becomes `.` (local); digit-leading => TCP |
| MSMQ QueueName | `QueueName` | String | `\private$\YourQueueName` | (default) | Yes | Appended after host in DIRECT path |
| Message Label | `Label` | String | `Submitted by PilotFish` | (default) | Yes | MSMQ message label |

Descriptor title: `MSMQ Configuration`.

## 3.2 Inherited AbstractTransport

Custom `sendData` preserves complete/error wrapper, but executeTransport swallowing errors defeats error propagation for send failures after init.

---

# 4. Message construction

```text
correlationID fixed = "L:none"
body = new String(bytes, UTF-16LE)
Message(body, Label, correlationID)
```

Payload must already be UTF-16LE-encoded bytes (or text that happens to decode meaningfully as UTF-16LE).

---

# 5. Transaction attributes

None read or written (correlation hardcoded).

---

# 6. Worked example

HostName blank; QueueName `\private$\eip.outbound`; Label `ClaimOut`.

Path becomes `DIRECT=OS:.\private$\eip.outbound`. Transaction body bytes decoded as UTF-16LE and sent with the label.

---

# 7. Known quirks and caveats

1. **`@Deprecated`** and Windows-only.
2. **Failures often do not fail the transaction** -- catch logs only inside `executeTransport`.
3. **UTF-16LE assumption** surprises UTF-8 pipelines.
4. **Shared LOCK** with `MSMQListener` -- global serialization for MSMQ modules using that lock.
5. **Init failures** also logged without throw; subsequent send may NPE or log again.
6. Digit-based TCP detection is crude (`10.x` works; hostnames starting with digit unlikely).
7. Prefer `modules.messaging.MSMQTransport` if present and supported in your install.

---

# 8. Operational recommendations

| Goal | Guidance |
|------|----------|
| Reliable failure detection | Add downstream verification; do not trust tx complete alone |
| Encoding | Emit UTF-16LE upstream (or dedicated conversion processor) |
| Local private queue | Host empty + `\private$\name` |
| Remote by IP | Use numeric host so DIRECT=TCP is selected |
| Listener + transport | Expect serialization via shared LOCK |

---

# 9. Source index

| Topic | Path under `war-pipeline/decompiled/eip-26R1.11/` |
|-------|---------------------------------------------------|
| MSMQ transport | `com/pilotfish/eip/modules/MSMQTransport.java` |
| MSMQ listener (lock) | `com/pilotfish/eip/modules/MSMQListener.java` |
| AbstractTransport | `com/pilotfish/eip/extend/AbstractTransport.java` |
| Module JAR | `war-pipeline/jars/eip-26R1.11/xcs-modules-messaging-1.0.1.jar` |

---

# 10. Pipeline provenance

```text
PilotFish WARs/eip.war.hs.26R1.11
  -> xcs-modules-messaging-1.0.1.jar
  -> CFR decompile
  -> Documents/Transports/26R1.11/PilotFish-MSMQ-Transport-Reference-26R1.11.(md|pdf)
```

*Deep-dive documentation from WAR decompile -- MSMQ Transport -- 26R1.11 -- August 2026.*

---
title: "PilotFish Legacy JMS Listener -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

In eiConsole this module appears under **Legacy — JMS**. It connects PilotFish to a **Java Message Service (JMS)** broker — either a **queue** (point-to-point) or a **topic** (publish/subscribe). When messages arrive, each one becomes an integration transaction your route can transform and deliver.

![At a glance (plain English)](../../_shared/overview-images/overview-legacy-jms-listener.png){ width=95% }

- **Legacy module** — older JMS integration path; prefer modern Kafka/RabbitMQ/AWS SQS where possible.
- **Connects** via JNDI to a queue or topic using your broker's connection factory names.
- **Receives** Text, Bytes, or Stream JMS messages and passes the body into the route.
- **Three engine versions:** 1.0 (poll), 2.0 (push), 2.0 Jakarta (same as 2.0 on Jakarta JMS).

\newpage

# Purpose

Deep dive into the **Legacy JMS** listener in **`eip.war.hs.26R1.11`**: version selection, JNDI connection setup, acknowledgement modes, synchronous ack, and configuration.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-messaging-1.0.1.jar` |
| Core JAR | `xcs-core-1.2.6.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.messaging.JMSListener` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../JMSListener.java` |
| Listener type string | `JMS` (Legacy — JMS in UI) |
| Description | `Receives data from a specified JMS queue or topic` |
| Help ID | `console.listener.jms` |
| Categories | WEB, QUEUE |

**Related classes:**

| Class | Role |
|-------|------|
| `JMSListener` | Facade — version dispatch, config descriptor |
| `JMSListenerV1` | Polling `receiveNoWait` loop (javax JMS) |
| `JMSListenerV2` | Push `MessageListener` + reconnect (javax JMS) |
| `JMSListenerV2Jakarta` | Same as V2 on Jakarta JMS API |
| `AbstractListener` | Base throttling, scheduling, sync dispatch |

---

# 1. High-level behavior

1. **`startListening`** reads **Listener Version** (`JmsListenerVersion`): `2.0 Jakarta` → `JMSListenerV2Jakarta`, `2.0` → `JMSListenerV2`, else → `JMSListenerV1`. Calls `super.startListening()` then delegate `startListening()`.
2. **Version 1.0:** `engageListener` schedules `doListening` at **Polling interval** (seconds). Each cycle calls `consumer.receiveNoWait()` up to **Max Messages per Poll**, acknowledges, dispatches.
3. **Version 2.0 / 2.0 Jakarta:** `engageListener` connects immediately with a **MessageListener**. **Polling interval** is a **reconnection interval** — `doListening` reconnects if disconnected. JMS exceptions close connections; next poll retries.
4. **Point-to-point vs pub/sub:** **Point to point mode** true → queue JNDI names; false → topic JNDI names.
5. **Acknowledgement:** V1 always uses `CLIENT_ACKNOWLEDGE` (mode 1) and calls `message.acknowledge()` after dispatch (or after sync response). V2 uses `AUTO_ACKNOWLEDGE` (1) unless **Synchronous Acknowledge** → `CLIENT_ACKNOWLEDGE` (2).

```text
startListening()
  -> pick JMSListenerV1 | V2 | V2Jakarta
  -> engageListener()
       V1: schedule poll -> receiveNoWait loop -> dispatch
       V2: connect + onMessage callback -> dispatch
  [SyncAck?]
     yes -> wait for route; then acknowledge
     no  -> dispatch (V2 ack after route unless sync)
```

---

# 2. Configuration reference

## 2.1 Core connection

| Label | Tag | Default | Tab | Notes |
|-------|-----|---------|-----|-------|
| Listener Version | `JmsListenerVersion` | `2.0` | Basic | Choices: `1.0`, `2.0`, `2.0 Jakarta`. Legacy routes without tag load as **`1.0`**. |
| Polling interval | `PollingInterval` | `-1` (required) | Basic | V1: seconds between polls. V2: reconnect check interval. |
| Naming context factory class | `NamingContextFactoryClass` | `""` | Basic | JNDI `java.naming.factory.initial` |
| Provider URL | `ProviderURL` | `""` | Basic | JNDI `java.naming.provider.url` |
| User name | `UserName` | `""` | Credentials | JNDI + connection credentials when both user/password set |
| Password | `Password` | `""` | Credentials | Stored encrypted in route XML |

## 2.2 Destination (Data Source tab)

| Label | Tag | Visible when |
|-------|-----|--------------|
| Point to point mode | `PointToPointMode` | always (trigger: Point-to-point / Publish/subscribe) |
| Topic name | `TopicName` | PointToPointMode = false |
| Topic connection factory name | `TopicConnectionFactoryName` | PointToPointMode = false |
| Queue name | `QueueName` | PointToPointMode = true |
| Queue Connection factory name | `QueueConnectionFactoryName` | PointToPointMode = true |

## 2.3 Advanced (version-dependent)

| Label | Tag | Default | Version |
|-------|-----|---------|---------|
| Max Messages per Poll | `MaximumPickupSize` | `50` | 1.0 only |
| Reconnect on Error | `ReconnectOnError` | false | 1.0 only — closes all JMS objects on error |
| Synchronous Acknowledge | `SyncAck` | false | 2.0, 2.0 Jakarta |
| Synchronous Ack Timeout | `Timeout` | `600` | 2.0, 2.0 Jakarta (when SyncAck true) |
| Text Encoding | `Encoding` | `UTF-8` | 2.0, 2.0 Jakarta — charset for TextMessage |
| JMS Client Type | `JMSClientType` | `Default` | Advanced — `IBM JMS Thin Client` sets IBM ORB property |

**IBM JMS Thin Client:** when selected, adds `com.ibm.CORBA.ORBInit=com.ibm.ws.sib.client.ORB` to JNDI environment.

---

# 3. Runtime algorithms

## 3.1 Message body extraction

| JMS type | V1 behavior | V2 behavior |
|----------|-------------|-------------|
| TextMessage | Raw `getText().getBytes()` (platform default) | `getText().getBytes(Encoding)` |
| BytesMessage | Read in 16 KiB chunks | Read full `getBodyLength()` |
| StreamMessage | `readObject()` cast to `byte[]` | Same |
| Other | Ignored (empty body) | `EIPException` |

## 3.2 Synchronous acknowledge

When **SyncAck** = true (V2) or set in V1 path:

1. Route runs via `dispatchForSynchronousResponseTransactionData` with **Timeout** seconds.
2. Null response → JMSException / EIPException (message not acked in V2 until success).
3. On success, `message.acknowledge()` is called.

V1 with SyncAck acknowledges **before** async dispatch in one code path and **after** sync in another — inspect route for ordering expectations.

## 3.3 V2 JMS property attributes

All JMS message properties are copied to transaction attributes prefixed with `com.pilotfish.jms.msg.prop.` + property name.

---

# 4. Transaction attributes

| Attribute | When set |
|-----------|----------|
| `com.pilotfish.jms.MessageID` | Non-empty JMSMessageID |
| `com.pilotfish.jms.CorrelationID` | Non-empty JMSCorrelationID (V2); V1 has a bug checking MessageID before setting CorrelID |
| `com.pilotfish.jms.msg.prop.*` | V2 only — one attribute per JMS property |

---

# 5. Worked example (queue, V2, sync ack)

Configuration: Version 2.0, Point to point = true, Queue factory + queue names set, SyncAck true, Timeout 120, Polling interval 30 (reconnect).

1. Listener connects via JNDI, registers `MessageListener`.
2. Text message arrives on queue; body encoded as UTF-8 bytes.
3. Attributes set for MessageID and any JMS properties.
4. Route runs synchronously; on success listener acks message.
5. If JMS connection drops, `onException` closes resources; within 30s `doListening` reconnects.

---

# 6. Known quirks

1. **Legacy naming:** UI groups this under **Legacy — JMS**; type string remains `JMS`.
2. **Missing version in XML:** routes without `JmsListenerVersion` element default to **1.0** on load.
3. **V1 engageListener:** after successful setup, bytecode falls through to `IllegalStateException("Listener does not have enough configuration...")` — may surface in logs even when listening works.
4. **V1 CorrelationID:** sets CorrelationID attribute only when MessageID is non-empty (likely copy-paste bug).
5. **V1 SyncAck:** acknowledges message before async `dispatchListeners` in non-sync branch ordering.
6. **Immediate save:** configuration descriptor sets `immediateSave=true`.

---

# 7. Operational recommendations

| Goal | Settings |
|------|----------|
| New integrations | Prefer Kafka / RabbitMQ / AWS SQS listeners over Legacy JMS |
| High throughput | Version 2.0 + push listener; tune broker prefetch externally |
| Guaranteed processing before ack | SyncAck true + adequate Timeout |
| IBM WebSphere MQ via JMS | JMS Client Type = IBM JMS Thin Client |
| Legacy route migration | Explicitly set Listener Version; retest ack semantics |

---

# 8. Inherited AbstractListener options

From `AbstractListener.getBaseConfiguration()` (Advanced, Throttling, Inactivity, Scheduling tabs):

| Label | Tag | Default |
|-------|-----|---------|
| Initialize on trigger only | `IS_TRIGGERABLE_LISTENER` | false |
| Allow command-line invocation | `CLIAllowed` | false |
| Restart on listening error | `RESTART_ON_ERROR_TAG` | false |
| FIFO Queue Name | `FIFOQueueName` | `""` |
| Throttling Mode / Mechanism / limits | `ThrottlingMode`, etc. | None / Blocking / 1 |
| Inactivity monitor options | `CheckInactivity`, etc. | disabled |
| Scheduler start/end, exclude days/dates | `SchedulerStartTag`, etc. | — |

---

# 9. Source index

| Topic | Path under `war-pipeline/decompiled/eip-26R1.11/` |
|-------|---------------------------------------------------|
| JMSListener | `com/pilotfish/eip/modules/messaging/JMSListener.java` |
| JMSListenerV1 | `com/pilotfish/eip/modules/messaging/JMSListenerV1.java` |
| JMSListenerV2 | `com/pilotfish/eip/modules/messaging/JMSListenerV2.java` |
| JMSListenerV2Jakarta | `com/pilotfish/eip/modules/messaging/JMSListenerV2Jakarta.java` |
| AbstractListener | `com/pilotfish/eip/extend/AbstractListener.java` |

*Deep-dive documentation from WAR decompile — Legacy JMS — 26R1.11 — August 2026.*

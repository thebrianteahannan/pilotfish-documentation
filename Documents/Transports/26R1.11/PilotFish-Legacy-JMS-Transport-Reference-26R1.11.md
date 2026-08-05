---
title: "PilotFish Legacy JMS Transport -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This **legacy JMS** transport sends the transaction bytes to a **JMS queue or topic**. It looks up a connection factory and destination in JNDI, wraps the payload as a `BytesMessage`, publishes or sends it, then tears the connection down.

![At a glance (plain English)](../../_shared/overview-images/overview-legacy-jms-transport.png){ width=95% }

- **Resolves** naming via optional Initial Context Factory and Provider URL.
- **Modes:** Point-to-point (queue) or Publish/subscribe (topic).
- **Sends** a Jakarta JMS `BytesMessage` of the transaction stream.
- **Closes** producer, session, connection, and JNDI context after every transport.

\newpage

# Purpose

Deep dive into **Legacy - JMS** transport (`com.pilotfish.eip.modules.JMSTransport`) in **`eip.war.hs.26R1.11`**. Distinct from `com.pilotfish.eip.modules.messaging.JMSTransport` in the same messaging JAR.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-messaging-1.0.1.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.JMSTransport` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../modules/JMSTransport.java` |
| Transport type string | `Legacy - JMS` |
| Description | `Sends data to a specified JMS queue or topic.` |
| Help ID | (none set on class) |
| Category | (none declared via `getCategories`) |

---

# 1. Conceptual model

```text
Transaction stream
        |
        v
 [not connected?] initConnections via JNDI
        |
        v
 create BytesMessage (copy available() bytes)
        |
        v
 PointToPointMode?
   true  -> QueueSender.send(msg)
   false -> TopicPublisher.publish(msg)
        |
        v
 closeConnections() always (finally)
```

---

# 2. High-level behavior (`executeTransport`)

1. If `!isConnected()` -> `initConnections(data)`.
2. Require connected (all of producer, destination, session, connection, factory, JNDI context non-null); else `IOException`.
3. `createMessage(data.getDataStream())`.
4. Send or publish based on **Mode** (`PointToPointMode` boolean).
5. Any throwable -> `EIPException("Error while executing JMS transport: ...")`.
6. `finally` -> `closeConnections()`.

`finalize()` also calls `closeConnections()`.

---

# 3. Connection algorithms

## 3.1 JNDI (`getInitialContext`)

Optional properties:

- `java.naming.factory.initial` <- Naming context factory class
- `java.naming.provider.url` <- Provider URL
- principal/credentials when **both** User name and Password non-empty

## 3.2 Queue (`PointToPointMode` = true)

1. Lookup `QueueConnectionFactoryName`
2. `createQueueConnection` (with optional user/pass)
3. `createQueueSession(false, Session.AUTO_ACKNOWLEDGE)` (ack mode `1`)
4. Lookup `QueueName` as `Queue`
5. `createSender(queue)`

## 3.3 Topic (`PointToPointMode` = false)

Symmetric topic factory / topic / publisher path with `createTopicSession(false, 1)`.

## 3.4 Message body

`DataUtil.copy(stream, BAOS, stream.available())` -- length is **`available()`**, not necessarily full content for all stream types. Writes bytes into `BytesMessage`. Debug logs hex dump of every byte.

---

# 4. Configuration reference

## 4.1 Module-specific options

| UI label | Tag | Type | Default | Tab | Required | Nuances |
|----------|-----|------|---------|-----|----------|---------|
| Naming context factory class | `NamingContextFactoryClass` | String | `""` | (default) | No | JNDI initial factory |
| Provider URL | `ProviderURL` | String | `""` | (default) | No | JNDI provider URL |
| User name | `UserName` | String | `""` | Credentials | No | JNDI + JMS createConnection |
| Password | `Password` | Password | `""` | Credentials | No | Pair with username |
| Mode | `PointToPointMode` | Trigger (bool) | `false` (Publish/subscribe) | Data Source | No | Labels: Point-to-point / Publish/subscribe |
| Topic connection factory name | `TopicConnectionFactoryName` | String | `""` | Data Source | When pub/sub | Visible when mode false |
| Topic name | `TopicName` | String | `""` | Data Source | When pub/sub | |
| Queue connection factory name | `QueueConnectionFactoryName` | String | `""` | Data Source | When P2P | Visible when mode true |
| Queue name | `QueueName` | String | `""` | Data Source | When P2P | |

Title on descriptor: `JMS transport`.

## 4.2 Inherited AbstractTransport

Standard `sendData` lifecycle. No custom `sendData`. Batch sync false.

---

# 5. Transaction attributes

None set by this transport.

---

# 6. Worked example -- queue send

Mode Point-to-point; factory `jms/ConnectionFactory`; queue `jms/Outbound`; naming factory + provider URL for the broker; credentials as required by the provider.

Each transaction: new JNDI+JMS session, BytesMessage of payload, send, full close.

---

# 7. Known quirks and caveats

1. **Default mode is Publish/subscribe** (`PointToPointMode` default `false`).
2. **available() copy** may truncate streams that do not report full length via `available()`.
3. **No connection reuse** across transactions despite `isConnected` checks -- `finally` always closes.
4. **Hex debug logging** can flood logs / expose payload at DEBUG.
5. **Legacy** naming -- prefer modern messaging `JMSTransport` variants when available for your deployment.
6. Uses **Jakarta JMS** APIs in this WAR decompile.

---

# 8. Operational recommendations

| Goal | Guidance |
|------|----------|
| Queue delivery | Set Mode to Point-to-point; configure queue CF + queue JNDI names |
| Fan-out | Publish/subscribe + topic CF/name |
| Security | Supply User name/Password for both JNDI and createConnection paths |
| Large payloads | Verify stream `available()` behavior or buffer upstream |
| Production | Consider non-legacy JMS transport in `modules.messaging` |

---

# 9. Source index

| Topic | Path under `war-pipeline/decompiled/eip-26R1.11/` |
|-------|---------------------------------------------------|
| Legacy JMS transport | `com/pilotfish/eip/modules/JMSTransport.java` |
| AbstractTransport | `com/pilotfish/eip/extend/AbstractTransport.java` |
| Module JAR | `war-pipeline/jars/eip-26R1.11/xcs-modules-messaging-1.0.1.jar` |

---

# 10. Pipeline provenance

```text
PilotFish WARs/eip.war.hs.26R1.11
  -> xcs-modules-messaging-1.0.1.jar
  -> CFR decompile
  -> Documents/Transports/26R1.11/PilotFish-Legacy-JMS-Transport-Reference-26R1.11.(md|pdf)
```

*Deep-dive documentation from WAR decompile -- Legacy JMS Transport -- 26R1.11 -- August 2026.*

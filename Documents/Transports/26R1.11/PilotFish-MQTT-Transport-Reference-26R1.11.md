---
title: "PilotFish MQTT Transport -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Think of this as an **MQTT publisher**. The finished transaction is connected to a broker as an MQTT client and published to one or more topics, each with its own Quality of Service setting.

![At a glance (plain English)](../../_shared/overview-images/overview-mqtt-transport.png){ width=95% }

- **Connects** with shared MQTTConfiguration (TLS, LWT, keep-alive, persistence).
- **Caches** the payload then publishes the **same bytes** to every Topic table row.
- **Sets QoS per topic** from the table's QoS column.
- **Disconnects** the client in `finally` (connect-per-transaction).

\newpage

# Purpose

Deep dive into the **MQTT** transport: shared MQTTConfiguration options, persistence/LWT/SSL, multi-topic publish loop, and client lifecycle.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-mqtt-1.0.1.jar` |
| Core JAR | `xcs-core-1.2.6.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.messaging.MQTTTransport` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../MQTTTransport.java` |
| Transport type string | `MQTT` |
| Description | `Send messages to an MQTT topic` |

| Category | `(messaging)` |

> Derived from WAR bytecode (CFR). Narrative follows executable logic in `executeTransport` / `sendData`.

---

# 1. Conceptual model

```text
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


---

# 2. High-level behavior

From `MQTTTransport.executeTransport`:

1. `MQTTConfiguration.buildConnectOptions` (may throw security/keystore exceptions wrapped as EIPException).
2. Read broker + clientId; if clean session is false, attach Memory or File persistence.
3. Construct `MqttClient`, `connect(options)`.
4. Copy transaction stream into EIP default cache; reset stream; build `MqttMessage` from cached bytes.
5. Parse Topic(s) table; for each pair: `message.setQos(qosFrom(value))` then `publish(topicName, message)`.
6. On failure -> EIPException `Failed to connect to MQTT Broker`.
7. `finally`: `disconnect` (errors logged, not rethrown).


---

# 3. Configuration reference

## 3.1 Shared MQTTConfiguration (also used by MQTT Listener)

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



## Inherited AbstractTransport lifecycle

From `AbstractTransport.sendData`:

1. `checkRequiredData(data)`
2. `executeTransport(data)`
3. On any exception: `setTransactionStateError()` then wrap as `EIPException("Error executing transport", e)`
4. On success: `setTransactionStateComplete()`

`supportsBatchSynchronization()` defaults to `false`. Redis (EvalXML) overrides `sendData` and does not re-wrap through the AbstractTransport path in the same way (see Redis section).


---

# 4. Runtime algorithms

### Multi-topic publish

The **same** `MqttMessage` instance is reused; each iteration only changes QoS then publishes. Retained flag is not set on the data message in transport code (only LWT retained option exists on connect options).

### Persistence gating

File/Memory persistence objects are only constructed when `!options.isCleanSession()`.


---

# 5. Transaction attributes

No PilotFish attributes registered by the transport.


---

# 6. Worked example

Broker `tcp://mqtt:1883`, Client ID `pf-out-1`, Topics table: `plant/line1` / At Least Once, `plant/alerts` / Exactly Once:

Connects once, publishes identical payload to both topics with QoS 1 then QoS 2, disconnects.


---

# 7. Known quirks and caveats

1. **Connect per transaction** -- no client pooling.
2. **`mqttClient.close()` not called** -- only disconnect.
3. Automatic reconnect forced **false** in connect options builder.
4. Failed QoS string mapping returns `-1` from `getQosFromConfigString`.
5. SSL path uses `SSLContext.getDefault()` then `init(...)` -- unusual; verify against target JVM.


---

# 8. Operational recommendations

| Goal | Guidance |
|------|----------|
| Multi-topic fanout | Multiple Topic table rows |
| Durable sessions | Clean Session false + File Persistence path |
| TLS brokers | Use SSL + trust/key stores |
| Unique clients | Distinct Client ID per concurrent transport instance |

---

# 9. Source index (this WAR)

| Topic | Path under `war-pipeline/decompiled/eip-26R1.11/` |
|-------|---------------------------------------------------|
| MQTT transport | `com/pilotfish/eip/modules/messaging/MQTTTransport.java` |
| Shared MQTT config | `com/pilotfish/eip/modules/messaging/MQTTConfiguration.java` |
| Module JAR | `war-pipeline/jars/eip-26R1.11/xcs-modules-mqtt-1.0.1.jar` |

---

# 10. Pipeline provenance

```text
PilotFish WARs/eip.war.hs.26R1.11
  -> xcs-modules-mqtt-1.0.1.jar
  -> CFR decompile
  -> Documents/Transports/26R1.11/PilotFish-MQTT-Transport-Reference-26R1.11.(md|pdf)
```

*Deep-dive documentation from WAR decompile -- MQTT Transport -- 26R1.11 -- August 2026.*

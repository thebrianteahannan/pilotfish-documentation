---
title: "MQTT Listener -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This listener **connects to an MQTT broker**, subscribes to one or more topics, and starts a PilotFish transaction whenever a message arrives. A background poll only checks broker connectivity and reconnects if needed; message delivery is push-based via the MQTT client callback.

![At a glance (plain English)](../../_shared/overview-images/overview-mqtt-listener.png){ width=95% }

- **Eclipse Paho** async client with per-topic QoS table.
- **Optional SSL**, username/password, Last Will, and persistence modes.
- **Topic name** stored on a configurable transaction attribute (default `topicReceived`).
- **Polling interval** is reconnect health check, not message poll.

\newpage

# Purpose

Deep dive into **MQTT** listener: connect options, subscribe flow, message callback, and MQTTConfiguration tabs.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-mqtt-1.0.1.jar` |
| Core JAR | `xcs-core-1.2.6.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.messaging.MQTTListener` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../MQTTListener.java` |
| Listener type string | `MQTT` |
| Description | `Listens for MQ messages using the MQTT protocol` |


---

# 1. High-level behavior

1. **engageListener:** schedule `doListening` at **Polling interval**; call `connectMqttClient()`.
2. **connectMqttClient:** build `MqttConnectOptions` from `MQTTConfiguration`; create `MqttAsyncClient`; connect; callback = listener.
3. **connectComplete:** `handleSubscribe()` -- subscribe all topics with configured QoS levels.
4. **messageArrived:** set topic attribute; `notifyListeners(payload)`.
5. **doListening:** if disconnected, attempt `reconnect()`.
6. **disengageListener:** disconnect client.

```text
engageListener -> connect + schedule health check
connectComplete -> subscribe(topics[], qos[])
messageArrived -> notifyListeners
doListening -> reconnect if needed
```

---

# 2. Configuration reference

From `MQTTConfiguration.getMqttConfigurationDescriptor()` plus listener-specific items:

| Label | Tag | Default | Tab | Notes |
|-------|-----|---------|-----|-------|
| MQTT Broker | `MqttBroker` | `tcp://127.0.0.1:1883` | Connection | Required |
| Topic(s) | `MqttTopic` | | Connection | Table: Topic + QoS |
| Client ID | `ClientId` | `""` | Connection | Required |
| Connection Timeout Interval | `ConnectionTimeout` | `30` | Connection | seconds |
| Enable Keep Alive | `EnableKeepAlive` | false | Connection | |
| Keep Alive Interval | `KeepAliveInterval` | `60` | Connection | when enabled |
| Max Inflight Messages | `MaxInflight` | `10` | Connection | |
| MQTT Version | `MqttVersion` | v3.1.1 | Connection | v3.1 / v3.1.1 |
| Is Clean Session | `CleanSession` | false | Persistence | |
| Persistence Type | `PersistenceType` | Memory Persistence | Persistence | when not clean session |
| File Persistence Location | `FilePersistenceDir` | `""` | Persistence | File Persistence mode |
| Polling interval | `PollingInterval` | `30` | Basic | Reconnect check |
| Topic Received Attribute | `TopicReceived` | `topicReceived` | Connection | Attribute name for topic |

**Security tab:** Username, Password, Use SSL + keystore/truststore fields.

**Last Will and Testament tab:** Enable LWT, topic, message, QoS, retained flag.

---

# 3. Runtime algorithms

### QoS mapping

`At Most Once Delivery` -> 0; `At Least Once Delivery` -> 1; `Exactly Once Delivery` -> 2.

### Persistence

When **Clean Session** false, uses Memory or File persistence so subscriptions survive reconnects (Paho behavior).

### SSL

Builds SSLContext from configured keystore/truststore when **Use SSL** enabled.

### Automatic reconnect

Paho `setAutomaticReconnect(false)` -- reconnect only via scheduled `doListening`.

---

# 4. Transaction attributes

| Attribute | Type | Meaning |
|-----------|------|---------|
| `{TopicReceived}` (default `topicReceived`) | String | MQTT topic message arrived on |

---

# 5. Worked example

Broker `ssl://broker.example:8883`, topics `plant/+/telemetry` QoS 1, Client ID `pf-line1`, Topic Received Attribute `mqttTopic`:

When message arrives on `plant/A/telemetry`, attribute `mqttTopic` = that string; payload bytes become transaction input.

---

# 6. Known quirks

1. **Paho automatic reconnect disabled** -- relies on polling interval reconnect.
2. **No sync ack / response path** -- fire-and-forget dispatch.
3. **Persistence only when Clean Session false**.
4. SSL uses `SSLContext.getDefault()` then re-inits with custom key/trust managers.
5. LWT configured on connect options when enabled.

---

# 7. Operational recommendations

| Goal | Settings |
|------|----------|
| Stable subscriptions | Clean Session false + File Persistence |
| TLS | Use SSL + truststore/keystore |
| Sensitive telemetry | QoS 1 or 2 per topic |
| Broker watchdog | Lower Polling interval for faster reconnect |
| Identify source topic | Topic Received Attribute |

---

# 8. Inherited AbstractListener options

Same base set as other listeners: Initialize on trigger only (`IS_TRIGGERABLE_LISTENER`), CLI (`CLIAllowed`), Restart on error, FIFO queue, throttling (None/Timed/Concurrent), inactivity monitor, scheduling tabs. See Directory Listener reference for dependency details.

---

# 9. Source index

| Topic | Path |
|-------|------|
| MQTTListener | `com/pilotfish/eip/modules/messaging/MQTTListener.java` |
| MQTTConfiguration | `com/pilotfish/eip/modules/messaging/MQTTConfiguration.java` |

*Deep-dive documentation from WAR decompile -- 26R1.11 -- August 2026.*

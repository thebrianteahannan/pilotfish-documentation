---
title: "PilotFish Kafka Transport -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Think of this as a **publisher onto an Apache Kafka topic**. The finished transaction bytes become a Kafka record value on the topic you name, using broker URLs and acknowledgement / retry settings you choose.

![At a glance (plain English)](../../_shared/overview-images/overview-kafka-transport.png){ width=95% }

- **Produces** one `ProducerRecord(topic, payloadBytes)` per transaction.
- **Configures** acks (None/Leader/All), retries, buffer.memory, compression.
- **Allows** extra producer properties via Advanced table.
- **Creates and closes** a `KafkaProducer` every transaction.

\newpage

# Purpose

Deep dive into the **Kafka** transport: producer property mapping, acknowledgement modes, compression, additional configs, and per-transaction producer lifecycle.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-kafka-1.0.3.jar` |
| Core JAR | `xcs-core-1.2.6.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.kafka.KafkaTransport` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../KafkaTransport.java` |
| Transport type string | `Kafka` |
| Description | `Sends data to a Kafka server` |

| Category | `QUEUE` |

> Derived from WAR bytecode (CFR). Narrative follows executable logic in `executeTransport` / `sendData`.

---

# 1. Conceptual model

```text
buildProperties(data)
        |
        v
 new KafkaProducer(props)
        |
        v
 send(ProducerRecord(topic, bytes))
        |
        v
 flush(); close()
```


---

# 2. High-level behavior

From `KafkaTransport.executeTransport`:

1. `buildProperties(data)` from Server URLs, ack mode, retries, buffer, compression, additional table.
2. Construct `KafkaProducer`.
3. Read all bytes from transaction stream.
4. `ProducerRecord(topicName, payload)` -- **no key / partition / headers**.
5. `producer.send(record)` (async fire; errors may surface on flush/close depending on acks).
6. `finally`: `flush()` then `close()`.
7. Exceptions -> `EIPException("Error writing to Kafka server")`.


---

# 3. Configuration reference

## 3.1 Module-specific options

| UI label | Tag | Type | Default | Tab | Nuances |
|----------|-----|------|---------|-----|---------|
| Server URLs | `ServerUrls` | List | `""` | Basic | Joined with `,` into `bootstrap.servers` |
| Topic Name | `TopicNames` | String | `""` | Basic | Single topic publish target |
| Acknowledgement Method | `AcknowledgementMethod` | Choice | `None` | Basic | Maps to `acks`: None=0, Leader=1, All=-1 |
| Number of Retries | `Retries` | Integer | `0` | Basic | `retries` |
| Record Buffer Size | `BufferMemory` | Integer | `33554432` (0x2000000) | Advanced | `buffer.memory` |
| Compression Type | `CompressionType` | Choice | `None` | Advanced | lowercased into `compression.type` (`none`,`gzip`,`snappy`,`lz4`) |
| Additional Configurations | `AdditionalConfig` | Table | empty | Advanced | Arbitrary producer key/value overrides |



## Inherited AbstractTransport lifecycle

From `AbstractTransport.sendData`:

1. `checkRequiredData(data)`
2. `executeTransport(data)`
3. On any exception: `setTransactionStateError()` then wrap as `EIPException("Error executing transport", e)`
4. On success: `setTransactionStateComplete()`

`supportsBatchSynchronization()` defaults to `false`. Redis (EvalXML) overrides `sendData` and does not re-wrap through the AbstractTransport path in the same way (see Redis section).


---

# 4. Runtime algorithms

### Serializer hard-coding

Always:

- `key.serializer` = `ByteArraySerializer`
- `value.serializer` = `ByteArraySerializer`

### Ack mapping

| UI | `acks` property |
|----|-----------------|
| All | `-1` |
| Leader | `1` |
| None / default | `0` |

### Additional configs

Applied after base props -- table can override earlier keys (including serializers/acks) if misconfigured.


---

# 5. Transaction attributes

No PilotFish attributes registered. Record has no key; metadata from Kafka send Future is not captured.


---

# 6. Worked example

Server URLs `broker1:9092`, `broker2:9092`; Topic `claims`; Acknowledgement All; Retries 3; Compression Snappy:

Produces durable publish with `acks=-1`, `compression.type=snappy`, then closes producer.


---

# 7. Known quirks and caveats

1. **New producer every transaction** -- expensive; no connection pooling/reuse in this class.
2. **Tooltip says "consume from"** on Server URLs (copy/paste from listener wording).
3. **No key** -- partitioning is Kafka default for null keys.
4. **`send` Future not checked** before flush -- with acks=0, losses are silent.
5. Compression choice `None` becomes string `none` (valid Kafka value).


---

# 8. Operational recommendations

| Goal | Guidance |
|------|----------|
| Durability | Acknowledgement = All + Retries > 0 |
| Throughput | Prefer fewer larger messages; accept producer churn cost |
| Security/SASL | Add via Additional Configurations (`security.protocol`, etc.) |
| Idempotence | Set `enable.idempotence=true` in Additional Configurations if needed |

---

# 9. Source index (this WAR)

| Topic | Path under `war-pipeline/decompiled/eip-26R1.11/` |
|-------|---------------------------------------------------|
| Kafka transport | `com/pilotfish/eip/modules/kafka/KafkaTransport.java` |
| Module JAR | `war-pipeline/jars/eip-26R1.11/xcs-modules-kafka-1.0.3.jar` |

---

# 10. Pipeline provenance

```text
PilotFish WARs/eip.war.hs.26R1.11
  -> xcs-modules-kafka-1.0.3.jar
  -> CFR decompile
  -> Documents/Transports/26R1.11/PilotFish-Kafka-Transport-Reference-26R1.11.(md|pdf)
```

*Deep-dive documentation from WAR decompile -- Kafka Transport -- 26R1.11 -- August 2026.*

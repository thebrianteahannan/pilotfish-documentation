---
title: "Kafka Listener -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This listener **subscribes to Kafka topics** and starts a PilotFish transaction for each consumed record. A dedicated background thread polls the Kafka consumer continuously; offsets commit according to Kafka auto-commit settings unless you override via additional configs.

![At a glance (plain English)](../../_shared/overview-images/overview-kafka-listener.png){ width=95% }

- **Long-running consumer thread** (not timer-based file polling).
- **ByteArray** deserializers for key and value.
- **Maps** offset, partition, topic, timestamp to transaction attributes.
- **Additional Configurations** table passes arbitrary consumer properties.

\newpage

# Purpose

Deep dive into **Kafka** listener: consumer property wiring, poll loop, shutdown, and offset/commit behavior.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-kafka-1.0.3.jar` |
| Core JAR | `xcs-core-1.2.6.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.kafka.KafkaListener` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../KafkaListener.java` |
| Listener type string | `Kafka` |
| Description | `Starts transactions from messages consumed from a Kafka server` |


---

# 1. High-level behavior

1. **startListening:** validate config; build `Properties`; start `KafkaConsumerRunner` on NTM thread.
2. **Runner:** `subscribe(topics)`; loop `poll(PollingInterval ms)` until shutdown.
3. **Per record:** build attributes; `notifyListeners(record.value())`.
4. **stopListening:** set closed flag; `consumer.wakeup()`; runner closes consumer in `finally`.

```text
startListening -> new KafkaConsumerRunner -> thread.start
run: subscribe -> while !closed: poll -> for record: notifyListeners
stopListening -> shutdown -> wakeup
```

---

# 2. Configuration reference

## 2.1 Consumer

| Label | Tag | Default | Kafka property |
|-------|-----|---------|----------------|
| Server URLs | `ServerUrls` | `""` | `bootstrap.servers` (comma-joined list) |
| Topic Names | `TopicNames` | `""` | subscribe list |
| Group ID | `GroupId` | `""` | `group.id` (required) |
| Polling Interval (ms) | `PollingInterval` | `100` | poll timeout when no data |
| Session Timeout (ms) | `SessionTimeout` | `10000` | `session.timeout.ms` |
| Heartbeat Interval (ms) | `HeartbeatInterval` | `3000` | see quirks (`heartbest.interval.ms`) |
| Auto-commit Transactions | `AutoCommit` | true | `enable.auto.commit` |
| Auto-commit Interval (ms) | `AutoCommitInterval` | `5000` | `auto.commit.interval.ms` |

## 2.2 Advanced

| Label | Tag | Default | Kafka property |
|-------|-----|---------|----------------|
| Minimum Fetch Size | `MinFetchBytes` | `1` | `fetch.min.bytes` |
| Maximum Fetch Size | `MaxFetchBytes` | `1048576` | `max.partition.fetch.bytes` |
| Additional Configurations | `AdditionalConfig` | `""` | key/value table merged into Properties |

---

# 3. Runtime algorithms

### Property build

Always sets `ByteArrayDeserializer` for key and value. Additional table pairs override/extend built-ins.

### Poll loop

Single-threaded consumer; each non-empty poll may deliver multiple records, each becoming its own transaction via async `notifyListeners`.

### Shutdown

`WakeupException` swallowed when closed flag set; consumer closed in `finally`.

---

# 4. Transaction attributes

| Attribute | Type | Meaning |
|-----------|------|---------|
| `com.pilotfish.kafka.offset` | Long | Record offset |
| `com.pilotfish.kafka.partition` | Integer | Partition number |
| `com.pilotfish.kafka.topic` | String | Topic name |
| `com.pilotfish.kafka.timestamp` | String | `Date(record.timestamp()).toString()` |

---

# 5. Worked example

Topics `orders`, Group `pf-consumer`, AutoCommit false (manual offset control via Additional Config if needed):

Consumer poll returns 3 records -> 3 concurrent route transactions (subject to engine throttling). Offsets commit per Kafka client when auto-commit true.

---

# 6. Known quirks

1. **Typo in property name:** `heartbest.interval.ms` instead of `heartbeat.interval.ms` -- heartbeat interval from UI may not apply unless set in Additional Configurations.
2. **No explicit commit after route success** -- relies on Kafka auto-commit semantics.
3. **Value treated as byte[]** -- routes should expect binary or decode in processors.
4. **Polling Interval** is poll **timeout**, not engage interval (no scheduled executor engage path).
5. No engage/disengage lifecycle -- uses start/stop listening only.

---

# 7. Operational recommendations

| Goal | Settings |
|------|----------|
| At-least-once | AutoCommit true; idempotent routes |
| Manual offset control | AutoCommit false + add consumer configs |
| Large messages | Raise Max Fetch Size |
| Fix heartbeat | Set `heartbeat.interval.ms` in Additional Configurations |
| Secure cluster | Add SASL/SSL props via Additional Configurations |

---

# 8. Inherited AbstractListener options

Same base set as other listeners: Initialize on trigger only (`IS_TRIGGERABLE_LISTENER`), CLI (`CLIAllowed`), Restart on error, FIFO queue, throttling (None/Timed/Concurrent), inactivity monitor, scheduling tabs. See Directory Listener reference for dependency details.

---

# 9. Source index

| Topic | Path |
|-------|------|
| KafkaListener | `com/pilotfish/eip/modules/kafka/KafkaListener.java` |
| KafkaConstants | `com/pilotfish/eip/modules/kafka/KafkaConstants.java` |

*Deep-dive documentation from WAR decompile -- 26R1.11 -- August 2026.*

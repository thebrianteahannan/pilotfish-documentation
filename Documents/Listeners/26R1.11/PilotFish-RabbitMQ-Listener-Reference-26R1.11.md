---
title: "RabbitMQ Listener -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This listener **consumes messages from RabbitMQ** in point-to-point queue mode or publish/subscribe topic mode. Messages arrive via push delivery; you can acknowledge immediately or wait for your route to finish (synchronous acknowledge) before ACK/NACK. Connection recovery and prefetch tuning are supported.

![At a glance (plain English)](../../_shared/overview-images/overview-rabbitmq-listener.png){ width=95% }

- **Modes:** Queue (point-to-point) or Topic (pub/sub with routing pattern).
- **Push consumer** with optional sync ACK and response codes.
- **Declare tab** controls durability, TTL, DLX, and queue limits.
- **Reconnect** watchdog every 5 minutes if consumer drops.

\newpage

# Purpose

Deep dive into **RabbitMQ** listener: connection methods, consume modes, sync ack response codes, shutdown/restart logic, and header attributes.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-rabbitmq-1.0.1.jar` |
| Core JAR | `xcs-core-1.2.6.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.messaging.rabbitmq.RabbitMQListener` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../RabbitMQListener.java` |
| Listener type string | `RabbitMQ` |
| Description | `Listens to RabbitMQ Queue for incoming messages.` |
| Help ID | `console.listener.rabbitmq` |

---

# 1. High-level behavior

1. **startListening:** parse connection (URI or Host/Port list); build `RabbitMQConnectionProperties`; start 5-minute re-init watchdog.
2. **initializeListener:** connect; declare queue/exchange; `basicConsume` with `this` as Consumer.
3. **handleDelivery:** map AMQP properties to attributes; sync ack -> thread pool dispatches sync route and ACK/NACK based on `com.pilotfish.rabbitmq.ResponseCode`; async -> **basicAck then notifyListeners**.
4. **Shutdown signals:** soft errors trigger re-init; sync ack timeout path can cancel consumer and optionally restart after delay.
5. **stopListening:** cancel consumer, return connection to pool, shutdown executors.

```text
startListening -> initializeListener -> basicConsume
handleDelivery -> [syncAck? threadPool sync route : ack + notify]
watchdog (5 min) -> re-initialize if !rmqListening
```

---

# 2. Configuration reference

## 2.1 Connection (RabbitMQUtils)

URI or Host and Port list, credentials, virtual host, SSL -- see `RabbitMQUtils.getConnectionDescriptor()`.

## 2.2 Consume

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| Mode | `PointToPointMode` | Queue (Point-to-Point) | Also Topic mode; **Polling mode listed but unsupported in code** |
| Queue | `Queue` | `""` | Queue name |
| Exchange | `Exchange` | `""` | Topic mode; defaults to `amq.topic` when empty |
| Topic Pattern | `TopicPattern` | `#` | Topic mode binding |

## 2.3 Declare

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| Durable | `Durable` | false | Queue durability |
| Exclusive | `Exclusive` | false | |
| Auto-Delete | `AutoDelete` | false | |
| Message TTL | `MessageTTL` | `0` | ms; x-message-ttl |
| Auto Expire | `AutoExpire` | `0` | x-expires |
| Max Length | `MaxLength` | `0` | x-max-length |
| Dead Letter Exchange | `DeadLetterExchange` | `""` | x-dead-letter-exchange |

## 2.4 Advanced

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| Synchronous Acknowledge | `SyncAck` | false | |
| Timeout | `Timeout` | `600` | Sync route seconds |
| Max Concurrent Messages | `MaxConcurrentSyncAckMessages` | `5` | Thread pool for sync ack |
| Shutdown Timeout | `SyncShutdownTimeout` | `-1` | ACK/NACK gap before shutdown |
| Restart After Shutdown Delay | `SyncShutdownRestart` | `-1` | Auto restart delay |
| Prefetch Count | `PrefetchCount` | `0` | 0 = unlimited |
| Automatic Recovery | `AutomaticRecovery` | false | |
| Recovery Interval | `AutomaticRecoveryInterval` | `5` | seconds |
| Heartbeat | `Heartbeat` | true | |
| Heartbeat Interval | `HeartbeatInterval` | `60` | seconds |
| Requeue Delay | `RequeueDelaySeconds` | `0` | Before NACK requeue |

---

# 3. Runtime algorithms

### Sync ack response codes

Route (via sync response transport) should set `com.pilotfish.rabbitmq.ResponseCode`:

| Code | Action |
|------|--------|
| `ACK` | basicAck |
| `NACK_TIMEOUT` | basicReject requeue true |
| `NACK_DLQ` | basicReject requeue false |
| `NACK_REQUEUE` | optional delay then basicReject requeue true |
| other / null response | reject requeue or ack per branch |

### Async mode

`basicAck` **before** `notifyListeners` -- message removed even if route fails.

### Topic mode

Declares topic exchange (unless blank -> `amq.topic`), binds queue with **Topic Pattern**, consumes from queue.

---

# 4. Transaction attributes

| Attribute | Meaning |
|-----------|---------|
| `com.pilotfish.rabbitmq.ContentEncoding` | AMQP content encoding |
| `com.pilotfish.rabbitmq.ContentType` | Content type |
| `com.pilotfish.rabbitmq.CorrelationId` | Correlation ID |
| `com.pilotfish.rabbitmq.MessageId` | Message ID |
| `com.pilotfish.rabbitmq.RoutingKey` | Routing key |
| `com.pilotfish.rabbitmq.Exchange` | Exchange |
| `com.pilotfish.rabbitmq.DeliveryTag` | Delivery tag |
| `com.pilotfish.rabbitmq.Headers` | Headers map |
| `com.pilotfish.rabbitmq.headers.{key}` | Individual header |
| (+ DeliveryMode, Expiration, Priority, ReplyTo, Timestamp, Type, UserId, AppId) | |

---

# 5. Worked example

Queue `orders`, SyncAck on, Timeout 300s, ResponseCode from route:

1. Message delivered -> thread pool runs sync route.
2. Route sets ResponseCode `ACK` -> basicAck.
3. If route hangs past Timeout -> null response -> basicReject requeue.

Async mode: message acked immediately, then route runs -- use only when loss acceptable.

---

# 6. Known quirks

1. **`Queue (Point-to-Point; Polling)` mode throws** -- not implemented in `initializeListener`.
2. **Async mode ACK before route** -- no automatic rollback.
3. **Max Length tooltip duplicates Auto Expire text** in descriptor (cosmetic).
4. Default **ConnectionMethod** to URI when missing from saved config.
5. Sync shutdown can stop entire listener and optionally restart after delay.

---

# 7. Operational recommendations

| Goal | Settings |
|------|----------|
| Reliable processing | SyncAck + ResponseCode from sync transport |
| High throughput | Async mode + Prefetch Count |
| Poison messages | NACK_DLQ + Dead Letter Exchange |
| Unstable network | Automatic Recovery + watchdog |
| Pub/sub | Topic mode + Topic Pattern |

---

# 8. Inherited AbstractListener options

Same base set as other listeners: Initialize on trigger only (`IS_TRIGGERABLE_LISTENER`), CLI (`CLIAllowed`), Restart on error, FIFO queue, throttling (None/Timed/Concurrent), inactivity monitor, scheduling tabs. See Directory Listener reference for dependency details.

---

# 9. Source index

| Topic | Path |
|-------|------|
| RabbitMQListener | `com/pilotfish/eip/modules/messaging/rabbitmq/RabbitMQListener.java` |
| RabbitMQUtils | `com/pilotfish/eip/modules/messaging/rabbitmq/RabbitMQUtils.java` |

*Deep-dive documentation from WAR decompile -- 26R1.11 -- August 2026.*

---
title: "PilotFish RabbitMQ Response Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

RabbitMQ Response is a processing step in PilotFish integration routes. It is part of the **eip.war.hs.26R1.11** WAR.

![At a glance (plain English)](../../_shared/overview-images/overview-rabbitmq-response.png){ width=95% }

\newpage

# Purpose

Deep dive into **RabbitMQ Response** processor in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-messaging-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.messaging.rabbitmq.RabbitMQResponseCodeProcessor` |
| Type string | `RabbitMQ Response` |
| Categories | `QUEUE`, `WEB` |

---

# 1. High-level behavior (`processData`)

1. Read configured **Response Code** value.
2. Validate it is not empty.
3. Set attribute `com.pilotfish.rabbitmq.ResponseCode` to the selected code string.
4. Return `data` unchanged.

---

# 2. Configuration reference

## 2.1 Response Code

| Property | Value |
|----------|-------|
| **Tag** | `ResponseCode` |
| **Type** | Multiple choice |
| **Choices** | `ACK`, `NACK_DLQ`, `NACK_REQUEUE`, `NACK_TIMEOUT` |
| **Default** | `ACK` |
| **Tooltip** | Select the Response Code for the RabbitMQ synchronous response |

## 2.2 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 3. Transaction attributes

| Attribute key | Type | Example |
|---------------|------|---------|
| `com.pilotfish.rabbitmq.ResponseCode` | `String` | `ACK`, `NACK_DLQ` |

---

# 4. Known quirks and caveats

1. **Listener-dependent** -- attribute only affects RabbitMQ listeners that honor synchronous responses.
2. **Static selection** -- dropdown value is fixed per processor instance.
3. **Ordering** -- codes list: ACK, NACK_DLQ, NACK_REQUEUE, NACK_TIMEOUT.

---

# 5. Source index

| Topic | Path |
|-------|------|
| RabbitMQ Response Processor | `com/pilotfish/eip/modules/messaging/rabbitmq/RabbitMQResponseCodeProcessor.java` |

*Deep-dive -- RabbitMQ Response Processor -- 26R1.11 -- August 2026.*

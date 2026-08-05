---
title: "PilotFish Legacy WebSphere MQ Listener -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

In eiConsole this module appears under **Legacy — WebSphere MQ Series Listener**. It polls an **IBM MQ queue** on a schedule, pulls messages with the IBM MQ Java client, and starts a PilotFish transaction for each message body. It is the inbound counterpart to the MQ transport family.

![At a glance (plain English)](../../_shared/overview-images/overview-legacy-websphere-mq-listener.png){ width=95% }

- **Legacy module** — direct IBM MQ API integration (not JMS-wrapped).
- **Polls** a named queue on **host / channel / port** at a configurable interval.
- **Exposes** raw message bytes to the route; optional correlation ID attribute.
- **Fine-grained** IBM MQ GET and OPEN option flags for advanced queue semantics.

\newpage

# Purpose

Deep dive into the **Legacy WebSphere MQ Series** listener in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-messaging-1.0.1.jar` |
| Core JAR | `xcs-core-1.2.6.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.messaging.MQListener` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../MQListener.java` |
| Listener type string | `WebSphere MQ Series` (Legacy in UI) |
| Description | `Listens to an WebSphere MQ Series Queue for any incoming messages.` |
| Help ID | `console.listener.websphere_mq_series` |
| Categories | QUEUE, WEB_SERVICE, WEB |

---

# 1. High-level behavior

1. **`startListening`** calls `initConnections()` then schedules `doListening()` every **Polling interval** seconds (default 10). First run delayed 1 second.
2. **`initConnections`** sets `MQEnvironment` (hostname, channel, port, transport `MQSeries`), creates `MQQueueManager`, opens queue with bitwise **OPEN Options**, keeps manager + queue handles open.
3. Each **`doListening`** cycle runs **Get Attempts** (default 1) calls to **`poll()`**.
4. **`poll()`** builds `MQGetMessageOptions` from boolean GET flags, sets `waitInterval = 200` ms, calls `queue.get(msg, gmo)`, reads full message into byte array, optionally sets correlation attribute, **`dispatchListeners`** async.
5. **`stopListening`** closes queue and queue manager.

```text
startListening()
  initConnections() -> MQQueueManager + accessQueue
  scheduleAtFixedRate(doListening, 1s, PollingInterval)

doListening()
  for i in 1..GetAttempts:
      poll() -> MQGET -> dispatchListeners(bytes)

Empty queue: MQ reason 2033 -> silent false return (no error notify)
```

---

# 2. Connection options

| Label | Tag | Default | Required |
|-------|-----|---------|----------|
| Polling interval | `PollingInterval` | `10` | yes (Scheduling tab tooltip incorrectly mentions "directory") |
| Queue Manager | `QueueManager` | `""` | yes |
| Queue Name | `Queue` | `""` | yes |
| Host | `Host` | `""` | yes |
| Channel | `Channel` | `""` | yes |
| Port | `Port` | `1414` | yes (0 .. MAX) |
| Get Attempts | `GetAttempts` | `1` | no — GET operations per poll cycle |
| Create Attribute for Correlation ID? | `UseCorrelID` | false | sets `com.pilotfish.eip.modules.MQTransport.CorrelID` |

Scheduler configuration descriptor is merged from `AbstractListener.getSchedulerConfigurationDescriptor()`.

---

# 3. GET message options (bit flags)

Each boolean adds an IBM MQ option bit. Defaults: **WAIT** true, **NO_SYNCPOINT** true; most others false.

| UI label | Tag | MQ constant (when true) |
|----------|-----|-------------------------|
| Option "WAIT" | `GetOptionWAIT` | MQGMO_WAIT (1) |
| Option "NO_WAIT" | `GetOptionNO_WAIT` | OR 0 (no-op) |
| Option "SYNCPOINT" | `GetOptionSYNCPOINT` | MQGMO_SYNCPOINT (2) |
| Option "NO_SYNCPOINT" | `GetOptionNO_SYNCPOINT` | MQGMO_NO_SYNCPOINT (4) |
| Option "BROWSE_FIRST" | `GetOptionBROWSE_FIRST` | 0x10 |
| Option "BROWSE_NEXT" | `GetOptionBROWSE_NEXT` | 0x20 |
| Option "ACCEPT_TRUNCATED_MSG" | `GetOptionACCEPT_TRUNCATED_MSG` | 0x40 |
| Option "MSG_UNDER_CURSOR" | `GetOptionMSG_UNDER_CURSOR` | 0x100 |
| Option "LOCK" / "UNLOCK" | `GetOptionLOCK` / `UNLOCK` | 0x200 / 0x400 |
| Option "FAIL_IF_QUIESCING" | `GetOptionFAIL_IF_QUIESCING` | 0x2000 |
| Option "CONVERT" | `GetOptionCONVERT` | 0x4000 |
| Browse/co-op variants | `GetOptionMARK_*`, `UNMARK_*` | high bits |
| Option "NONE" | `GetOptionNONE` | OR 0 |

**Wait interval:** hard-coded **200 ms** in `gmo.waitInterval` regardless of polling interval.

**Empty queue:** exception message containing `2033` (MQRC_NO_MSG_AVAILABLE) is treated as normal — returns false without error notification.

---

# 4. OPEN queue options (bit flags)

Defaults: **INPUT_AS_Q_DEF** and **OUTPUT** both true (openOptions |= 1 and |= 0x10).

| Tag prefix | Examples | Purpose |
|------------|----------|---------|
| `OpenOptionINPUT_*` | INPUT_AS_Q_DEF, INPUT_SHARED, INPUT_EXCLUSIVE | Open for consume |
| `OpenOptionBROWSE` | | Browse without destructive get |
| `OpenOptionOUTPUT` | | Also open for put (unusual for pure listener) |
| Context / bind / resolve | PASS_* , BIND_* , RESOLVE_* | IBM MQ advanced open semantics |

**BIND_AS_Q_DEF** when true ORs 0 (no additional bit).

---

# 5. Transaction attributes

| Attribute | When |
|-----------|------|
| `com.pilotfish.eip.modules.MQTransport.CorrelID` | **UseCorrelID** true — raw `msg.correlationId` byte array as object |

No message ID or reply-to attributes are registered.

---

# 6. Worked example

Configuration: Queue Manager `QM1`, Queue `IN.ORDERS`, Host `mq.example.com`, Channel `DEV.APP.SVRCONN`, Port 1414, Polling interval 5, Get Attempts 3, UseCorrelID true, WAIT + NO_SYNCPOINT.

Each 5-second cycle attempts up to three GETs (200 ms wait each). Each successful message dispatches one transaction with correlation attribute. Empty queue produces no errors between cycles.

---

# 7. Known quirks

1. **Legacy naming** in eiConsole; class name `MQListener`.
2. **Polling interval tooltip** copied from Directory Listener ("directory is polled").
3. **NO_SYNCPOINT tooltip** typo: `"NO_SYNCPOINT7"`.
4. **NO_WAIT option** ORs 0 — enabling both WAIT and NO_WAIT still leaves WAIT bit set.
5. **initConnections errors** are logged but do not prevent scheduler start — subsequent polls may fail until fixed.
6. **`getTransactionData()`** returns fresh empty `TransactionData` (not listener context).
7. **OUTPUT open option default true** — queue opened for put as well as get.

---

# 8. Operational recommendations

| Goal | Settings |
|------|----------|
| Steady drain | Increase Get Attempts; keep WAIT true |
| Avoid destructive browse | Do not enable BROWSE_* GET options unless intended |
| Correlation to route | UseCorrelID true; map attribute in route |
| Coordinated commit with MQ transport | Evaluate SYNCPOINT GET + matching transport syncpoint |
| New projects | Consider JMS or Kafka listeners if architecture allows |

---

# 9. Inherited AbstractListener options

Standard base options: trigger-only init, CLI, restart on error, FIFO, throttling, inactivity, scheduling (see Directory Listener reference section 9 for tag table).

---

# 10. Source index

| Topic | Path |
|-------|------|
| MQListener | `com/pilotfish/eip/modules/messaging/MQListener.java` |
| AbstractListener | `com/pilotfish/eip/extend/AbstractListener.java` |

*Deep-dive documentation from WAR decompile — Legacy WebSphere MQ — 26R1.11 — August 2026.*

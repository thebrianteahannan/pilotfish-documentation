---
title: "PilotFish MSMQ Listener -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

The **MSMQ Listener** connects PilotFish to a **Microsoft Message Queuing (MSMQ)** queue on Windows. On each timer tick it tries to receive one message and, if present, starts a route transaction with the message body. This is a Windows-only integration path using the ionic MSMQ Java bridge.

![At a glance (plain English)](../../_shared/overview-images/overview-msmq-listener.png){ width=95% }

- **Windows only** — requires MSMQ infrastructure and compatible eiPlatform deployment.
- **Opens** a DIRECT-format queue path built from host name + queue path.
- **Receives** at most one message per scheduled cycle.
- **Minimal configuration** — host, queue path, and receive wait interval.

\newpage

# Purpose

Deep dive into the **MSMQ** listener in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-messaging-1.0.1.jar` |
| Core JAR | `xcs-core-1.2.6.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.messaging.MSMQListener` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../MSMQListener.java` |
| Listener type string | `MSMQ` |
| Description | `Listens to an MSMQ queue for incoming messages. (Microsoft Windows Support Only)` |
| Help ID | `console.listener.msmq` |
| Categories | MISC, QUEUE, WEB |

---

# 1. High-level behavior

1. **`startListening`** validates configuration, creates single-thread scheduled executor. Interval = **Receive Wait Interval** (ms) / 1000, used for both initial delay and fixed rate in **milliseconds**.
2. **`doListening`** (synchronized on static `LOCK`):
   - `initializeData()` + `checkRequiredData()`
   - Lazy `initConnection()` if queue handle null
   - `Msmq.receive(1)` — timeout parameter **1** (ionic API unit)
   - On message: `notifyListeners(msg.getBody())` — **no custom attributes**
   - `Thread.yield()`
3. **`initConnection`** closes prior queue if needed, constructs `new Queue(getQueueFullName())`.
4. **`stopListening`** calls `super.stopListening()` (shuts down scheduler); does not explicitly close MSMQ queue in stop path.

```text
startListening()
  scheduleAtFixedRate(doListening, intervalMs, intervalMs)

doListening() [global LOCK]
  initConnection() if needed
  receive(1) -> notifyListeners(body) | ignore empty-queue HRESULT
```

---

# 2. Configuration reference

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| MSMQ HostName | `HostName` | `""` | Empty → `"."` (local). Leading digit → TCP direct format |
| MSMQ QueueName | `QueueName` | `\private$\YourQueueName` | Must include leading `\` for Windows paths |
| Receive Wait Interval | `WaitInterval` | `10000` | Milliseconds; min 1000; drives scheduler period |

**Queue path format** (`getQueueFullName`):

```text
DIRECT=<OS|TCP>:<host><queueName>
```

- Host empty → host `"."`, format `OS`
- Host first char digit `1-9` → format `TCP` (IP address style)
- Otherwise `OS` with supplied host name

Example: host blank, queue `\private$\Orders` → `DIRECT=OS:.\private$\Orders`

---

# 3. Error handling

| Condition | Behavior |
|-----------|----------|
| `MessageQueueException` HRESULT **-1072824293** | Ignored (no message available) |
| Other `MessageQueueException` on receive | Logged ERROR; queue closed |
| Other throwables on receive | `notifyListenersOnError`; queue closed and nulled |
| Connection open failure | `notifyListenersOnError` "Could not open MSMQ connection." |

---

# 4. Transaction attributes

None registered. Payload is raw message body bytes only.

---

# 5. Worked example

Configuration: HostName empty (local), QueueName `\private$\PilotFishIn`, WaitInterval 5000.

Every 5 seconds the listener attempts one receive. When a message exists, one transaction starts with the body. Empty queue cycles silently.

---

# 6. Known quirks

1. **Global static LOCK** serializes all MSMQ listener instances in the JVM.
2. **`receive(1)` timeout** is hard-coded — not tied to WaitInterval (WaitInterval only schedules polls).
3. **No engageListener override** — uses base `AbstractListener.startListening` path only through custom `startListening`.
4. **Queue not closed on stopListening** — relies on error paths or redeploy to release.
5. **supportsGraphicalConfiguration** returns true.

---

# 7. Operational recommendations

| Goal | Settings |
|------|----------|
| Lower latency | Reduce WaitInterval (minimum 1000 ms) |
| Remote queue | Use numeric IP host for TCP DIRECT format |
| Private vs public queues | Follow OS path conventions in QueueName |
| Production | Run eiPlatform on Windows with MSMQ feature enabled; monitor ERROR logs for non-empty-queue failures |

---

# 8. Inherited AbstractListener options

Standard AbstractListener base configuration (trigger-only, CLI, restart, FIFO, throttling, inactivity, scheduling).

---

# 9. Source index

| Topic | Path |
|-------|------|
| MSMQListener | `com/pilotfish/eip/modules/messaging/MSMQListener.java` |
| ionic.Msmq.Queue | External MSMQ bridge library |

*Deep-dive documentation from WAR decompile — MSMQ — 26R1.11 — August 2026.*

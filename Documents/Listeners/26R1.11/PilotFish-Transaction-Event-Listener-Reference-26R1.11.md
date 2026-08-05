---
title: "PilotFish Transaction Event Listener -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This listener is an **activity tap** on the integration platform. While your other routes run, the engine publishes lifecycle events (transaction start/end, stage begin/end, forks, errors). This listener filters those events and starts its own route transactions carrying an XML snapshot of each matching event — ideal for monitoring, auditing, or alerting.

![At a glance (plain English)](../../_shared/overview-images/overview-transaction-event-listener.png){ width=95% }

- **Subscribes** to platform transaction events (global listener registration).
- **Filters** by event type and stage kind with per-flag toggles.
- **Queues** events in memory or on disk, then dequeues sequentially.
- **Dispatches** JAXB-marshalled `TransactionLog` XML to the route.

\newpage

# Purpose

Deep dive into the **Transaction Event Listener** in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-core-1.0.3.jar` |
| Implementation class | `com.pilotfish.eip.modules.internal.TransactionEventListener` |
| Listener type string | `Transaction Event Listener` |
| Description | `Activates on transaction events` |
| Help ID | `console.listener.transactionEventListener` |
| Category | PILOT_FISH |
| Capabilities | `txnEventListenerStatus` — REST/status introspection |

---

# 1. High-level behavior

1. **`initializeListener`:** capture `NTMServerTransactionFramework` from `ServerCore`.
2. **`startListening`:** `super.startListening()` + `ntmFramework.addTransactionListener(this)`.
3. **`stopListening`:** `super.stopListening()` + `ntmFramework.removeTransactionListener(this)`.
4. **`engageListener`:**
   - Require `ServerCore` started; ensure transaction event directory exists.
   - Create queue: **Memory** (`TransactionLogMemoryQueue`) or **File** (`TransactionLogFileQueue` under event dir).
   - Schedule `doListening` once immediately on single-thread executor.
5. **`transactionEvent(TransactionEvent event)`:** `TransactionLogConfigUtil.enqueueTransactionEvent(event, eventQueue)` — called by framework for all platform events.
6. **`doListening` loop** while `isListening()`:
   - `eventQueue.dequeue()` (blocking).
   - Map metadata to `EventType` + `StageType`.
   - If both pass filters → `notifyListeners(marshallLog(log, false), empty attributes)`.
7. **`dispatchListeners` override:** calls `loadTransactionAttributes` then forwards to registered route listeners (standard data path).

```text
Any route txn -> framework TransactionEvent -> transactionEvent() -> queue
Background doListening -> dequeue -> filter -> notifyListeners(TransactionLog XML)
```

---

# 2. Configuration reference

Descriptor uses `new ConfigurationDescriptor(true)` — module-specific only (no `super.getConfigurationDescriptor()`).

## 2.1 Event filters (tab: EVENT) — all Boolean, default **true**

| Label | Tag | EventType enum |
|-------|-----|----------------|
| Transaction Begin | `ListenOnTransactionBegin` | TransactionBegin |
| Transaction End | `ListenOnTransactionEnd` | TransactionEnd |
| Stage Begin | `ListenOnStageBegin` | StageBegin |
| Stage End | `ListenOnStageEnd` | StageEnd |
| Stage Error | `ListenOnStageError` | StageError |
| Transaction Fork | `ListenOnTransactionFork` | TransactionFork |
| Transaction Join | `ListenOnTransactionJoin` | TransactionJoin |
| Transaction Lost | `ListenOnTransactionLost` | TransactionLost |
| Originating Txn Complete | `ListenOnOriginComplete` | OriginatingTransactionComplete |
| Route Txn Complete | `ListenOnRouteComplete` | RouteTransactionComplete |

**Route Txn Complete nuance (tooltip):** Fired once after all route sub-transactions (forking, multiple transports) complete — distinct from Transaction End.

## 2.2 Stage filters (tab: Stage) — all Boolean, default **true**

| Label | Tag | StageType |
|-------|-----|-----------|
| Listener | `ListenerStage` | LISTENER |
| Processor | `ProcessorStage` | PROCESSOR (+ POSTPROCESSOR at runtime) |
| Xslt | `XsltStage` | XSLT |
| Transformation | `TransformationStage` | TRANSFORMATION |
| Joining | `JoiningStage` | JOINING |
| Routing | `RoutingStage` | ROUTING |
| Forking | `ForkingStage` | FORKING |
| Transport | `TransportStage` | TRANSPORT |
| Checkpoint | `CheckpointStage` | CHECKPOINT |

**Processor stage nuance:** `listeningForStageType` treats both `PROCESSOR` and `POSTPROCESSOR` as matching **Processor** flag.

## 2.3 Queue (tab: Queue)

| Label | Tag | Type | Default | Choices |
|-------|-----|------|---------|---------|
| Queue Type | `QueueType` | Multiple choice (required) | `File` | `File`, `Memory` |

**File queue path:** `{ServerCore.transactionEventDirectory}/{routeURI}.{listenerName}.queue` with non-alphanumeric chars in URI sanitized via `replaceAll` (result not reassigned — see quirks).

**Memory queue:** `TransactionLogMemoryQueue(null)` — volatile; lost on restart.

---

# 3. Filtering algorithm

Both must pass:

```text
listeningForEventType(eventType from log metadata) == true
AND listeningForStageType(stageType from log metadata) == true
```

Unrecognized event types fall through to `return false` in `listeningForEventType`.

`isListeningFor(TransactionEvent)` private method exists but dequeue path uses log metadata directly (equivalent when metadata matches original event).

---

# 4. Output format

- Payload: JAXB `marshallLog(TransactionLog, includeXMLHeader=false)` bytes.
- Empty `TransactionAttributes` on notify — event context is inside XML body.
- Lazy `JAXBContext` per object class on first marshal.

---

# 5. Module capabilities

| Capability | ID | Returns |
|------------|-----|---------|
| Status | `txnEventListenerStatus` | `TransactionEventListenerStatusDTO` |

Status includes: name, route URI, listening flag, queued event count, `LocalAttribute` config string, nested DTOs mirroring event/stage filter flags.

**Note:** `LOCAL_ATTRIBUTE_TAG` (`LocalAttribute`) referenced in `getStatus()` but **not** added in `getConfigurationDescriptor()` in decompile — likely legacy or inherited elsewhere.

---

# 6. Inherited behavior

Does not expose base FIFO/throttling/inactivity in its descriptor. Still extends `AbstractListener` for engage/disengage and dispatch semantics.

---

# 7. Worked example

**Goal:** Alert when any transport stage errors anywhere on the server.

1. Transaction Event Listener route with:
   - **Stage Error** = true; all other event types false (or minimal set).
   - **Transport** stage = true; other stages false.
   - **Queue Type** = File (survive bursts).
2. Downstream processor parses `TransactionLog` XML and sends notification.

---

# 8. Known quirks

1. **Global listener** — receives events from **all routes** on the JVM, not scoped to one interface (filter in route logic if needed).
2. **Single consumer thread** — `doListening` dequeues serially; high event volume can backlog (`eventQueue.size()` in status).
3. **File queue filename sanitization** — `queueFileName.replaceAll(...)` result discarded; odd characters may remain in filename.
4. **`InterruptedException` swallowed** in dequeue loop (continues listening).
5. **Engage failures** logged but may leave listener without consumer thread if queue setup throws.
6. **Default all filters true** — very noisy unless trimmed.
7. **`LocalAttribute` in status** without visible config item in decompiled descriptor.

---

# 9. Operational recommendations

| Goal | Approach |
|------|----------|
| Reduce noise | Disable unused event and stage flags |
| Durability | File queue + monitor `queuedEvents` via capability |
| Transport-only errors | Stage Error + Transport stage only |
| Performance | Narrow filters before deployment; watch queue depth |

---

# 10. Source index

| Topic | Path |
|-------|------|
| TransactionEventListener | `com/pilotfish/eip/modules/internal/TransactionEventListener.java` |
| TransactionEvent / EventType | `com/pilotfish/eip/transact/` |
| TransactionLogConfigUtil | `com/pilotfish/eip/txlog/config/TransactionLogConfigUtil.java` |
| TransactionLogMemoryQueue / FileQueue | `com/pilotfish/eip/txlog/` |

*Deep-dive documentation from WAR decompile — 26R1.11 — August 2026.*

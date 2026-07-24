---
title: "PilotFish Orchestration Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "July 24, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Think of this as **checking a piece into a shared job folder**. Several routes can each contribute a part (for example "Order" and "Payment") under the same process ID. This processor parks the current transaction in that shared process and signals an event so another route (an Orchestration Listener) can continue when the needed pieces have arrived.

![At a glance (plain English)](../../_shared/overview-images/overview-orchestration-processor.png){ width=95% }

- **Joins** this transaction to a named process (or creates one).
- **Labels** its role with a Process Component name.
- **Announces** an Event Type that listeners can wait for.
- **Important:** after this step the current message stream is cleared on purpose--usually this is near the end of that route's work.

\newpage

# Purpose

This document is a **deep dive** into the **Process Orchestration** processor as shipped in **`eip.war.hs.26R1.11`**: how it attaches a transaction to a multi-route **process instance**, assigns a **component role**, optionally parks payload on disk vs memory, and notifies orchestration listeners via a named **event**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-core-1.0.3.jar` |
| Core JAR | `xcs-core-1.2.6.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.internal.OrchestrationProcessor` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../OrchestrationProcessor.java` |
| Module type string | `Process Orchestration` (shared with Orchestration Listener / Transport) |
| Description | `Marks a transaction as ready to participate as a component of a larger process orchestration in a given role.` |
| UI title | `Orchestration` |

**Related orchestration stack (same WAR):**

| Class | Role |
|-------|------|
| `OrchestrationProcessor` | Join current tx into a process + fire event (this doc) |
| `OrchestrationListener` | Wait for events; fire aggregated / continued transactions |
| `OrchestrationTransport` | Emit orchestration events from a transport stage |
| `ProcessOrchestrationManager` | Singleton registry of process instances + event listeners |
| `ProcessInstance` | In-memory process: component bags of stored transactions |
| `StoredTransactionData` | Persist tx stream/attrs to file cache or keep in memory |
| `ProcessEvent` | Event payload delivered to listeners |

> The **type string** `Process Orchestration` comes from `IOrchestrationModule.PROCESS_ORCHESTRATION_TYPE`. Listener, Processor, and Transport all share that type name; eiConsole distinguishes them by stage kind.

---

# 1. Conceptual model

Process orchestration correlates **multiple transactions** (often from different routes) into one logical **process instance**, keyed by an ID. Each participating transaction plays a **component** role (a string name). When enough components arrive (or other firing rules match), an **Orchestration Listener** watching the same **event type** creates follow-on work.

```text
Route A (or any stage)                  Orchestration Listener (other route)
  ... stages ...                          listens for Event Type = X
  Orchestration Processor -------------> ProcessOrchestrationManager.notifyProcessListeners
       | join component "Order"                    |
       | fire Event Type X                         v
       |                                           evaluate firing conditions
       v                                           emit new / continued txs
  returns TransactionData with dataStream = null
```

This processor is the **producer / joiner** side: it does not wait; it registers and notifies.

---

# 2. High-level behavior (`processData`)

From decompiled / source `OrchestrationProcessor.processData`:

1. Resolve **Process Instance**:
   - If **Process Instance** config is non-blank after trim -> `ProcessInstance.getInstance(processId)` (creates if missing).
   - Else -> `ProcessOrchestrationManager.getOrCreateProcessInstance(data)` (uses existing association or attribute `com.pilotfish.eip.process.ProcessInstanceId`, else allocates `AnonymousProcess_{n}`).
2. Build **cloned** `TransactionData`:
   - Attributes: `data.getAttributes().cloneAllForResponse()`
   - Stream: moved from original -> clone (`clonedTransaction.setDataStream(data.getDataStream())`)
   - Original: `data.setDataStream(null)`
3. `processInstance.joinToProcess(componentId, clonedTransaction, storeInMemory)`.
4. Construct `ProcessEvent(eventType, clonedTransaction, processInstance, thisModule)`.
5. `ProcessOrchestrationManager.getInstance().notifyProcessListeners(event)` -- each matching listener runs on a **new thread** (`NTMThreadFactory`).
6. **Return the original `data`** (now with **null data stream**).

**Critical downstream nuance:** After this processor, stages later in the *same* route see a transaction whose stream was cleared. Design the route accordingly (end after this processor, or restore data if needed).

---

# 3. Configuration reference

Items from `OrchestrationProcessor.getConfigurationDescriptor()` (plus `AbstractProcessor` super).

## 3.1 Event Type

| Property | Value |
|----------|-------|
| **UI label** | Event Type |
| **Tag** | `EventType` |
| **Type** | String (required) |
| **Default** | `TransactionReceived` |
| **Tooltip** | The orchestration event name that will be passed to the components monitoring changes to this process |

**Nuances:**

- Must match the **Event Type** configured on Orchestration Listeners that should wake up.
- Default `TransactionReceived` is a conventional name, not a reserved engine constant -- any string works if listeners agree.
- Orchestration Listener UI can also pick from events discovered on Orchestration Transports (`OrchestrationEvents`); the processor uses a free-text field.

## 3.2 Store transaction in memory

| Property | Value |
|----------|-------|
| **UI label** | Store transaction in memory |
| **Tag** | `StoreTransactionsInMemory` |
| **Type** | Boolean |
| **Default** | `false` |
| **Tooltip** | If selected, queue of the waiting transactions will be stored in memory, not on the hard drive |

**Nuances (via `StoredTransactionData`):**

| Flag | Behavior |
|------|----------|
| **false** (default) | Payload copied into an EIP **file cache**; serializable attributes and `InputStream` attributes also spilled to file caches |
| **true** | Keeps the live `TransactionData` in memory without file spill in the constructor path |

- File mode avoids holding large payloads only in heap while waiting for sibling components, at the cost of disk I/O.
- Non-serializable, non-stream attribute values are **skipped** when spilling to disk (not stored in the attribute cache map).
- Restore later uses `StoredTransactionData.restoreTransactionData()`.

## 3.3 Process Instance

| Property | Value |
|----------|-------|
| **UI label** | Process Instance |
| **Tag** | `ProcessInstanceID` |
| **Type** | String (optional) |
| **Default** | `""` |
| **Tooltip** | ID to correlate this transaction with other orchestration components. If blank, the process previously associated with the transaction will be used |

**Resolution algorithm:**

1. Non-empty configured ID -> `ProcessInstance.getInstance(id)` (singleton map per ID; creates new instance if absent).
2. Blank -> manager `getOrCreateProcessInstance(data)`:
   - Prefer weak map association for this `TransactionData`
   - Else attribute `com.pilotfish.eip.process.ProcessInstanceId`
   - Else create `AnonymousProcess_{counter}` and register, setting that attribute

**Nuances:**

- Explicit IDs are how independent routes join the **same** process (e.g. shared order ID).
- `ProcessInstance` constructor throws if two constructions race the same ID incorrectly; `getInstance` is synchronized create-or-get.
- Attribute key for correlation: `ProcessOrchestrationManager.PROCESS_INSTANCE_ID` = `com.pilotfish.eip.process.ProcessInstanceId`.

## 3.4 Process Component

| Property | Value |
|----------|-------|
| **UI label** | Process Component |
| **Tag** | `ProcessComponentID` |
| **Type** | String (required) |
| **Default** | `""` |
| **Tooltip** | Identifier used to determine what role this transaction plays in the process |

**Nuances:**

- Component names are the roles Orchestration Listeners wait for (e.g. comma-separated **Process Component Names Required** on the listener).
- Multiple transactions can join under the **same** component key (stored in a collection / set per component).
- Value is read using the **cloned** transaction as context (`getStringValue(..., clonedTransaction)`), so expressions can see cloned attributes.

---

# 4. Inherited AbstractProcessor options

| Tag | Default | Tab |
|-----|---------|-----|
| `ExecuteProcessor` | `true` | Conditional execution |

When conditional execution is false, this processor is skipped (no join / no event).

---

# 5. `joinToProcess` details

`ProcessInstance.joinToProcess(componentKey, data, storeInMemory)`:

1. `ProcessOrchestrationManager.register(data, this)` -- weak association + sets `com.pilotfish.eip.process.ProcessInstanceId` on the (cloned) transaction attributes.
2. Ensure a collection exists for `componentKey`.
3. Add `new StoredTransactionData(data, storeInMemory)` to that collection.

Process instances also support queries used by listeners: `containsTransactionsForComponent`, `getComponentTransactions`, `getAllComponentTransactions` (stamps `process.{id}.component` on restored txs), `restoreTransaction`, `terminate`.

---

# 6. Event notification

`ProcessOrchestrationManager.notifyProcessListeners(event)`:

1. Look up listeners registered for `event.getType()` (exact string match on Event Type).
2. For **each** listener, start a dedicated thread named like `Process Orchestration Manager event processing thread` via `NTMThreadFactory`.
3. Thread calls `listener.onProcessEvent(event)`.

**Nuances:**

- Notification is **asynchronous** relative to the processor thread; `processData` does not wait for listener completion.
- No listeners registered for that event type -> silent no-op (join still happened).
- Listener registration occurs when an Orchestration Listener starts (`registerListener(eventType, this)`).

---

# 7. Ecosystem: how this fits with Listener / Transport

| Module | Stage | Role |
|--------|-------|------|
| **Orchestration Processor** | Processor | Join + notify (this document) |
| **Orchestration Transport** | Transport | Typically ends a route by signaling an event (produces event types listed in `OrchestrationEvents`) |
| **Orchestration Listener** | Listener | Subscribes to an event; evaluates required components / counts / conditions; creates aggregate or continued transactions; timeouts |

Documenting the Listener/Transport in full is out of scope here, but configuring the Processor without a matching Listener Event Type usually means joined transactions sit in the process instance until something else consumes them (or the process is terminated / times out via a listener).

---

# 8. Worked examples

## 8.1 Correlate two inbound routes by business key

**Route Orders** ends (or mid-flow) with Orchestration Processor:

- Process Instance = `${OrderId}` (expression resolving to business id)
- Process Component = `Order`
- Event Type = `PairReady`
- Store in memory = false (large payloads)

**Route Payments** similarly:

- Process Instance = same `${OrderId}`
- Process Component = `Payment`
- Event Type = `PairReady`

**Orchestration Listener** on a third route:

- Event Type = `PairReady`
- Process Component Names Required = `Order,Payment`
- Action = Aggregate Transactions (typical)

When both components have joined, the listener fires.

## 8.2 Anonymous process within one route chain

Leave Process Instance blank so the manager allocates / reuses `AnonymousProcess_*` via the transaction association. Useful for multi-stage correlation inside related callouts without inventing an ID -- still requires agreed Event Type + Component names.

## 8.3 Same route after the processor

If later stages need the payload, **do not** assume the stream is intact -- it was moved to the orchestration clone and the returned `TransactionData` has `dataStream == null`. Prefer ending the route at this processor or explicitly restoring from elsewhere.

---

# 9. Known quirks and caveats

1. **Returned transaction stream is null** after successful processing -- easy to misconfigure routes.
2. **Shared type name** `Process Orchestration` across Listener/Processor/Transport -- filter by module class when automating docs or licenses.
3. **Async notify** -- race between join visibility and listener evaluation is generally OK because join completes before notify is invoked, but listener work is concurrent afterward.
4. **File vs memory storage** -- default file spill; non-serializable attributes may not round-trip from disk storage.
5. **Blank Process Component** is marked required in the descriptor but still a string default `""` -- empty component keys collapse unrelated txs into one bag; always set a meaningful name.
6. **ProcessInstance ID uniqueness** -- creating two instances with the same ID throws `IllegalStateException`; use `getInstance` path (as the processor does).
7. **WeakHashMap** association from `TransactionData` to process can drop if the original tx object is GC'd; the attribute `com.pilotfish.eip.process.ProcessInstanceId` is the durable correlation on the cloned/stored side.
8. Descriptor title is `Orchestration`; help for the *listener* uses `console.listener.process_orchestration` -- processor help ID is not set in this class.

---

# 10. Operational recommendations

| Goal | Guidance |
|------|----------|
| Cross-route correlation | Set explicit Process Instance to a stable business key |
| Large waiting payloads | Keep Store in memory = false |
| Small / short waits | Memory mode may be simpler |
| Reliable wake-ups | Match Event Type exactly on Processor and Listener |
| Component contracts | Document required component name strings alongside listener firing conditions |
| Route design | Treat Orchestration Processor as a terminal (or near-terminal) stage for that transaction's stream |

---

# 11. Source index (this WAR)

| Topic | Path under `war-pipeline/decompiled/eip-26R1.11/` |
|-------|------|
| Orchestration Processor | `com/pilotfish/eip/modules/internal/OrchestrationProcessor.java` |
| Orchestration Listener | `com/pilotfish/eip/modules/internal/OrchestrationListener.java` |
| Orchestration Transport | `com/pilotfish/eip/modules/internal/OrchestrationTransport.java` |
| ProcessOrchestrationManager | `com/pilotfish/eip/process/ProcessOrchestrationManager.java` |
| ProcessInstance | `com/pilotfish/eip/process/ProcessInstance.java` |
| StoredTransactionData | `com/pilotfish/eip/process/StoredTransactionData.java` |
| Type constant | `com/pilotfish/eip/extend/IOrchestrationModule.java` |

---

# 12. Pipeline provenance

```text
PilotFish WARs/eip.war.hs.26R1.11
  -> xcs-modules-core-1.0.3.jar (+ xcs-core)
  -> CFR decompile
  -> Documents/Processors/26R1.11/PilotFish-Orchestration-Processor-Reference-26R1.11.(md|pdf)
```

*Deep-dive documentation from WAR decompile -- Orchestration Processor -- 26R1.11 -- July 2026.*

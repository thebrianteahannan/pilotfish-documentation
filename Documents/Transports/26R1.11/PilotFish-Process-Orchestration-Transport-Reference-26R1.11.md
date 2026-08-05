---
title: "PilotFish Process Orchestration Transport -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

At the **end of a route**, this transport **checks the current message into a shared multi-route job** and announces an event so another route’s Orchestration Listener can continue when enough pieces have arrived. It is the transport-stage twin of the Orchestration Processor.

![At a glance (plain English)](../../_shared/overview-images/overview-process-orchestration-transport.png){ width=95% }

- **Joins** this transaction to a process instance (named or auto-created).
- **Labels** its role with a Process Component name.
- **Announces** an Event Type that Orchestration Listeners can wait for.
- **Moves** the payload into the process bag — the original stream is cleared after join.

\newpage

# Purpose

This document is a **deep dive** into the **Process Orchestration** transport as shipped in **`eip.war.hs.26R1.11`**: file-cache staging, process join, event notification, and how it differs from the Orchestration Processor / Listener.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-core-1.0.3.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.internal.OrchestrationTransport` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../OrchestrationTransport.java` |
| Transport type string | `Process Orchestration` |
| Description | `Marks a transaction as ready to participate as a component of a larger process orchestration in a given role.` |
| Help ID | `console.transport.process_orchestration` |
| UI title | `Orchestration` |
| Category | `PILOT_FISH` |

**Related orchestration stack:**

| Class | Stage | Role |
|-------|-------|------|
| `OrchestrationProcessor` | Processor | Join + notify mid-route |
| `OrchestrationTransport` | Transport | Join + notify at transport stage (this doc) |
| `OrchestrationListener` | Listener | Subscribe to events and fire follow-on txs |
| `ProcessOrchestrationManager` | Core | Registry + async notify |
| `ProcessInstance` | Core | Component bags of stored transactions |

Listener, Processor, and Transport share type string `Process Orchestration`; eiConsole distinguishes them by stage kind.

> Derived from WAR bytecode (CFR). Narrative follows executable logic in `sendData` / `executeTransport`.

---

# 1. Conceptual model

Process orchestration correlates transactions from different routes into one **process instance**. Each participant plays a **component** role. This transport is a **producer**: it does not wait for other components; it registers, notifies, and finishes the transport.

```text
Route A (transport stage)
        |
        v
 Copy stream into file cache (OrchestrationTransport.sendData)
        |
        v
 Resolve ProcessInstance (config ID or getOrCreate)
        |
        v
 Clone attrs + move stream into cloned TransactionData
 Original dataStream = null
        |
        v
 joinToProcess(ProcessComponentID, clone, storeInMemory)
        |
        v
 ProcessEvent(EventType, clone, process, thisModule)
        |
        v
 ProcessOrchestrationManager.notifyProcessListeners(event)
        |
        v
 Orchestration Listener(s) on other routes (async threads)
```

---

# 2. High-level behavior

## 2.1 Custom `sendData` (overrides AbstractTransport)

Unlike the default `AbstractTransport.sendData`, this class:

1. Reads `data.getDataStream()`.
2. `checkRequiredData(data)`.
3. Copies stream into **file cache**: `EIPCacheManager.getInstance().getFileCache()` via `DataUtil.copyAndClose`.
4. Rebinds `data.setDataStream(cache.getInputStream())`.
5. Calls `executeTransport(data)`.
6. On any `Throwable`: `setTransactionStateError()` + `EIPException("Error executing transport", e)`.
7. On success: `setTransactionStateComplete()`.

**Nuance:** Staging always uses the **file** cache before join, regardless of **Store transaction in memory**. The boolean only affects how `joinToProcess` stores the cloned transaction in the process bag.

## 2.2 `executeTransport`

1. Read **Process Instance** (`ProcessInstanceID`) via manager (tokens / attributes supported).
2. If non-blank after trim → `ProcessInstance.getInstance(processId)`.
3. Else → `ProcessOrchestrationManager.getInstance().getOrCreateProcessInstance(data)`.
4. Build clone:
   - Attributes: `data.getAttributes().cloneAllForResponse()`
   - Stream: moved from original onto clone
   - Original: `data.setDataStream(null)`
5. `processInstance.joinToProcess(ProcessComponentID, clonedTransaction, StoreTransactionsInMemory)`.
6. Build `ProcessEvent(EventType, clonedTransaction, processInstance, this)`.
7. `notifyProcessListeners(event)`.

No attributes are written by the transport itself; process metadata lives on the process instance / manager.

---

# 3. Configuration reference

## 3.1 Module-specific options

Descriptor title: **Orchestration**. Immediate-save descriptor (`ConfigurationDescriptor(true)`).

| UI label | Tag | Type | Default | Required | Nuances |
|----------|-----|------|---------|----------|---------|
| Event Type | `EventType` | String | `TransactionReceived` | Yes | Must match Orchestration Listener **Event Type** exactly |
| Store transaction in memory | `StoreTransactionsInMemory` | Boolean | `false` | No | If true, waiting component txs stay in memory; else on hard drive (per join API) |
| Process Instance | `ProcessInstanceID` | String | `""` | No | Blank → manager associates/creates from transaction |
| Process Component | `ProcessComponentID` | String | `""` | Yes | Role name used by listener firing rules |

### Tooltip notes (from descriptor)

- **Event Type:** “The orchestration event name that will be passed to the components monitoring changes to this process.”
- **Process Instance:** “The ID to use to correlate this transaction with other components… If blank, the process previously associated with the transaction will be used.”
- **Process Component:** “The identifier used to determine what role this transaction plays in the process.”

## 3.2 Inherited AbstractTransport

| Behavior | Detail |
|----------|--------|
| Module type | `ModuleType.TRANSPORT` |
| `supportsBatchSynchronization()` | `false` |
| Parent | `RoutingTarget` via `setParent` / `getParent` |
| Default `sendData` | **Not used** — subclass overrides with file-cache staging |
| Completion | Success → Complete; failure → Error + EIPException |

`AbstractTransport` contributes **no** UI configuration items. Completeness uses standard `checkRequiredData` against required descriptor fields.

---

# 4. Transaction attributes

## 4.1 Consumed / correlated (indirect)

| Key / mechanism | Usage |
|-----------------|-------|
| Process association on tx / attributes | Used by `getOrCreateProcessInstance` when **Process Instance** blank |
| Config tokens on all four fields | Resolved via `ConfigurationManager` against `TransactionData` |

## 4.2 Written

None registered by `OrchestrationTransport`. Downstream Orchestration Listeners create new transactions with cloned/merged attributes.

---

# 5. Worked example — Order + Payment join at transport

**Route OrderOut** transport config:

- Event Type: `PartsReady`
- Process Component: `Order`
- Process Instance: `{TrAttr OrderId}` (example token)
- Store in memory: `false`

**Route PaymentOut** transport config:

- Event Type: `PartsReady`
- Process Component: `Payment`
- Process Instance: same OrderId token

**Route Aggregator** Orchestration Listener:

- Event Type: `PartsReady`
- Required components: `Order,Payment`
- Action: Aggregate Transactions

Behavior:

1. Whichever route finishes first joins its component and notifies; listener does not fire yet.
2. When the second component arrives, listener OR-conditions match and emit aggregated `<XCSData>`.
3. Each producer route’s transport ends with a null/cleared original stream after join.

---

# 6. Known quirks and caveats

1. **Stream cleared** — Original `TransactionData` stream is set to `null` after move to clone; no further transport work on that payload.
2. **Always file-cache first** — Even when Store-in-memory is true for the process bag, `sendData` copies through file cache before `executeTransport`.
3. **Same type string as Processor/Listener** — Selection depends on module stage (Transport vs Processor vs Listener).
4. **Async notify** — Listeners run on manager threads; transport returns without waiting for aggregation.
5. **Throwable catch** — Broader than AbstractTransport’s `Exception` catch; any `Throwable` fails the transport.
6. **No descriptor inheritance** — Does not merge AbstractTransport base panels (there are none); only orchestration fields appear.

---

# 7. Operational recommendations

| Goal | Guidance |
|------|----------|
| Pair with consumer | Configure Orchestration Listener with identical Event Type |
| Stable correlation | Set **Process Instance** explicitly (attribute/token), avoid anonymous IDs when ops need traceability |
| Large payloads | Prefer Store in memory = false so waiting components land on disk |
| End of route | Place this as the final transport; following stages would see empty stream |
| Documentation cross-ref | See Process Orchestration Listener + Orchestration Processor docs in this WAR |

---

# 8. Source index (this WAR)

| Topic | Path under `war-pipeline/decompiled/eip-26R1.11/` |
|-------|---------------------------------------------------|
| Process Orchestration transport | `com/pilotfish/eip/modules/internal/OrchestrationTransport.java` |
| Abstract transport base | `com/pilotfish/eip/extend/AbstractTransport.java` |
| Orchestration manager / instance | `com/pilotfish/eip/process/` (related) |
| Module JAR | `war-pipeline/jars/eip-26R1.11/xcs-modules-core-1.0.3.jar` |

---

# 9. Pipeline provenance

```text
PilotFish WARs/eip.war.hs.26R1.11
  -> xcs-modules-core-1.0.3.jar
  -> CFR decompile
  -> Documents/Transports/26R1.11/PilotFish-Process-Orchestration-Transport-Reference-26R1.11.(md|pdf)
```

*Deep-dive documentation from WAR decompile -- Process Orchestration Transport -- 26R1.11 -- August 2026.*

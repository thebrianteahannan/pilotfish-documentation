---
title: "PilotFish Process Orchestration Listener -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This is the **waiting room** side of multi-route coordination. When another route's Orchestration Processor (or Transport) announces an event, this listener decides whether enough pieces have arrived — then starts new work on *this* route, either by merging payloads or continuing individual transactions.

![At a glance (plain English)](../../_shared/overview-images/overview-process-orchestration-listener.png){ width=95% }

- **Listens** for a named orchestration **Event Type** (must match producers).
- **Evaluates** firing rules: required component names, transaction count, optional condition string.
- **Creates** aggregate XML, individual continuations, or restores the triggering transaction.
- **Stage:** Listener — **not** the Orchestration Processor (which joins and notifies).

\newpage

# Purpose

Deep dive into the **Process Orchestration** **Listener** in **`eip.war.hs.26R1.11`**. Compare with the Orchestration **Processor** doc at `Documents/Processors/26R1.11/PilotFish-Orchestration-Processor-Reference-26R1.11.md`.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-core-1.0.3.jar` |
| Implementation class | `com.pilotfish.eip.modules.internal.OrchestrationListener` |
| Listener type string | `Process Orchestration` |
| Description | `Responds to Process Orchestration events created by other modules, such as the Orchestration Transport, and determines whether a new event should be fired.` |
| Help ID | `console.listener.process_orchestration` |
| UI title | `Orchestration` |
| Category | PILOT_FISH |

**Listener vs Processor (same type string):**

| Aspect | Orchestration **Processor** | Orchestration **Listener** (this doc) |
|--------|----------------------------|---------------------------------------|
| Stage | Processor | Listener |
| Role | Join tx into process + **notify** listeners | **Subscribe** to events + **fire** route txs |
| Waits? | No — returns immediately | Evaluates conditions when events arrive |
| Payload | Clears original stream after join | Builds aggregate XML or restores stored txs |
| Registration | N/A | `ProcessOrchestrationManager.registerListener(eventType, this)` |

Both share type string `Process Orchestration` from `IOrchestrationModule.PROCESS_ORCHESTRATION_TYPE`.

**Related stack:**

| Class | Role |
|-------|------|
| `OrchestrationProcessor` | Producer — join + notify |
| `OrchestrationTransport` | Producer — event from transport stage |
| `OrchestrationListener` | Consumer — this document |
| `ProcessOrchestrationManager` | Registry + async notify |
| `ProcessInstance` | In-memory component bags |

---

# 1. High-level behavior

1. **`startListening`:**
   - `enabled = true`.
   - `ProcessOrchestrationManager.registerListener(EventType config, this)`.
   - Start background thread `"Orchestration Listener Check Timeouts Thread"` running `checkTimeouts()` loop.
2. **`stopListening`:** `enabled = false` only — **does not unregister** from manager or stop timeout thread via flag alone (`setCheckingTimeouts` is never called from stop).
3. **`onProcessEvent(ProcessEvent evt)`** (called async from manager on dedicated threads):
   - Ignore if process inactive/terminated.
   - Build temporary `TransactionData` merging source attributes + process-level attributes.
   - Register/update timeout handler for process ID.
   - Evaluate firing conditions (OR logic — see §4).
   - If fire: `fireTransactions(evt, action, componentList)`.
   - Optionally terminate process per **Remove Process Instance** setting.
4. **`triggerInternal`:** removes `com.pilotfish.eip.OriginatingTransactionID`, dispatches on new thread `"Orchestration Listener dispatching thread"`.

```text
Orchestration Processor/Transport -> notifyProcessListeners(event)
  -> OrchestrationListener.onProcessEvent
       -> evaluate firing (OR)
       -> fireTransactions -> triggerInternal -> dispatchListeners
```

---

# 2. Configuration reference

Descriptor built in `getConfigurationDescriptor()` — **does not** call `super.getConfigurationDescriptor()`; only orchestration-specific items appear in this module's panel (no inherited throttling/FIFO in descriptor).

## 2.1 Event selection

| Label | Tag | Type | Default | Tab |
|-------|-----|------|---------|-----|
| Select from existing event types | `EventTypeExists` | Orchestration picker | `Input Manually` | Basic |
| Event Type | `EventType` | String (required) | `TransactionReceived` | Basic |

**Nuances:**

- `OrchestrationSelectionConfigurationItem` links picker to **Event Type** field; manual entry shown when `Input Manually` selected.
- Must match **Event Type** on Orchestration Processor / Transport exactly.
- Default `TransactionReceived` is conventional, not reserved.

## 2.2 Firing conditions (tab: FIRING_CONDITIONS)

| Label | Tag | Type | Default | Tooltip summary |
|-------|-----|------|---------|-----------------|
| Process Component Names Required | `RequiredProcessComponents` | String | `""` | Comma-separated component keys that must exist on the process |
| Transaction Count Required | `RequiredTransactionCount` | String | `""` | Count before firing (descriptor mentions OGNL; see quirks) |
| Conditional Statement | `RequiredConditionalEvaluation` | String | `""` | Must evaluate to TRUE to fire (descriptor; see quirks) |

**Firing algorithm (OR):**

```text
bCond = (conditional string is literal "true" via Boolean.valueOf)
bCond = bCond OR (registered tx count == parsed integer count)
bCond = bCond OR (all comma-separated required components present)
if bCond -> fireTransactions
```

Empty/unset condition fields contribute false for that branch; multiple set fields **OR** together.

## 2.3 Action (tab: ACTION)

| Label | Tag | Choices | Default |
|-------|-----|---------|---------|
| Type of Transaction to Create | `ActionType` | See below | `Aggregate Transactions` |
| Remove Process Instance | `RemoveProcessInstanceWhen` | Always / When Transactions Fired / Never | `When Transactions Fired` |

**ActionType choices (`actionType_TAG`):**

| Choice | Behavior |
|--------|----------|
| Aggregate Transactions | Merge selected component streams into one `<XCSData>` with `<ProcessComponent name="...">` wrappers |
| Continue Individual Transactions | Dispatch each selected component stream separately |
| Continue Triggering Transaction | Restore triggering tx by ID via `restoreTransaction` |
| Create New Transaction Shell | Fire one transaction with empty aggregate shell (no component body merge) |

**Remove Process Instance:**

| Choice | Cleanup |
|--------|---------|
| Always | Terminate process after every event handling |
| When Transactions Fired | Terminate only if firing conditions matched (`bCond` true) |
| Never | Keep process instance |

## 2.4 Timeouts (tab: TIMEOUTS)

| Label | Tag | Type | Default |
|-------|-----|------|---------|
| Timeout Interval | `TimeoutInterval` | Integer (seconds) | `3600` |
| Remove Process | `RemoveProcessOnTimeout` | Boolean | true |
| Log Exception | `LogExceptionOnTimeout` | Boolean | true |
| Throw Exception | `ThrowExceptionOnTimeout` | Boolean | false |

Timeout handler refreshed on each event for that process ID. Background loop sleeps 1s, compares wall clock to deadline, then log/throw/terminate per flags.

## 2.5 Runtime-only: Components to fire

Code reads `ComponentsToFire` tag in `onProcessEvent`, but **no configuration item** adds this tag in the decompiled descriptor. When blank, aggregate/continue modes use **all** component transactions. If present (manual XML / legacy), comma-separated list limits which components are included.

---

# 3. `fireTransactions` algorithm

## 3.1 Aggregate / Continue Individual / New Shell

1. Resolve transaction list:
   - **New Shell:** empty list.
   - **ComponentsToFire** blank: `getAllComponentTransactions()`.
   - Else: tokenize comma list → `getComponentTransactions(key)` for each.
2. **Aggregate:** write to default cache:
   - Outer `<XCSData>`.
   - For each tx: `<ProcessComponent name="{process.{id}.component attr}">` + stream lines (strip first XML declaration line) + `</ProcessComponent>`.
   - Single `triggerInternal(aggregateStream, sourceAttributes.cloneAllForResponse())`.
3. **Continue Individual:** `triggerInternal` per component stream + cloned attributes.
4. **New Shell:** aggregate path with empty transaction list → minimal `<XCSData></XCSData>`.

## 3.2 Continue Triggering Transaction

`evt.getProcess().restoreTransaction(evt.getSource().getTransactionID())` — throws `EIPException` if restore fails.

---

# 4. Comparison with Orchestration Processor

| Step | Processor | Listener |
|------|-----------|----------|
| Join components | Yes (`joinToProcess`) | No |
| Fire `ProcessEvent` | Yes (`notifyProcessListeners`) | Receives event |
| Evaluate components/count | No | Yes |
| Emit route transactions | No | Yes (`dispatchListeners`) |
| Clear caller stream | Yes (original data stream nulled) | N/A |

Typical pattern: Route A/B end with **Processor** joining components → Route C **Listener** waits for same Event Type + required component names → aggregate action feeds downstream mapping.

---

# 5. Transaction attributes

- Dispatch uses cloned attributes from event **source** (aggregate) or restored component attrs.
- `triggerInternal` strips `com.pilotfish.eip.OriginatingTransactionID`.
- Aggregated streams embed component name via attribute `process.{processId}.component` set during `getAllComponentTransactions` / restore paths on `ProcessInstance`.

---

# 6. Worked example

**Three-route order fulfillment:**

1. **Orders route** — Orchestration Processor: Process Instance `${OrderId}`, Component `Order`, Event Type `ReadyToFulfill`.
2. **Payments route** — same Process Instance, Component `Payment`, Event Type `ReadyToFulfill`.
3. **Fulfillment route** — Orchestration **Listener**: Event Type `ReadyToFulfill`, Required Process Components `Order,Payment`, Action `Aggregate Transactions`, Remove Process Instance `When Transactions Fired`.

When both components joined, listener emits one XML transaction with both payloads wrapped in `<ProcessComponent>` elements.

---

# 7. Known quirks

1. **Conditional Statement** uses `Boolean.valueOf(conditional)` — only literal `"true"`/`"false"` strings work; **not** OGNL/expression evaluation despite tooltip.
2. **Transaction Count Required** uses `Float.parseFloat` + int cast — numeric literal only, not OGNL.
3. **Firing conditions are OR'd**, not AND — any one satisfied condition fires.
4. **`ComponentsToFire`** used at runtime but absent from UI descriptor in decompile.
5. **`stopListening`** sets `enabled=false` but does not unregister listener or call `setCheckingTimeouts(false)` — timeout thread may continue until route teardown.
6. **`enabled` gate** on `triggerInternal` — throws if listener stopped mid-flight.
7. **Shared type name** with Processor/Transport — filter by stage in automation.

---

# 8. Operational recommendations

| Goal | Guidance |
|------|----------|
| Match producers | Event Type string identical on Processor/Transport and Listener |
| Component contract | Document `RequiredProcessComponents` names matching Processor **Process Component** values |
| Aggregate mapping | Expect `<ProcessComponent name="...">` XML structure downstream |
| Timeout safety | Set **Timeout Interval** for long waits; enable log/throw as needed |
| Process cleanup | Use **When Transactions Fired** or **Always** to avoid memory leaks |
| Cross-reference | See Orchestration Processor doc for join/storage semantics |

---

# 9. Source index

| Topic | Path |
|-------|------|
| OrchestrationListener | `com/pilotfish/eip/modules/internal/OrchestrationListener.java` |
| OrchestrationProcessor | `com/pilotfish/eip/modules/internal/OrchestrationProcessor.java` |
| ProcessOrchestrationManager | `com/pilotfish/eip/process/ProcessOrchestrationManager.java` |
| ProcessInstance | `com/pilotfish/eip/process/ProcessInstance.java` |
| IOrchestrationModule | `com/pilotfish/eip/extend/IOrchestrationModule.java` |

*Deep-dive documentation from WAR decompile — Orchestration Listener — 26R1.11 — August 2026.*

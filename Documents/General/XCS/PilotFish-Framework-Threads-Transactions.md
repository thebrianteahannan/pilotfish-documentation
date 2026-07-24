---
title: "PilotFish Framework -- Threads, Transactions, TransactionData, and TransactionAttributes"
author: "Derived from PilotFish XCS source"
date: "July 24, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This document explains how PilotFish moves work through an interface. A **listener** brings work in; that work becomes a **transaction** (the message plus useful labels called attributes); **thread pools** run each stage of the route so many transactions can be in flight safely.

![At a glance (plain English)](../../_shared/overview-images/overview-framework.png){ width=95% }

- **Transactions** = one unit of work traveling through your route.
- **Transaction data** = the message payload (stream).
- **Attributes** = named labels that travel with the message.
- **Threads / pools** = how stages actually execute concurrently.

\newpage

# Purpose

This document explains how the PilotFish / eiPlatform runtime moves work through routes: **threads and thread pools**, **transactions**, **TransactionData**, and **TransactionAttributes**. It is derived from the XCS codebase (`com.pilotfish.eip`), primarily the Native Transaction Manager (NTM) path used in production.

**Primary packages / classes:**

| Topic | Location |
|-------|----------|
| Stage execution (sync walker) | `com.pilotfish.eip.transact.Transaction` |
| Production framework | `com.pilotfish.eip.server.ntm.NTMServerTransactionFramework` |
| Thread pools | `com.pilotfish.eip.server.ntm.pool.NTMThreadPool` |
| Stage tasks | `com.pilotfish.eip.server.ntm.transact.StageTransactionRunner` |
| Payload envelope | `com.pilotfish.eip.TransactionData` |
| Metadata bag | `com.pilotfish.eip.TransactionAttributes` |

---

# 1. Architecture overview

An interface (route) is a **graph of stages**: Listener -> (optional Format / Processors / Transformations) -> Transport, with optional forks, joins, and callouts to other routes.

Work is modeled as a **transaction**: a unit of work identified by IDs, carrying a **data stream** (the payload) and a bag of **attributes** (metadata that travels with the payload without altering it).

In production, the **NTM (Native Transaction Manager)** path is authoritative:

| Layer | Role |
|-------|------|
| **Listener thread** | I/O, polling, protocol callbacks; builds attributes and hands off a stream |
| **`NTMTransactionManager`** | Implements `DataEventListener`; creates `TransactionData` and calls `startTransaction` |
| **`NTMServerTransactionFramework`** | Owns live transactions, pools, stage scheduling, fork/join, TTL, events |
| **`NTMThreadPool` + `StageTransactionRunner`** | Executes **one stage** per pool task on a worker thread |
| **`Transaction` (transact package)** | Synchronous, single-threaded stage walker used for testing / non-NTM; same stage API, no pools |

---

# 2. Threads and thread pools

## 2.1 Mental model

There are **two distinct threading concerns**:

1. **Listener concurrency** -- how the listener acquires data (its own timer/executor, socket accept threads, throttling pool).
2. **Stage concurrency** -- how stages of a route execute after a transaction is started (NTM thread pools).

A listener typically does *not* run processors and transports on its own thread. It notifies the framework; a **pool worker** runs each stage via `StageTransactionRunner`.

```
Listener thread
  -> notifyListeners / dispatchListeners / dispatchForSynchronousResponse
    -> NTMTransactionManager.dataReceived
      -> NTMServerTransactionFramework.startTransaction
        -> findThreadPoolForStage
          -> StageTransactionRunner on NTMThreadPool worker
            -> next stage (another pool submission) … -> TransactionEnd
```

## 2.2 `NTMThreadPool`

**Class:** `com.pilotfish.eip.server.ntm.pool.NTMThreadPool`  
Extends `java.util.concurrent.ThreadPoolExecutor`. Bound to a **`Route`** and registered under a **`PoolStageConfiguration`**.

### Sizing and queue

| Parameter | Typical source |
|-----------|----------------|
| Core pool size | `PoolConfiguration.getBaseThreadCount()` or EIP stage/route defaults |
| Max pool size | `PoolConfiguration.getMaxThreadCount()` |
| Keep-alive | `PoolConfiguration.getIdleTimeout()` (seconds) |
| Allow core timeout | `EIPSettings.getAllowCoreTimeout()` |
| Queue | From `queueSize` (see below) |

**Queue creation** (`createNewThreadPoolQueue`):

| `queueSize` | Implementation | Effect |
|-------------|----------------|--------|
| `0` | `SynchronousQueue` | No buffering; a free worker must take the task immediately (or submitter blocks -- see rejection handler) |
| `> 0` | `ArrayBlockingQueue(queueSize)` | Bounded buffer |
| `< 0` | Custom `LinkedTransferQueue` (`offer` -> `tryTransfer`) | Unbounded-style handoff |

### Rejection handler (important nuance)

On reject, the handler calls **`executor.getQueue().put(r)`** instead of aborting. With a full bounded queue and max threads in use, this **blocks the submitting thread** until capacity exists. That is intentional **back-pressure** into whoever called `execute` (often the previous stage's completion path or the listener handoff).

### Lifecycle hooks

- **`beforeExecute`:** For `StageTransactionRunner`, calls `initializeStartTime()`; sets **`NTMRouteThreadLocal.setRoute(route)`**; tracks the runner in `activeTasks`.
- **`afterExecute`:** Removes the runner; may log pool depth (`Threads: active / max`, `Queue: size / capacity`). Route ThreadLocal is **not** cleared here -- the next task on the same worker overwrites it.

### Pause and resume

| API | Behavior |
|-----|----------|
| `pause()` | New work is diverted to `pausedTasks` (except a one-off `singleResumedRunner`) |
| While paused | Optional spill of payload to `{transactionID}.tpstx` under the temporary tx directory when `isSaveDataToFileOnPoolPause` is enabled |
| `resume()` | Reloads from file if needed, re-executes all paused runners, clears pause |
| `resumeTaskByTransactionID` | Resume a single paused transaction |
| `deletePausedTransaction` / `reOrderPausedTasks` / `setTransactionDataByID` | Admin/debug controls on paused work |

### Pool naming

Pools are named from `PoolConfiguration` / `PoolStageConfiguration` (e.g. `{stageInfo}_pool` or `{poolName}_{stageInfo}`). Logs include route URI and stage list on initialization.

### Terminated pool recovery

If `findThreadPoolForStage` finds a **terminated** pool, settings are cloned via `new NTMThreadPool(oldThreadPool)` and the pool is re-registered (PLIT-1341).

## 2.3 How a stage finds its pool

**`NTMServerTransactionFramework.findThreadPoolForStage(StageHandler)`:**

1. Lookup pool keyed by `PoolStageConfiguration(stage)`.
2. Fallback: "ANY" stage for that route.
3. If still missing, create a pool from **global EIP stage defaults** (base/max threads, idle timeout, queue size, expiration).

**Route initialization (`initThreadPoolsForRoute`):**

| Condition | Behavior |
|-----------|----------|
| No route pools, or route-specific pooling disabled | Either one **ANY** pool per route (`isPoolPerRoute`) **or** one pool per mapped stage plus an ANY catch-all |
| Route defines `List<PoolConfiguration>` | One pool per config; stage mappings point stages at that pool. `StageType.EVERY` acts as catch-all sizing for unmapped stages |

**`PoolConfiguration` fields:** `name`, `baseThreadCount`, `maxThreadCount`, `idleTimeout`, `queueSize`, `expirationTimeout`, `stagesPoolConfig`.

## 2.4 `NTMThreadFactory`

**Class:** `com.pilotfish.eip.server.ntm.NTMThreadFactory` (enum singleton `INSTANCE`)

- Default worker name: **`EIPThread`**
- Named threads: prefix **`EIP Thread: `**
- Optional custom `ThreadFactory` via class name
- Shared `Timer` via `getSharedTimer()`
- Also used **outside** stage pools: Directory Listener's scheduled poller, listener throttling fixed pools, inactivity monitors, statistics collectors, etc.

## 2.5 `NTMRouteThreadLocal`

**Class:** `com.pilotfish.eip.server.ntm.NTMRouteThreadLocal`

Holds a `ThreadLocal<Route>` set in `NTMThreadPool.beforeExecute` so stage code on pool threads can resolve the current route without threading it through every API call.

## 2.6 `StageTransactionRunner`

**Class:** `com.pilotfish.eip.server.ntm.transact.StageTransactionRunner` implements `Runnable`

- Thread rename includes pool name, originating ID, and transaction ID.
- Fires **TransactionBegin** when the stage has no previous stages.
- **`runStage()`:** clears callout counters; ensures a non-null data stream (empty XML placeholder if missing); sets `CURRENT_STAGE_KEY`; builds `NTMTransactionControl`; fires StageBegin; calls `handler.process(...)`; fires StageEnd with next handlers (this drives NTM stage walking); errors go to `framework.handleStageError`.

## 2.7 Listener-side throttling threads (separate from route pools)

`AbstractListener` can enable **Throttling Mode** (`None` / `Timed` / `Concurrent`) with Blocking or Queued mechanisms. Concurrent mode uses a **separate** `Executors.newFixedThreadPool(..., NTMThreadFactory.INSTANCE)` sized by **Max Concurrent Messages**. That pool is **not** the route's stage pool.

---

# 3. Transactions

## 3.1 Two implementations

| | **`Transaction`** | **`NTMTransaction`** |
|---|-------------------|----------------------|
| Package | `com.pilotfish.eip.transact` | `com.pilotfish.eip.server.ntm.transact` |
| Execution | Same thread; internal queue of stage items | One stage per pool submission |
| Control | Inner `ControlImpl` | `NTMTransactionControl` |
| Events | Local listener list | Framework `fireTransactionEvent` |
| Tracing | File-based `TransactionTrace` | `TraceManager` |

Both process the same conceptual stage handlers (`StageHandler.process(TransactionData, TransactionControl)`).

## 3.2 Lifecycle: from listener to completion

### Listener entry points (`AbstractListener`)

| Method | Use |
|--------|-----|
| `notifyListeners(byte[])` | Dispatch with empty attributes |
| `notifyListeners(byte[], TransactionAttributes)` | Dispatch with caller attributes |
| `dispatchListeners(InputStream, TransactionAttributes)` | Async path (with optional throttling) |
| `dispatchForSynchronousResponse(...)` | Wait for route completion / timeout |

Before handoff, attributes may be merged from the listener's own `TransactionData`, FIFO queue settings, and caller-supplied attributes (`loadTransactionAttributes`).

### `NTMTransactionManager.dataReceived`

Creates:

```text
TransactionData data = new TransactionData(attributes).setDataStream(stream);
data.setOriginatingListener(...);
data.setCurrentListener(listener);
framework.startTransaction(data, initialStage, route, optionalCallback);
```

Initial stage comes from the route's stage mapping for that listener (and format profile when applicable).

### `startTransaction` -- IDs and registration

On start, the framework typically sets:

- `TRANSACTION_CREATION_TIME`
- `ORIGINATING_TRANSACTION_CREATION_TIME` (when originating ID is first assigned)
- `ORIGINATING_LISTENER` (if unset)

**Transaction ID vs originating transaction ID:**

| Concept | Meaning |
|---------|---------|
| **Transaction ID** | ID of *this* `TransactionData` instance's journey through a route |
| **Originating transaction ID (OID)** | Correlation / group ID across forks, joins, and route callouts. Default until assigned: **`"-1"`** (`TransactionData.DEFAULT_OTXID`) |

**Generators** (EIP setting for custom class; default UUID generator):

| Generator | Behavior |
|-----------|----------|
| `UUIDTransactionIDGenerator` | Random UUID (hyphens stripped); OID often set equal to tx ID if not preset |
| `DefaultTransactionIDGenerator` | Monotonic OID; tx IDs like `{oid}_{n}` |
| `DebugDefaultTransactionIDGenerator` | Debug/restart-oriented OID coupling |

**Important:** `TransactionData.setTransactionID` may be called **only once**; a second call throws `IllegalStateException`.

The transaction is registered in the live map, optionally with a sync `ListenerExecutionCallback`, then **`startStage`** submits the first `StageTransactionRunner`.

## 3.3 Stage walking (NTM)

After a stage's **StageEnd** event:

| Next handlers | Action |
|---------------|--------|
| Tx marked to stop (`transactionsToStop`) | Fire **TransactionEnd** only (used after fork completion / join) |
| Exactly one next | `startStage` on the same `NTMTransaction` |
| Multiple next | Fan-out: clone data/attributes; new IDs like `{parentId}.{index}`; start each; parent ends |
| Zero next | **TransactionEnd** |

On **TransactionEnd**: remove from live map; invoke sync listener callback if present.

### Synchronous `Transaction` difference

The non-NTM walker advances only if the control is **not** marked forked/joined and there is a single next handler. NTM relies more on `transactionsToStop`, fork registration, and `allForksCompleted()`.

## 3.4 Fork and join

**Fork (`NTMTransactionControl.forkTransaction`):**

1. Append `TransactionHistory` record `FORKED_FROM`
2. Framework registers `ForkingData` for the source
3. Fire `TransactionFork`
4. Fork modules call **`allForksCompleted()`** when all sub-transactions are registered

**`allForksCompleted`:** Marks the source to stop advancing, then starts each forked sub-transaction at its next stage.

**Join (`joinTransaction`):** If source ID != joined ID, source is marked to stop; join uses `CURRENT_JOIN_KEY` (`com.pilotfish.joinKey`) toward the join target.

## 3.5 Transaction state

On `TransactionData.transactionState`:

| Value | Meaning |
|-------|---------|
| `0` | Incomplete / unknown |
| `< 0` | Error (`setTransactionStateError()` -> `-1`) |
| `> 0` | Success (`setTransactionStateComplete()` -> `1`) |

Arbitrary ints are allowed via `setTransactionState(int)`.

## 3.6 Time-to-live (TTL)

When EIP settings enable transaction live-time checks, a timer compares `now - transactionStartTime` against a route-specific or global TTL. Expiry produces a stage error with a timeout message naming route, stage, and transaction ID.

`transactionStartTime` is set in the public `TransactionData(TransactionAttributes)` constructor. Private clone constructors do **not** always copy every field -- a nuance when reasoning about TTL on clones.

---

# 4. TransactionData

**Class:** `com.pilotfish.eip.TransactionData`

> Represents a transaction moving through the EIP. In addition to an `InputStream` containing the transaction's actual data, this class stores arbitrarily-typed attributes so modules can share information without disturbing the payload.

## 4.1 Core fields

| Field | Description |
|-------|-------------|
| `dataStream` | Payload bytes as an `InputStream` |
| `attributes` | `TransactionAttributes` (non-null after public constructors) |
| `transactionID` | Current transaction ID (set-once) |
| `originatingTransactionID` | Correlation ID; default `"-1"` |
| `transactionState` | Incomplete / error / success semantics |
| `transactionStartTime` | Milliseconds at construction; TTL input |
| `batch` | Optional `TransactionBatch` (also via attribute `com.pilotfish.eip.util.TransactionBatch.instance`) |
| `originatingListener` | Listener that started the logical chain |
| `currentListener` | Most recent listener this data ran through |
| `calloutsSent` | Temporary counter for route callouts; **not** preserved across stage clones by design |

## 4.2 Empty stream placeholder

If a stage runs with a null stream, NTM / sync walkers may inject:

```xml
<?xml version="1.0" encoding="UTF-8"?><XCSData></XCSData>
```

## 4.3 Callouts

| Method | Purpose |
|--------|---------|
| `newCallout()` | Increment callout count |
| `isCallout()` / `getCalloutCount()` | Query |
| `clearCallouts()` | Cleared at the start of each `StageTransactionRunner.runStage` |

Callout state exists only long enough to interpret the **next** transaction event correctly.

## 4.4 Clone variants

| Method | Behavior |
|--------|----------|
| `clone(InputStream)` | Same tx ID and **same attributes object reference**; new stream; branches `TransactionSequence` |
| `cloneWithShallowAttributes(stream, attrs)` | Same tx ID; `attrs.cloneAllForResponse()`; branched sequence |
| `cloneDeep()` | Synchronized; copies stream through `EIPCacheManager`; then shallow-attribute clone |
| `isSame(other)` | Same transaction ID only |
| `equals` / `hashCode` | OID + tx ID (+ equals compares attribute values) |

---

# 5. TransactionAttributes

**Class:** `com.pilotfish.eip.TransactionAttributes` implements `Serializable`

Attributes are how listeners, processors, formats, and transports share metadata for the **same** transaction without stuffing it into the payload.

## 5.1 Storage model

- Backing map: `TreeMap` with case-insensitive key ordering (`AttributeComparator`)
- Default constructor initializes **transaction history** via `TransactionHistory.initializeHistory(this)`
- Naming convention (documented on `setAttribute`): reverse-DNS style, e.g. `com.pilotfish.FileName`, `com.pilotfish.eip.receivedDate`

## 5.2 Well-known framework keys

| Constant | Key / purpose |
|----------|---------------|
| `CURRENT_JOIN_KEY` | `com.pilotfish.joinKey` |
| `SR_TICKET` / `SR_TICKET_STACK` | Synchronous response tickets |
| `REQUEST_DATA` | Associated request data |
| `TESTING_FLAG` | Testing mode |
| `TRANSACTION_HISTORY` | History of forks/joins/stages |
| `CURRENT_STAGE_KEY` | Current stage path key (`com.pilotfish.eip.currentPathKey`) |
| `SOURCE_DATA_STREAM_NAME` | Source stream name |
| `ATTACHMENTS` | Attachments bag |
| `VALIDATION_REPORT` / `IS_VALIDATION_ERRONEOUS` | Validation results |
| `ORIGINATING_TRANSACTION_ID` | Mirrors OID field |
| `TRANSACTION_CREATION_TIME` / `ORIGINATING_TRANSACTION_CREATION_TIME` | Creation timestamps |
| `TARGET_FILE_PATH` / `TARGET_FILE_NAME` / `TARGET_FILE_EXTENSION` | File targeting for transports |
| `TRANSACTION_INFO` | Route/stage/tx metadata object |
| `CALLOUT_TIMEOUT` | Sync callout timeout |
| `CALL_TICKET` / `CALL_TICKET_STACK` | Callout tickets |
| `THROTTLING_RESPONSE_CODE` | Throttling acknowledgement |
| `ORIGINATING_LISTENER` | Listener reference for chains/callouts |
| `ERROR_ROUTE` | Set on stage error for monitors |

**Logging nuance:** Attribute keys starting with `#` can be copied into Log4j MDC with the `#` stripped (`StageTransactionRunner.setLoggingProperties`).

## 5.3 Global attributes

Static `GlobalAttributes` buckets are **separate** from per-transaction maps (`setGlobalAttribute` / `getGlobalAttribute` / remove APIs). They are for cross-transaction shared state and are **not** automatically merged into every `TransactionData`.

## 5.4 Clone behaviors

| Method | Keys copied |
|--------|-------------|
| `clone(String[] retainKeys)` | Explicit list only |
| `cloneAll()` | All keys |
| `cloneForResponse()` | `SR_TICKET`, `TESTING_FLAG` |
| `cloneAllForResponse()` | All current keys (used heavily on fan-out and listener dispatch) |
| `cloneForFork()` | `TESTING_FLAG` only |
| `importAttributes(source)` | `putAll` |

## 5.5 Key listing

- **`getKeys()`** -- "user/route" keys; excludes several internal PilotFish keys (history, testing flag, SR ticket, source stream name, request data, current stage, attachments, transaction info)
- **`getAllKeys()`** -- everything

## 5.6 Metadata vs runtime -- `TransactionAttributesMetadata`

**Class:** `com.pilotfish.eip.TransactionAttributesMetadata`

Design-time registry used by the console so modules can **advertise** which attributes they produce/consume. Class Javadoc: metadata is **not used at runtime**.

Modules call `registerTransactionAttribute(name, description, Class, typeFlag)` where type flags are:

| Flag | Value |
|------|-------|
| PROCESSOR | 1 |
| LISTENER | 2 |
| TRANSPORT | 4 |
| FORMAT | 8 |
| CUSTOM | 16 |

At runtime, modules still call `attributes.setAttribute(...)` on live transactions independently of metadata.

---

# 6. End-to-end example (file pickup)

1. **Directory Listener** poller thread finds `orders.xml`.
2. Builds attributes (`com.pilotfish.FileName`, `FileExtension`, `FileSize`, `SourceFile`, polling cycle IDs, relative folder path).
3. Copies file into an EIP cache stream; post-process may delete/move via `AutoDeleteFileInputStream`.
4. `dispatchListeners` -> `NTMTransactionManager` creates `TransactionData` with that stream + attributes.
5. Framework assigns transaction IDs, registers the transaction, submits stage 1 to an `NTMThreadPool`.
6. Each subsequent stage runs on a (possibly different) pool worker; attributes accumulate (targets, validation, history).
7. Transport completes; **TransactionEnd** fires; sync listeners (if any) unblock; resources are cleaned up.

Throughout, the **payload** is the stream; the **attributes** are the shared blackboard; the **thread pools** decide how much of that work can run concurrently per route/stage.

---

# 7. Practical takeaways

1. **Do not conflate listener threads with stage threads.** Listener I/O and NTM stage execution are separate concurrency domains.
2. **Attributes are the integration glue.** Prefer reverse-DNS keys; register them for design-time visibility; set them at runtime.
3. **Transaction ID != Originating ID.** Use OID for correlation across forks, joins, and callouts.
4. **Pool queue size and rejection behavior create back-pressure.** A full bounded queue can block submitters.
5. **Synchronous listeners** complete only when the transaction ends (or times out), tying listener progress to full route completion.
6. **Cloning is subtle.** Shallow vs deep clones, shared attribute maps, and sequence branching matter for fan-out and fork modules.

---

# 8. Source index

| Topic | Path under XCS |
|-------|----------------|
| Sync transaction walker | `src/main/java/com/pilotfish/eip/transact/Transaction.java` |
| TransactionData | `src/main/java/com/pilotfish/eip/TransactionData.java` |
| TransactionAttributes | `src/main/java/com/pilotfish/eip/TransactionAttributes.java` |
| Attribute metadata | `src/main/java/com/pilotfish/eip/TransactionAttributesMetadata.java` |
| NTM framework | `src/main/java/com/pilotfish/eip/server/ntm/NTMServerTransactionFramework.java` |
| Thread pool | `src/main/java/com/pilotfish/eip/server/ntm/pool/NTMThreadPool.java` |
| Stage runner | `src/main/java/com/pilotfish/eip/server/ntm/transact/StageTransactionRunner.java` |
| Listener dispatch | `src/main/java/com/pilotfish/eip/extend/AbstractListener.java` |
| Listener -> NTM | `src/main/java/com/pilotfish/eip/server/ntm/NTMTransactionManager.java` |
| Pool configuration | `src/main/java/com/pilotfish/eip/config/pools/PoolConfiguration.java` |

---

*Generated from PilotFish XCS source inspection -- July 2026.*

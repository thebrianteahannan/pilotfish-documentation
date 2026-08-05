---
title: "PilotFish Statistical Collection Listener -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This is a **load test with a spreadsheet**. Like Saturation, it generates many transactions from random files in a folder — but it also varies batch sizes and timing, waits for each transaction to finish, and periodically writes throughput and latency statistics to a tab-separated file.

![At a glance (plain English)](../../_shared/overview-images/overview-statistical-collection-listener.png){ width=95% }

- **Class:** `SaturationListener` — UI type **Statistical Collection** (not Saturation / `LowSaturationListener`).
- **Picks** a new random file each cycle; dispatches a **random batch size** of async transactions.
- **Records** completion via asynchronous callbacks; logs metrics on an interval.
- **Requires** route configured for asynchronous response handling.

\newpage

# Purpose

Deep dive into the **Statistical Collection** listener (`SaturationListener`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-core-1.0.3.jar` |
| Implementation class | `com.pilotfish.eip.modules.other.SaturationListener` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../SaturationListener.java` |
| Listener type string | `Statistical Collection` |
| Description | `Saturates the EIP with transactions, chosen randomly from the specified source directory, and evaluates statistics on their processing behavior.` |
| Category | (inherits default — no explicit `getCategories` override) |

**Staturation vs Statistical Collection:**

| | **Saturation** | **Statistical Collection** (this doc) |
|--|----------------|--------------------------------------|
| Class | `LowSaturationListener` | `SaturationListener` |
| Interval unit | Milliseconds | Seconds (random range) |
| File selection | Once at start | Each `doListening` cycle |
| Dispatch | Sync | `dispatchForAsynchronousResponse` |
| Output | Route only | Route + **Statistics File** |

Implements `AsynchronousResponseListener` for completion callbacks.

---

# 1. High-level behavior

1. **`engageListener`:**
   - Create single-thread `scheduledExecutor`.
   - Schedule first `runTask` after `getDelay()` seconds.
   - Schedule first `logTask` after `getLoggingDelay()` seconds.
   - `stopRequested = false`.
2. **`runTask.run`:**
   - Calls `doListening()`.
   - If not stopped, reschedule self after another `getDelay()` seconds (variable delay each cycle).
3. **`doListening`:**
   - Pick random file from **Source Directory** (`PollingDirectory` tag).
   - Copy to cache; `initializeBatch()` sets random batch size.
   - Create `TransactionBatch(STATISTICS_BATCH)` shared across batch.
   - While `batchRemaining()`: set attributes (`FileSize`, `TransactionCreationTime`, batch ref), `dispatchForAsynchronousResponse(stream, att, this)`, increment in-memory counter.
4. **`asynchronousCallback(TransactionData data)`:**
   - Update rolling averages (processing time, bits/ms, batch completion times, transactions/hour ring).
5. **`logTask.run`:**
   - `logStatistics()` append tab-separated row to **Statistics File**; reschedule.
6. **`disengageListener`:** `stopRequested = true`; shutdown executor.

```text
runTask -> doListening -> N async dispatches per batch
Each completion -> asynchronousCallback (metrics)
logTask -> logStatistics -> TSV file
```

---

# 2. Configuration reference

Via `super.getConfigurationDescriptor()` plus:

| Label | Tag | Type | Default | Tab |
|-------|-----|------|---------|-----|
| Source Directory | `PollingDirectory` | Path (dir) | null | Basic |
| Statistics File | `FileName` | Path (file) | null | Basic |
| Minimum polling interval | `MinimumPollingInterval` | Time (seconds) | `-1` | Basic |
| Maximum polling interval | `MaximumPollingInterval` | Time (seconds) | `-1` | Basic |
| Statistics logging interval | `PollingInterval` | Time (seconds) | `-1` | Basic |
| Minimum Batch Size | `MinimumTransactionBatchSize` | Integer | `1` | Basic |
| Maximum Batch Size | `MaximumTransactionBatchSize` | Integer | `50` | Basic |
| Distribution Type | `DistributionType` | Choice | `Flat` | Advanced |

**Distribution Type choices:**

| Value | Delay between cycles | Batch size |
|-------|---------------------|------------|
| `Flat` | Uniform random in [min, max] interval | Uniform in [min, max] batch |
| `Normal` | Gaussian centered on midpoint, clamped | Gaussian (÷5 scaling), clamped |
| `Inverse Normal` | Gaussian biased toward min/max tails | Same inverse pattern |

Constants: `FLAT_DISTRIBUTION_VALUE`, `NORMAL_DISTRIBUTION_VALUE`, `INVERSE_NORMAL_DISTRIBUTION_VALUE`.

**Tooltip copy-paste quirk:** Maximum polling interval tooltip text incorrectly says "minimum" in decompiled source.

---

# 3. Random delay and batch algorithms

## 3.1 `getDelay()` (seconds until next cycle)

- Read min/max interval ints; `dif = max - min`, `avg = (min+max)/2`.
- **Flat:** `min + random.nextInt(dif)` — if min==max, dif=0 → always min.
- **Normal:** `nextGaussian() * (dif/3) + avg`, clamp to [min,max].
- **Inverse Normal:** Gaussian scaled; negative shifts toward max, positive toward min; clamp.

## 3.2 `initializeBatch()`

Same distribution family with `/5` scaling for batch size; sets instance field `size` transaction count for current cycle.

## 3.3 `batchRemaining()`

Decrements `size` until zero — controls loop count in `doListening`.

---

# 4. Asynchronous dispatch and attributes

Per transaction in batch:

| Attribute key | Value |
|---------------|-------|
| `FileSize` | Long — source file length |
| `TransactionCreationTime` | Long — `System.currentTimeMillis()` at dispatch |
| `com.pilotfish.eip.modules.other.SaturationListener.StatisticsBatch` | Shared `TransactionBatch` object |

`dispatchForAsynchronousResponse(..., this)` — route must complete and invoke callback for metrics to advance.

**In-flight counter:** `currentlyInMemory` incremented per dispatch, decremented in callback.

---

# 5. Statistics file format

Written under synchronized block when `totalBatches > 0`.

**Header row (first create):** tab-separated columns:

```text
Transactions processed
Millisecond time of last file processed
Total bits processed
Average file size in bits
Transaction load
Total batches
Average transactions per batch
Total time spent processing batches
Average time spent processing batch
Average bits processed per millisecond per batch
Percent time active
Observed transactions per hour
Maximum transactions per hour
```

**Data rows:** computed metrics appended; `% time active` shows `<1%` when ratio under 1.

**Observed transactions per hour:** rolling count from 60-slot minute ring (`calculateTransactionsPerHour`).

**Maximum transactions per hour:** derived as `3600000 / (totalBatchProcessingTime / currentTransactionsProcessed)` — approximation sensitive to early-sample division.

---

# 6. Inherited AbstractListener options

`super.getConfigurationDescriptor()` includes standard FIFO, throttling, inactivity, etc. Async saturation tests often run with throttling disabled; consider platform limits separately.

---

# 7. Worked example

**Goal:** Measure route throughput with 5–20 transactions every 10–30 seconds.

1. **Source Directory** = folder of varied sample payloads.
2. **Minimum/Maximum polling interval** = `10` / `30` seconds.
3. **Minimum/Maximum Batch Size** = `5` / `20`.
4. **Distribution Type** = Normal.
5. **Statistics File** = `/logs/saturation.tsv`; **Statistics logging interval** = `60`.
6. Configure route for asynchronous response so callbacks fire.

---

# 8. Known quirks

1. **Class name `SaturationListener` vs UI "Statistical Collection"** — opposite naming confusion with **Saturation** / `LowSaturationListener`.
2. **Requires async response path** — sync-only routes stall metrics (`currentlyInMemory` stays high).
3. **Shared cache stream** across batch dispatches — same byte content for every tx in cycle (new random file each cycle only).
4. **First callback initializes averages** with formulas that mix file size and timestamps (`averageProcessingTimePerBit = fileSize / creationTimeMillis` on first sample) — treat early rows as warm-up.
5. **`batchesInUse` raw Map** — unsynchronized type in field declaration; outer sync in callback mitigates.
6. **Flat distribution `nextInt(dif)`** when dif=0 always returns 0 offset — OK when min equals max.
7. **Statistics logging interval** reuses tag name `PollingInterval` — different meaning from min/max cycle delays.

---

# 9. Operational recommendations

| Goal | Approach |
|------|----------|
| Simple fixed replay | Use **Saturation** (`LowSaturationListener`) instead |
| Benchmarking | Statistical Collection + async route + dedicated stats file path |
| Steady load | Flat distribution, narrow min/max intervals |
| Burst load | Wide batch size range + Normal distribution |
| Analysis | Import TSV into spreadsheet; ignore first rows after startup |

---

# 10. Source index

| Topic | Path |
|-------|------|
| SaturationListener | `com/pilotfish/eip/modules/other/SaturationListener.java` |
| TransactionBatch | `com/pilotfish/eip/util/TransactionBatch.java` |
| AsynchronousResponseListener | `com/pilotfish/eip/extend/AsynchronousResponseListener.java` |
| LowSaturationListener (Saturation) | `com/pilotfish/eip/modules/internal/LowSaturationListener.java` |

*Deep-dive documentation from WAR decompile — 26R1.11 — August 2026.*

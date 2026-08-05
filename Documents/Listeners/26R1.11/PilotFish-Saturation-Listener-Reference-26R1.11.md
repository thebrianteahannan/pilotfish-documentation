---
title: "PilotFish Saturation Listener -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This is a **simple load generator**. It picks one random file from a folder when the route starts, then fires that same payload over and over as fast as the polling interval allows — to stress-test how much work your route can handle.

![At a glance (plain English)](../../_shared/overview-images/overview-saturation-listener.png){ width=95% }

- **Class:** `LowSaturationListener` — UI type **Saturation** (not Statistical Collection).
- **Loads** one random file at start; **replays** cached bytes every interval.
- **Does not** collect statistics or write log files.
- **Category:** Filesystem — intended for performance / soak testing.

\newpage

# Purpose

Deep dive into the **Saturation** listener (`LowSaturationListener`) in **`eip.war.hs.26R1.11`**.

> **Do not confuse** with **Statistical Collection** (`SaturationListener` in `com.pilotfish.eip.modules.other`) — different class, different behavior, metrics logging.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-core-1.0.3.jar` |
| Implementation class | `com.pilotfish.eip.modules.internal.LowSaturationListener` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../LowSaturationListener.java` |
| Listener type string | `Saturation` |
| Description | `Saturates the EIP with transactions, chosen randomly from the specified source directory.` |
| Help ID | `console.listener.saturation` |
| Category | FILESYSTEM |

**Saturation vs Statistical Collection:**

| | **Saturation** (this doc) | **Statistical Collection** |
|--|---------------------------|----------------------------|
| Class | `LowSaturationListener` | `SaturationListener` |
| Package | `modules.internal` | `modules.other` |
| File pick | Once at start | Each cycle |
| Batch | One tx per tick | Random batch per cycle |
| Metrics | None | Tab-separated statistics file |
| Dispatch | Sync `dispatchListeners` | Async + callback |

---

# 1. High-level behavior

1. **`startListening`:**
   - Resolve **Source Directory**; list files; `pickChild` random entry.
   - Copy chosen file into default EIP cache (`cache` field).
   - Read **Polling Interval (ms)** from config item value directly (`pollingMillis.getValue()`).
   - `timer.scheduleAtFixedRate(SaturationThread, 0, millis)` — fires **immediately**, then every N ms.
   - Set `listening = true`.
2. **`SaturationThread.run` (each tick):**
   - `dispatchListeners(cache.getInputStream())` — replays **same cached stream**.
3. **`stopListening`:**
   - `timer.cancel()`; `listening = false`; `cache = null`.
4. **Start failure** (empty directory, IO error): `notifyListenersOnError` and **do not** set listening.

```text
startListening -> pick random file -> cache once
Timer every N ms -> dispatchListeners(same cache stream)
```

---

# 2. Configuration reference

Via `super.getConfigurationDescriptor()` plus:

| Label | Tag | Type | Default | Tooltip |
|-------|-----|------|---------|---------|
| Source Directory | `SourceDirectory` | Path (directory) | `""` | Specifies the directory to poll transactions from |
| Polling Interval (ms) | `PollingMillis` | Integer | `1000` | Specifies the time, in milliseconds, between each transaction |

**Nuances:**

- **Source Directory** uses `PathConfigurationItem` directory mode (`1`).
- **Polling Interval** is **milliseconds** (unlike Null/Static Polling listeners using seconds).
- Integer range: `1` to `Integer.MAX_VALUE`.
- Config items held as fields (`pollingDirectory`, `pollingMillis`) — values read from item objects at start, not only via `ConfigurationManager` expressions at runtime.

---

# 3. Inherited AbstractListener options

Standard base items from `super.getConfigurationDescriptor()`:

| Area | Tags (summary) |
|------|----------------|
| Advanced | `IS_TRIGGERABLE_LISTENER`, `CLIAllowed`, `RESTART_ON_ERROR_TAG`, `FIFOQueueName`, `FIFOQueueDelay` |
| Throttling | `ThrottlingMode`, `ThrottlingMechanism`, `ThrottlingConcurrentMessages`, etc. |
| Inactivity | `CheckInactivity`, `InactivityTransactionCount`, ... |

Throttling can cap concurrent load tests when combined with this listener.

---

# 4. Runtime algorithms

## 4.1 File selection

- `source.listFiles()` — **non-recursive**; only immediate children.
- Random index via `Random.nextInt(children.length)`.
- Empty or null directory listing → `IllegalArgumentException` → start error.
- **No re-randomization** after start — same file for entire listening session.

## 4.2 Dispatch

Uses `dispatchListeners(InputStream)` directly (not `notifyListeners`), so standard attribute loading still occurs through base dispatch path.

## 4.3 Threading

`java.util.Timer` + `TimerTask` — separate from NTM scheduled executors used by other listeners. Fixed-rate scheduling in milliseconds.

## 4.4 Timer lifecycle quirk

New `Timer` instance per class field default; `stopListening` calls `cancel()` but **does not** allocate fresh Timer on restart — restarting same module instance after stop may require route reload depending on Timer state.

---

# 5. Transaction attributes

No module-specific attributes. Standard listener attributes from dispatch initialization.

---

# 6. Worked example

**Goal:** Hammer a route with 500 ms spacing using a 2 KB sample XML.

1. Place several sample files in `/testdata/samples/` (one picked at random at start).
2. **Source Directory** = that folder.
3. **Polling Interval (ms)** = `500`.
4. Monitor route duration and platform resources; enable throttling if needed.

---

# 7. Known quirks

1. **Single file cached for session** — changing files on disk mid-run has no effect until restart.
2. **Milliseconds not seconds** for interval — easy to misconfigure vs other polling listeners.
3. **Flat directory only** — no subfolder traversal.
4. **Random pick includes subdirectories?** — `listFiles()` returns files and dirs; if directory entries present, they may be picked and fail on read.
5. **Help ID shared naming** with saturation concept — verify eiConsole module by type string **Saturation**.
6. **Not Statistical Collection** — no statistics file, no batch randomization.

---

# 8. Operational recommendations

| Goal | Approach |
|------|----------|
| Steady replay | Use this listener (LowSaturation) |
| Metrics / variable batch load | Use **Statistical Collection** listener instead |
| Realistic file mix | Restart route to re-randomize, or use Statistical Collection |
| Protect production | Never deploy on shared production interfaces |

---

# 9. Source index

| Topic | Path |
|-------|------|
| LowSaturationListener | `com/pilotfish/eip/modules/internal/LowSaturationListener.java` |
| SaturationListener (Statistical Collection) | `com/pilotfish/eip/modules/other/SaturationListener.java` |

*Deep-dive documentation from WAR decompile — 26R1.11 — August 2026.*

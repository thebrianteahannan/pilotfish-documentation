---
title: "PilotFish Static Polling Listener -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This listener is a **repeating file replay**. You point it at one file on disk and tell it how often to poll. Each time the timer fires, it reads that same file and starts a new route transaction with the file contents — useful for testing, demos, or reprocessing a fixed sample.

![At a glance (plain English)](../../_shared/overview-images/overview-static-polling-listener.png){ width=95% }

- **Reads** one configured input file every polling cycle.
- **Copies** file bytes into the default EIP cache before dispatch.
- **Repeats** the identical payload on each interval until the route stops.
- **Category:** Filesystem (not a directory scanner).

\newpage

# Purpose

Deep dive into the **Static Polling** listener in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-file-1.0.1.jar` |
| Core JAR | `xcs-core-1.2.6.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.file.StaticPollingListener` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../StaticPollingListener.java` |
| Listener type string | `Static Polling` |
| Description | `Uses the same input to trigger a route at the specified interval` |
| Help ID | `console.listener.staticpolling` |
| Category | FILESYSTEM |

---

# 1. High-level behavior

1. **`startListening` (overridden, synchronized):**
   - Requires `isConfigurationComplete()`; else `IllegalStateException`.
   - Calls `stopListening()` first (reset prior scheduler).
   - Parse **Polling Interval** as integer seconds; on failure log + `notifyListenersOnError` and return.
   - Schedule `doListening` on fixed rate: initial delay **1 second**, then every interval.
2. **`doListening` (each tick):**
   - `initializeData()`.
   - `checkRequiredData(getTransactionData())` — validates required config.
   - Resolve **Input file** path via `manager.getFile("InputFile", ...)`.
   - If path non-empty: read file → copy to default cache → read bytes → `notifyListeners(data)`.
   - If path empty: tick completes without dispatch (no error).
3. **Errors** in `doListening`: caught, `notifyListenersOnError(ex, "Unexpected error while listening.")`.

```text
startListening -> scheduleAtFixedRate(doListening, 1s, interval)
doListening -> read InputFile -> cache -> notifyListeners(bytes)
```

---

# 2. Configuration reference

## 2.1 Module-specific

| Label | Tag | Type | Default | Tooltip | Required |
|-------|-----|------|---------|---------|----------|
| Polling Interval | `PollingInterval` | Time (seconds) | `1000` | Specifies how often the route should be triggered | yes |
| Input file | `InputFile` | Path (file) | `""` | Specifies the file to be utilized as the input | yes |

**Nuances:**

- **Polling Interval** is interpreted as **seconds** (`TimeUnit.SECONDS`), despite default `1000` in the time item (likely meaning 1000 seconds in UI default, not milliseconds).
- **Input file** uses `PathConfigurationItem` with file mode (`0`) and `manager.getFile` for resolution relative to route/interface context.
- Empty **Input file** string skips read/dispatch silently for that cycle.
- File is re-read from disk every cycle — external edits to the file appear on the next poll.

---

# 3. Inherited AbstractListener options

Via `super.getConfigurationDescriptor()`:

## 3.1 Advanced

| Label | Tag | Default |
|-------|-----|---------|
| Initialize on trigger only | `IS_TRIGGERABLE_LISTENER` | false |
| Allow command-line invocation | `CLIAllowed` | false |
| Restart on listening error | `RESTART_ON_ERROR_TAG` | false |
| FIFO Queue Name | `FIFOQueueName` | `""` |
| FIFO Queue Delay | `FIFOQueueDelay` | `500` |

## 3.2 Throttling

| Label | Tag |
|-------|-----|
| Throttling Mode | `ThrottlingMode` |
| Throttling Mechanism | `ThrottlingMechanism` |
| Max Concurrent Messages | `ThrottlingConcurrentMessages` |
| Timed Emission Interval | `ThrottlingTimedInterval` |
| Synchronous Timeout Interval | `ThrottlingSynchronousTimeout` |

## 3.3 Inactivity monitoring

Standard inactivity items (`CheckInactivity`, `InactivityTransactionCount`, etc.) — see Directory Listener reference for full table.

---

# 4. Runtime algorithms

## 4.1 File read path

1. `FileInputStream` on resolved file.
2. `EIPCacheManager.getInstance().getDefaultCache((int) file.length())`.
3. `DataUtil.copyAndClose(inputStream, cache.getOutputStream())`.
4. `DataUtil.readBytes(cache.getInputStream())` → byte array passed to `notifyListeners`.

Entire file loaded into memory each tick — large files can pressure heap.

## 4.2 Threading

`newSingleThreadScheduledExecutor` — one poll at a time; slow route processing can overlap with next scheduled tick if interval is short.

## 4.3 Lifecycle difference from Null listener

Uses **`startListening` / `stopListening`** override rather than `engageListener` / `disengageListener`. Scheduler is (re)started from `startListening`.

---

# 5. Transaction attributes

No module-specific registered attributes. Standard listener attributes from `initializeData` apply. No file-name attributes are set (unlike Directory Listener).

---

# 6. Worked example

**Goal:** Replay a sample HL7 message every 30 seconds in a test environment.

1. Place `sample.hl7` on disk; set **Input file** to that path.
2. **Polling Interval** = `30`.
3. Downstream HL7 validation/transform stages process the same content repeatedly.

---

# 7. Known quirks

1. **Default interval 1000 seconds** in descriptor — confirm unit is seconds before assuming sub-minute polling.
2. **Full file re-read every poll** — no inode caching or change detection.
3. **No post-process** — source file is never deleted or moved by this listener.
4. **Empty Input file** skips dispatch without error.
5. **`startListening` calls `stopListening` first** — restarting resets the scheduler.

---

# 8. Operational recommendations

| Goal | Approach |
|------|----------|
| Integration testing | Small fixture file + short interval |
| Large payloads | Watch heap; consider throttling |
| Production feeds | Prefer Directory or protocol listeners |
| Changing test data | Edit file on disk; next poll picks up changes |

---

# 9. Source index

| Topic | Path |
|-------|------|
| StaticPollingListener | `com/pilotfish/eip/modules/file/StaticPollingListener.java` |
| AbstractListener | `com/pilotfish/eip/extend/AbstractListener.java` |

*Deep-dive documentation from WAR decompile — 26R1.11 — August 2026.*

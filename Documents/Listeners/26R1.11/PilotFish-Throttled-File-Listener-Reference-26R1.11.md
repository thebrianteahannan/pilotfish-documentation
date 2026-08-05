---
title: "PilotFish Throttled File Listener -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This is a **rate-controlled folder listener**. It picks up files from a directory, but only up to a configured number (and optional total size) **at the same time**. Each file runs **synchronously** through the route — the listener waits for the response before archiving, deleting, or keeping the file.

![At a glance (plain English)](../../_shared/overview-images/overview-throttled-file-listener.png){ width=95% }

- **Limits** concurrent in-flight files (and optional total KB).
- **Sorts** candidates by size, name, or modified date.
- **Waits** for synchronous route response per file (with timeout).
- **Archives or deletes** based on success/failure policies.

\newpage

# Purpose

Deep dive into **Throttled File** (`ThrottledDirectoryListener`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-throttling-1.0.4.jar` |
| Implementation class | `com.pilotfish.eip.modules.file.throttling.ThrottledDirectoryListener` |
| Type string | `Throttled File` |
| Description | `File / Directory Listener that can control throttling of throughput` |

**Extended by:** `CSVThrottledDirectoryListener`, `EDIThrottledDirectoryListener` (same throttling shell, different `processFileStream`).

**Contrast with Directory listener:** Thread pool per max concurrent files; **synchronous** dispatch; completion/failure file actions; response code attribute check.

---

# 1. High-level behavior

1. **Engage:** fixed-rate scheduler + `FixedThreadPool(Max Concurrent Files)`.
   - Period = `PollingInterval * 1000` **milliseconds** (TimeConfigurationItem value treated as seconds × 1000).
   - Initial delay **1000 ms**.
2. **Each poll (`doListening`):**
   - Deferred delete/move queue processed (`processFiles`)
   - If concurrent slot full (count and/or total KB), **skip entire poll**
   - List files in polling directory (non-recursive, non-hidden, regex name match)
   - Optional **Check for File Size Changes** — skip files whose length changed since last poll
   - Sort by configured criteria
   - For each candidate until concurrency limit: copy file to cache, submit worker thread
3. **Worker thread:**
   - Set file attributes + unique `com.pilotfish.TrackingID`
   - `dispatchForSynchronousResponseTransactionData` with **Concurrent Timeout** (seconds)
   - On success: **On Completion** action; on exception: **On Failure** action (see quirk §8)
   - Remove from concurrent set; clear size monitor

```text
poll -> [concurrent full? skip]
  sort files -> for each: threadPool.submit
    sync dispatch (timeout)
    checkResponseCode (com.pilotfish.ThrottledResponseCode)
    On Completion: Delete | Move | Keep
    [error path] On Failure action
```

---

# 2. Configuration reference

## 2.1 Basic

| Label | Tag | Default |
|-------|-----|---------|
| Polling interval | `PollingInterval` | required (seconds; scheduled as ×1000 ms) |
| Polling directory | `PollingDirectory` | required |
| File Name Pattern | `FilePattern` | `.+\..+` (regex on **file name**) |

## 2.2 Sorting

| Label | Tag | Default |
|-------|-----|---------|
| Sort By | `SortBy` | Size / Name / Modified Date |
| Sort Order | `SortOrder` | Ascending / Descending |
| Check for File Size Changes | `CheckIfSizeChanged` | false |

When size-change check enabled, first sighting stores size; subsequent poll skips file if length changed (in-progress write detection).

## 2.3 Completion

| Label | Tag | Default |
|-------|-----|---------|
| Fail on Error Response | `FailOnErrorResponse` | false |
| On Completion | `OnCompletion` | Move File |
| Archive directory | `ArchiveDirectory` | | Move completion |
| On Failure | `OnFailure` | Move File |
| Archive directory | `FailureArchiveDirectory` | | Move failure |

Actions: **Delete File**, **Move File**, **Keep File**.

## 2.4 Throttling

| Label | Tag | Default |
|-------|-----|---------|
| Max Concurrent Files | `ConcurrentFileCount` | 10 |
| Concurrent Timeout | `ConcurrentTimeout` | 3600 (seconds) |
| Check for File Size | `CheckConcurrentFileSize` | false |
| Total Concurrent Files Size (Kb) | `ConcurrentFileSize` | 1000 |

Concurrency full when **either** file count ≥ max **or** (when enabled) sum of in-flight file sizes in KB ≥ limit.

## 2.5 Advanced

| Label | Tag | Default |
|-------|-----|---------|
| Debug Logging | `DebugLogging` | false |

Debug messages logged at **warn** level with concurrent count/KB prefix.

---

# 3. Response handling

`checkResponseCode`: if attribute `com.pilotfish.ThrottledResponseCode` equals `"error"` (case insensitive), throws — treated as failure path.

Route must set this attribute (typically via **Throttling Response Processor**) for error signaling.

---

# 4. Transaction attributes (runtime)

| Key | Meaning |
|-----|---------|
| `com.pilotfish.FileName` | Base name |
| `com.pilotfish.FileExtension` | Extension |
| `com.pilotfish.FileSize` | Length |
| `com.pilotfish.SourceFile` | File object |
| `com.pilotfish.TrackingID` | `{fileName}_{UUID}` |

---

# 5. Inherited AbstractListener options

Standard Advanced / Throttling / Inactivity / Scheduling from `AbstractListener`.

Note: listener-level throttling (AbstractListener) is **separate** from **Max Concurrent Files** (this module's file-level throttle).

---

# 6. Worked example

**Settings:** Max Concurrent Files = 2, Concurrent Timeout = 300s, On Completion = Move, Sort By Modified Date Ascending, Fail on Error Response = true.

1. Poll finds files A, B, C, D (oldest first)
2. Starts A and B in thread pool (concurrent full)
3. Each runs sync route; response processor sets ThrottledResponseCode
4. On success, files moved to Archive directory
5. Next poll picks C, D as slots free

If route returns error code on B, fail-on-error notifies listener error and failure archive path used.

---

# 7. Differences vs Directory / File listener

| Aspect | Directory listener | Throttled File |
|--------|-------------------|----------------|
| Dispatch | Async (default) | Synchronous per file |
| Concurrency | Max tx per poll only | In-flight file cap + optional KB |
| Post-process | On stream close after read | After sync response |
| Subfolders | Optional recursion | Flat listing only |
| Growing files | Min seconds since modified | Optional size-change skip |

---

# 8. Known quirks

1. **On Failure reads wrong tag in bytecode** — `onFailure = manager.getStringValue(TAG_ON_COMPLETION, ...)` instead of `TAG_ON_FAILURE`; failure path may use **On Completion** setting unless route XML stores both separately and completion value matches intent.
2. **Rejected-file re-queue loop** (lines 295–298) calls `removeRejectedFile` twice — likely broken re-admission of rejected files.
3. **Polling units** — engage uses milliseconds (`interval * 1000`); differs from Directory listener's `TimeUnit.SECONDS` direct use.
4. **Debug at warn level** — not debug logger despite name.
5. **Move retry** — failed rename appends `-1` before extension via regex replace.
6. **Hidden files skipped** — no include-hidden option on base class.
7. **Keep** adds file to `alreadyProcessedFiles` — skipped on subsequent polls while file still exists.

---

# 9. Operational recommendations

| Goal | Settings |
|------|----------|
| Stable sync processing | Match Concurrent Timeout to route SLA |
| Protect disk share | Check for File Size Changes = true |
| Error quarantine | On Failure = Move + separate Failure archive |
| Back-pressure | Lower Max Concurrent Files; tune AbstractListener throttling |

---

# 10. Source index

| Topic | Path |
|-------|------|
| ThrottledDirectoryListener | `com/pilotfish/eip/modules/file/throttling/ThrottledDirectoryListener.java` |
| CSVThrottledDirectoryListener | `.../CSVThrottledDirectoryListener.java` |
| EDIThrottledDirectoryListener | `.../EDIThrottledDirectoryListener.java` |

*Deep-dive documentation from WAR decompile — 26R1.11 — August 2026.*

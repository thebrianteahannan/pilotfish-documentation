---
title: "PilotFish Null (Empty/Trigger) Listener -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Think of this as a **heartbeat timer** for a route. It does not read files, databases, or network traffic. On a schedule you define, it starts a new integration transaction carrying a tiny empty XML document so downstream stages can run on a clock.

![At a glance (plain English)](../../_shared/overview-images/overview-null-empty-trigger-listener.png){ width=95% }

- **Fires** on a fixed interval (seconds) after the route engages.
- **Emits** a minimal `<XCSData/>` XML payload every time.
- **Useful** for scheduled jobs, keep-warm triggers, or testing route logic without real input.
- **Supports** standard listener scheduling windows (start/end times, excluded days).

\newpage

# Purpose

Deep dive into the **Null (Empty/Trigger)** listener in **`eip.war.hs.26R1.11`**: timer-based dispatch, empty payload shape, scheduler integration, and inherited base options.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-core-1.0.3.jar` |
| Core JAR | `xcs-core-1.2.6.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.internal.NullListener` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../NullListener.java` |
| Listener type string | `Null (Empty/Trigger)` |
| Description | `Creates empty transactions for triggering purposes on a specified interval.` |
| Help ID | `console.listener.null_listener` |
| Category | PILOT_FISH |

---

# 1. High-level behavior

1. **`initializeListener`:** no-op.
2. **`engageListener`:**
   - Parse **Trigger Interval** (`PollingInterval`) as integer seconds via `manager.getIntValue`.
   - On parse failure: log error, call `notifyListenersOnError`, **do not schedule**.
   - Create `scheduledExecutor` (`newSingleThreadScheduledExecutor` with `NTMThreadFactory`).
   - `scheduleAtFixedRate(task, 1, pollingInterval, SECONDS)` — first fire after **1 second**, then every interval.
3. **`doListening` (each tick):**
   - `initializeData()` — standard listener attribute setup.
   - `notifyListeners(output, new TransactionAttributes())` where `output` is static bytes: `<?xml version="1.0" encoding="UTF-8"?>\n<XCSData/>`.
4. **`disengageListener`:** `scheduledExecutor.shutdown()` and null the executor.

```text
Route engage -> engageListener -> scheduleAtFixedRate
Each tick -> initializeData -> notifyListeners(empty XCSData XML)
Route disengage -> disengageListener -> shutdown scheduler
```

**Lifecycle note:** Uses `engageListener` / `disengageListener` (not `startListening` override). Scheduling obeys route engage/disengage plus optional scheduler configuration items.

---

# 2. Configuration reference

## 2.1 Module-specific

| Label | Tag | Type | Default | Tooltip | Tab |
|-------|-----|------|---------|---------|-----|
| Trigger Interval | `PollingInterval` | Time (seconds) | `-1` | How often this Listener triggers. | Basic |

**Nuances:**

- Stored as a time configuration item; runtime uses `getIntValue("PollingInterval", ...)`.
- Default `-1` in the descriptor is a UI placeholder — you must set a positive interval for meaningful polling. Invalid/non-numeric values prevent scheduling and surface an error on engage.
- Interval unit is **seconds** (`TimeUnit.SECONDS` in `scheduleAtFixedRate`).
- First transaction fires **1 second** after engage, not immediately at t=0.

## 2.2 Scheduling (module adds `getSchedulerConfigurationDescriptor()`)

| Label | Tag |
|-------|-----|
| Scheduled start time | `SchedulerStartTag` |
| Scheduled end time | `SchedulerEndTag` |
| Weekly Days to exclude | `ExcludeDaysTag` |
| Dates to exclude | `ExcludeDatesTag` |
| Time Zone | `TimeZone` |

These restrict **when the listener is allowed to run** per base `AbstractListener` scheduler behavior.

---

# 3. Inherited AbstractListener options

`NullListener` calls `super.getConfigurationDescriptor()` then adds module items. Inherited via `getBaseConfiguration()` in `AbstractListener` (`xcs-core`):

## 3.1 Advanced

| Label | Tag | Default |
|-------|-----|---------|
| Initialize on trigger only | `IS_TRIGGERABLE_LISTENER` | false |
| Allow command-line invocation | `CLIAllowed` | false |
| Restart on listening error | `RESTART_ON_ERROR_TAG` | false |
| FIFO Queue Name | `FIFOQueueName` | `""` |
| FIFO Queue Delay | `FIFOQueueDelay` | `500` |

## 3.2 Throttling

| Label | Tag | Default / choices |
|-------|-----|-------------------|
| Throttling Mode | `ThrottlingMode` | None / Timed / Concurrent |
| Throttling Mechanism | `ThrottlingMechanism` | Blocking / Queued |
| Max Concurrent Messages | `ThrottlingConcurrentMessages` | `1` |
| Timed Emission Interval | `ThrottlingTimedInterval` | `1` |
| Synchronous Timeout Interval | `ThrottlingSynchronousTimeout` | `60` |

Throttling caps how fast empty transactions enter the framework — useful if downstream work cannot keep pace with the timer.

## 3.3 Inactivity monitoring

| Label | Tag | Default |
|-------|-----|---------|
| Enable Inactivity Monitor | `CheckInactivity` | false |
| Min. Transactions to Expect | `InactivityTransactionCount` | `1` |
| Monitoring Interval | `InactivityPolling` | `500` |
| Times to Monitor | `MonitoringTime` | (time-of-day default) |
| Days to Exclude from Monitoring | `InactivityExcludedDays` | `""` |
| Include Errors in Transaction Count | `InactivityIncludeErrors` | false |

When enabled, failing to emit enough transactions in the monitoring window triggers `notifyListenersOnError`.

---

# 4. Runtime algorithms

## 4.1 Payload

Static byte array — not read from disk or generated per tick:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<XCSData/>
```

No transaction attributes are set by this module (empty `TransactionAttributes` passed to `notifyListeners`).

## 4.2 Error handling

- Invalid **Trigger Interval** on engage: error logged, listener error notification, **no scheduler started**.
- Runtime errors inside `doListening` follow base `notifyListeners` / listener error paths.

## 4.3 Threading

Single-thread scheduled executor; ticks are serialized. Overlapping route work from a slow prior tick can stack if interval is shorter than route duration — combine with throttling or longer intervals.

---

# 5. Transaction attributes

No module-registered attributes. Standard originating/current listener attributes from `initializeData` / `loadTransactionAttributes` apply.

---

# 6. Worked example

**Goal:** Run a nightly cleanup processor every hour during business hours.

1. Null (Empty/Trigger) listener with **Trigger Interval** = `3600` (1 hour).
2. Configure scheduler start/end and exclude weekends.
3. Downstream processor performs cleanup; empty `<XCSData/>` is sufficient if logic is entirely attribute-driven or external.

---

# 7. Known quirks

1. **Fixed empty XML** — always the same payload; no templating or attribute injection by this listener.
2. **1-second initial delay** before the first tick (`scheduleAtFixedRate(..., 1L, ...)`).
3. **`PollingInterval` default -1** in UI descriptor — must be configured to a valid positive integer.
4. **No `startListening` override** — behavior tied to engage/disengage lifecycle.
5. **Distinct from Static Polling** — Static Polling reads a file; Null emits built-in empty XML.

---

# 8. Operational recommendations

| Goal | Approach |
|------|----------|
| Cron-like behavior | Set interval + scheduler windows / exclude days |
| Avoid overlapping runs | Enable throttling or lengthen interval |
| Prove route health | Pair with inactivity monitor expecting N ticks per window |
| Real payload needed | Use Static Polling or another listener instead |

---

# 9. Source index

| Topic | Path |
|-------|------|
| NullListener | `com/pilotfish/eip/modules/internal/NullListener.java` |
| AbstractListener | `com/pilotfish/eip/extend/AbstractListener.java` |

*Deep-dive documentation from WAR decompile — 26R1.11 — August 2026.*

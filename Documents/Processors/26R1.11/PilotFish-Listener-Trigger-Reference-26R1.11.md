---
title: "PilotFish Listener Trigger Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **triggers another listener** from within a running route -- it can activate a listener, deactivate it, run it for a timed window, or fire a single cycle passing the current transaction data. This enables orchestration patterns where one route controls the lifecycle of another.

![At a glance (plain English)](../../_shared/overview-images/overview-listener-trigger.png){ width=95% }

- **Run One Cycle** fires the target listener once with current transaction context.
- **Activate** starts the target listener.
- **Deactivate** stops it (optionally after a timed window).
- **Triggerable listeners** can be invoked directly with current data.

\newpage

# Purpose

Deep dive into **Listener Trigger** (`ListenerTriggeringProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-internal` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.internal.ListenerTriggeringProcessor` |
| Handler | `com.pilotfish.eip.modules.internal.ListenerTriggeringHandler` |
| Type string | `Listener Trigger` |
| Help ID | `console.processor.listener_triggering` |
| Categories | `PILOT_FISH` |

---

# 1. High-level behavior

Delegates to `ListenerTriggeringHandler.executeListenerTriggering(manager, data, this)`:

1. Resolve listener by **ServiceName** via `TransactionUtilities.getListener(name)`.
2. If listener is null -> throw `EIPException`.
3. If listener is `TriggerableListener` and currently listening -> `TriggerableListenerUtils.trigger(...)` with current data stream.
4. If **Run One Cycle** = true:
   - Create new `TransactionData` with imported attributes.
   - Launch `doListening(triggerData)` on a new NTM thread.
5. Else:
   - If **Activate** = true and not listening -> `startListening()`.
   - If **Deactivate** = true:
     - If not activated in this call -> `stopListening()` immediately.
     - If activated -> schedule `stopListening()` after **Wait Time Window** seconds.

---

# 2. Configuration reference

## 2.1 Target Listener

| Property | Value |
|----------|-------|
| **Tag** | `ServiceName` |
| **Type** | Listener selector |
| **Tooltip** | The listener name to be targeted; should be Triggerable-enabled. |

## 2.2 Run One Cycle

| Property | Value |
|----------|-------|
| **Tag** | `RUN_ONCE` |
| **Type** | Boolean |
| **Default** | `false` |
| **Tooltip** | Runs one cycle, passing current transaction data/attributes. Overrides activate/deactivate. |

## 2.3 Activate Listener

| Property | Value |
|----------|-------|
| **Tag** | `ENABLE_LISTENER_ACTION` |
| **Type** | Boolean |
| **Default** | `true` |
| **Visible when** | Run One Cycle = false |

## 2.4 Deactivate Listener

| Property | Value |
|----------|-------|
| **Tag** | `DISABLE_LISTENER_ACTION` |
| **Type** | Boolean |
| **Default** | `true` |
| **Visible when** | Run One Cycle = false |

## 2.5 Wait Time Window

| Property | Value |
|----------|-------|
| **Tag** | `ACTION_WAIT_TIME` |
| **Type** | Time (seconds) |
| **Default** | `30` |
| **Visible when** | Deactivate = true |

## 2.6 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 3. Transaction attributes

None directly written. Run One Cycle imports all current attributes into the triggered listener's context.

---

# 4. Known quirks and caveats

1. **Async execution** -- Run One Cycle launches on a separate NTM thread; the calling route continues immediately.
2. **Timer-based deactivation** -- uses `NTMThreadFactory.getSharedTimer().schedule()`.
3. **Wait time in seconds** -- multiplied by 1000 internally for milliseconds.
4. **Listener name resolution** -- uses `ServiceName` which may include `::` prefix for programmatic listeners.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Orchestration | Use to chain listener processing from a controlling route |
| One-shot processing | Run One Cycle for single-fire listener with current data |
| Timed window | Activate + Deactivate with Wait Time for batch-window patterns |

---

# 6. Source index

| Topic | Path |
|-------|------|
| ListenerTriggeringProcessor | `com/pilotfish/eip/modules/internal/ListenerTriggeringProcessor.java` |
| ListenerTriggeringHandler | `com/pilotfish/eip/modules/internal/ListenerTriggeringHandler.java` |

*Deep-dive -- Listener Trigger Processor -- 26R1.11 -- August 2026.*

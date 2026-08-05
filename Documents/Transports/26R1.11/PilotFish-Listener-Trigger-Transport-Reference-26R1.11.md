---
title: "PilotFish Listener Trigger Transport -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This transport does **not** write the transaction to an external system. Instead it **controls another listener**: turn it on, turn it off, leave it on for a timed window, or **run one listening cycle** (optionally feeding attributes into that cycle). Use it to orchestrate polling or triggerable listeners from a route.

![At a glance (plain English)](../../_shared/overview-images/overview-listener-trigger-transport.png){ width=95% }

- **Targets** a named listener (`ServiceName` / Target Listener).
- **Can fire** Triggerable listeners immediately with the current stream.
- **Can start/stop** ordinary listeners, with an optional wait window when both activate and deactivate are set.
- **Can run** one `doListening` cycle on a background NTM thread.

\newpage

# Purpose

Deep dive into **Listener Trigger** transport (`ListenerTriggeringTransport`) and shared **`ListenerTriggeringHandler`** in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-core-1.0.3.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.internal.ListenerTriggeringTransport` |
| Shared helper | `com.pilotfish.eip.modules.internal.ListenerTriggeringHandler` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../ListenerTriggeringTransport.java` |
| Transport type string | `Listener Trigger` |
| Description | `Enables and/or disables a specified listener` |
| Help ID | `console.transport.listener_trigger` |
| Category | `PILOT_FISH` |
| Interfaces | `AbstractConfiguration`, `AbstractReferencedListeners` |

Also used by `ListenerTriggeringProcessor` for the same handler logic.

---

# 1. Conceptual model

```text
executeTransport
  ListenerTriggeringHandler.executeListenerTriggering(manager, data, this)
        |
        v
 resolve Listener by ServiceName
        |
        +-- if TriggerableListener AND isListening
        |     TriggerableListenerUtils.trigger(name, stream, data, caller)
        |
        +-- if Run One Cycle
        |     spawn thread: ((AbstractListener)listener).doListening(cloned attrs)
        |
        +-- else
              [Activate?] startListening if not listening
              [Deactivate?]
                 if not just activated -> stopListening now
                 else schedule stopListening after Wait Time Window seconds
```

---

# 2. High-level behavior

Transport delegates entirely to the handler. Standard `AbstractTransport.sendData` wraps success/error.

## 2.1 Triggerable path (always considered first)

If the resolved listener is a `TriggerableListener`:

- If `isListening()` -> `TriggerableListenerUtils.trigger` with current data stream, transaction data, and caller (this transport).
- Else -> `EIPException` that it cannot be triggered while not listening.

This runs **before** Run One Cycle / activate / deactivate branching. Then activation logic may still run depending on flags.

## 2.2 Run One Cycle (`RUN_ONCE` = true)

Overrides activate/deactivate UI (dependent panels hidden when true):

1. Listener must be `AbstractListener` or error.
2. `data.newCallout()`; build new `TransactionData` and **import attributes** from current transaction (stream for trigger path already handled separately for Triggerables).
3. If transaction observer enabled, store `CalloutTicket` on trigger data attributes.
4. Start `NTMThreadFactory` thread named `"Listener Triggering Transport Thread"` running `doListening(triggerData)`.

## 2.3 Activate / Deactivate (`RUN_ONCE` = false)

| Activate | Deactivate | Behavior |
|----------|------------|----------|
| true | false | `startListening()` if not already listening |
| false | true | `stopListening()` if currently listening |
| true | true | Start if needed; schedule `stopListening` after **Wait Time Window** seconds on shared timer |
| false | false | No start/stop (Triggerable fire may still have occurred) |

Wait window value: `ACTION_WAIT_TIME` integer **seconds** * 1000 for `Timer.schedule`.

---

# 3. Configuration reference

## 3.1 Options (`ListenerTriggeringHandler.getConfigurationDescriptor`)

Descriptor title set by transport: `Trigger Transport`.

| UI label | Tag | Type | Default | Tab | Required | Nuances |
|----------|-----|------|---------|-----|----------|---------|
| Target Listener | `ServiceName` | Listener | `""` | Basic | Yes | Triggerable-capable recommended; storage may be `route::listener` URI |
| Run One Cycle | `RUN_ONCE` | Boolean | `false` | Basic | No | Hides activate/deactivate/wait when true; passes attributes into `doListening` |
| Activate Listener | `ENABLE_LISTENER_ACTION` | Boolean | `true` | Basic | No | Visible when Run One Cycle false |
| Deactivate Listener | `DISABLE_LISTENER_ACTION` | Boolean | `true` | Basic | No | Shows wait window when true |
| Wait Time Window | `ACTION_WAIT_TIME` | Time | `30` | Basic | No | Seconds; only meaningful when both activate and deactivate |

Default activate+deactivate both true => timed window behavior by default.

## 3.2 Inherited AbstractTransport

Standard send/complete/error. Batch sync false.

## 3.3 Referenced listener rename support

Implements `AbstractReferencedListeners`:

- `referencedProgramListenerNameIsUsed` -- splits `ServiceName` on `::`; compares second segment to listener name.
- `replaceProgramListenerName` -- replaces when raw `ServiceName` equals `oldName` (exact raw match; not the split form).

---

# 4. Transaction attributes

| Direction | Behavior |
|-----------|----------|
| Into Run One Cycle | Attributes imported onto new `TransactionData` for `doListening` |
| Triggerable path | Same `TransactionData` (with stream) passed to trigger util |
| Written by transport | None of its own |

Callout ticket stored on trigger attributes when observer enabled.

---

# 5. Worked example -- timed poll window

Target Listener = file polling listener; Run One Cycle = false; Activate = true; Deactivate = true; Wait = 60.

When the route hits this transport: listener starts (if stopped), runs for 60 seconds, then scheduled stop. Transaction body itself is not written to a sink.

---

# 6. Known quirks and caveats

1. **Defaults activate AND deactivate true** -- unexpected timed window if operators leave defaults.
2. **Triggerable + Run One Cycle** -- trigger attempt happens first; then Run One Cycle may also spawn `doListening`.
3. **Run One Cycle** new `TransactionData` gets attributes but not an explicit copy of the parent body stream in handler construction (listener cycle uses whatever `doListening` initializes).
4. **rename API asymmetry** -- `referencedProgramListenerNameIsUsed` understands `::` URIs; `replaceProgramListenerName` compares full raw value only.
5. **Async stop** -- deactivate-after-window uses shared timer; process exit may cancel pending stops unpredictably.
6. Description emphasizes enable/disable; Run One Cycle / Triggerable behavior are equally important.

---

# 7. Operational recommendations

| Goal | Guidance |
|------|----------|
| Fire triggerable once | Ensure target is listening; disable Run One Cycle if you only want trigger util |
| Single poll shot | Run One Cycle = true against AbstractListener poller |
| Temporary listen window | Activate + Deactivate + Wait Time Window |
| Avoid surprise window | Set Deactivate false when you only want start |
| Rename safety | Keep ServiceName format consistent with console listener references |

---

# 8. Source index

| Topic | Path under `war-pipeline/decompiled/eip-26R1.11/` |
|-------|---------------------------------------------------|
| ListenerTriggeringTransport | `com/pilotfish/eip/modules/internal/ListenerTriggeringTransport.java` |
| ListenerTriggeringHandler | `com/pilotfish/eip/modules/internal/ListenerTriggeringHandler.java` |
| Related processor | `com/pilotfish/eip/modules/internal/ListenerTriggeringProcessor.java` |
| AbstractTransport | `com/pilotfish/eip/extend/AbstractTransport.java` |
| Module JAR | `war-pipeline/jars/eip-26R1.11/xcs-modules-core-1.0.3.jar` |

---

# 9. Pipeline provenance

```text
PilotFish WARs/eip.war.hs.26R1.11
  -> xcs-modules-core-1.0.3.jar
  -> CFR decompile
  -> Documents/Transports/26R1.11/PilotFish-Listener-Trigger-Transport-Reference-26R1.11.(md|pdf)
```

*Deep-dive documentation from WAR decompile -- Listener Trigger Transport -- 26R1.11 -- August 2026.*

---
title: "PilotFish Exception Thrower Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **unconditionally throws an exception** with a configured message. Use it to force error handling, test exception branches, or reject transactions that reach an invalid state.

![At a glance (plain English)](../../_shared/overview-images/overview-exception-thrower.png){ width=95% }

- **Always throws** an `EIPException` with the configured message.
- **Message supports** PilotFish expression resolution for dynamic content.
- **Typically used** with conditional execution to throw only when conditions are met.
- **Simplest** processor -- single option, single line of logic.

\newpage

# Purpose

Deep dive into **Exception Thrower** (`ExceptionThrowerProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.other.ExceptionThrowerProcessor` |
| Type string | `Exception Thrower` |
| Categories | `PILOT_FISH` |

---

# 1. Conceptual model

```text
Transaction arrives
        |
        v
  Exception Thrower Processor
        |
        +-- throw EIPException(message)
        |
        v
  Error branch / exception handler
```

---

# 2. High-level behavior (`processData`)

1. Read configured **Message** (supports expression resolution).
2. `throw new EIPException(message)`.
3. (Method never returns.)

---

# 3. Configuration reference


## Message

| Property | Value |
|----------|-------|
| **UI label** | Message |
| **Tag** | `ExceptionMessage` |
| **Type** | String |
| **Default** | empty |
| **Required** | yes |

The exception message text. Supports PilotFish expressions.


## Inherited AbstractProcessor options

| Tag | Label | Default | Description |
|-----|-------|---------|-------------|
| `ExecuteProcessor` | Conditional Execution | `true` | When false (or expression evaluates false), the processor is skipped entirely. Supports PilotFish enhanced expressions. |

---

# 4. Transaction attributes

None written by this processor.

---

# 5. Known quirks and caveats

**Always throws** -- `processData` never returns normally.

**Use conditional execution** -- pair with ExecuteProcessor expression to throw only when conditions are met.

**Expression support** -- message resolved via `getStringValue` which supports PilotFish expressions.



---

# 6. Operational recommendations

| Goal | Guidance |
|------|----------|
| Testing | Place on error branches to verify exception handling works correctly |
| Validation | Use conditional execution to reject invalid transactions |
| Dynamic messages | Include transaction attributes or OGNL expressions in the message |


---

# 7. Source index

| Topic | Path |
|-------|------|
| Exception Thrower | `com/pilotfish/eip/modules/other/ExceptionThrowerProcessor.java` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |

*Deep-dive -- Exception Thrower Processor -- 26R1.11 -- August 2026.*

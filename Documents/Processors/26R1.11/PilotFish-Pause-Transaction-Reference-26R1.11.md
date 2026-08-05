---
title: "PilotFish Pause Transaction Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Pause Transaction is a processing step in PilotFish integration routes. It is part of the **eip.war.hs.26R1.11** WAR.

![At a glance (plain English)](../../_shared/overview-images/overview-pause-transaction.png){ width=95% }

\newpage

# Purpose

Deep dive into **Pause Transaction** processor (`PauseProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.3.jar` |
| Implementation class | `com.pilotfish.eip.modules.other.PauseProcessor` |
| Type string | `Pause Transaction` |
| Categories | `PILOT_FISH` |

---

# 1. High-level behavior (`processData`)

1. Read **Pause time (seconds)** value.
2. Call `Thread.sleep(seconds * 1000)`.
3. If interrupted, throw `EIPException`.
4. Return `data` unchanged.

---

# 2. Configuration reference

## 2.1 Pause time (seconds)

| Property | Value |
|----------|-------|
| **Tag** | `Period` |
| **Type** | Integer |
| **Default** | `5` |

Validation: `isConfigurationComplete()` requires value >= 0.

## 2.2 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 3. Known quirks and caveats

1. **Blocks thread** -- holds the processing thread for the configured duration.
2. **InterruptedException** -- thread interrupt causes transaction failure.
3. **Zero allowed** -- value of 0 is valid (no-op pause).
4. **No data change** -- transaction stream and attributes pass through unchanged.

---

# 4. Source index

| Topic | Path |
|-------|------|
| Pause Processor | `com/pilotfish/eip/modules/other/PauseProcessor.java` |

*Deep-dive -- Pause Transaction Processor -- 26R1.11 -- August 2026.*

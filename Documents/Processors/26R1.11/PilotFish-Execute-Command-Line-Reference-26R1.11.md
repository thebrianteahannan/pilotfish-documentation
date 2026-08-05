---
title: "PilotFish Execute Command Line Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **executes an operating system command** and optionally replaces the transaction data stream with the command's output. When results-in-data is disabled, the command runs silently and the stream passes through unchanged.

![At a glance (plain English)](../../_shared/overview-images/overview-execute-command-line.png){ width=95% }

- **Runs** a configured OS command via `CommandLineUtil.executeCommand()`.
- **Results in Data** mode replaces the transaction stream with command output.
- **Silent mode** preserves the original transaction data stream.
- **Command configuration** delegated to shared `CommandLineUtil` descriptor.

\newpage

# Purpose

Deep dive into **Execute Command Line** (`ExecuteCommandProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.other.ExecuteCommandProcessor` |
| Type string | `Execute Command Line` |
| Categories | `FILES` |

---

# 1. Conceptual model

```text
Transaction Data
        |
        v
  Execute Command Line Processor
        |
        +-- Results in Data = true  -> stream = command output
        +-- Results in Data = false -> stream unchanged, command runs silently
        |
        v
  Route continues
```

---

# 2. High-level behavior (`processData`)

1. Check **Results in Data** flag.
2. If false: create backup of `data`, create new empty `TransactionData` with same attributes/IDs,
   execute command on empty data, copy attributes back to backup, return backup (original stream preserved).
3. If true: execute command on original `data`, return result (stream replaced with command output).
4. Command execution delegated to `CommandLineUtil.executeCommand(loader, manager, data)`.

---

# 3. Configuration reference


## Results in Data

| Property | Value |
|----------|-------|
| **UI label** | Results in Data |
| **Tag** | `ResultsData` |
| **Type** | Boolean |
| **Default** | true |
| **Required** | no |

When true, command output replaces the transaction stream. When false, command runs silently (Advanced tab).


## Inherited AbstractProcessor options

| Tag | Label | Default | Description |
|-----|-------|---------|-------------|
| `ExecuteProcessor` | Conditional Execution | `true` | When false (or expression evaluates false), the processor is skipped entirely. Supports PilotFish enhanced expressions. |

---

# 4. Transaction attributes

Attributes may be set by `CommandLineUtil` during command execution. Command configuration options provided by `CommandLineUtil.getExecuteCommandLineConfigDescriptorWithData()`.

---

# 5. Known quirks and caveats

**Silent mode creates new TransactionData** -- attributes are copied but some state may be lost.

**Command config delegated** -- actual command, working directory, etc. configured via CommandLineUtil descriptor.

**Platform-dependent** -- command syntax varies by OS.



---

# 6. Operational recommendations

| Goal | Guidance |
|------|----------|
| External tools | Use for calling system utilities like scripts, converters, or file operations |
| Security | Restrict command execution in production; validate inputs to prevent injection |
| Timeout | Configure via CommandLineUtil options to avoid hanging on long-running commands |


---

# 7. Source index

| Topic | Path |
|-------|------|
| Execute Command Line | `com/pilotfish/eip/modules/other/ExecuteCommandProcessor.java` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |

*Deep-dive -- Execute Command Line Processor -- 26R1.11 -- August 2026.*

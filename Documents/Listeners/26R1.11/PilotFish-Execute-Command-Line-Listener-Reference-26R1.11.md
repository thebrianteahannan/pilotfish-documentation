---
title: "PilotFish Execute Command Line Listener -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

On a timer this listener **runs an operating-system command** (executable plus arguments), captures stdout/stderr, and sends the output to your route -- the same engine used by the Execute Command Line transport, but triggered by polling instead of mid-route.

![At a glance (plain English)](../../_shared/overview-images/overview-execute-command-line-listener.png){ width=95% }

- **Polls** on **Polling interval** (default 30s).
- **Command source:** Simple Config or Script File.
- **Timeout** and **Allow Failure** control error handling.
- **Sets** command string and exit code on attributes.

\newpage

# Purpose

Deep dive into the **Execute Command Line** listener in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-commandline-1.0.1.jar` |
| Core JAR | `xcs-core-1.2.6.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.other.ExecuteCommandLineListener` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../ExecuteCommandLineListener.java` |
| Listener type string | `Execute Command Line` |
| Description | `A listener that executes commands on the command line and passes the results along as a new transaction.` |
| Help ID | `(none in class)` |

> Derived from WAR bytecode (CFR). Narrative follows executable logic in decompiled sources.


# 1. High-level behavior

1. **Engage:** scheduler every **Polling interval** (default 30), 1s initial delay.
2. **Poll:** `CommandLineUtil.executeCommand(loader, manager, transactionData)`.
3. **Build command array** from Simple Config (command + comma-split params) or Script File path + params.
4. **Execute:** `Runtime.exec(command)` with stream reader threads; optional stdin pipe from transaction data (listener has empty input -- pipe rarely used).
5. **Output:** stdout (or error text on failure) copied to new `StringInputStream` on transaction data.
6. **Dispatch:** `notifyListeners(byteStream, attributes)`.

Includes inherited **Scheduling** tab via `getSchedulerConfigurationDescriptor()`.

---

# 2. Configuration reference

## 2.1 Listener-specific

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| Polling interval | `PollingInterval` | 30 | Seconds |

## 2.2 Command (from CommandLineUtil)

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| Command Source | `CmdSrc` | Simple Config | Simple Config or Script File (no Transaction Data option) |
| Command | `Cmd` | `""` | When Simple Config |
| Script | `Script` | `""` | File path when Script File |
| Params | `Params` | `""` | Comma-separated args (Simple Config splits `,`; config builder uses `, ` in generateXML) |
| Command timeout | `CommandTimeout` | 30 | Seconds |
| Allow Failure | `AllowFail` | false | Continue with error text in data |
| Pipe Data | `Data` | false | Hidden for listener (noData descriptor) |

---

# 3. Execution algorithm

1. Set `com.pilotfish.commandLine.command` to logged command string.
2. Start stdout/stderr reader threads; CountDownLatch (2 or 3 if pipe).
3. Await latch up to **Command timeout**; interrupt readers on timeout.
4. `process.waitFor(timeout)`.
5. Set `com.pilotfish.commandLine.exitCode`.
6. Non-zero exit or stderr: if !AllowFail throw; else put error text in output.
7. Empty output -> `"Command Succeeded\nNO OUTPUT"` or stdout text.

---

# 4. Transaction attributes

| Attribute | Type | Meaning |
|-----------|------|---------|
| `com.pilotfish.commandLine.command` | String | Full command for logging |
| `com.pilotfish.commandLine.exitCode` | Integer | Process exit code |

---

# 5. Worked example

PollingInterval=60, CmdSrc=Simple Config, Cmd=`/opt/scripts/export.sh`, Params=``, CommandTimeout=120, AllowFail=false.

Every minute script runs; stdout becomes transaction body; non-zero exit raises listener error.

---

# 6. Known quirks

1. **Tooltip on Polling interval** mentions "directory" (copied from file listener template).
2. **Params split** uses comma without trim in execute path (`split(",")`) vs trim in getCommandFromConfig.
3. **Process destroyed in finally** regardless of completion state.
4. **No Transaction Data command source** for listener variant.

---

# 7. Operational recommendations

- Run with least-privilege OS user for eiPlatform.
- Set CommandTimeout above worst-case script runtime.
- Use Allow Failure only when route handles error text intentionally.

---

# 8. Source index

| Topic | Path |
|-------|------|
| ExecuteCommandLineListener | `com/pilotfish/eip/modules/other/ExecuteCommandLineListener.java` |
| CommandLineUtil | `com/pilotfish/eip/util/CommandLineUtil.java` |

# Inherited AbstractListener options

From `AbstractListener.getBaseConfiguration()` (Advanced, Throttling, Inactivity tabs):

| Label | Tag | Default |
|-------|-----|---------|
| Initialize on trigger only | `IS_TRIGGERABLE_LISTENER` | false |
| Allow command-line invocation | `CLIAllowed` | false |
| Restart on listening error | `RESTART_ON_ERROR_TAG` | false |
| FIFO Queue Name | `FIFOQueueName` | `""` |
| FIFO Queue Delay | `FIFOQueueDelay` | `500` |
| Throttling Mode | `ThrottlingMode` | None |
| Throttling Mechanism | `ThrottlingMechanism` | Blocking |
| Max Concurrent Messages | `ThrottlingConcurrentMessages` | `1` |
| Timed Emission Interval | `ThrottlingTimedInterval` | `1` |
| Synchronous Timeout Interval | `ThrottlingSynchronousTimeout` | `60` |
| Enable Inactivity Monitor | `CheckInactivity` | false |
| Min. Transactions to Expect | `InactivityTransactionCount` | `1` |
| Monitoring Interval | `InactivityPolling` | `500` |
| Times to Monitor | `MonitoringTime` | builder default |
| Days to Exclude from Monitoring | `InactivityExcludedDays` | `""` |
| Include Errors in Transaction Count | `InactivityIncludeErrors` | false |

Scheduling (when descriptor includes scheduler): `SchedulerStartTag`, `SchedulerEndTag`, `ExcludeDaysTag`, `ExcludeDatesTag`, `TimeZone`.


*Deep-dive documentation from WAR decompile -- 26R1.11 -- August 2026.*

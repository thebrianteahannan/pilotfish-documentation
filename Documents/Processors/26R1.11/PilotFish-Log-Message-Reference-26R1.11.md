---
title: "PilotFish Log Message Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **writes a custom message to the EIP server log** (`eip.log`) at a chosen severity level. Optionally appends the originating and transaction IDs for traceability.

![At a glance (plain English)](../../_shared/overview-images/overview-log-message.png){ width=95% }

- **Writes** a configurable message to `eip.log`.
- **Supports** FATAL, ERROR, WARN, INFO, DEBUG log levels.
- **Optionally** prepends `[OID:...]` and `[TxID:...]` to the message.
- **Does not** modify the data stream.

\newpage

# Purpose

Deep dive into **Log Message** (`LogMessageProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.7.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.other.LogMessageProcessor` |
| Type string | `Log Message` |
| Help ID | `console.processor.log_message` |
| Categories | `FILES` |

---

# 1. High-level behavior (`processData`)

1. Read **AppendTxID** boolean (no-data variant).
2. Get `Logger` from `EIPLogManager2.getModuleLogger()`.
3. Build header: if AppendTxID, prepend `[OID:xxx] [TxID:xxx]` (only non-empty IDs).
4. Concatenate header + **Message** (resolved with expression support).
5. Dispatch by **Level**: `log.fatal/error/warn/info/debug(message)`.
6. Unknown level defaults to `info`.
7. Return `data` unchanged.

---

# 2. Configuration reference

## 2.1 Message to Log

| Property | Value |
|----------|-------|
| **Tag** | `Message` |
| **Type** | String |
| **Default** | empty |
| **Required** | yes |
| **Tooltip** | The message to write to the eip.log file |

## 2.2 Log Level

| Property | Value |
|----------|-------|
| **Tag** | `Level` |
| **Type** | Multiple choice |
| **Choices** | `FATAL`, `ERROR`, `WARN`, `INFO`, `DEBUG` |
| **Default** | `INFO` |

## 2.3 Append TxID

| Property | Value |
|----------|-------|
| **Tag** | `AppendTxID` |
| **Type** | Boolean |
| **Default** | `false` |
| **Tooltip** | If enabled, the OID and TxID will be appended to log message |

## 2.4 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 3. Transaction attributes

None written by this processor.

---

# 4. Known quirks and caveats

1. **AppendTxID read without data** -- uses `getBooleanValue(TAG)` (no-data), so this value is not expression-resolved.
2. **Module logger** -- writes to the module-level Log4j logger, not the server logger.
3. **Expression support in message** -- the Message field is resolved via `getStringValue(tag, data)`, supporting dynamic expressions.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Debug tracing | Use DEBUG level with AppendTxID=true |
| Production alerts | Use ERROR/FATAL for exception-path logging |
| Performance | Avoid DEBUG level on high-volume routes in production |

---

# 6. Source index

| Topic | Path |
|-------|------|
| Log Message processor | `com/pilotfish/eip/modules/other/LogMessageProcessor.java` |

*Deep-dive -- Log Message Processor -- 26R1.11 -- August 2026.*

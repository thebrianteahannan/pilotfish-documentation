---
title: "PilotFish Database Reporting Listener -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This is an **audit trail writer** attached to your integration route. When selected modules start, finish, or error at configured stage types, it records status rows (and optionally a snapshot of transaction data) into a separate **reporting database** whose SQL is driven by a properties file you provide.

![At a glance (plain English)](../../_shared/overview-images/overview-database-reporting-listener.png){ width=95% }

- **Listens** for stage begin/end/error events — not folder or socket polling.
- **Filters** by system name/type, module names, and stage types (Listener, Transport, etc.).
- **Queues** work to a background JDBC thread so route stages are not blocked for long.
- **Inserts** via named SQL in a configuration file (lookups, snapshots, status tables).

\newpage

# Purpose

Deep dive into the **Database Reporting** stage listener in **`eip.war.hs.26R1.11`**: event registration, snapshot handling, JDBC properties file contract, async reporting thread, and configuration.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-reporting-1.0.1.jar` (reporting package) |
| Core JAR | `xcs-core-1.2.6.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.reporting.ReportingStageListener` |
| Base class | `AbstractReportingStageListener` |
| Module type | `STAGE_LISTENER` (not a route listener) |
| Listener type string | `Database Reporting` |
| Description | `Performs insertions into a reporting database at various defined stages and modules.` |
| Synchronous | `true` (stage callback returns quickly; DB work is async) |

**Related classes:**

| Class | Role |
|-------|------|
| `ReportingStageListener` | Event capture, queue push, JDBC prep |
| `ReportingEvent` | `operate()` — lookups + inserts from properties |
| `AbstractReportingStageListener` | Shared event-filter configuration |

> Derived from WAR bytecode (CFR).

---

# 1. High-level behavior

1. At class load, a static **`EventReportingThread`** starts (100 ms sleep loop).
2. When a subscribed **stage event** fires, `handleEvent`:
   - Lazily loads JDBC connection + **Config File** properties (first event)
   - Optionally copies transaction stream to file cache for snapshot
   - Builds index key map from **Index Keys / Values** table
   - Pushes `ReportingEvent` onto a static queue
3. Background thread calls `ReportingEvent.operate(properties, connection)` for each queued event.
4. On SQL failure, connection marked unprepared (`setPrepared(false)`) for reconnect on next event.
5. On **system shutdown**, reporting thread interrupted and connection closed.

```text
StageBegin/End/Error on matched module
  handleEvent()
    [first time] load ConfigFile properties, JDBC connect
    optional: copy data stream to cache for snapshot
    push ReportingEvent -> queue

EventReportingThread (every ~100ms)
  pop ReportingEvent
  operate() -> lookup LU_* rows, insert snapshot/status
```

---

# 2. Configuration reference

## 2.1 Event filtering (from `AbstractReportingStageListener`)

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| System Name | `SystemName` | `Any` | Source/target system filter |
| System Type | `SystemType` | `Source` (index 0) | Radio: Source / Target |
| Module Name(s) | `ModuleNames` | `Any` | Comma-separated list |
| Use FORKING | `USE_FORKING` | false | Stage type toggles |
| Use JOINING | `USE_JOINING` | false | |
| Use LISTENER | `USE_LISTENER` | **true** | |
| Use POSTPROCESSOR | `USE_POSTPROCESSOR` | false | |
| Use PROCESSOR | `USE_PROCESSOR` | false | |
| Use ROUTING | `USE_ROUTING` | false | |
| Use TRANSFORMATION | `USE_TRANSFORMATION` | false | |
| Use TRANSPORT | `USE_TRANSPORT` | **true** | |
| Use XSLT | `USE_XSLT` | false | |
| Report Stage Beginnings | `ReportStageStart` | true | Events tab |
| Report Stage Completions | `ReportStageEnd` | true | |
| Report Stage Errors | `ReportStageError` | true | |

`getRequiredEventTypes()` builds `StageListenerEventType` entries for each enabled combination of module name × stage type × event type.

## 2.2 Reporting tab

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| Configuration File | `ConfigFile` | `""` | **Required** path to JDBC SQL properties |
| Report Scope | `Scope` | `Transaction` (index 0) | `Transaction` or `Process` |
| Report Status Detail | `StatusDetail` | `""` | Free-text status |
| Take Snapshot | `TakeSnapshot` | false | Copy transaction stream to reporting DB |
| Snapshot MIME Type | `SnapshotMIMEType` | `1` | Lookup key for mime type LU |
| Client Name | `Client` | `""` | Client LU key |

## 2.3 Indexing tab

| Label | Tag | Notes |
|-------|-----|-------|
| Index Keys / Values | `IndexedData` | Table of name + evaluation expression pairs → stored on event (TreeMap) |

## 2.4 Process tab

| Label | Tag | Default |
|-------|-----|---------|
| Process Context | `ProcessContext` | `""` |
| Process Component Count | `ProcessComponents` | `0` |

Visible when scope/process reporting applies.

## 2.5 Connection tab

| Label | Tag | Required |
|-------|-----|----------|
| User name | `UserName` | No |
| Password | `Password` | No |
| JDBC driver | `JdbcDriver` | Yes |
| JDBC URL | `JdbcURL` | Yes |
| Test Connection | (button) | `TestSqlConnection` |

---

# 3. Properties file contract (`ReportingEvent.operate`)

The configuration file is a standard Java **`Properties`** file loaded from **Config File** path. Keys referenced in decompiled code include (non-exhaustive — your file defines full SQL):

| Property prefix | Purpose |
|-----------------|--------|
| `query.lu.*` / `insert.lu.*` | Lookup/insert for client, interface, route, stage, statusType, mimeType |
| `insert.snapshot` / `query.snapshot` | CLOB snapshot storage |
| Process/transaction IQU and status insert keys | Used in `iquProcess`, `iquTransaction`, `insertProcessStatus`, `insertTransactionStatus` |

**Status type mapping:**

| Event | `_LU_statusType` |
|-------|------------------|
| StageBegin | `Began` |
| StageEnd | `Completed` |
| StageError | `Errored` (message from exception chain) |

**Process scope:** When `Scope` = `Process`, process-level inserts run; transaction ID split on `.` into main/sub IDs.

**Interface name:** Attribute `INTERFACE_NAME` if set, else route context name.

---

# 4. Runtime algorithms

## 4.1 Snapshot path

When **Take Snapshot** is true and transaction has a data stream:

1. Stream copied to EIP file cache; transaction stream replaced with cache input
2. `InputStreamReader` on cache passed into `ReportingEvent`
3. `operate` inserts CLOB via `NamedPreparedStatement` and resolves snapshot ID

## 4.2 Async queue

Static `LinkedList` queue — `push`/`pop` synchronized. Single consumer thread; no batching beyond sequential `operate` calls.

## 4.3 Connection sharing

Static singleton `Connection` shared across all reporting listener instances in the JVM. Replaced when `set(Connection, Properties)` runs.

## 4.4 Config file load failure

Empty catch on `FileInputStream` load — failed load leaves empty properties; downstream SQL likely fails at runtime.

---

# 5. Transaction attributes

Reporting reads attributes from the **transaction under observation** (copied to string map in `ReportingEvent`). It does not register outbound listener attributes. Runtime reads include:

| Key | Use |
|-----|-----|
| `com.pilotfish.eip.process.ProcessInstanceId` | Process ID when scope involves process |
| `INTERFACE_NAME` | Override interface label |

Index table evaluations are stored on the event object, not as standard transaction attributes.

---

# 6. Worked example

**Setup:** Report Stage End on **Transport** modules `OutboundFile`, Scope = Transaction, Take Snapshot = true, ConfigFile points to `reporting.sql.properties`.

1. Transport stage completes successfully on `OutboundFile`.
2. `handleEvent` copies payload to cache, queues event with stage/route/interface metadata.
3. Background thread runs lookups for route/stage/status, inserts snapshot CLOB, inserts transaction status row linking snapshot ID.
4. Route continues without waiting for INSERT completion (beyond minimal queue push).

If JDBC fails, error logged and `isPrepared` reset — next event attempts new connection.

---

# 7. Known quirks

1. **Stage listener, not route listener** — configure on stage listener slot in route editor, not as inbound listener.
2. **Static global queue and connection** — all reporting listeners share one JDBC connection and one worker thread.
3. **Legacy driver API** — `Class.forName(...).newInstance()` for driver load.
4. **Config file load errors swallowed** — missing/invalid file fails silently at load.
5. **Duplicate descriptor entries** — `ReportingStageListener` re-adds `Report Stage Errors` on Events tab (also on base descriptor).
6. **Synchronous flag** — `isSynchronous()` true for stage framework; DB still async via queue.
7. **Transaction ID parsing** — IDs with `.` split into main and sub components for reporting schema.

---

# 8. Operational recommendations

| Goal | Suggested settings |
|------|--------------------|
| Minimal reporting DB load | Report errors only; disable snapshots |
| Full audit | Begin + End + Error; snapshot on critical transports |
| Process-level metrics | Scope = Process; set Process Context |
| Reliable JDBC | Test Connection; monitor logs for "resetting connection" |
| Custom dimensions | Index Keys / Values table with attribute expressions |

---

# 9. Source index

| Topic | Path |
|-------|------|
| ReportingStageListener | `com/pilotfish/eip/modules/reporting/ReportingStageListener.java` |
| AbstractReportingStageListener | `com/pilotfish/eip/modules/reporting/AbstractReportingStageListener.java` |
| ReportingEvent | `com/pilotfish/eip/modules/reporting/ReportingEvent.java` |

*Deep-dive documentation from WAR decompile — 26R1.11 — August 2026.*

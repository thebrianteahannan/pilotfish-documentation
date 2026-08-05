---
title: "PilotFish Database Table Insert Stage Listener -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This **stage listener** writes simple audit rows to a database table whenever configured modules hit stage begin, end, or error events. You map table columns to literal values or expressions; inserts run on a background thread so the route keeps moving.

![At a glance (plain English)](../../_shared/overview-images/overview-database-table-insert-stage-listener.png){ width=95% }

- **Fires** on stage events (same filters as Database Reporting base).
- **Builds** `INSERT INTO ... VALUES (?)` from your column table.
- **Enriches** context with route/stage/error attributes before insert.
- **Queues** each insert — retries same event on failure after logging.

\newpage

# Purpose

Deep dive into the **Database Table Insert Stage Listener** in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Implementation class | `com.pilotfish.eip.modules.reporting.DatabaseInsertStageListener` |
| Base class | `AbstractReportingStageListener` |
| Module type | `STAGE_LISTENER` |
| Type string | `Database Table Insert Stage Listener` |
| Description | `Inserts data into specific columns in a specific table according to configuration.` |
| Synchronous | `false` |

---

# 1. High-level behavior

1. Static **`EventReportingThread`** (100 ms loop) shared at class load — same pattern as Database Reporting.
2. On matched stage event, `handleEvent`:
   - Clones all transaction attributes from the event transaction
   - Adds reporting helper attributes (error message/trace, event type, stage type name, route, interface)
   - Pushes `DatabaseInsert` (manager + transaction data) onto queue
3. Worker thread pops insert, opens **new JDBC connection per insert**, executes prepared INSERT, commits, closes connection.
4. On failure: logs error and **re-pushes the same insert** onto the queue (potential infinite retry).

```text
Stage event -> handleEvent -> push DatabaseInsert
EventReportingThread:
  getConnection(JdbcDriver, JdbcURL, User, Password)
  INSERT from TableColumns table
  commit, close
  [on error] push(insert) again
```

---

# 2. Configuration reference

## 2.1 Event filtering

Identical to **`AbstractReportingStageListener`** — see Database Reporting doc §2.1 (System Name, Module Names, USE_* stage types, Report Stage Begin/End/Error).

## 2.2 Query tab

| Label | Tag | Required | Notes |
|-------|-----|----------|-------|
| Table Name | `TableName` | Yes | Insert target |
| Columns | `TableColumns` | Yes | Table: Name (column), Value (evaluated string) |

INSERT built as:

```sql
insert into <TableName> (col1,col2,...) VALUES (?,?...);
```

All bound values via `statement.setString` — **no typed binding** per column.

## 2.3 Connection tab

Same as Database Reporting: `UserName`, `Password`, `JdbcDriver`, `JdbcURL`, Test Connection button.

---

# 3. Registered transaction attributes (design-time)

Populated in `handleEvent` for use in column value expressions:

| Attribute key | Source |
|---------------|--------|
| `com.pilotfish.report.errorExceptionTrace` | `getStackTrace()` if error exception present |
| `com.pilotfish.report.errorMessage` | `event.getErrorMessage()` |
| `com.pilotfish.report.eventTypeName` | `EventType.name()` |
| `com.pilotfish.report.stageName` | **`StageType.name()`** (not stage object name) |
| `com.pilotfish.report.routeName` | Route local name |
| `com.pilotfish.report.interfaceName` | Context name |

All attributes from the live transaction are copied first, so route attributes remain available in column evaluations.

---

# 4. Runtime algorithms

## 4.1 Column evaluation

`TableConfigurationItem.convertInputToMetaObject` resolves **Value** cells against `TransactionData` built in `handleEvent`.

## 4.2 Connection per operation

Unlike Database Reporting's shared connection, each successful path:

1. `Class.forName(JdbcDriver)`
2. `DriverManager.getConnection(JdbcURL, UserName, Password)`
3. executeUpdate + commit
4. close in `finally`

## 4.3 Failure retry

Catch block logs `"Exception encountered during event reporting - resetting connection."` and **`push(event)`** — failed insert re-queued without backoff.

## 4.4 Thread naming

Worker thread name: `"ReportingStageListener event reporting thread"` (same string as Database Reporting — shared naming in bytecode).

---

# 5. Worked example

**Config:** Report Stage Error on Processor `ValidateEDI`, table `STAGE_ERRORS`, columns:

| Name | Value |
|------|-------|
| ROUTE | `{com.pilotfish.report.routeName}` |
| MSG | `{com.pilotfish.report.errorMessage}` |
| EVT | `{com.pilotfish.report.eventTypeName}` |

When `ValidateEDI` processor errors:

1. Insert queued with evaluated strings
2. Background thread INSERTs one row
3. Route error handling continues without waiting for INSERT (async queue)

---

# 6. Known quirks

1. **Stage listener** — attach to route stage listener configuration, not inbound listener.
2. **All parameters as strings** — JDBC `setString` for every column.
3. **stageName attribute is StageType enum name** — e.g. `PROCESSOR`, not configured stage label.
4. **Retry loop on failure** — failed inserts re-queued indefinitely until success.
5. **No shared connection pooling** — new connection per insert.
6. **Error stack trace stored as Object** — `getStackTrace()` array stringified by JDBC layer behavior may be unhelpful; prefer errorMessage column.

---

# 7. Operational recommendations

| Goal | Suggestion |
|------|------------|
| Lightweight audit | Report Stage Error only |
| Rich context | Map route + interface + custom transaction attrs in Columns table |
| Avoid retry storms | Monitor logs; fix JDBC errors promptly |
| Typed columns | Prefer Database Reporting + properties file for complex schemas |

---

# 8. Source index

| Topic | Path |
|-------|------|
| DatabaseInsertStageListener | `com/pilotfish/eip/modules/reporting/DatabaseInsertStageListener.java` |
| AbstractReportingStageListener | `com/pilotfish/eip/modules/reporting/AbstractReportingStageListener.java` |

*Deep-dive documentation from WAR decompile — 26R1.11 — August 2026.*

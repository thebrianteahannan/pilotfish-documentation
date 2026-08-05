---
title: "PilotFish Database Table (SQL) Listener -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Think of this as a **table drain**. On a schedule you set, it connects to a database, reads every row currently in a named table, turns those rows into XML transactions for your route, and **deletes each row** after it has been read so the same data is not picked up again on the next poll.

![At a glance (plain English)](../../_shared/overview-images/overview-database-table-sql-listener.png){ width=95% }

- **Polls** a JDBC table on a fixed interval (seconds).
- **Runs** `SELECT * FROM <table>` — table name is configuration, not parameterized SQL-XML.
- **Emits** one combined XML stream or one transaction per row (your choice).
- **Deletes** rows after read using all columns or a single key column.

\newpage

# Purpose

Deep dive into the **Database Table (SQL)** listener in **`eip.war.hs.26R1.11`**: polling, row-to-XML conversion, delete semantics, JDBC connection reuse, and every configuration option.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-db-1.0.1.jar` |
| Core JAR | `xcs-core-1.2.6.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.db.DatabaseTableListener` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../DatabaseTableListener.java` |
| Listener type string | `Database Table (SQL)` |
| Description | `Monitors a specified database table for new records` |
| Help ID | `console.listener.databasetable` |
| Categories | DATABASE, SQL |

> Derived from WAR bytecode (CFR). Narrative follows executable logic in `doListening`, `getElements`, and `deleteRow`.

---

# 1. High-level behavior

1. On **engage**, a single-thread scheduled executor runs `doListening()` at **Polling interval** (seconds). First execution is delayed **1 second**.
2. Each poll:
   - Initializes listener `TransactionData` and validates required fields
   - Opens or reuses a JDBC connection (`setAutoCommit(false)`)
   - Executes `SELECT * FROM <TableName>` (semicolon in table name is rejected)
   - For each row: builds XML under `<DataStream>` with child elements named after the table; each column becomes a child element
   - **Deletes** the row from the table (see §5)
   - Commits the JDBC transaction on success
3. On **disengage**, the scheduler shuts down. On **system shutdown**, connections are closed.

```text
engageListener()
  scheduleAtFixedRate(doListening, 1s, PollingInterval seconds)

doListening()
  checkConnection() -> SELECT * FROM table
  for each row:
      rowDataToXML -> deleteRow
      [SeparateTransaction?] notifyListeners(single row XML)
  [not SeparateTransaction?] notifyListeners(combined DataStream)
  connection.commit()
  [unless KeepConnection] closeConnections()
```

**Critical design point:** This is **not** a change-data-capture or cursor listener. Every poll reads **all rows currently in the table** and removes them. An empty table yields zero transactions.

---

# 2. Configuration reference (module-specific)

## 2.1 Basic

### Polling interval

| Property | Value |
|----------|-------|
| **UI label** | Polling interval |
| **Tag** | `PollingInterval` |
| **Type** | Time (seconds) |
| **Default** | none (required) |
| **Tooltip** | Time between poll attempts; must be positive non-zero. |

### Table name

| Property | Value |
|----------|-------|
| **UI label** | Table name |
| **Tag** | `TableName` |
| **Type** | String |
| **Default** | `""` |
| **Required** | Yes |

**Nuances:**

- Embedded directly in SQL: `SELECT * FROM ` + table and `DELETE FROM ` + table.
- Must **not** contain `;` — throws `EIPException` if present.
- Not quoted or schema-qualified by the listener; include schema in the name if your DB requires it (e.g. `dbo.MyQueue`).

### JDBC driver

| Property | Value |
|----------|-------|
| **UI label** | JDBC driver |
| **Tag** | `JdbcDriver` |
| **Tab** | Connection |
| **Required** | Yes |

Loaded via `Class.forName` and registered with `CommonDatabaseUtils.registerDriver`.

## 2.2 Connection (via `CommonDatabaseUtils.configurateDescriptor`)

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| JDBC URL | `JdbcURL` | `""` | Required |
| User name | `UserName` | `""` | Optional — if empty, `DriverManager.getConnection(url)` only |
| Password | `Password` | `""` | Used with username when username non-empty |
| Test Connection | (button) | — | Action `TestSqlConnection` |

## 2.3 Key field / delete scope

| Label | Tag | Default | Tooltip summary |
|-------|-----|---------|-----------------|
| Use key field | `UseKeyField` | false | Use one column as delete key |
| Key field | `KeyField` | `""` | Column name for key (visible when Use key field = true) |

**Delete row map:**

- **UseKeyField = false:** All columns (and null markers) participate in `DELETE ... WHERE col = ? AND ...`.
- **UseKeyField = true:** Only the key column (case-insensitive name match) is stored for delete. If no matching column value, throws `Invalid key field specified in configuration`.

## 2.4 Advanced

| Label | Tag | Default | Nuances |
|-------|-----|---------|---------|
| Keep connection | `KeepConnection` | false | When false, connection closed after each poll in `closeAll`; when true, reused across polls |
| Separate transaction | `SeparateTransaction` | false | When true, `notifyListeners` once per row; on error path commits instead of rollback |

**Immediate save:** `configDescriptor.setImmediateSave(true)`.

---

# 3. XML output shape

Root element: **`DataStream`**.

Each row: child element named **`TableName`** (same string as config).

Each non-null column: element named **`columnName`** with text content:

| JDBC type family | Formatting |
|------------------|------------|
| Date/time (91, 92, 93) | `yyyy-MM-dd'T'kk:mm:ss` |
| Numeric (2, 3, 6, 7, 8) | US locale number format, grouping disabled |
| Other | `toString()` |

Null columns are omitted from XML but still included in delete map when not using key field (as `IS NULL` in WHERE).

---

# 4. Inherited AbstractListener options

From `AbstractListener.getBaseConfiguration()` (Advanced, Throttling, Inactivity, Scheduling tabs):

| Label | Tag | Default |
|-------|-----|---------|
| Initialize on trigger only | `IS_TRIGGERABLE_LISTENER` | false |
| Allow command-line invocation | CLI allowed tag | false |
| Restart on listening error | `RESTART_ON_ERROR_TAG` | false |
| FIFO Queue Name | `FIFOQueueName` | `""` |
| FIFO Queue Delay | `FIFOQueueDelay` | `500` |
| Throttling Mode | `ThrottlingMode` | None |
| Throttling Mechanism | `ThrottlingMechanism` | Blocking / Queued |
| Max Concurrent Messages | `ThrottlingConcurrentMessages` | `1` |
| Timed Emission Interval | `ThrottlingTimedInterval` | `1` |
| Synchronous Timeout Interval | `ThrottlingSynchronousTimeout` | `60` |
| Enable Inactivity Monitor | `CheckInactivity` | false |
| Min. Transactions to Expect | `InactivityTransactionCount` | `1` |
| Monitoring Interval | `InactivityPolling` | `500` |
| Times to Monitor | `MonitoringTime` | builder default |
| Days to Exclude from Monitoring | `InactivityExcludedDays` | `""` |
| Include Errors in Transaction Count | `InactivityIncludeErrors` | false |

Scheduling: `SchedulerStartTag`, `SchedulerEndTag`, `ExcludeDaysTag`, `ExcludeDatesTag`, `TimeZone`.

Throttling limits emissions into the framework; it does not change SQL poll frequency.

---

# 5. Runtime algorithms

## 5.1 Row processing loop

`getElements` walks the `ResultSet`:

1. Lazily creates `Document` / `DataStream` root on first row
2. `extractColumnsInfo` — column names and JDBC types from metadata (order preserved in `LinkedHashMap`)
3. `rowDataToXML` — append row element, populate column children
4. `deleteRow` — prepared DELETE for that row
5. If **Separate transaction:** dispatch XML for **current row only** (root contains one row), reset root for next row
6. After loop, if **not** separate transaction and rows existed, dispatch combined `DataStream`

## 5.2 Error handling

On exception in `doListening`:

- If **SeparateTransaction:** `connection.commit()` (partial work may persist)
- Else: `connection.rollback()`
- `notifyListenersOnError` with `"Unexpected error while listening."`

## 5.3 Connection lifecycle

`checkConnection` creates connection if null/closed, sets `autoCommit(false)`.

`closeAll` closes statement/result set; closes connection unless **Keep connection** is true.

---

# 6. Transaction attributes

The listener does **not** register design-time transaction attribute metadata. Dispatch uses default listener attribute loading only. Payload is the **XML byte stream** described in §3.

---

# 7. Worked example

**Configuration:** Table `INBOUND_QUEUE`, Separate transaction = false, Use key field = false, Polling interval = 60s, Keep connection = true.

**Table state:**

| ID | PAYLOAD |
|----|---------|
| 1 | alpha |
| 2 | beta |

**Poll 1:**

1. SELECT returns 2 rows
2. One transaction with XML roughly:

```xml
<DataStream>
  <INBOUND_QUEUE><ID>1</ID><PAYLOAD>alpha</PAYLOAD></INBOUND_QUEUE>
  <INBOUND_QUEUE><ID>2</ID><PAYLOAD>beta</PAYLOAD></INBOUND_QUEUE>
</DataStream>
```

3. Both rows deleted; commit
4. **Poll 2:** empty result — no transaction

With **Separate transaction = true**, poll 1 emits **two** transactions (one row each).

---

# 8. Known quirks

1. **Full table scan every poll** — no `WHERE`, watermark, or status column filter in code.
2. **Delete-before-dispatch-commit ordering** — rows are deleted in the same JDBC transaction as the read; rollback on combined-mode error restores rows.
3. **Separate transaction error path commits** — partial rows may remain deleted if later rows fail.
4. **Table name injection** — table name is concatenated into SQL; must be trusted configuration only.
5. **No data source mode** — direct JDBC only (driver + URL + credentials).
6. **Column element names** — use JDBC metadata column names as XML tags (driver-dependent casing).
7. **Immediate save** enabled on descriptor.

---

# 9. Operational recommendations

| Goal | Suggested settings |
|------|--------------------|
| One message per row | Separate transaction = true |
| Bulk handoff to XML route | Separate transaction = false |
| High poll rate | Keep connection = true |
| Exactly-once handoff | Use dedicated queue table + key field delete |
| Least DB load | Longer polling interval + listener throttling |
| Safe table name | Schema-qualify in Table name; never user-supplied |

---

# 10. Source index

| Topic | Path under `war-pipeline/decompiled/eip-26R1.11/` |
|-------|---------------------------------------------------|
| DatabaseTableListener | `com/pilotfish/eip/modules/db/DatabaseTableListener.java` |
| CommonDatabaseUtils | `com/pilotfish/eip/util/CommonDatabaseUtils.java` |
| AbstractListener | `com/pilotfish/eip/extend/AbstractListener.java` |

*Deep-dive documentation from WAR decompile — 26R1.11 — August 2026.*

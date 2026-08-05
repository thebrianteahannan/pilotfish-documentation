---
title: "PilotFish Database Table (SQL) Transport -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Think of this as the **table inbox writer**. When a transaction finishes processing, this transport reads XML shaped like database rows and **inserts** (or **updates**) those rows into a named JDBC table. It is the outbound counterpart to the Database Table (SQL) listener's row XML.

![At a glance (plain English)](../../_shared/overview-images/overview-database-table-sql-transport.png){ width=95% }

- **Parses** XML whose child elements match the configured table name.
- **Maps** child column tags to JDBC column types from database metadata.
- **Inserts** every row, or **updates then inserts** when a key field is enabled.
- **Commits** once per transaction (rollback on any failure).

\newpage

# Purpose

This document is a **deep dive** into the **Database Table (SQL)** transport as shipped in **`eip.war.hs.26R1.11`**: XML-to-row mapping, upsert via key field, connection reuse, and JDBC type conversion.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-db-1.0.1.jar` |
| Core JAR | `xcs-core-1.2.6.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.db.DatabaseTableTransport` |
| Shared helper | `com.pilotfish.eip.util.CommonDatabaseUtils` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../DatabaseTableTransport.java` |
| Transport type string | `Database Table (SQL)` |
| Description | `Stores data as records in a specified database table.` |
| Help ID | `console.transport.databasetable` |
| Categories | `SQL`, `DATABASE` |

> Derived from WAR bytecode (CFR). Narrative follows executable logic in `executeTransport`.

---

# 1. Conceptual model

```text
TransactionData.dataStream (XML)
        |
        v
 checkConnection (JDBC, autoCommit=false)
        |
        v
 extractColumnsInfo(TableName) via DatabaseMetaData
        |
        v
 for each element child of document root:
      tag must equal TableName
      readRowDataFromElement (typed)
      [UseKeyField?] update; if 0 rows -> insert
      [else] insert
        |
        v
 connection.commit()
        |
        v
 [unless KeepConnection] close connection
```

Root element name is **ignored** for matching; only immediate element children are treated as rows.

---

# 2. High-level behavior (`executeTransport`)

1. `checkConnection(data)` -- load JDBC driver class, register via `CommonDatabaseUtils.registerDriver`, open `DriverManager` connection if null/closed, `setAutoCommit(false)`.
2. Parse transaction stream with `DocumentBuilder`.
3. `extractColumnsInfo(TableName)` -- `getColumns(null, null, tableName.toUpperCase(), "%")`; map `COLUMN_NAME` (upper) to JDBC `DATA_TYPE`.
4. If **Use key field** and key not in columns map -> `EIPException("Invalid key field...")`.
5. For each child of root: `insertRow` (element nodes only).
6. `connection_.commit()`.
7. On any exception: `rollback`, wrap as `EIPException("Error while performing transport : ...")`.
8. `finally`: close connection unless **Keep connection** is true.

`systemShutdown()` closes retained `connection_` if present.

---

# 3. XML and type algorithms

## 3.1 Expected XML shape

```xml
<AnyRoot>
  <MYTABLE>
    <COL_A>value</COL_A>
    <COL_B>2026-08-04T13:00:00</COL_B>
  </MYTABLE>
  <MYTABLE>
    <COL_A>other</COL_A>
  </MYTABLE>
</AnyRoot>
```

- Row element tag must equal **Table name** (case-insensitive).
- Column tags uppercased for metadata lookup; unknown column -> error.
- Text content is first direct text node of each column element only.

## 3.2 JDBC type conversion (`readRowDataFromElement`)

| JDBC type code | Handling |
|----------------|----------|
| 91 (`DATE`) | `SimpleDateFormat("yyyy-MM-dd'T'kk:mm:ss")` -> `java.sql.Date` |
| 92 (`TIME`) | same formatter -> `java.sql.Time` |
| 93 (`TIMESTAMP`) | same formatter -> `java.sql.Timestamp` |
| 2,3,6,7,8 (numeric) | `NumberFormat` US locale, no grouping; full string must parse |
| other | stored as `String` |

Nulls: columns absent from XML remain `null` in the row map. Inserts skip null columns; updates set `= null` SQL for null non-key columns.

## 3.3 Upsert (`UseKeyField`)

1. Build `UPDATE table SET col=? ... WHERE key = ?` (or `IS NULL` if key value null).
2. If `executeUpdate()` returns 0 -> `INSERT` with non-null columns only.

---

# 4. Configuration reference

## 4.1 Module + CommonDatabaseUtils options

| UI label | Tag | Type | Default | Tab | Required | Nuances |
|----------|-----|------|---------|-----|----------|---------|
| JDBC driver | `JdbcDriver` | JDBC driver | `""` | Connection | Yes | Class name; must be on classpath |
| Table name | `TableName` | String | `""` | (default) | Yes | Embedded in SQL (not parameterized) |
| JDBC URL | `JdbcURL` | String | `""` | Connection | Yes | Via `CommonDatabaseUtils.configurateDescriptor` |
| User name | `UserName` | String | `""` | Connection | No | Empty -> connect without credentials |
| Password | `Password` | Password | `""` | Connection | No | Used with username |
| Use key field | `UseKeyField` | Boolean | `false` | (default) | No | Enables update-then-insert |
| Key field | `KeyField` | String | `""` | (default) | When key on | Must exist in table metadata (uppercased) |
| Keep connection | `KeepConnection` | Boolean | `false` | Advanced | No | Retain field `connection_` across transactions |
| Separate transaction | `SeparateTransaction` | Boolean | `false` | Advanced | No | **Present in descriptor but unused by this transport** |
| Test Connection | (button) | Action `TestSqlConnection` | -- | Connection | No | Shared test action name |

## 4.2 Inherited AbstractTransport

From `AbstractTransport.sendData`:

1. `checkRequiredData(data)`
2. `executeTransport(data)`
3. On exception: `setTransactionStateError()` + `EIPException("Error executing transport", e)`
4. On success: `setTransactionStateComplete()`

`supportsBatchSynchronization()` returns `false`. Module type is `TRANSPORT`. No transport-specific inherited configuration panels beyond standard EIP module completeness.

---

# 5. Transaction attributes

This transport does **not** register design-time attribute keys and does not write target-file style attributes. Consumes only the data stream XML.

---

# 6. Worked example -- key-field upsert

Configuration:

- JDBC driver / URL for PostgreSQL (or other)
- Table name: `CLAIM_STAGE`
- Use key field: true
- Key field: `CLAIM_ID`

Input: two `<CLAIM_STAGE>` elements, one existing `CLAIM_ID`, one new.

Behavior:

1. Metadata loads all table columns.
2. Existing key -> UPDATE non-key columns; new key -> UPDATE affects 0 -> INSERT.
3. Single `commit()` for both rows.

---

# 7. Known quirks and caveats

1. **Separate transaction unused** -- UI option from `CommonDatabaseUtils` is never read; one JDBC commit wraps all rows.
2. **Metadata uppercases table** -- `getColumns(..., tableName.toUpperCase(), ...)` can fail on case-sensitive catalogs that store mixed-case names.
3. **Driver field** -- `driver_` instance field is passed to `registerDriver` but never assigned after instantiation inside `checkConnection` (re-register path relies on null check).
4. **Typo in error** -- connect failure message says `"databse"`.
5. **Date format uses `kk`** (1-24 hour) not `HH`.
6. **SQL identifiers unsanitized** -- table/column names concatenated into SQL strings.
7. **Not SQLXML** -- unlike Database (SQL) transport; purely element-to-column mapping.

---

# 8. Operational recommendations

| Goal | Guidance |
|------|----------|
| Pair with table listener | Emit compatible XML (table-named row elements) |
| Idempotent loads | Enable **Use key field** with a natural primary key |
| High volume | Enable **Keep connection** to avoid reconnect cost |
| Safer SQL | Prefer Database (SQL) transport / SQLXML for parameterized statements |
| Date columns | Format source values as `yyyy-MM-dd'T'HH:mm:ss` (mind `kk` semantics) |

---

# 9. Source index (this WAR)

| Topic | Path under `war-pipeline/decompiled/eip-26R1.11/` |
|-------|---------------------------------------------------|
| Database Table transport | `com/pilotfish/eip/modules/db/DatabaseTableTransport.java` |
| Common DB config helper | `com/pilotfish/eip/util/CommonDatabaseUtils.java` |
| Abstract transport base | `com/pilotfish/eip/extend/AbstractTransport.java` |
| Module JAR | `war-pipeline/jars/eip-26R1.11/xcs-modules-db-1.0.1.jar` |

---

# 10. Pipeline provenance

```text
PilotFish WARs/eip.war.hs.26R1.11
  -> xcs-modules-db-1.0.1.jar
  -> CFR decompile
  -> Documents/Transports/26R1.11/PilotFish-Database-Table-SQL-Transport-Reference-26R1.11.(md|pdf)
```

*Deep-dive documentation from WAR decompile -- Database Table (SQL) Transport -- 26R1.11 -- August 2026.*

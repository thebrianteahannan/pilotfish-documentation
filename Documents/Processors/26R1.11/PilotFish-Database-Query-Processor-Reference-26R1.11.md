---
title: "PilotFish Database Query Processor Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **executes a SQL query** against a database and stores the **first column of the first row** into a transaction attribute. Optionally throws an exception if the query returns results (exception-condition mode) or defaults to a fallback value on error.

![At a glance (plain English)](../../_shared/overview-images/overview-database-query-processor.png){ width=95% }

- **Executes** a parameterized `PreparedStatement` query.
- **Stores** the first result value into a named transaction attribute.
- **Supports** String, Clob, and InputStream return types.
- **Default Value** fallback on errors or empty results.
- **Exception Condition** mode throws when a result IS found.

\newpage

# Purpose

Deep dive into **Database Query Processor** (`DatabaseQueryProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-db-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.db.DatabaseQueryProcessor` |
| Type string | `Database Query Processor` |
| Categories | `DATABASE` |

---

# 1. Conceptual model

```text
SQL Query + Parameters
        |
        v
  Database Query Processor
        |
        +-- result found   -> setAttribute(attrName, value)
        +-- no result      -> use Default Value or no-op
        +-- exception mode -> throw if result exists
        |
        v
  Transaction continues (stream unchanged)
```

---

# 2. High-level behavior (`processData`)

1. Parse **Parameters** table into key-value pairs via `TableConfigurationItem`.
2. Open JDBC connection using configured driver/URL/credentials.
3. Create `PreparedStatement` with configured **Query**; bind parameters positionally.
4. Execute query, advance to first row.
5. Read first column as String:
   - **String**: store directly as attribute.
   - **Clob**: copy ASCII stream to cache, store cache InputStream.
   - **InputStream**: copy to cache, store cache InputStream.
6. If **Is Exception Condition** is true and result found -> throw `EIPException`.
7. On error: if **Default Value** is set, store it as attribute; otherwise throw.
8. Return `data` (stream unchanged).

---

# 3. Configuration reference


## Query

| Property | Value |
|----------|-------|
| **UI label** | Query |
| **Tag** | `DatabaseQuery` |
| **Type** | String |
| **Default** | empty |
| **Required** | yes |

SQL query to execute (supports ? placeholders).

## Attribute Name

| Property | Value |
|----------|-------|
| **UI label** | Attribute Name |
| **Tag** | `TransactionAttribute` |
| **Type** | String |
| **Default** | empty |
| **Required** | yes |

Transaction attribute to store the query result in.

## Parameters

| Property | Value |
|----------|-------|
| **UI label** | Parameters |
| **Tag** | `Parameters` |
| **Type** | Table (ID/Parameter) |
| **Default** | empty |
| **Required** | no |

Ordered parameter values bound to ? placeholders.

## User name

| Property | Value |
|----------|-------|
| **UI label** | User name |
| **Tag** | `UserName` |
| **Type** | String |
| **Default** | empty |
| **Required** | no |

Database username.

## Password

| Property | Value |
|----------|-------|
| **UI label** | Password |
| **Tag** | `Password` |
| **Type** | Password |
| **Default** | empty |
| **Required** | no |

Database password.

## JDBC driver

| Property | Value |
|----------|-------|
| **UI label** | JDBC driver |
| **Tag** | `JdbcDriver` |
| **Type** | JDBCDriver |
| **Default** | empty |
| **Required** | yes |

JDBC driver class.

## JDBC URL

| Property | Value |
|----------|-------|
| **UI label** | JDBC URL |
| **Tag** | `JdbcURL` |
| **Type** | String |
| **Default** | empty |
| **Required** | yes |

JDBC connection URL.

## Default Value

| Property | Value |
|----------|-------|
| **UI label** | Default Value |
| **Tag** | `Default` |
| **Type** | String |
| **Default** | empty |
| **Required** | no |

Fallback value when query fails or returns nothing.

## Is Exception Condition

| Property | Value |
|----------|-------|
| **UI label** | Is Exception Condition |
| **Tag** | `IsExceptionCondition` |
| **Type** | Boolean |
| **Default** | false |
| **Required** | no |

Throw exception when query returns a result (Advanced tab).


## Inherited AbstractProcessor options

| Tag | Label | Default | Description |
|-----|-------|---------|-------------|
| `ExecuteProcessor` | Conditional Execution | `true` | When false (or expression evaluates false), the processor is skipped entirely. Supports PilotFish enhanced expressions. |

---

# 4. Transaction attributes

User-configured attribute name receives the query result (String, or InputStream for Clob/stream types).

---

# 5. Known quirks and caveats

**First column only** -- `RS.getString(1)` always reads column 1 of row 1.

**No multi-row support** -- only first row is read; subsequent rows ignored.

**Connection not closed explicitly** -- connection close relies on GC after method exit (potential leak).

**Exception-condition dual path** -- throws even if Default Value is set when exception mode is on.

**Clob branch uses type check** -- `response instanceof Clob` checked after `getString()` which may not return Clob.



---

# 6. Operational recommendations

| Goal | Guidance |
|------|----------|
| Lookups | Ideal for single-value lookups like config flags or sequence numbers |
| Multi-row results | Use Database SQL Processor for full result set XML |
| Connection pooling | Use DataSource-based connection in production for better resource management |


---

# 7. Source index

| Topic | Path |
|-------|------|
| Database Query Processor | `com/pilotfish/eip/modules/db/DatabaseQueryProcessor.java` |
| Module JAR | `xcs-modules-db-1.0.1.jar` |

*Deep-dive -- Database Query Processor Processor -- 26R1.11 -- August 2026.*

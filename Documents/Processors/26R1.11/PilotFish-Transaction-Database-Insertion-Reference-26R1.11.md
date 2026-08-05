---
title: "PilotFish Transaction Database Insertion Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Inserts the transaction contents into a database table and sets transaction attributes to generated keys values.

![At a glance (plain English)](../../_shared/overview-images/overview-transaction-database-insertion.png){ width=95% }

- **Resolve JDBC connection parameters (Username, Password, Driver, URL).**
- **Resolve SQL query and parameter table.**
- **Copy transaction stream to EIP cache.**
- **Load JDBC driver class.**

\newpage

# Purpose

Deep dive into **Transaction Database Insertion** (`DatabaseInsertionProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-db-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.db.DatabaseInsertionProcessor` |
| Type string | `Transaction Database Insertion` |
| Categories | `DATABASE, ATTRIBUTES, PILOT_FISH` |

---

# 1. High-level behavior (`processData`)

1. Resolve JDBC connection parameters (Username, Password, Driver, URL).
2. Resolve SQL query and parameter table.
3. Copy transaction stream to EIP cache.
4. Load JDBC driver class.
5. Open connection with auto-commit=true.
6. Prepare statement with generated keys.
7. Set parameter index 1 to transaction stream (ASCII/Binary/BLOB/CLOB per config).
8. Set additional parameters from the Parameters table (index -> value).
9. If Use OUTPUT=true: executeQuery() and parse result set for IDs.
10. If Use OUTPUT=false: executeUpdate(), then getGeneratedKeys().
11. Store generated key values as attributes: com.pilotfish.dbi.{row}.{column}.
12. Reset transaction stream to cached copy.
13. Close statement and connection in finally block.

---

# 2. Configuration reference

## 2.1 Username

| Property | Value |
|----------|-------|
| **UI label** | Username |
| **Tag** | `Username` |
| **Type** | String |
| **Default** | `empty` |
| **Nuance** | JDBC connection username (required) |

## 2.2 Password

| Property | Value |
|----------|-------|
| **UI label** | Password |
| **Tag** | `Password` |
| **Type** | Password |
| **Default** | `empty` |
| **Nuance** | JDBC connection password (required) |

## 2.3 Driver

| Property | Value |
|----------|-------|
| **UI label** | Driver |
| **Tag** | `Driver` |
| **Type** | JDBC Driver |
| **Default** | `empty` |
| **Nuance** | JDBC driver class name (required) |

## 2.4 URL

| Property | Value |
|----------|-------|
| **UI label** | URL |
| **Tag** | `URL` |
| **Type** | String |
| **Default** | `empty` |
| **Nuance** | JDBC connection URL (required) |

## 2.5 Query

| Property | Value |
|----------|-------|
| **UI label** | Query |
| **Tag** | `Query` |
| **Type** | String |
| **Default** | `insert into records(transaction) output Inserted.ID values(?)` |
| **Nuance** | SQL query with ? placeholder for transaction data (required) |

## 2.6 Use 'OUTPUT'

| Property | Value |
|----------|-------|
| **UI label** | Use 'OUTPUT' |
| **Tag** | `TAG_USE_OUTPUT` |
| **Type** | Boolean |
| **Default** | `true` |
| **Nuance** | Use OUTPUT SQL operator (MS SQL Server) for retrieving inserted IDs |

## 2.7 Parameters

| Property | Value |
|----------|-------|
| **UI label** | Parameters |
| **Tag** | `Parameters` |
| **Type** | Table (Indices, Values) |
| **Default** | `empty` |
| **Nuance** | Additional query parameters by index |

## 2.8 Data Column Type

| Property | Value |
|----------|-------|
| **UI label** | Data Column Type |
| **Tag** | `TransactionType` |
| **Type** | Multiple Choice |
| **Default** | `ASCII Stream` |
| **Nuance** | How to bind transaction data: ASCII Stream, Binary Stream, BLOB, CLOB |

## Inherited AbstractProcessor options

| Property | Value |
|----------|-------|
| **UI label** | Conditional Execution |
| **Tag** | `ExecuteProcessor` |
| **Type** | Boolean (expression-capable) |
| **Default** | `true` |
| **Tab** | Conditional Execution |
| **Nuance** | When false (or expression resolves false), processor is skipped entirely. Supports enhanced expression toggle for complex conditions. |

---

# 3. Transaction attributes

Sets: com.pilotfish.dbi.{rowIndex}.{columnLabel} for each generated key column

---

# 4. Known quirks and caveats

1. Auto-commit is always true -- no transaction rollback support.
2. Use OUTPUT is specifically for Microsoft SQL Server OUTPUT Inserted.{col} syntax.
3. BLOB/CLOB binding uses java.sql stream methods -- driver must support them.
4. Connection is opened and closed per transaction (no connection pooling).
5. Parameter indices in the table must be numeric strings starting from 2 (1 is the data).

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Connection pooling | Consider Database SQL Processor with connection pooling for high-throughput |
| MS SQL | Enable Use OUTPUT with OUTPUT Inserted.ID in query for GUID columns |
| Data type | Use BLOB for binary data, ASCII Stream for text/XML |
| Error handling | Connection failures throw EIPException -- add error handling fork |

---

# 6. Source index

| Topic | Path |
|-------|------|
| Transaction Database Insertion processor | `com/pilotfish/eip/modules/db/DatabaseInsertionProcessor.java` |
| Module JAR | `xcs-modules-db-1.0.1.jar` |
| AbstractProcessor | `com/pilotfish/eip/extend/AbstractProcessor.java` |

*Deep-dive -- Transaction Database Insertion Processor -- 26R1.11 -- August 2026.*
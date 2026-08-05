---
title: "PilotFish Database Metadata Listing Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **connects to a database** via JDBC and produces an **XML listing of all tables**, their columns (name, type, size), and foreign key relationships. The XML replaces the transaction stream.

![At a glance (plain English)](../../_shared/overview-images/overview-database-metadata-listing.png){ width=95% }

- **Connects** using configured JDBC URL, driver, username, and password.
- **Queries** `DatabaseMetaData.getTables()` for all table metadata.
- **Lists** columns with name, type, and size for each table.
- **Includes** foreign key relationships via `getImportedKeys()`.
- **Outputs** structured `<DatabaseMetadata>` XML on the transaction stream.

\newpage

# Purpose

Deep dive into **Database Metadata Listing** (`DatabaseMetadataListingProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-db-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.db.DatabaseMetadataListingProcessor` |
| Type string | `Database Metadata Listing` |
| Categories | `DATABASE` |

---

# 1. Conceptual model

```text
JDBC Connection
        |
        v
  Database Metadata Listing Processor
        |
        +-- getTables(%) -> for each table:
        |     +-- getImportedKeys() -> <ForeignKeys>
        |     +-- getColumns(%)     -> <Columns>
        |
        v
  <DatabaseMetadata> XML on stream
```

---

# 2. High-level behavior (`processData`)

1. Load JDBC driver via `Class.forName(driver)`.
2. Open connection via `DriverManager.getConnection(url, user, pass)`.
3. Get `DatabaseMetaData` from connection.
4. Iterate `getTables(null, null, "%", null)`:
   - For each table, emit `<Table name="...">`.
   - Query `getImportedKeys()` -> emit `<ForeignKey fkColumn/refTable/refCol>`.
   - Query `getColumns(null, null, tableName, "%")` -> emit `<Column name/type/size>`.
5. Close connection in finally block.
6. Convert XML string to UTF-8 bytes, set as transaction stream.
7. Return `data`.

---

# 3. Configuration reference


## JDBC URL

| Property | Value |
|----------|-------|
| **UI label** | JDBC URL |
| **Tag** | `JDBC_URL` |
| **Type** | String |
| **Default** | empty |
| **Required** | yes |

JDBC connection URL.

## JDBC Driver

| Property | Value |
|----------|-------|
| **UI label** | JDBC Driver |
| **Tag** | `JDBC_DRIVER` |
| **Type** | JDBCDriver |
| **Default** | empty |
| **Required** | yes |

Fully qualified JDBC driver class name.

## Username

| Property | Value |
|----------|-------|
| **UI label** | Username |
| **Tag** | `JDBC_USER` |
| **Type** | String |
| **Default** | empty |
| **Required** | yes |

Database login username.

## Password

| Property | Value |
|----------|-------|
| **UI label** | Password |
| **Tag** | `JDBC_PASS` |
| **Type** | Password |
| **Default** | empty |
| **Required** | no |

Database login password.


## Inherited AbstractProcessor options

| Tag | Label | Default | Description |
|-----|-------|---------|-------------|
| `ExecuteProcessor` | Conditional Execution | `true` | When false (or expression evaluates false), the processor is skipped entirely. Supports PilotFish enhanced expressions. |

---

# 4. Transaction attributes

None written by this processor.

---

# 5. Known quirks and caveats

**Scans all tables** -- `getTables(null, null, "%", null)` returns system tables too on some DBMS.

**XML escaping** -- uses `StringEscapeUtils.escapeXml()` for table/column names.

**Connection not pooled** -- opens and closes a fresh JDBC connection each invocation.

**Close errors logged** -- `SQLException` on close is logged at error but not rethrown.



---

# 6. Operational recommendations

| Goal | Guidance |
|------|----------|
| Scope control | Use schema-filtered queries if you need only application tables |
| Sensitive data | Use encrypted password field; avoid hardcoding credentials |
| Performance | Cache results for large databases; metadata queries can be slow |


---

# 7. Source index

| Topic | Path |
|-------|------|
| Database Metadata Listing | `com/pilotfish/eip/modules/db/DatabaseMetadataListingProcessor.java` |
| Module JAR | `xcs-modules-db-1.0.1.jar` |

*Deep-dive -- Database Metadata Listing Processor -- 26R1.11 -- August 2026.*

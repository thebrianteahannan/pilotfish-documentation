---
title: "PilotFish PostgreSQL Copy Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

PostgreSQL Copy is a processing step in PilotFish integration routes. It is part of the **eip.war.hs.26R1.11** WAR.

![At a glance (plain English)](../../_shared/overview-images/overview-postgresql-copy.png){ width=95% }

\newpage

# Purpose

Deep dive into **PostgreSQL Copy** processor (`PostgresCopyProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-postgresql-1.0.0.jar` |
| Implementation class | `com.pilotfish.eip.modules.postgresql.PostgresCopyProcessor` |
| Type string | `PostgreSQL Copy` |
| Categories | `DATABASE` |

---

# 1. High-level behavior (`processData`)

1. Read JDBC URL, username, password, table name, file path, delimiter from config.
2. Validate delimiter is exactly one character; throw if not.
3. Load PostgreSQL driver via `Class.forName`.
4. Open JDBC connection, unwrap to `PGConnection`, get `CopyManager`.
5. Execute `COPY tableName FROM STDIN DELIMITER 'x' CSV` using `FileReader`.
6. Close connection in `finally` block.
7. Return `data` unchanged.

---

# 2. Configuration reference

## 2.1 Username

| **Tag** | `UserName` | **Tab** | Connection | **Required** | yes |

## 2.2 Password

| **Tag** | `Password` | **Tab** | Connection | **Required** | yes |

## 2.3 JDBC URL

| **Tag** | `JdbcURL` | **Tab** | Connection | **Required** | yes |
| **Tooltip** | JDBC String which describes the connection to a PostgreSQL database |

## 2.4 Table Name

| **Tag** | `TableName` | **Required** | yes |

## 2.5 Delimiter Character

| **Tag** | `Delimiter` | **Default** | `,` | **Required** | yes |
| **Tooltip** | Only single characters are valid |

## 2.6 File Path

| **Tag** | `FilePath` | **Required** | yes |
| **Tooltip** | Fully qualified path to the file being copied |

## 2.7 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 3. Known quirks and caveats

1. **File-based** -- reads from disk file, not the transaction stream.
2. **Single char delimiter** -- multi-char delimiters cause an exception.
3. **No connection pooling** -- opens and closes a new connection each call.
4. **SQL injection risk** -- table name is concatenated into the COPY command.
5. **Driver class loading** -- uses `Class.forName("org.postgresql.Driver")`.

---

# 4. Source index

| Topic | Path |
|-------|------|
| PostgreSQL Copy Processor | `com/pilotfish/eip/modules/postgresql/PostgresCopyProcessor.java` |

*Deep-dive -- PostgreSQL Copy Processor -- 26R1.11 -- August 2026.*

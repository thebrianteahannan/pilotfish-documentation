---
title: "PilotFish JDBC Lookup Context Manager Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **registers a database-backed lookup table** that downstream XSLT or processors can query by key. It connects to a JDBC database, optionally pre-caches results with a bulk query, and makes the lookup context available under a named "domain."

![At a glance (plain English)](../../_shared/overview-images/overview-jdbc-lookup-context.png){ width=95% }

- **Connects** to a JDBC database with configured credentials.
- **Pre-caches** key/value rows from a bulk SQL query.
- **Registers** a `JDBCLookupContext` under a domain name.
- **Supports** per-transaction or time-based cache refresh.

\newpage

# Purpose

Deep dive into **JDBC Lookup Context Manager** (`JDBCLookupContextProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.7.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.other.JDBCLookupContextProcessor` |
| Type string | `JDBC Lookup Context Manager` |

---

# 1. High-level behavior (`processData`)

1. Get or create `LookupContextManager` from attribute `com.pilotfish.LookupContextManager`.
2. Determine if cache should refresh:
   - **Per Transaction**: always refresh.
   - **By Elapsed Time**: refresh only if `cacheLifetime` has elapsed since `lastCacheUpdate`.
3. Establish JDBC connection (`Class.forName(driver)` + `DriverManager.getConnection`).
4. If refreshing: execute **Pre-Caching Query**, iterate `ResultSet`:
   - Read `"value"` column and `"key1"`, `"key2"`, ... columns.
   - Store in `cachedLookups` map as `LookupKey -> value`.
5. Create `JDBCLookupContext` with either a maintained connection or reconnection credentials.
6. Copy cached lookups into the context.
7. Close connection if not maintaining.
8. Register context under the configured **Lookup Domain**.
9. Return `data` (stream unchanged).

---

# 2. Configuration reference

## 2.1 Lookup Domain

| Property | Value |
|----------|-------|
| **Tag** | `LookupDomain` |
| **Type** | String |
| **Default** | empty |
| **Tooltip** | The desired "domain" name to use for look-ups |

## 2.2 Pre-Caching Query

| Property | Value |
|----------|-------|
| **Tag** | `PrecachingQuery` |
| **Type** | String |
| **Tooltip** | A query returning `value` and `key1`, `key2`, etc. columns |

## 2.3 Look-Up Query

| Property | Value |
|----------|-------|
| **Tag** | `LookupQuery` |
| **Type** | String |
| **Tooltip** | A query with `:key1`, `:key2` parameters returning `value` |

## 2.4 Pre-Establish Connection

| Property | Value |
|----------|-------|
| **Tag** | `KeepConnection` |
| **Type** | Boolean |
| **Default** | `false` |
| **Tab** | Advanced |

## 2.5 Cache Refresh Method

| Property | Value |
|----------|-------|
| **Tag** | `CacheRefreshMethod` |
| **Type** | Multiple choice |
| **Choices** | `Per Transaction`, `By Elapsed Time` |
| **Default** | `Per Transaction` |
| **Tab** | Advanced |

## 2.6 Cache Lifetime

| Property | Value |
|----------|-------|
| **Tag** | `CacheLifetime` |
| **Type** | Time (seconds) |
| **Default** | `0` |
| **Visible when** | Cache Refresh = By Elapsed Time |
| **Tab** | Advanced |

## 2.7 JDBC tab

| Tag | Label | Default |
|-----|-------|---------|
| `JDBC_Username` | Username | empty |
| `JDBC_Password` | Password | empty |
| `JDBC_Driver` | Driver | empty |
| `JDBC_URL` | URL | empty |

## 2.8 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 3. Transaction attributes

| Attribute key | Direction | Type |
|---------------|-----------|------|
| `com.pilotfish.LookupContextManager` | Read/Write | `LookupContextManager` |

---

# 4. Known quirks and caveats

1. **Key column naming** -- pre-cache query must alias columns as `key1`, `key2`, ... and `value` exactly.
2. **Connection not pooled** -- creates a new JDBC connection per refresh (unless KeepConnection=true).
3. **Cache is instance-level** -- `cachedLookups` and `lastCacheUpdate` are fields on the processor instance; shared across transactions on the same route.
4. **Elapsed time checked only at transaction time** -- not a background timer.
5. **Connection leak risk** -- if KeepConnection=true and processor is undeployed, the connection may not be closed.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| High-volume routes | Use By Elapsed Time with a reasonable lifetime to avoid per-txn DB hits |
| Connection pooling | Prefer JNDI DataSource externally; this processor uses direct DriverManager |
| Multi-key lookups | Structure pre-cache query with key1, key2 columns; lookup query with :key1, :key2 params |

---

# 6. Source index

| Topic | Path |
|-------|------|
| JDBC Lookup Context processor | `com/pilotfish/eip/modules/other/JDBCLookupContextProcessor.java` |
| Module JAR | `xcs-modules-other-1.0.7.jar` |

*Deep-dive -- JDBC Lookup Context Manager Processor -- 26R1.11 -- August 2026.*

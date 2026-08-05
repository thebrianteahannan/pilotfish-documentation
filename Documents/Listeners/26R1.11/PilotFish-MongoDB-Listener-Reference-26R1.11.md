---
title: "PilotFish MongoDB Listener -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

The **MongoDB Listener** runs a **MongoDB command on a schedule** (Find, Aggregate, Count, Insert, Update, Delete, or Bulk Write) and feeds the JSON result into your integration route. Think of it as scheduled database polling, but against MongoDB collections instead of SQL tables.

![At a glance (plain English)](../../_shared/overview-images/overview-mongodb-listener.png){ width=95% }

- **Polls** MongoDB at **Polling interval** (seconds).
- **Executes** one configured command per poll — output becomes transaction payload.
- **Shares** connection settings with MongoDB processor/transport via connection string + pool options.
- **Migrates** legacy `GET_REQUEST_FROM_FILE` / `QueryString` XML into modern filter JSON fields on load.

\newpage

# Purpose

Deep dive into the **MongoDB** listener in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-mongo-1.0.1.jar` |
| Core JAR | `xcs-core-1.2.6.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.db.mongo.MongoDbListener` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../MongoDbListener.java` |
| Listener type string | `MongoDB` |
| Description | `Performs MongoDB Operations` |
| Help ID | `console.listener.MongoDB` |
| Category | DATABASE |

**Shared utility:** `MongoDbModuleUtil` (same command engine as MongoDB processor).

---

# 1. High-level behavior

1. **`engageListener`** schedules `doListening` every **Polling interval** seconds (first after 1 s). Invalid interval → error notification, no schedule.
2. **`doListening`**: `initializeData()` → `checkRequiredData()` → `MongoDbModuleUtil.executeMongoOperation()` → `dispatchListeners(result stream, attributes)`.
3. **`systemShutdown`**: `MongoConnectionUtil.closeModuleConnections(this)`.
4. **`disengageListener`**: shuts down scheduler.

```text
engageListener -> scheduleAtFixedRate(doListening)

doListening()
  executeMongoOperation(module, data)
    getOrCreateMongoClient
    pick Command -> find|insert|update|...
    write JSON to EIP cache stream
  dispatchListeners(stream)
```

Each poll produces **one transaction** with the command output (possibly empty string for zero find results).

---

# 2. Listener-specific configuration

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| Polling interval | `PollingInterval` | `-1` (required) | Seconds between operations |

All Mongo operation fields come from `MongoDbModuleUtil.getConfigurationDescriptor()` plus `MongoConnectionUtil.getConnectionConfigDescriptor(true)`.

---

# 3. Command reference (summary)

| Command | Tag `Commands` | Primary inputs | Output shape |
|---------|----------------|----------------|--------------|
| Find | `Find` | Filter (config/file/data) | JSON doc or `[...]` array |
| Insert | `Insert` | Document JSON | Inserted docs JSON |
| Update | `Update` | Filter + document; Update type | UpdateResult JSON or matched doc |
| Delete | `Delete` | Filter; Delete type | DeleteResult or deleted doc |
| Count | `Count` | Optional filter | `{"CountResult":{"Count":N}}` |
| Aggregate | `Aggregate` | Pipeline JSON (filter source) | Iterable JSON |
| Bulk Write | `Bulk Write` | Bulk op list JSON | BulkWriteResult JSON |

**Filter / document sources** (`FilterOpt`, `DocOpt`): From Configuration, From Data, From File — with `FilterJson` / `DocJson` / `FilterFile` / `DocFile`.

**Advanced:** Write Concern, Read Preference, Read Concern, encodings (`FilterEncoding`, `DocumentEncoding` default UTF-8).

**Command-specific options:** Insert ordered, upsert, update type (Replace One / Update One / Update Many), delete type, return matched document, bulk write ordered.

---

# 4. Connection configuration (MongoConnectionUtil)

| Label | Tag | Purpose |
|-------|-----|---------|
| Connection String | `CONNECTION_STRING` | MongoDB URI |
| Use Credentials | `UseCredentials` | Username/password auth |
| User name / Password | `UserName`, `Password` | Credential pair |
| Auth Database | `AuthDbName` | Auth DB name |
| Credential Protocol | `CredentialProtocol` | SCRAM-SHA-1/256, etc. |
| Use Shared Connection | `UseSharedConnection` | Global named pool |
| Global Connection Name | `GlobalConnectionName` | Shared connection key |
| Max Pool Size | `MaxPoolSize` | Pool limit |
| Timeout | `Timeout` | Connect timeout |
| Max Connection Idle Time | `MaxConnectionIdleTime` | Idle ms |
| SSL Enabled / Allow Invalid Host | `SslEnabled`, `SslAllowInvalidHost` | TLS options |

Connections cached per module key in static map; module shutdown closes module-scoped clients.

---

# 5. Legacy configuration migration

`readConfiguration`:

| Legacy | Migration |
|--------|-----------|
| `GET_REQUEST_FROM_FILE` = true | Sets `FilterOpt` = From File; copies `InputFile` → `FilterFile` |
| `QueryString` non-empty | Sets `FilterOpt` = From Configuration; `FilterJson` = query string |

---

# 6. Runtime algorithms

## 6.1 Find

Empty filter → `collection.find()` all documents. Non-empty → `find(Document.parse(filter))`. Multiple docs → JSON array; single → one object; zero → empty string.

## 6.2 Delete

Requires filter. Delete One + Return Matched Document → returns document JSON instead of DeleteResult summary.

## 6.3 Update

Requires document JSON. Update Many never returns matched document even if Return Matched Document true.

## 6.4 Bulk Write

Filter JSON must parse to BSON array of single-key operation documents (`insertOne`, `updateOne`, etc.).

---

# 7. Transaction attributes

Listener does not register design-time attributes. Result is JSON in data stream only.

---

# 8. Worked example (scheduled Find)

Polling interval 60, Command Find, Database `orders`, Collection `inbound`, Filter Source From Configuration, Filter JSON `{"status":"NEW"}`, connection string to replica set.

Every 60 seconds: find matching documents, emit JSON array (or single object), one transaction dispatched.

---

# 9. Known quirks

1. Description says "Operations" — listener always **reads** results into a transaction (including Insert side effects).
2. **Aggregate** reuses filter file/JSON as pipeline stages list.
3. **Empty find** returns empty stream string — route should handle zero-length input.
4. Constructor calls `MongoConfigManager.getInstance()` for side-effect initialization.
5. Tooltip on polling interval mentions "Input File query" (shared wording with SQL listeners).

---

# 10. Operational recommendations

| Goal | Settings |
|------|----------|
| Read-only polling | Command Find or Count; read preference Secondary |
| Idempotent polling | Use Count or Find with narrow filter; avoid Insert on listener |
| Shared DB connections | Use Shared Connection + Global Connection Name across mongo modules |
| Large result sets | Prefer Aggregate with `$limit` in pipeline JSON |
| Secure access | SCRAM-SHA-256, SSL enabled, invalid host false |

---

# 11. Inherited AbstractListener options

Standard base: trigger-only, CLI, restart, FIFO, throttling, inactivity, scheduling.

---

# 12. Source index

| Topic | Path |
|-------|------|
| MongoDbListener | `com/pilotfish/eip/modules/db/mongo/MongoDbListener.java` |
| MongoDbModuleUtil | `com/pilotfish/eip/modules/db/mongo/MongoDbModuleUtil.java` |
| MongoConnectionUtil | `com/pilotfish/eip/modules/db/mongo/connection/MongoConnectionUtil.java` |

*Deep-dive documentation from WAR decompile — MongoDB — 26R1.11 — August 2026.*

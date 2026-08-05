---
title: "PilotFish MongoDB Transport -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

The **MongoDB** transport runs a **MongoDB command** (Find, Insert, Update, Delete, Count, Aggregate, or Bulk Write) at the end of a route and puts the **JSON result** back into the transaction stream. Optionally it can fire a **callback listener** with that result.

![At a glance (plain English)](../../_shared/overview-images/overview-mongodb-transport.png){ width=95% }

- **Shares** the same command engine as the MongoDB listener/processor (`MongoDbModuleUtil`).
- **Connects** via connection string / shared pool (`MongoConnectionUtil`).
- **Replaces** the transaction data stream with JSON operation results.
- **Can trigger** a named callback listener after success.

\newpage

# Purpose

Deep dive into the **MongoDB** transport in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-mongo-1.0.1.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.db.mongo.MongoDbTransport` |
| Shared engine | `MongoDbModuleUtil` |
| Connection helper | `MongoConnectionUtil` / `MongoConfigManager` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../MongoDbTransport.java` |
| Transport type string | `MongoDB` |
| Description | `Performs MongoDB operations.` |
| Help ID | `console.transport.MongoDB` |
| Category | `DATABASE` |

---

# 1. Conceptual model

```text
TransactionData
        |
        v
 MongoDbModuleUtil.executeMongoOperation(module, data)
   getOrCreateMongoClient
   collection with WriteConcern / ReadPreference / ReadConcern
   switch(Commands) -> find|insert|update|delete|count|aggregate|bulkWrite
   data.setDataStream(result JSON)
        |
        v
 [CallbackListener non-empty?]
   copy stream to cache
   TriggerableListenerUtils.trigger(listener, stream, data, this)
```

Constructor calls `MongoConfigManager.getInstance()` for side-effect init. `systemShutdown` -> `MongoConnectionUtil.closeModuleConnections(this)`.

---

# 2. High-level behavior

## 2.1 `executeTransport`

1. `data = MongoDbModuleUtil.executeMongoOperation(this, data)` (mutates stream to result JSON).
2. Read **Callback Listener** (`CallbackListener`).
3. If non-empty: copy current stream into EIP default cache; reset `data` stream; `TriggerableListenerUtils.trigger(...)`.
4. IOException on callback path -> `EIPException("Unable to invoke callback listener")`.

Uses standard `AbstractTransport.sendData` wrapper (no custom override).

---

# 3. Configuration reference

## 3.1 Transport-only option

| UI label | Tag | Type | Default | Tab | Required | Nuances |
|----------|-----|------|---------|-----|----------|---------|
| Callback Listener | `CallbackListener` | Listener | `""` | Advanced | No | Triggerable listener; receives result stream copy |

## 3.2 Operation options (`MongoDbModuleUtil`)

| UI label | Tag | Default / choices | Notes |
|----------|-----|-------------------|-------|
| Database | `DbName` | `""` required | Target DB |
| Collection | `CollectionName` | `""` required | Target collection |
| Command | `Commands` | `Find` (index 0) | Find, Insert, Update, Delete, Count, Aggregate, Bulk Write |
| Filter Source | `FilterOpt` | From Configuration | From Configuration / From Data / From File |
| Filter File | `FilterFile` | `""` | When From File |
| Filter JSON | `FilterJson` | `""` | When From Configuration; prefix stripped |
| Document Source | `DocOpt` | From Configuration | Same triad as filter |
| Document File | `DocFile` | `""` | |
| Document JSON | `DocJson` | `""` | |
| Insert Is Ordered | `InsertOrdered` | `true` | Insert many only |
| Update Type | `UpdateType` | Replace One | Replace One / Update One / Update Many |
| Upsert | `Upsert` | `false` | Update path |
| Return Matched Document | `ReturnMatchedDocument` | `false` | Replace/Update One / Delete One |
| Delete Type | `DeleteType` | Delete One | Delete One / Delete Many |
| Bulk Write Is Ordered | `BulkWriteOrdered` | `true` | Ordered bulk; stop on failure |
| Write Concern | `WriteConcern` | Unacknowledged | Unacknowledged / Acknowledged / Journaled |
| Read Preference | `ReadPreference` | Primary | Primary / Primary Preferred / Secondary / Secondary Preferred / Nearest |
| Read Concern | `ReadConcern` | Default | Default / Local / Majority / Linearizable |
| Filter Encoding | `FilterEncoding` | `UTF-8` | |
| Document Encoding | `DocumentEncoding` | `UTF-8` | |

Command-dependent panels hide irrelevant fields (e.g. Find shows filter only).

## 3.3 Connection options (`MongoConnectionUtil.getConnectionConfigDescriptor(true)`)

| UI label | Tag | Default | Notes |
|----------|-----|---------|-------|
| Use Shared Connection | `UseSharedConnection` | `true` | Recommended pool mode |
| Shared Connection Name | `GlobalConnectionName` | `""` | Required when shared |
| Connection String | `CONNECTION_STRING` | `""` | URI when not shared |
| Use Credentials | `UseCredentials` | `true` | |
| Username / Password | `UserName`, `Password` | `""` | |
| Auth Database | `AuthDbName` | `""` | |
| Credentials Protocol | `CredentialProtocol` | Auto Detect | SCRAM-SHA1/256, CR, Plain, Auto |
| Timeout | `Timeout` | `30` | Seconds |
| Max Pool Size | `MaxPoolSize` | `100` | |
| Max Connection Idle Time | `MaxConnectionIdleTime` | `10` | |
| SSL Enabled | `SslEnabled` | `false` | |
| SSL Allow Invalid Hostnames | `SslAllowInvalidHost` | `false` | Shown when SSL on |

## 3.4 Inherited AbstractTransport

Standard send/complete/error. `supportsBatchSynchronization()` false.

---

# 4. Command algorithms (engine summary)

| Command | Behavior | Typical output |
|---------|----------|----------------|
| Find | Empty filter = all docs; else `find(parse)` | Single JSON object, `[...]` array, or empty string |
| Insert | `insertMany` from JSON object or array | Inserted docs as Extended JSON |
| Update | Requires document; upsert optional | `UpdateResult` JSON or returned doc |
| Delete | Requires filter | `DeleteResult` JSON or deleted doc (Delete One + return) |
| Count | Optional filter | `{"CountResult":{"Count":N}}` |
| Aggregate | Filter source = pipeline JSON/array | Result iterable as JSON |
| Bulk Write | Filter source = ops array (`insertOne`, `updateOne`, ...) | `BulkWriteResult` JSON |

**Source modes:** From Data reads transaction stream (consumes it for that query side); From File uses resource loader; From Configuration uses Json field.

---

# 5. Transaction attributes

No design-time attribute registration. Result is JSON in the data stream. Callback receives a copy of that stream plus the same `TransactionData` attributes.

---

# 6. Worked example -- Insert From Data

Command Insert; Document Source **From Data**; Database `orders`; Collection `inbound`; shared connection configured.

Route body is a JSON document (or JSON array of documents). Transport inserts, then stream becomes Extended JSON of inserted docs. If Callback Listener = `MongoResults`, that listener is triggered with the result.

---

# 7. Known quirks and caveats

1. Default **Write Concern** is **Unacknowledged** (index 0) -- confirmed writes need Acknowledged/Journaled.
2. **Update Many** ignores Return Matched Document (always summary JSON).
3. **Aggregate** reuses the filter source as the aggregation pipeline.
4. Bulk Write JSON must be an array of single-key operation documents.
5. Callback copies stream through cache; stream must be readable after operation.
6. Distinct class from newer messaging modules; this is the mongo module transport.

---

# 8. Operational recommendations

| Goal | Guidance |
|------|----------|
| Durable writes | Write Concern Acknowledged or Journaled |
| Shared clients | Use Shared Connection + named global connection |
| Outbound insert from route | Document Source From Data |
| Fire secondary route | Set Callback Listener to a Triggerable listener |
| Shutdown hygiene | Rely on systemShutdown to close module-scoped clients |

---

# 9. Source index

| Topic | Path under `war-pipeline/decompiled/eip-26R1.11/` |
|-------|---------------------------------------------------|
| MongoDbTransport | `com/pilotfish/eip/modules/db/mongo/MongoDbTransport.java` |
| MongoDbModuleUtil | `com/pilotfish/eip/modules/db/mongo/MongoDbModuleUtil.java` |
| MongoConnectionUtil | `com/pilotfish/eip/modules/db/mongo/connection/MongoConnectionUtil.java` |
| AbstractTransport | `com/pilotfish/eip/extend/AbstractTransport.java` |
| Module JAR | `war-pipeline/jars/eip-26R1.11/xcs-modules-mongo-1.0.1.jar` |

---

# 10. Pipeline provenance

```text
PilotFish WARs/eip.war.hs.26R1.11
  -> xcs-modules-mongo-1.0.1.jar
  -> CFR decompile
  -> Documents/Transports/26R1.11/PilotFish-MongoDB-Transport-Reference-26R1.11.(md|pdf)
```

*Deep-dive documentation from WAR decompile -- MongoDB Transport -- 26R1.11 -- August 2026.*

---
title: "PilotFish OGNL Joining Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

OGNL Joining Processor is a processing step in PilotFish integration routes. It is part of the **eip.war.hs.26R1.11** WAR.

![At a glance (plain English)](../../_shared/overview-images/overview-ognl-joining.png){ width=95% }

\newpage

# Purpose

Deep dive into **OGNL Joining Processor** (`OGNLJoiningProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.3.jar` |
| Implementation class | `com.pilotfish.eip.modules.other.OGNLJoiningProcessor` |
| Type string | `OGNL Joining Processor` |
| Categories | (none listed) |

---

# 1. Conceptual model

```text
Transaction 1 (key=A)  ----+
                            |   Hold until all keys arrive
Transaction 2 (key=B)  ----+--->  CombinedDocumentBuilder  --->  Merged XML
                            |
Transaction N (key=N)  ----+
```

---

# 2. High-level behavior (`processData`)

1. Spin-wait on `_accessed` flag (simple mutex).
2. Read `com.pilotfish.OGNLJoiningKey` from transaction attributes -- **required**; throws if null.
3. Look up matching expression by name from the `OGNLExpressions` table.
4. Evaluate the OGNL expression against the transaction to produce a **grouping result**.
5. Store transaction bytes in a `LinkedList<OGNLJoiningTransaction>` keyed by that result.
6. If the list size >= the expression count, combine all stored documents via `CombinedDocumentBuilder`, serialize to XML, and replace the transaction stream.
7. If not yet complete, set the stream to `<NULL />` and return.
8. Clear the held list for that key after combination.

---

# 3. Configuration reference

## 3.1 OGNL Expressions

| Property | Value |
|----------|-------|
| **UI label** | OGNL Expressions |
| **Tag** | `OGNLExpressions` |
| **Type** | Table (Name / Value pairs) |
| **Default** | empty |
| **Tooltip** | Lists required join keys and their OGNL expressions. |

Each row name is a join key label; the value is the OGNL expression evaluated against the transaction.

## 3.2 Transaction Expiration Time

| Property | Value |
|----------|-------|
| **UI label** | Transaction Expiration Time |
| **Tag** | `TransactionExpirationTime` |
| **Type** | Time (seconds) |
| **Default** | `3600` (1 hour) |
| **Tooltip** | Defines how long a transaction can wait at this processor before being removed and logging an error. |

## 3.3 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 4. Transaction attributes

| Attribute key | Direction | Type | Notes |
|---------------|-----------|------|-------|
| `com.pilotfish.OGNLJoiningKey` | Read (required) | `Object` | Must be set upstream; matched against table key names |

---

# 5. Worked examples

## 5.1 Joining two HL7 feeds

Set `OGNLExpressions` with keys `ADT` and `ORM`, each with an OGNL path extracting patient ID. Both transactions arrive, get joined into one combined XML document.

## 5.2 Timeout expiry

If one feed never arrives within 3600 s, the held transaction is removed and an error is logged.

---

# 6. Known quirks and caveats

1. **Spin-wait mutex** -- `while(isBeingAccessed()){}` is a busy-wait; high throughput may cause CPU spin.
2. **NULL body** -- incomplete joins return `<NULL />` XML, not an empty stream.
3. **Memory** -- all held transaction bytes reside in heap until join completes or expires.
4. **Not thread-safe via locks** -- uses a boolean flag rather than `synchronized` on the map.
5. **Expiration is defined but not enforced in `processData`** -- expiration cleanup likely handled externally.

---

# 7. Operational recommendations

| Goal | Guidance |
|------|----------|
| Multi-source joins | Set the `OGNLJoiningKey` attribute upstream via Attribute Population |
| Memory | Keep expiration low and monitor heap on high-volume routes |
| Ordering | Combined document order depends on arrival order |
| Alternatives | For simple two-party joins consider Process Orchestration |

---

# 8. Source index

| Topic | Path |
|-------|------|
| OGNL Joining Processor | `com/pilotfish/eip/modules/other/OGNLJoiningProcessor.java` |

*Deep-dive -- OGNL Joining Processor -- 26R1.11 -- August 2026.*

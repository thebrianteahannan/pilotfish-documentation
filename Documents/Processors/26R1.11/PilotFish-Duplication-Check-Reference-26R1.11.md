---
title: "PilotFish Duplication Check Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **detects duplicate transactions** by evaluating an expression and checking it against an in-memory table. Duplicates are marked via a transaction attribute, with optional exception throwing.

![At a glance (plain English)](../../_shared/overview-images/overview-duplication-check.png){ width=95% }

- **Evaluates** a configurable expression to produce a fingerprint for each transaction.
- **Maintains** an in-memory `TreeMap` of previously seen fingerprints with timestamps.
- **Expires** entries after a configurable TTL in milliseconds.
- **Sets** `com.pilotfish.eip.IsDuplicateTransaction` to `"true"` or `"false"`.

\newpage

# Purpose

Deep dive into **Duplication Check** (`DuplicationCheckProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.other.DuplicationCheckProcessor` |
| Type string | `Duplication Check` |
| Categories | `MISC` |

---

# 1. Conceptual model

```text
Transaction arrives
        |
        v
  Duplication Check Processor
        |
        +-- evaluate expression -> fingerprint
        +-- check duplicate table
        |     +-- found    -> attr = "true", optionally throw
        |     +-- not found -> attr = "false", add to table
        |
        v
  Route continues (stream unchanged)
```

---

# 2. High-level behavior (`processData`)

1. Get current time; iterate duplicate table and remove entries older than **Expression Expiration** ms.
2. Evaluate **Evaluation Expression** to produce a string fingerprint.
3. If fingerprint exists in table:
   - Set `com.pilotfish.eip.IsDuplicateTransaction` = `"true"`.
   - If **Exception on Duplicate** is true -> throw `EIPException`.
   - Log duplicate detection at debug level.
4. If fingerprint not in table:
   - Set attribute to `"false"`.
   - Add fingerprint with current timestamp to table.
5. Return `data`.

---

# 3. Configuration reference


## Evaluation Expression

| Property | Value |
|----------|-------|
| **UI label** | Evaluation Expression |
| **Tag** | `EvaluationExpression` |
| **Type** | String |
| **Default** | empty |
| **Required** | no |

Expression evaluated to produce a unique fingerprint per transaction.

## Expression Expiration (ms)

| Property | Value |
|----------|-------|
| **UI label** | Expression Expiration (ms) |
| **Tag** | `ExpressionExpiration` |
| **Type** | Integer |
| **Default** | 86400000 |
| **Required** | no |

TTL in ms for entries in the duplicate table (default 24 hours).

## Exception on Duplicate

| Property | Value |
|----------|-------|
| **UI label** | Exception on Duplicate |
| **Tag** | `ExceptionOnDuplicate` |
| **Type** | Boolean |
| **Default** | false |
| **Required** | no |

Throw an exception when a duplicate is detected.


## Inherited AbstractProcessor options

| Tag | Label | Default | Description |
|-----|-------|---------|-------------|
| `ExecuteProcessor` | Conditional Execution | `true` | When false (or expression evaluates false), the processor is skipped entirely. Supports PilotFish enhanced expressions. |

---

# 4. Transaction attributes

| Attribute key | Type | Values |
|---------------|------|--------|
| `com.pilotfish.eip.IsDuplicateTransaction` | String | `"true"` or `"false"` |

---

# 5. Known quirks and caveats

**Instance-scoped table** -- each processor instance has its own `TreeMap`; not shared across routes.

**Not thread-safe** -- `TreeMap` operations are not synchronized; concurrent access may corrupt state.

**Integer overflow risk** -- TTL difference cast to `int` from `long` subtraction.

**Expiration scan is linear** -- scans entire table on every invocation.

**Expression must be deterministic** -- same logical transaction must produce same fingerprint.



---

# 6. Operational recommendations

| Goal | Guidance |
|------|----------|
| Idempotency | Use with message IDs or hash-based fingerprints for exactly-once processing |
| High volume | Monitor table size; long TTLs on high-volume routes consume memory |
| Cluster | In-memory table is JVM-local; use database-backed dedup for clustered deployments |


---

# 7. Source index

| Topic | Path |
|-------|------|
| Duplication Check | `com/pilotfish/eip/modules/other/DuplicationCheckProcessor.java` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |

*Deep-dive -- Duplication Check Processor -- 26R1.11 -- August 2026.*

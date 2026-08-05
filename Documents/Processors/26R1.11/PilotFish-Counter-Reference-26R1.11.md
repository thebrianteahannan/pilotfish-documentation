---
title: "PilotFish Counter Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **manipulates thread-safe counters** scoped to a route, interface, or the entire server. Use it to count transactions, assign sequence numbers, or read a running tally into a transaction attribute.

![At a glance (plain English)](../../_shared/overview-images/overview-counter.png){ width=95% }

- **Increment / Decrement / Set Value / Get** actions on named `AtomicLong` counters.
- **Scoped** to GLOBAL, INTERFACE, or ROUTE level.
- **Thread-safe** -- all operations synchronized on a shared static map.
- **Auto-creates** a counter if `Create counter if not found` is enabled.

\newpage

# Purpose

Deep dive into **Counter** (`CounterProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.other.CounterProcessor` |
| Type string | `Counter` |
| Categories | `MISC` |

---

# 1. Conceptual model

```text
Transaction arrives
        |
        v
  Counter Processor  (synchronized)
        |
        +-- Increment / Decrement -> counter.getAndIncrement/Decrement
        +-- Set Value             -> counter.set(newValue)
        +-- Get And Populate      -> setAttribute(attrName, counter.get())
        |
        v
  Route continues (data unchanged)
```

---

# 2. High-level behavior (`processData`)

1. Acquire **synchronized lock** on static `countersMap`.
2. Resolve **Counter Name** and **Scope** (GLOBAL / INTERFACE / ROUTE).
3. Derive scoped ID: GLOBAL -> literal `"GLOBAL"`, INTERFACE -> parent context URI, ROUTE -> route URI.
4. Look up or create `AtomicLong` counter in the nested map structure.
   - If counter not found and **Create counter if not found** is false -> `EIPException`.
5. Execute configured **Action**:
   - `Increment` -> `counter.getAndIncrement()`
   - `Decrement` -> `counter.getAndDecrement()`
   - `Set Value` -> `counter.set(intValue)` (requires New Value)
   - `Get And Populate Txn Attribute` -> `setAttribute(attrName, counter.get())`
6. Return `data` (stream unchanged).

---

# 3. Configuration reference


## Scope

| Property | Value |
|----------|-------|
| **UI label** | Scope |
| **Tag** | `Scope` |
| **Type** | Multiple choice |
| **Default** | ROUTE |
| **Required** | yes |

Counter visibility: GLOBAL, INTERFACE, or ROUTE.

## Counter Name

| Property | Value |
|----------|-------|
| **UI label** | Counter Name |
| **Tag** | `CounterName` |
| **Type** | String |
| **Default** | count |
| **Required** | no |

Identifies the counter within the selected scope.

## Action

| Property | Value |
|----------|-------|
| **UI label** | Action |
| **Tag** | `Action` |
| **Type** | Multiple choice |
| **Default** | Increment |
| **Required** | yes |

Operation: Increment, Decrement, Set Value, Get And Populate Txn Attribute.

## New Value

| Property | Value |
|----------|-------|
| **UI label** | New Value |
| **Tag** | `CounterValue` |
| **Type** | String |
| **Default** | empty |
| **Required** | yes |

Value for Set Value action. Visible only when Action = Set Value.

## Attribute Name

| Property | Value |
|----------|-------|
| **UI label** | Attribute Name |
| **Tag** | `AttributeName` |
| **Type** | String |
| **Default** | empty |
| **Required** | yes |

Transaction attribute name for Get action. Visible only when Action = Get And Populate Txn Attribute.

## Create counter if not found

| Property | Value |
|----------|-------|
| **UI label** | Create counter if not found |
| **Tag** | `CreateCounter` |
| **Type** | Boolean |
| **Default** | true |
| **Required** | no |

Auto-create and initialize counter to 0 if missing.


## Inherited AbstractProcessor options

| Tag | Label | Default | Description |
|-----|-------|---------|-------------|
| `ExecuteProcessor` | Conditional Execution | `true` | When false (or expression evaluates false), the processor is skipped entirely. Supports PilotFish enhanced expressions. |

---

# 4. Transaction attributes

Attribute set by **Get And Populate Txn Attribute** action: user-specified name, value is `Long`.

---

# 5. Known quirks and caveats

**Static map** -- counters persist for the JVM lifetime; no reset on route redeploy unless JVM restarts.

**Synchronized block** -- high-contention routes may bottleneck on the single lock.

**Integer parse for Set Value** -- uses `getIntValue` with default -1; non-numeric throws.

**Scope ID derivation** -- INTERFACE uses parent context URI, not interface name.



---

# 6. Operational recommendations

| Goal | Guidance |
|------|----------|
| Sequence numbers | Use ROUTE scope + Increment + Get And Populate to assign unique IDs per transaction |
| Monitoring | Use GLOBAL scope with Get action to expose cross-route totals |
| Reset on deploy | Use Set Value action in an initialization route if counters must start at a known value |


---

# 7. Source index

| Topic | Path |
|-------|------|
| Counter | `com/pilotfish/eip/modules/other/CounterProcessor.java` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |

*Deep-dive -- Counter Processor -- 26R1.11 -- August 2026.*

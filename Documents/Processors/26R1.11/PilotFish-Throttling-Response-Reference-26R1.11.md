---
title: "PilotFish Throttling Response Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Returns a response code for Listeners configured with a Concurrent Throttling Mode.

![At a glance (plain English)](../../_shared/overview-images/overview-throttling-response.png){ width=95% }

- **Retrieve synchronousResponseTicket attribute from transaction.**
- **If null -> throw EIPException (listener not configured for concurrent throttling**...
- **If not SynchronousResponseTicket type -> throw EIPException.**
- **Clone transaction with minimal '<Response />' body.**

\newpage

# Purpose

Deep dive into **Throttling Response** (`ThrottlingResponseProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-internal-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.internal.ThrottlingResponseProcessor` |
| Type string | `Throttling Response` |
| Categories | `INTERNAL` |

---

# 1. High-level behavior (`processData`)

1. Retrieve synchronousResponseTicket attribute from transaction.
2. If null -> throw EIPException (listener not configured for concurrent throttling).
3. If not SynchronousResponseTicket type -> throw EIPException.
4. Clone transaction with minimal '<Response />' body.
5. Set com.pilotfish.eip.ThrottlingResponseCode attribute on clone to configured ResponseCode.
6. Return the clone via SynchronousResponseBroker.returnTicket().
7. Return original data for continued route processing.

---

# 2. Configuration reference

## 2.1 Response Code

| Property | Value |
|----------|-------|
| **UI label** | Response Code |
| **Tag** | `ResponseCode` |
| **Type** | Multiple Choice |
| **Default** | `SUCCESS` |
| **Nuance** | Choices: SUCCESS, FAILURE_DISCARD, FAILURE_REQUEUE. Controls how the throttled listener handles completion. |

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

Sets on response clone: com.pilotfish.eip.ThrottlingResponseCode

---

# 4. Known quirks and caveats

1. Only works with listeners using Concurrent throttling mode.
2. Response body is always '<Response />' -- content is ignored by the throttling framework.
3. FAILURE_REQUEUE causes the listener to re-attempt the transaction.
4. FAILURE_DISCARD drops the transaction permanently.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Pairing | Must be paired with a listener using Concurrent Throttling Mode |
| Placement | Place at the end of processing when outcome is determined |
| Error paths | Use FAILURE_REQUEUE for transient errors, FAILURE_DISCARD for permanent |

---

# 6. Source index

| Topic | Path |
|-------|------|
| Throttling Response processor | `com/pilotfish/eip/modules/internal/ThrottlingResponseProcessor.java` |
| Module JAR | `xcs-modules-internal-1.0.1.jar` |
| AbstractProcessor | `com/pilotfish/eip/extend/AbstractProcessor.java` |

*Deep-dive -- Throttling Response Processor -- 26R1.11 -- August 2026.*
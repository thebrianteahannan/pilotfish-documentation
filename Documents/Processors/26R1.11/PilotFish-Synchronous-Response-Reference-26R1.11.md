---
title: "PilotFish Synchronous Response Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Sends a synchronous response back to the listener instance in the route that triggered this transaction.

![At a glance (plain English)](../../_shared/overview-images/overview-synchronous-response.png){ width=95% }

- **Call checkRequiredData(data).**
- **Copy transaction stream into EIP default cache (ensures seekability).**
- **Replace data stream with cached copy.**
- **Retrieve synchronousResponseTicket attribute from transaction attributes.**

\newpage

# Purpose

Deep dive into **Synchronous Response** (`SynchronousResponseProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.other.SynchronousResponseProcessor` |
| Type string | `Synchronous Response` |
| Categories | `MISC` |

---

# 1. High-level behavior (`processData`)

1. Call checkRequiredData(data).
2. Copy transaction stream into EIP default cache (ensures seekability).
3. Replace data stream with cached copy.
4. Retrieve synchronousResponseTicket attribute from transaction attributes.
5. If ticket is null -> throw EIPException.
6. If ticket is not a SynchronousResponseTicket -> throw EIPException.
7. Clone the TransactionData with a fresh cache input stream.
8. Return the cloned data to SynchronousResponseBroker via returnTicket().
9. Return original data to continue route.

---

# 2. Configuration reference

No user-configurable options for this processor.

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

Reads: com.pilotfish.eip.synchronousResponseTicket (set by sync listeners)

---

# 4. Known quirks and caveats

1. No user-configurable options beyond ExecuteProcessor.
2. Must be paired with a synchronous listener (HTTP Post, SOAP, etc.) that creates the ticket.
3. Route continues AFTER response is sent -- downstream processors still execute.
4. Data is cloned so the response and downstream see independent streams.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Placement | Place immediately before the point where you want to return the response |
| Error handling | Wrap in try/catch fork if downstream failures should not affect the response |
| Listener pairing | Only works with listeners that create synchronous response tickets |

---

# 6. Source index

| Topic | Path |
|-------|------|
| Synchronous Response processor | `com/pilotfish/eip/modules/other/SynchronousResponseProcessor.java` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |
| AbstractProcessor | `com/pilotfish/eip/extend/AbstractProcessor.java` |

*Deep-dive -- Synchronous Response Processor -- 26R1.11 -- August 2026.*
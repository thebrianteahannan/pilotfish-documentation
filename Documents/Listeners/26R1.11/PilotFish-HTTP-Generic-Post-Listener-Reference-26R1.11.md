---
title: "PilotFish HTTP Generic Post Listener -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Think of this as a **content-type-aware HTTP Post**. It accepts POST bodies of various MIME types, routes parsing through pluggable content handlers (XML by default, multipart/related when registered), and dispatches the normalized payload.

![At a glance (plain English)](../../_shared/overview-images/overview-http-generic-post-listener.png){ width=95% }

- **Routes** request parsing by Content-Type via AbstractContentHandler.
- **Defaults** to XML handler when no specific handler matches.
- **Supports** synchronous response with handler-specific response formatting.
- **Shares** HTTP Post auth, SSL, WSDL, and resource options.

\newpage

# Purpose

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-http-1.0.3.jar` |
| Implementation class | `com.pilotfish.eip.modules.http.HttpGenericPostListener` |
| Listener type string | `HTTP Generic Post` |
| Help ID | `console.listener.http_generic_post` |

**Related:** `AbstractContentHandler`, `XMLContentHandler`, `MultipartRelatedContentHandler`.

---

# 1. High-level behavior

1. Same servlet registration pattern as HttpPostListener (path, additional resources, WSDL init).
2. **`postReceived(data, event)`:** build attributes -> create `TransactionData`.
3. **`AbstractContentHandler.handleRequest(request, transactionData)`** selects handler:
   - Match registered handler by Content-Type root
   - Else first handler where `acceptRequest` true
   - Else **XMLContentHandler** (Content-Type contains `XML`)
4. Handler populates `transactionData` data stream.
5. Async: `notifyListeners` with processed bytes. Sync: dispatch then **`AbstractContentHandler.handleResponse`**.

---

# 2. Configuration reference

Same table as **HTTP Post** (Request path, Timeout, Synchronous, Require SSL, Timeout handling, HTTP Headers, WSDL, auth, Additional Resources). **No** Validate At Listener Level option (unlike HttpPostListener).

---

# 3. Content handler registry

Static `loadedOperations` map populated at class load (`MultipartRelatedContentHandler.registerThis()`).

**XMLContentHandler:** copies request input stream to cache when Content-Type contains `XML`.

**getHeaderProperties:** parses Content-Type parameters (boundary, action, etc.).

---

# 4. Known quirks

1. **`postReceived(InputStream)` returns null** -- only event-based entry supported.
2. **Basic auth invalid credentials** may send 401 without early return in some branches (differs from HttpPostListener).
3. **No WSDL validation** at listener level.
4. Sync timeout uses same three Timeout handling choices as HttpPostListener.


# Inherited AbstractListener options

From `AbstractListener.getBaseConfiguration()` (Advanced, Throttling, Inactivity, Scheduling tabs):

| Label | Tag | Default |
|-------|-----|---------|
| Initialize on trigger only | `IS_TRIGGERABLE_LISTENER` | false |
| Allow command-line invocation | `CLIAllowed` | false |
| Restart on listening error | `RESTART_ON_ERROR_TAG` | false |
| FIFO Queue Name | `FIFOQueueName` | `""` |
| FIFO Queue Delay | `FIFOQueueDelay` | `500` |
| Throttling Mode | `ThrottlingMode` | None |
| Throttling Mechanism | `ThrottlingMechanism` | Blocking |
| Max Concurrent Messages | `ThrottlingConcurrentMessages` | `1` |
| Timed Emission Interval | `ThrottlingTimedInterval` | `1` |
| Synchronous Timeout Interval | `ThrottlingSynchronousTimeout` | `60` |
| Enable Inactivity Monitor | `CheckInactivity` | false |
| Min. Transactions to Expect | `InactivityTransactionCount` | `1` |
| Monitoring Interval | `InactivityPolling` | `500` |
| Excluded Days / Dates | `InactivityExcludedDays`, `InactivityExcludedDates` | `""` |
| Start / End schedule | Scheduler items | -- |

Scheduling uses Quartz cron when configured; polling listeners also honor engage/disengage lifecycle.


---

# 5. Source index

| Topic | Path |
|-------|------|
| HttpGenericPostListener | `com/pilotfish/eip/modules/http/HttpGenericPostListener.java` |
| AbstractContentHandler | `com/pilotfish/eip/modules/http/content/AbstractContentHandler.java` |
| XMLContentHandler | `com/pilotfish/eip/modules/http/content/handlers/XMLContentHandler.java` |

*Deep-dive documentation from WAR decompile -- 26R1.11 -- August 2026.*

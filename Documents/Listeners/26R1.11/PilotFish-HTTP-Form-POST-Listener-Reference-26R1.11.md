---
title: "PilotFish HTTP Form/POST Listener -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Think of this as a **web form receiver**. Browsers or apps POST form fields (urlencoded or multipart) to your path; the listener converts them to XML and starts a route. It can wait and return an HTML or multipart response.

![At a glance (plain English)](../../_shared/overview-images/overview-http-form-post-listener.png){ width=95% }

- **Listens** at Servlet path + Request path (default servlet `/http-post`).
- **Converts** application/x-www-form-urlencoded bodies to XML via HTTPUtil.
- **Parses** multipart fields into `com.pilotfish.multipart.*` attributes when enabled.
- **Optional** synchronous wait (`Wait for response`) with multipart reply support.

\newpage

# Purpose

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-http-1.0.3.jar` |
| Implementation class | `com.pilotfish.eip.modules.http.HttpFormListener` |
| Listener type string | `HTTP Form/POST` |
| Help ID | `console.listener.httpformpost` |

---

# 1. High-level behavior

1. **`startListening`:** full path = **Servlet path** + **Request path** (each normalized with `/`).
2. On POST: detect multipart via `ProcessMultipartBody` or Content-Type containing `boundary=`.
3. **Non-multipart:** read body -> `HTTPUtil.convertPostToXML` -> XML transaction stream (default `<XCSData />` shell).
4. **Multipart:** parse with Jakarta FileUpload; field bytes -> `com.pilotfish.multipart.{fieldName}` attributes.
5. **Wait for response** true -> sync dispatch with Timeout; can build multipart response from attributes prefixed `com.pilotfish.multipart.`.
6. Async -> `POST Received` acknowledgment bytes.

**Effective URL:** `{ServletPath}{RequestPath}` e.g. `/http-post/default`.

---

# 2. Configuration reference

| Label | Tag | Default | Tab | Notes |
|-------|-----|---------|-----|-------|
| Request Path | `RequestPath` | `/default` | Basic | Appended to servlet path |
| Servlet path | `ServletPath` | `/http-post` | Advanced | HttpPostServlet prefix |
| Wait for response | `WaitResponse` | false | Basic | Sync mode |
| Timeout (Seconds) | `Timeout` | `120` | Basic | Sync wait |
| Process Multipart Body | `ProcessMultipartBody` | false | Advanced | Shows response/debug options |
| Respond with Multipart Body | `ResponseMultipartBody` | true | Advanced | Sync multipart reply |
| Keep Message Body | `DebugMultipartBody` | false | Advanced | Transaction body = raw multipart |
| WSDL file | `WsdlFile` | -- | WSDL | |
| WSDL Content Type | `WsdlContentType` | `application/wsdl+xml` | WSDL | |

---

# 3. Multipart algorithms

- Temp directory: HttpSession `jakarta.servlet.context.tempdir` or `java.io.tmpdir`.
- **DebugMultipartBody:** stores attributes but transaction stream is raw request body (UTF-8).
- **Sync multipart response:** random GUID boundary; rebuilds form parts from response attributes matching `com.pilotfish.multipart.*`.
- **setResponseHeaders:** always sets `Content-Type: text/html` then merges StoredHeaders.

---

# 4. Transaction attributes

Registered HTTP metadata (RequestPath, ServerName, ServerPort, RemoteAddr, RemoteHost, RequestURL, Protocol, Locale).

Runtime: all request headers as `com.pilotfish.{header}`, `com.pilotfish.Synchronous`, multipart fields as `com.pilotfish.multipart.{name}`.

Sync: `com.pilotfish.HTTPResponseCode`, `com.pilotfish.SyncResponseError`, StoredHeaders.

---

# 5. Known quirks

1. **`isListening` flag never set true** in startListening (always false from field default).
2. **Fallback `postReceived(InputStream)`** uses hardcoded sync timeout **10** seconds (not configured Timeout).
3. **Error path** returns HTTP 500 with error message body.
4. **Invalid HTTPResponseCode** (non-numeric) throws EIPException in sync path.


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

# 6. Source index

| Topic | Path |
|-------|------|
| HttpFormListener | `com/pilotfish/eip/modules/http/HttpFormListener.java` |

*Deep-dive documentation from WAR decompile -- 26R1.11 -- August 2026.*

---
title: "PilotFish HTTP Form File Post Listener -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Think of this as a **file upload endpoint**. Clients POST multipart forms with file attachments; the listener Base64-encodes each file into an `<XCSData>` XML document and starts a transaction. Form field values become transaction attributes.

![At a glance (plain English)](../../_shared/overview-images/overview-http-form-file-post-listener.png){ width=95% }

- **Accepts** multipart POST with file and form field parts.
- **Builds** XML with `<File encoding="Base64" number="N" name="..." fieldName="...">` elements.
- **Inherits** HTTP Post sync/async, auth, SSL, and WSDL configuration.
- **Maps** non-file form fields to `com.pilotfish.{{fieldName}}` attributes.

\newpage

# Purpose

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-http-1.0.3.jar` |
| Implementation class | `com.pilotfish.eip.modules.http.HttpPostAttachmentListener` |
| Extends | `HttpPostListener` |
| Listener type string | `HTTP Form File Post` |
| Help ID | `console.listener.HTTP_form_file_post` |

---

# 1. High-level behavior

1. Overrides **`postReceived(HttpPostEvent)`** entirely (does not use parent SSL/auth wrapper first -- auth handled only if caller uses inherited path; **note:** this override bypasses parent event-level SSL/auth checks).
2. Parses multipart via Jakarta FileUpload.
3. **`buildTransactionAttributes`** + **`addFormFieldsToTransactionAttributes`** (form fields only).
4. **`buildXMLDocumentFromFiles`:** non-form items -> File elements with Base64 content.
5. Async: `notifyListeners` -> `pf:default`. Sync: `dispatchForSynchronousResponseTransactionData` with Timeout; applies HTTPResponseCode to servlet status.

**XML shape:**

```xml
<XCSData>
  <File encoding="Base64" number="1" name="upload.pdf" fieldName="document">...</File>
</XCSData>
```

---

# 2. Configuration reference

Inherits full **HttpPostListener** descriptor (Request path, Timeout, Synchronous, Require SSL, auth, WSDL, Additional Resources, etc.). No module-specific items beyond type/description.

---

# 3. Transaction attributes

Form fields: `com.pilotfish.{fieldName}`.

HTTP metadata same as HttpPostListener. Files are in transaction **data stream** as XML (not separate attributes).

---

# 4. Known quirks

1. **Overrides postReceived(event)** without duplicating parent's Require SSL / Basic auth checks in the override path -- security relies on servlet container or upstream config.
2. **Sync timeout** returns literal `"Transaction Timeout"` bytes (no TimeoutHandlingMechanism branching in override).
3. **Legacy XMLSerializer** used for output (Apache `org.apache.xml.serialize.XMLSerializer`).
4. **File numbering** starts at 1; form-field items skipped in XML.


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
| HttpPostAttachmentListener | `com/pilotfish/eip/modules/http/HttpPostAttachmentListener.java` |
| HttpPostListener | `com/pilotfish/eip/modules/http/HttpPostListener.java` |

*Deep-dive documentation from WAR decompile -- 26R1.11 -- August 2026.*

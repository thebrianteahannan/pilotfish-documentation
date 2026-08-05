---
title: "PilotFish API XL Listener -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Think of this as a **scheduled API caller**. On a timer, it reads an API XL document (PilotFish's XML language for HTTP/API orchestration), executes the HTTP steps inside it, and starts a route transaction with the combined result.

![At a glance (plain English)](../../_shared/overview-images/overview-api-xl-listener.png){ width=95% }

- **Polls** on a configured interval and runs an API XL input file.
- **Executes** outbound HTTP/REST calls, JSON transforms, and XML logic defined in the document.
- **Emits** one transaction per poll when the evaluation produces output.
- **Supports** schema validation, proxy settings, and JSON transformer version selection.

\newpage

# Purpose

Deep dive into the **API XL** listener in **`eip.war.hs.26R1.11`**: EvalXML polling lifecycle, HTTP execution options, and configuration.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-httpxml-1.0.1.jar` |
| Core JAR | `xcs-core-1.2.6.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.httpxml.HttpXmlListener` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../HttpXmlListener.java` |
| Listener type string | `API XL` |
| Description | `A listener that executes an API XL document at specific intervals.` |
| Help ID | `console.listener.http_xml` |
| Categories | WEB, HTTP |
| Schema | `com/pilotfish/eip/modules/httpxml/httpxml-final.xsd` |

**Related classes:** `HttpXmlListener`, `AbstractEvalXmlListener`, `HttpXmlModuleUtil`, `HttpXmlEvaluationBuilder`, `EvalXmlModuleUtil`.

**Dialect guide:** `PilotFish-API-XL-Guide-26R1.11.md` — document shape, HTTP method nodes, encodings, Output quirks.

---

# 1. High-level behavior

1. **`engageListener`** schedules `doListening()` at **Polling Interval** (seconds × 1000 ms); first execution after 1 second.
2. Each poll: load **Input File** -> optional **Validate XML** against `httpxml-final.xsd` -> `evaluateXml()`.
3. **`evaluateXml`:** builds `HttpXmlEvaluationBuilder`, applies `HttpXmlModuleUtil.configureBuilder`, runs `XMLExecutionEvaluator` with JSON converter (Saxon transformer pool).
4. If builder reports output (`hasOutput`), **`dispatchListeners`** with result stream; else DEBUG log only.
5. **`disengageListener`** shuts down scheduler.

```text
engageListener -> scheduleAtFixedRate(doListening)
doListening()
  getContents(InputFile)
  [ValidateXml?] validateSchema
  evaluateXml -> HTTP/API XL execution
  [hasOutput?] dispatchListeners : skip
```

---

# 2. Configuration reference


## EvalXML base options (AbstractEvalXmlListener + EvalXmlModuleUtil)

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| Polling Interval | `PollingInterval` | `5` | Seconds between executions; first run delayed 1s |
| Input File | `InputFile` | `""` | Required; API XL / Redis-XML document |
| Validate XML | `ValidateXml` | false | Validates against module XSD before execute |
| Cache Schema | `CacheSchema` | false | Visible when Validate XML true |
| Evaluation Logging | `EvaluationLogging` | false | Debug tab; may log sensitive data |
| Cache Type | `CacheType` | Default Cache | Default / Memory / File / Segment |

**Polling nuance:** `AbstractEvalXmlListener.engageListener` multiplies interval by 1000 and schedules in **milliseconds** (unlike `HttpGetListener` which uses seconds directly).

**Dispatch:** If evaluation produces no output (`hasOutput` false), no transaction is emitted (DEBUG log only).


## Module-specific (HttpXmlModuleUtil)

| Label | Tag | Default | Tab | Notes |
|-------|-----|---------|-----|-------|
| Timeout | `Timeout` | `300` | Advanced | HTTP connection timeout (seconds) |
| Handle Bad Response | `HandleBadResponse` | false | Advanced | 4xx/5xx returned in XML Response section instead of exception |
| Normalize Response Stream | `NormalizeStream` | false | Advanced | Strip invalid encoding bytes from HTTP bodies |
| JSON Transformer Version | `JsonTransformer` | `2.0` | Advanced | `1.0` or `2.0`; legacy routes without tag load as **1.0** |
| Use Proxy | `UseProxy` | false | Proxy | Gates proxy fields |
| Proxy Host | `ProxyHost` | `""` | Proxy | Required when Use Proxy true |
| Proxy Port | `ProxyPort` | `0` | Proxy | Required when Use Proxy true |
| Proxy User | `ProxyUser` | `""` | Proxy | Optional credentials |
| Proxy Password | `ProxyPassword` | `""` | Proxy | Optional credentials |

---

# 3. Runtime algorithms

- **JSON handling:** Uses pooled Saxon `ProfessionalTransformerFactory` + `JSONConverter` for JSON↔XML during evaluation.
- **Error path:** Any evaluation failure -> `notifyListenersOnError` with message `"Unable to evaluate API XL"`.
- **Validation:** When enabled, invalid documents fail before HTTP execution begins.
- **Legacy migration:** `readConfiguration` calls `HttpXmlModuleUtil.readConfigJsonTransformerFix` -- missing `JsonTransformer` element defaults to **1.0**.

---

# 4. Transaction attributes

No design-time registered attributes. Transaction **data stream** is evaluation output XML/bytes. Inherited listener attributes loaded on dispatch via `AbstractListener.loadTransactionAttributes`.

---

# 5. Worked example

Input File `poll-orders.apixml`, Polling Interval 60s, Handle Bad Response true, JSON Transformer 2.0.

1. Every 60s listener loads API XL defining GET to `/api/orders`.
2. HTTP 404 still produces eval output (not exception) because Handle Bad Response enabled.
3. Route receives XML containing response metadata; checks status element before mapping.

---

# 6. Known quirks

1. **Polling units:** UI label says seconds; scheduler uses milliseconds internally (`PollingInterval * 1000`).
2. **No output = no transaction** -- silent skip except DEBUG log.
3. **JSON transformer default mismatch:** UI default 2.0; legacy XML without element forces 1.0 on load.
4. **Supports validation + eval logging** flags true on this module (unlike some EvalXML modules).

---

# 7. Operational recommendations

| Goal | Settings |
|------|----------|
| Reliable polling | Set Timeout above slowest upstream SLA |
| Debug failing API XL | Evaluation Logging true (disable in prod) |
| Strict inputs | Validate XML true + Cache Schema true |
| Legacy API XL docs | JSON Transformer 1.0 |
| Corporate proxy | Use Proxy with credentials |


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

# 8. Source index

| Topic | Path |
|-------|------|
| HttpXmlListener | `com/pilotfish/eip/modules/httpxml/HttpXmlListener.java` |
| HttpXmlModuleUtil | `com/pilotfish/eip/modules/httpxml/HttpXmlModuleUtil.java` |
| AbstractEvalXmlListener | `com/pilotfish/eip/evalxml/AbstractEvalXmlListener.java` |
| EvalXmlModuleUtil | `com/pilotfish/eip/evalxml/EvalXmlModuleUtil.java` |

*Deep-dive documentation from WAR decompile -- 26R1.11 -- August 2026.*

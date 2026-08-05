---
title: "PilotFish VistA RPC Listener -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This **scheduled VistA broker client** loads an RPC XML document, optionally validates it against the VistA RPC XSD, executes remote procedures against a configured host, and passes the result XML to your route.

![At a glance (plain English)](../../_shared/overview-images/overview-vista-rpc-listener.png){ width=95% }

- **Polls** on **Polling Interval** (seconds; internally x1000 ms).
- **Input File** supplies RPC XML when stream empty.
- **Validates** against `vista-rpc-final.xsd` when enabled.
- **Connection** host, port, access/verify, context from Connection tab.

\newpage

# Purpose

Deep dive into the **VistA RPC** listener in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-vistarpc-1.0.1.jar` |
| Core JAR | `xcs-core-1.2.6.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.vistaxml.VistARPCXmlListener` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../VistARPCXmlListener.java` |
| Listener type string | `VistA RPC` |
| Description | `Parse the VistA RPC XML and execute the commands against a VistA RPC system.` |
| Help ID | `(none in class)` |

> Derived from WAR bytecode (CFR). Narrative follows executable logic in decompiled sources.


# 1. High-level behavior

Extends `AbstractEvalXmlListener`:

1. **Engage:** scheduler -- initial delay 1s, period **PollingInterval * 1000 ms** (note: milliseconds unlike most listeners).
2. **Load content:** transaction stream or **Input File** via `EvalXmlModuleUtil.getContents`.
3. **Validate:** optional XSD validation (`ValidateXml`, `CacheSchema`).
4. **Evaluate:** `VistARPCXmlEvaluationBuilder` + `XMLExecutionEvaluator` connect to VistA RPC broker; execute XML-defined RPCs.
5. **Dispatch:** if output produced, `dispatchListeners` with result cache stream.

```text
doListening()
  contents = getContents(data)
  [ValidateXml?] validateSchema (vista-rpc-final.xsd)
  cache = evaluateXml(contents)  // VistARPC broker calls
  dispatchListeners(cache.getInputStream())
```

---

# 2. Configuration reference

## 2.1 Eval-XML (inherited)

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| Polling Interval | `PollingInterval` | 5 | Seconds (converted to ms for scheduler) |
| Input File | `InputFile` | `""` | Required when no inbound stream |
| Validate XML | `ValidateXml` | false | Against module XSD |
| Cache Schema | `CacheSchema` | false | When Validate true |
| Evaluation Logging | `EvaluationLogging` | false | Debug tab |
| Cache Type | `CacheType` | Default Cache | Default / Memory / File / Segment |

## 2.2 VistA connection (`VistARPCModuleUtil`)

| Label | Tag | Default |
|-------|-----|---------|
| Host | `RpcHost` | `""` |
| Port | `RpcPort` | 9430 |
| Access Code | `RpcAccessCode` | `""` |
| Verify Code | `RpcVerifyCode` | password |
| Context | `Context` | OR CPRS GUI CHART | Hidden when Use Custom Context |
| Use Custom Context | `UseCustomContext` | false |
| Custom Context | `CustomContext` | `""` |

**Context choices:** ACKQROES3, ACKQROES3E, DVBA CAPRI GUI, OR CPRS GUI CHART, XOBE ESIG USER, EC GUI CONTEXT, XQAL GUI ALERTS, YS BROKER1, VEJD PCE RECORD MANAGER, VEJD VG FOR QM MEDREC, XUS SIGNON.

XML `<Context>` elements override configured context per Eval-XML rules.

---

# 3. Schema and validation

- XSD path: `com/pilotfish/eip/modules/vistaxml/vista-rpc-final.xsd`
- `supportsValidation()` and `supportsEvalLogging()` both true.

---

# 4. Transaction attributes

None registered on listener. Output is Eval-XML result stream (typically XML).

`hasOutput` ThreadLocal can suppress dispatch when evaluation produces no output (inherited Eval-XML behavior).

---

# 5. Worked example

PollingInterval=10, InputFile=`rpc/patient-lookup.xml`, RpcHost=`vista.example.va.gov`, RpcPort=9430, ValidateXml=true.

Every 10 seconds listener loads XML, validates, runs RPCs, dispatches result XML once per poll.

---

# 6. Known quirks

1. **Polling uses milliseconds** in scheduler (`* 1000`) while label says seconds -- same tag as other listeners but different unit handling than LDAP/Email.
2. **Context list** is fixed enum in code; custom only via Use Custom Context or XML.
3. **Sensitive logging** possible when Evaluation Logging enabled.

---

# 7. Operational recommendations

- Protect access/verify codes; rotate per VA policy.
- Enable Validate XML in production after XSD-stable payloads.
- Keep Input File RPC definitions under version control.

---

# 8. Source index

| Topic | Path |
|-------|------|
| VistARPCXmlListener | `com/pilotfish/eip/modules/vistaxml/VistARPCXmlListener.java` |
| VistARPCModuleUtil | `com/pilotfish/eip/modules/vistaxml/VistARPCModuleUtil.java` |
| AbstractEvalXmlListener | `com/pilotfish/eip/evalxml/AbstractEvalXmlListener.java` |
| EvalXmlModuleUtil | `com/pilotfish/eip/evalxml/EvalXmlModuleUtil.java` |

# Inherited AbstractListener options

From `AbstractListener.getBaseConfiguration()` (Advanced, Throttling, Inactivity tabs):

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
| Times to Monitor | `MonitoringTime` | builder default |
| Days to Exclude from Monitoring | `InactivityExcludedDays` | `""` |
| Include Errors in Transaction Count | `InactivityIncludeErrors` | false |

Scheduling (when descriptor includes scheduler): `SchedulerStartTag`, `SchedulerEndTag`, `ExcludeDaysTag`, `ExcludeDatesTag`, `TimeZone`.


*Deep-dive documentation from WAR decompile -- 26R1.11 -- August 2026.*

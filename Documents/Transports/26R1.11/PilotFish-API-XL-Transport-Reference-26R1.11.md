---
title: "PilotFish API XL Transport -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Think of this as an **API playbook executor** at the end of a route. It takes an **API XL** document (PilotFish XML that describes HTTP calls, JSON transforms, and response handling), runs those steps, and replaces the transaction body with the evaluation result.

![At a glance (plain English)](../../_shared/overview-images/overview-api-xl-transport.png){ width=95% }

- **Loads** an API XL document from the transaction stream or an optional Input File.
- **Optionally validates** against `httpxml-final.xsd` before execution.
- **Runs** outbound HTTP / JSON / XML logic defined inside the document.
- **Can trigger** a programmable Response Listener with the evaluation output.

\newpage

# Purpose

Deep dive into the **API XL** transport in **`eip.war.hs.26R1.11`**: EvalXML lifecycle, HTTP-specific options from `HttpXmlModuleUtil`, and how evaluation output becomes the transaction stream.

**Dialect guide:** `Documents/Listeners/26R1.11/PilotFish-API-XL-Guide-26R1.11.md` — `<APIXL>` / Request / Response / Output reference.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-httpxml-1.0.1.jar` |
| Core JAR | `xcs-core-1.2.6.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.httpxml.HttpXmlTransport` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../HttpXmlTransport.java` |
| Transport type string | `API XL` |
| Description | `Evaluates and executes API XL documents` |
| Help ID | `console.transport.http_xml` |
| Categories | WEB, HTTP |
| Schema | `com/pilotfish/eip/modules/httpxml/httpxml-final.xsd` |

**Related:** `AbstractEvalXmlTransport`, `EvalXmlModuleUtil`, `HttpXmlModuleUtil`, `HttpXmlEvaluationBuilder`.

---

# 1. Conceptual model

```text
Transaction stream OR Input File
        |
        v
 AbstractEvalXmlTransport.sendData
   - optional ValidateXml -> schema
   - evaluateXml (HttpXmlTransport)
        |
        v
 HttpXmlEvaluationBuilder + XMLExecutionEvaluator
   (+ JSONConverter / Saxon pools)
        |
        v
 Result stream on TransactionData
   [optional Response Listener trigger]
```

Unlike HTTP Post (single URL), the **document** owns URLs, methods, and branching.

---

# 2. High-level behavior (`sendData` / `evaluateXml`)

From `AbstractEvalXmlTransport.sendData` + `HttpXmlTransport.evaluateXml`:

1. Read `ValidateXml`, `ResponseListener`; set `hasOutput=true` (ThreadLocal).
2. `checkRequiredData(data)`.
3. `evalXmlModuleUtil.getContents(data)` -- transaction body and/or Input File into a `Cache`.
4. If Validate XML: `validateSchema` against module XSD (`supportsValidation()` true).
5. `evaluateXml`:
   - Factory builds `HttpXmlEvaluationBuilder` for this transaction.
   - `HttpXmlModuleUtil.configureBuilder` applies timeout, proxy, bad-response, normalize, JSON version, eval logging, cache type.
   - `builder.newExecutionEvaluator(jsonConverter).evaluate(InputSource)` -> sets data stream.
   - `hasOutput` updated from `builder.hasOutput()`.
6. If has output and Response Listener name non-empty: `TriggerableListenerUtils.trigger(...)`.
7. If no output: DEBUG log only.
8. Mark transaction complete. IOException loading contents -> error state + exception.

`HttpXmlTransport` does not use default `AbstractTransport.executeTransport`; work is entirely in overridden `sendData`.

---

# 3. Configuration reference

## 3.1 EvalXML base (`EvalXmlModuleUtil` + Response Listener)

For transport, `getConfigurationDescriptor(..., requireInput=false)` -- Input File optional if stream holds the document.

| UI label | Tag | Type | Default | Tab | Required | Nuances |
|----------|-----|------|---------|-----|----------|---------|
| Input File | `InputFile` | File | `""` | Basic | No* | Used when stream does not contain the API XL document |
| Validate XML | `ValidateXml` | Boolean | false | Basic | No | Validates against `httpxml-final.xsd` |
| Cache Schema | `CacheSchema` | Boolean | false | Basic | No | Shown when Validate XML true; reuse compiled schema |
| Evaluation Logging | `EvaluationLogging` | Boolean | false | Debug | No | May log sensitive data |
| Cache Type | `CacheType` | Choice | Default Cache | Advanced | No | Default / Memory / File / Segment Cache |
| Response Listener | `ResponseListener` | Listener | `""` | Basic | No | Programmable listener for evaluation output |

\* Required in console only when you rely on file instead of stream (`isConfigurationComplete` rules may still apply via UI manager).

## 3.2 HTTP / API XL module (`HttpXmlModuleUtil`)

| UI label | Tag | Type | Default | Tab | Required | Nuances |
|----------|-----|------|---------|-----|----------|---------|
| Timeout | `Timeout` | Time | `300` | Advanced | No | Seconds for HTTP connections inside evaluation |
| Handle Bad Response | `HandleBadResponse` | Boolean | false | Advanced | No | 4xx/5xx returned in XML Response section instead of throwing |
| Normalize Response Stream | `NormalizeStream` | Boolean | false | Advanced | No | Strip invalid encoding bytes; adds CPU cost |
| JSON Transformer Version | `JsonTransformer` | Choice | `2.0` (UI index 1) | Advanced | No | `1.0` or `2.0`; see legacy quirk |
| Use Proxy | `UseProxy` | Boolean | false | Proxy | No | Gates proxy fields |
| Proxy Host | `ProxyHost` | String | `""` | Proxy | Yes* | Required when Use Proxy |
| Proxy Port | `ProxyPort` | Integer | `0` | Proxy | Yes* | Required when Use Proxy |
| Proxy User | `ProxyUser` | String | `""` | Proxy | No | Empty -> host/port only |
| Proxy Password | `ProxyPassword` | Password | `""` | Proxy | No | With user for authenticated proxy |

## 3.3 Inherited AbstractTransport behavior

| Behavior | Detail |
|----------|--------|
| Default `sendData` | **Not used** -- EvalXML override |
| `executeTransport` | Empty on AbstractTransport; unused here |
| `supportsBatchSynchronization` | false |
| Parent `RoutingTarget` | Set by framework |

## 3.4 Dependency panels

- Validate XML true -> Cache Schema visible.
- Use Proxy true -> Proxy Host/Port/User/Password.

---

# 4. Runtime algorithms

- **JSON:** Pooled Saxon `ProfessionalTransformerFactory` + `JSONConverter` for JSON<->XML during eval.
- **Bad responses:** When Handle Bad Response enabled, HTTP failures surface in document Response structures for XPath/branch checks.
- **Legacy JSON version:** `readConfiguration` calls `readConfigJsonTransformerFix` -- missing `JsonTransformer` element forces **1.0**.
- **Listener rename bug:** `referencedProgramListenerNameIsUsed` checks raw tag `CallbackListenerName`, but descriptor stores `ResponseListener` -- rename tooling may not track the Response Listener field.

---

# 5. Transaction attributes

No design-time attributes registered. Output is the **evaluation result stream**. Downstream stages should read body / API XL Response sections rather than HTTP transport response-code attributes (those are not written by this class).

---

# 6. Worked example

1. Upstream stage places API XL document in stream (or configure Input File `submit-claim.apixml`).
2. Validate XML true, JSON Transformer 2.0, Timeout 60, Handle Bad Response true.
3. Transport evaluates document: POST tokens, GET status, assemble Result XML.
4. Response Listener `Log-ApiXl-Out` receives stream if `hasOutput`.
5. Route continues with combined result as current payload.

---

# 7. Known quirks and caveats

1. **No output** -- evaluation may complete without dispatching Response Listener or leaving meaningful body; check DEBUG logs.
2. **Legacy JsonTransformer 1.0** for old route XML missing the tag.
3. **Listener rename mismatch** (`CallbackListenerName` vs `ResponseListener`).
4. **Sensitive eval logging** -- keep Evaluation Logging off in production.
5. **Schema path** fixed to `httpxml-final.xsd` in module resources.

---

# 8. Operational recommendations

| Goal | Guidance |
|------|----------|
| Prefer stream or file | Prefer putting finalized API XL on the stream for dynamic docs; use Input File for static playbooks |
| Production | Handle Bad Response + explicit status checks inside the document |
| JSON | Use **2.0** unless maintaining legacy documents |
| Debugging | Enable Evaluation Logging briefly; scrub logs |

---

# 9. Source index (this WAR)

| Topic | Path under `war-pipeline/decompiled/eip-26R1.11/` |
|-------|---------------------------------------------------|
| API XL transport | `com/pilotfish/eip/modules/httpxml/HttpXmlTransport.java` |
| Module util | `com/pilotfish/eip/modules/httpxml/HttpXmlModuleUtil.java` |
| EvalXML base transport | `com/pilotfish/eip/evalxml/modules/AbstractEvalXmlTransport.java` |
| EvalXML util | `com/pilotfish/eip/evalxml/EvalXmlModuleUtil.java` |
| Abstract transport | `com/pilotfish/eip/extend/AbstractTransport.java` |
| Module JAR | `war-pipeline/jars/eip-26R1.11/xcs-modules-httpxml-1.0.1.jar` |

---

# 10. Pipeline provenance

```text
PilotFish WARs/eip.war.hs.26R1.11
  -> xcs-modules-httpxml-1.0.1.jar
  -> CFR decompile
  -> Documents/Transports/26R1.11/PilotFish-API-XL-Transport-Reference-26R1.11.(md|pdf)
```

*Deep-dive documentation from WAR decompile -- API XL Transport -- 26R1.11 -- August 2026.*

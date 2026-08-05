---
title: "PilotFish VistA RPC Transport -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This transport **talks to a VistA RPC broker**: it takes RPC instructions as XML, logs into VistA, runs the remote procedure(s), and puts the response back on the transaction — optionally notifying a programmable listener with that result.

![At a glance (plain English)](../../_shared/overview-images/overview-vista-rpc-transport.png){ width=95% }

- **Connects** with host, port, access code, verify code, and RPC context.
- **Executes** RPC calls defined in XML against VistA.
- **Returns** broker response as the new transaction body.
- **Prefer** the Eval-XML implementation (`VistARPCXmlTransport`); a legacy class remains deprecated in this WAR.

\newpage

# Purpose

This document is a **deep dive** into the **VistA RPC** transport type in **`eip.war.hs.26R1.11`**. The WAR ships **two** classes that both report type string `VistA RPC`. **Primary** documentation targets the Eval-XML module; the legacy OpenMash-based module is covered for migration and identification.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-vistarpc-1.0.1.jar` |
| Core Eval-XML | `xcs-core` (EvalXml base classes) |
| Decompiler | CFR 0.152 |
| **Primary** class | `com.pilotfish.eip.modules.vistaxml.VistARPCXmlTransport` |
| **Legacy** class | `com.pilotfish.eip.modules.vista.VistaRPCTransport` (`@Deprecated`) |
| Transport type string | `VistA RPC` (both) |
| XSD (primary) | `com/pilotfish/eip/modules/vistaxml/vista-rpc-final.xsd` |

> Derived from WAR bytecode (CFR). Prefer `VistARPCXmlTransport` for new work.

---

# 1. Two implementations — how they differ

| Aspect | Primary: `VistARPCXmlTransport` | Legacy: `VistaRPCTransport` |
|--------|----------------------------------|-----------------------------|
| Status | Current Eval-XML transport | `@Deprecated` |
| Base class | `AbstractEvalXmlTransport` | `AbstractTransport` |
| Connection tags | `RpcHost`, `RpcPort`, `RpcAccessCode`, `RpcVerifyCode`, `Context` / `CustomContext` | `VISTA_RPC_HOST_TAG`, `VISTA_RPC_PORT_TAG`, … |
| Default context UI | `OR CPRS GUI CHART` | First list item (`ACKQROES3`) as choice index 0 |
| XML model | Full VistA RPC Eval-XML schema + builder | Hand-parsed XPath for one procedure + parameters |
| Validation / logging | `supportsValidation` + `supportsEvalLogging` | None |
| Response listener | `ResponseListener` (Eval-XML base) | `CallbackListener` (advanced) |
| Multi-RPC XML | Supported via Eval-XML structure | Single `RemoteProcedure` per parse |
| Namespace | Eval-XML / schema | `http://www.pilotfishtechnology.com/schemas/vistarpc` (`v:` prefix) |

Both share category membership via JAR packaging and **identical type string**, so eiConsole selection may depend on which class the catalog registers — use the Eval-XML module unless you are maintaining a legacy route.

---

# 2. Primary: `VistARPCXmlTransport`

## 2.1 Conceptual model

Extends `AbstractEvalXmlTransport`: load XML (stream or Input File) → optional XSD validate → evaluate with `VistARPCXmlEvaluationBuilder` → optionally trigger Response Listener.

```text
AbstractEvalXmlTransport.sendData
        |
        v
 getContents(tx stream or InputFile) -> Cache
        |
        v
 [ValidateXml?] validate against vista-rpc-final.xsd
        |
        v
 evaluateXml:
   new VistARPCXmlEvaluationBuilder
   VistARPCModuleUtil.configureBuilder(host/port/codes/context/logging)
   XMLExecutionEvaluator.evaluate(InputSource)
   data.setDataStream(result)
   hasOutput = builder.hasOutput()
        |
        v
 if hasOutput && ResponseListener set
   TriggerableListenerUtils.trigger(ResponseListener, stream, data, this)
```

## 2.2 High-level behavior

Inherited `sendData` (not AbstractTransport’s simpler path):

1. Default `hasOutput = true`.
2. `checkRequiredData`.
3. Load contents via `EvalXmlModuleUtil.getContents`.
4. Optional schema validation.
5. Subclass `evaluateXml` performs broker work; replaces `data` stream with evaluation output.
6. If output produced and **Response Listener** non-empty → trigger that programmable listener with the result stream.
7. If no output → debug log only (transport still completes).
8. IOException loading XML → Error + EIPException; success → Complete.

`evaluateXml` failures wrap as `EIPException("Error parsing and evaluating VistA RPC XML contents", ex)`.

## 2.3 Configuration — Eval-XML base (`EvalXmlModuleUtil`, `requireInput=false`)

| UI label | Tag | Default | Tab | Notes |
|----------|-----|---------|-----|-------|
| Input File | `InputFile` | `""` | Basic | Used when transaction stream lacks document; **not** required by descriptor |
| Validate XML | `ValidateXml` | `false` | Basic | Against module XSD |
| Cache Schema | `CacheSchema` | `false` | Basic | Shown when Validate = true |
| Evaluation Logging | `EvaluationLogging` | `false` | Debug | May log sensitive data; also sent to builder |
| Cache Type | `CacheType` | `Default Cache` | Advanced | Default / Memory / File / Segment |
| Response Listener | `ResponseListener` | `""` | Basic | Programmable listener for evaluation output |

## 2.4 Configuration — VistA connection (`VistARPCModuleUtil`)

| UI label | Tag | Default | Tab | Required |
|----------|-----|---------|-----|----------|
| Host | `RpcHost` | `""` | Connection | Yes |
| Port | `RpcPort` | `9430` | Connection | Yes |
| Access Code | `RpcAccessCode` | `""` | Connection | Yes |
| Verify Code | `RpcVerifyCode` | (password) | Connection | Yes |
| Context | `Context` | `OR CPRS GUI CHART` | Connection | Yes when not custom |
| Use Custom Context | `UseCustomContext` | `false` | Connection | No |
| Custom Context | `CustomContext` | `""` | Connection | Yes when custom |

**Context list (fixed):** ACKQROES3, ACKQROES3E, DVBA CAPRI GUI, OR CPRS GUI CHART, XOBE ESIG USER, EC GUI CONTEXT, XQAL GUI ALERTS, YS BROKER1, VEJD PCE RECORD MANAGER, VEJD VG FOR QM MEDREC, XUS SIGNON.

Tooltips note XML `<Context>` elements **override** configured context.

`configureBuilder` sets eval logging, host, port, access/verify, and selected context onto `VistARPCXmlEvaluationBuilder`.

## 2.5 Schema / capabilities

| Method | Value |
|--------|-------|
| `getType()` | `VistA RPC` |
| `getDescription()` | `Parse the VistA RPC XML and execute the commands against a VistA RPC system.` |
| `supportsValidation()` | `true` |
| `supportsEvalLogging()` | `true` |
| `getSchemaPath()` | `com/pilotfish/eip/modules/vistaxml/vista-rpc-final.xsd` |

---

# 3. Legacy: `VistaRPCTransport` (deprecated)

## 3.1 Conceptual model

Direct OpenMash `RPCClient` usage with namespace-aware DOM/XPath parse of a single remote procedure document.

```text
executeTransport
  RPCClient(host,port).login(access,verify)
  client.context(custom or list)
  parse dataStream as namespace-aware Document
  XPath ProcedureString + Parameters children
  build RemoteProcedure + Parameter subtypes
  client.call(procedure)
  data.setDataStream(StringInputStream(response))
  [CallbackListener] TriggerableListenerUtils.trigger(listener, response, attrs)
```

## 3.2 Configuration

| UI label | Tag | Default | Tab | Required |
|----------|-----|---------|-----|----------|
| Host | `VISTA_RPC_HOST_TAG` | `""` | Basic | Yes |
| Port | `VISTA_RPC_PORT_TAG` | `9430` | Basic | Yes |
| Access Code | `VISTA_RPC_ACCESS_CODE_TAG` | `""` | Basic | Yes |
| Verify Code | `VISTA_RPC_VERIFY_CODE_TAG` | (password) | Basic | Yes |
| Context | `CONTEXT` | index 0 → `ACKQROES3` | Basic | Yes when not custom |
| Use Custom Context | `USE_CUSTOM_CONTEXT` | `false` | Basic | No |
| Custom Context | `CUSTOM_CONTEXT` | `""` | Basic | Yes when custom |
| Callback Listener | `CALLBACK_LISTENER` | `""` | Advanced | No |

Same context name list as primary, but **default selection differs** (index 0 vs named `OR CPRS GUI CHART`).

## 3.3 XML parameter mapping (legacy)

Namespace: `http://www.pilotfishtechnology.com/schemas/vistarpc` with prefix `v`.

| Element local name | Parameter class | Attributes / children |
|--------------------|-----------------|------------------------|
| `EmptyParameter` | `EmptyParameter` | — |
| `EncryptedParameter` | `EncryptedParameter` | `value` |
| `GlobalParameter` | `GlobalParameter` | `key`, `value` |
| `ListParameter` | `ListParameter` | child elements `key`/`value` → map |
| `ReferenceParameter` | `ReferenceParameter` | `value` |
| `LiteralParameter` | `LiteralParameter` | `value` |

XPath:

- Procedure: `v:VistARPC/v:RemoteProcedure/v:ProcedureString`
- Parameters: `v:VistARPC/v:RemoteProcedure/v:Parameters`

Wrong namespace prefix for XPath throws `IllegalArgumentException("Wrong prefix for evaluating Vista")`.

## 3.4 Legacy quirks

1. **Deprecated** — Prefer `VistARPCXmlTransport`.
2. **Different property tags** — Routes cannot silently swap implementation without remapping config.
3. **Callback vs Response** — Uses `CALLBACK_LISTENER`, not Eval-XML `ResponseListener`.
4. **Callback gets attributes object** — `trigger(listener, stream, data.getAttributes())` (not full `TransactionData` like Eval-XML path).
5. **Single procedure** — Not the full Eval-XML multi-node graph.
6. Uses `AbstractTransport.sendData` (standard).

---

# 4. Inherited AbstractTransport / AbstractEvalXmlTransport notes

### AbstractTransport

| Behavior | Detail |
|----------|--------|
| `sendData` | check → `executeTransport` → Complete / Error |
| `supportsBatchSynchronization()` | `false` |
| Used by | Legacy `VistaRPCTransport` |

### AbstractEvalXmlTransport (primary)

| Behavior | Detail |
|----------|--------|
| Overrides `sendData` | Full Eval-XML lifecycle; does **not** call `executeTransport` |
| `hasOutput` ThreadLocal | Set by subclass builder; suppresses Response Listener when false |
| Rename hooks | `referencedProgramListenerNameIsUsed` / `replaceProgramListenerName` look up tag `CallbackListenerName` — **not** `ResponseListener` (rename maintenance quirk) |

---

# 5. Transaction attributes

Neither class registers dedicated VistA attributes. Primary and legacy both **replace** the transaction `dataStream` with the RPC response text/XML stream.

---

# 6. Worked example (primary)

Configuration:

- Host: `vista.example.va.gov`
- Port: `9430`
- Access / Verify: service codes
- Context: `OR CPRS GUI CHART`
- Validate XML: `true`
- Response Listener: `VistaResultTrigger` (optional)

Body: VistA RPC XML conforming to `vista-rpc-final.xsd`.

Behavior: validate → connect/login via Eval-XML builder → execute RPC structure → response stream on transaction → trigger `VistaResultTrigger` if configured and output was produced.

---

# 7. Known quirks and caveats

1. **Duplicate type string** — Two classes named `VistA RPC` in inventory; primary is Eval-XML.
2. **Sensitive Evaluation Logging** — May expose codes/data; leave off in production.
3. **Context override in XML** — Config context overridden by XML Context elements (primary).
4. **Rename bug risk** — AbstractEvalXmlTransport rename helpers reference `CallbackListenerName` while UI stores `ResponseListener`.
5. **Legacy default context** differs from primary — migration can change RPC context silently if you only “same type.”
6. **Listener sibling** — Pair understanding with VistA RPC Listener doc (same util / schema).

---

# 8. Operational recommendations

| Goal | Guidance |
|------|----------|
| New routes | Use `VistARPCXmlTransport` only |
| Migrate legacy | Remap tags; validate XML against current XSD; re-test context |
| Security | Protect access/verify; disable Evaluation Logging in prod |
| Callbacks | Prefer Response Listener on primary; ensure Programmable (Trigger) exists |
| Schema | Enable Validate XML once payloads are stable |

---

# 9. Source index (this WAR)

| Topic | Path under `war-pipeline/decompiled/eip-26R1.11/` |
|-------|---------------------------------------------------|
| Primary transport | `com/pilotfish/eip/modules/vistaxml/VistARPCXmlTransport.java` |
| Legacy transport | `com/pilotfish/eip/modules/vista/VistaRPCTransport.java` |
| Connection util | `com/pilotfish/eip/modules/vistaxml/VistARPCModuleUtil.java` |
| Eval builder | `com/pilotfish/eip/modules/vistaxml/VistARPCXmlEvaluationBuilder.java` |
| Eval-XML transport base | `com/pilotfish/eip/evalxml/modules/AbstractEvalXmlTransport.java` |
| EvalXml util | `com/pilotfish/eip/evalxml/EvalXmlModuleUtil.java` |
| Abstract transport | `com/pilotfish/eip/extend/AbstractTransport.java` |
| Module JAR | `war-pipeline/jars/eip-26R1.11/xcs-modules-vistarpc-1.0.1.jar` |

---

# 10. Pipeline provenance

```text
PilotFish WARs/eip.war.hs.26R1.11
  -> xcs-modules-vistarpc-1.0.1.jar
  -> CFR decompile
  -> Documents/Transports/26R1.11/PilotFish-VistA-RPC-Transport-Reference-26R1.11.(md|pdf)
```

*Deep-dive documentation from WAR decompile -- VistA RPC Transport -- 26R1.11 -- August 2026.*

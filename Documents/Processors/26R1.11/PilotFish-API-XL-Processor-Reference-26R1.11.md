---
title: "PilotFish API XL Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **evaluates and executes API XL documents** -- PilotFish's XML-driven HTTP/REST call language. It reads an API XL script from the transaction data (or a configured file), performs HTTP requests, and returns the response as the new transaction body.

![At a glance (plain English)](../../_shared/overview-images/overview-api-xl-processor.png){ width=95% }

- **Parses** API XL XML instructions from data or file.
- **Executes** HTTP/REST calls defined in the document.
- **Optionally validates** XML against a schema before execution.
- **Returns** the API response as the transaction data stream.

\newpage

# Purpose

Deep dive into **API XL** (`HttpXmlProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-httpxml-1.0.1.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.httpxml.HttpXmlProcessor` |
| Processor type string | `API XL` |
| Categories | `WEB, HTTP` |

---

# 1. High-level behavior (`processData`)

1. Read `ValidateXml` boolean from config.
2. Load API XL contents via `evalXmlModuleUtil.getContents(data)` (from data stream or configured file).
3. If validation enabled, validate contents against configured schema.
4. Obtain XMLEvaluationBuilderFactory singleton.
5. Create HttpXmlEvaluationBuilder, configure via HttpXmlModuleUtil.
6. Build XMLExecutionEvaluator with JSONConverter support.
7. Evaluate the API XL document (executes HTTP calls).
8. Set response stream on transaction data.
9. On IOException -> set transaction state error + throw EIPException.

---

# 2. Configuration reference

## 3.1 Configuration

Configuration is provided by `HttpXmlModuleUtil.getConfigurationDescriptor()` and `EvalXmlModuleUtil.getConfigurationDescriptor()`. Key options include API XL source selection, schema validation, HTTP settings, and JSON conversion. See the API XL Guide for full option reference.

## 3.2 Inherited AbstractProcessor options

| Tag | Label | Type | Default |
|-----|-------|------|---------|
| `ExecuteProcessor` | Conditional Execution | Boolean | `true` |

---

# 3. Transaction attributes

Depends on the API XL document executed. HTTP response headers and status may be stored as attributes by the evaluation engine.

---

# 4. Known quirks and caveats

1. **Uses object pools** -- DocumentBuilder and Transformer instances are pooled for performance.
2. **Saxon Professional** -- requires ProfessionalTransformerFactory on classpath.
3. **JSON support** -- JSONConverter handles JSON-to-XML and XML-to-JSON transparently.
4. **No output warning** -- if API XL produces no output, a debug message is logged.
5. **Error sets transaction state** -- IOException marks transaction as error before throwing.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| REST API calls | Use API XL documents for complex HTTP orchestration |
| Simple GET/POST | Consider HTTP Transport instead for single calls |
| Schema validation | Enable for production; disable for development speed |
| Full reference | See PilotFish-API-XL-Guide-26R1.11 |

---

# 6. Source index (this WAR)

| Topic | Path |
|-------|------|
| API XL | `com/pilotfish/eip/modules/httpxml/HttpXmlProcessor.java` |
| Module JAR | `xcs-modules-httpxml-1.0.1.jar` |

---

*Deep-dive documentation -- API XL Processor -- 26R1.11 -- August 2026.*

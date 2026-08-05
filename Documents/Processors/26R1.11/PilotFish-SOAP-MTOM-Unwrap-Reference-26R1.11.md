---
title: "PilotFish SOAP MTOM Unwrap Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

SOAP MTOM Unwrap Processor is a processing step in PilotFish integration routes. It is part of the **eip.war.hs.26R1.11** WAR.

![At a glance (plain English)](../../_shared/overview-images/overview-soap-mtom-unwrap.png){ width=95% }

\newpage

# Purpose

Deep dive into **SOAP MTOM Unwrap Processor** in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-http-1.0.3.jar` |
| Implementation class | `com.pilotfish.eip.modules.http.SoapMTOMUnwrapProcessor` |
| Type string | `SOAP MTOM Unwrap Processor` |

---

# 1. High-level behavior (`processData`)

1. Copy the transaction stream to a byte array.
2. Call `SOAP_HANDLER.soapMessageToData(bytes, needsUnescaping, rootTagRegex)`.
3. If result is null, set empty byte array.
4. Set result as the new transaction stream.

---

# 2. Configuration reference

## 2.1 XML data needs unescaping

| **Tag** | `NeedsUnescaping` | **Default** | `false` |

## 2.2 Root Tag Name Regex

| **Tag** | `XPath_TAG` | **Default** | `dtcc:attachmentRequest` |

## 2.3 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 3. Known quirks and caveats

1. **Regex root tag** -- the root tag name is treated as a regex pattern, not a literal.
2. **Null result** -- if MTOM extraction finds nothing, stream becomes empty.
3. **Full copy** -- entire message is buffered in memory.

---

# 4. Source index

| Topic | Path |
|-------|------|
| SOAP MTOM Unwrap | `com/pilotfish/eip/modules/http/SoapMTOMUnwrapProcessor.java` |

*Deep-dive -- SOAP MTOM Unwrap Processor -- 26R1.11 -- August 2026.*

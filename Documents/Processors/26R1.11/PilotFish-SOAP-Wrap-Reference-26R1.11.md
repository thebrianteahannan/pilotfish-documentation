---
title: "PilotFish SOAP Wrap Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

SOAP Wrap is a processing step in PilotFish integration routes. It is part of the **eip.war.hs.26R1.11** WAR.

![At a glance (plain English)](../../_shared/overview-images/overview-soap-wrap.png){ width=95% }

\newpage

# Purpose

Deep dive into **SOAP Wrap** processor in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-http-1.0.3.jar` |
| Implementation class | `com.pilotfish.eip.modules.http.SOAPWrapProcessor` |
| Type string | `SOAP Wrap` |
| Categories | `WEB`, `HTTP` |

---

# 1. High-level behavior (`processData`)

1. Call `SOAP_HANDLER.dataToSoapMessage(inputStream, soapVersion, needsEscaping)`.
2. Set the resulting SOAP envelope stream as the new transaction data.
3. Close the original stream in `finally`.

---

# 2. Configuration reference

## 2.1 SOAP Version

| **Tag** | `SoapVersion` | **Type** | Multiple choice | **Choices** | (from `SoapCommon.transporter_choices`) | **Default** | first choice |

## 2.2 XML data needs escaping

| **Tag** | `NeedsEscaping` | **Default** | `false` |

## 2.3 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 3. Known quirks and caveats

1. **Inverse of SOAP Unwrap** -- wraps XML into a SOAP envelope/body.
2. **Escaping** -- if enabled, XML special characters in the body are escaped.

---

# 4. Source index

| Topic | Path |
|-------|------|
| SOAP Wrap Processor | `com/pilotfish/eip/modules/http/SOAPWrapProcessor.java` |

*Deep-dive -- SOAP Wrap Processor -- 26R1.11 -- August 2026.*

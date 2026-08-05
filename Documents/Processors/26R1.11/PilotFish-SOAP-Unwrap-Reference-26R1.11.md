---
title: "PilotFish SOAP Unwrap Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

SOAP Unwrap is a processing step in PilotFish integration routes. It is part of the **eip.war.hs.26R1.11** WAR.

![At a glance (plain English)](../../_shared/overview-images/overview-soap-unwrap.png){ width=95% }

\newpage

# Purpose

Deep dive into **SOAP Unwrap** processor in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-http-1.0.3.jar` |
| Implementation class | `com.pilotfish.eip.modules.http.SOAPUnwrapProcessor` |
| Type string | `SOAP Unwrap` |
| Categories | `WEB`, `HTTP` |

---

# 1. High-level behavior (`processData`)

1. Buffer the transaction stream to a byte array.
2. Call `SOAP_HANDLER.soapMessageToData(bytes, soapVersion, needsUnescaping)`.
3. Set the unwrapped body content as the new transaction stream.
4. Close the original stream in `finally`.

---

# 2. Configuration reference

## 2.1 SOAP Version

| **Tag** | `SoapVersion` | **Type** | Multiple choice | **Choices** | (from `SoapCommon.listener_choices`) | **Default** | first choice |

## 2.2 XML data needs unescaping

| **Tag** | `NeedsUnescaping` | **Default** | `false` |

## 2.3 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 3. Known quirks and caveats

1. **Version selection** -- autodetect behavior is unspecified on non-SOAP messages.
2. **Full buffer** -- entire message copied to byte array before unwrap.

---

# 4. Source index

| Topic | Path |
|-------|------|
| SOAP Unwrap Processor | `com/pilotfish/eip/modules/http/SOAPUnwrapProcessor.java` |

*Deep-dive -- SOAP Unwrap Processor -- 26R1.11 -- August 2026.*

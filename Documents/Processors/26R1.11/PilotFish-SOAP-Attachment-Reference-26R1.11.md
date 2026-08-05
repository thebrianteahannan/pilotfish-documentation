---
title: "PilotFish SOAP Attachment Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

SOAP Attachment is a processing step in PilotFish integration routes. It is part of the **eip.war.hs.26R1.11** WAR.

![At a glance (plain English)](../../_shared/overview-images/overview-soap-attachment.png){ width=95% }

\newpage

# Purpose

Deep dive into **SOAP Attachment** processor in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-http-1.0.3.jar` |
| Implementation class | `com.pilotfish.eip.modules.http.SOAPAttachmentProcessor` |
| Type string | `SOAP Attachment` |
| Categories | `WEB`, `HTTP` |

---

# 1. High-level behavior (`processData`)

1. Parse transaction stream as a SOAP message via `MessageFactory`.
2. Set the SOAP part Content-ID from configuration.
3. If **Data Attribute** is non-empty, look up the attachment data from transaction attributes:
   - If attribute value exists, create attachment from its `toString()` with configured MIME type.
   - If null, try to interpret the attribute name as a URL and create attachment from URL.
4. Set the attachment Content-ID to the configured **Data Title**.
5. Write the complete SOAP message (with attachment) to cache.
6. Extract MIME headers and store in attribute `com.pilotfish.eip.modules.http.StoredHeaders`.
7. Modify Content-Type header to include the `start` parameter.
8. Set cache stream as the new transaction data stream.

---

# 2. Configuration reference

## 2.1 Data Attribute

| **Tag** | `ATTACHMENT_ATTRIBUTE` | **Tooltip** | Specifies the transaction attribute to pick the attachment up from |

## 2.2 Data MIME Type

| **Tag** | `ATTACHMENT_MIME_TYPE` | **Choices** | image/tif, xml, html, image/jpg, image/png | **Default** | image/tif |

## 2.3 Data Title

| **Tag** | `ATTACHMENT_TITLE` | **Tooltip** | Specifies the MIME name of the data attachment |

## 2.4 SOAP Action

| **Tag** | `SOAP_ACTION` |

## 2.5 Content ID

| **Tag** | `CONTENT_ID` |

## 2.6 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 3. Transaction attributes

| Attribute key | Direction | Type |
|---------------|-----------|------|
| `com.pilotfish.eip.modules.http.StoredHeaders` | Written | `HashMap<String,Object>` |

---

# 4. Known quirks and caveats

1. **Content-Type manipulation** -- boundary and start parameters are manually spliced into the header string.
2. **URL fallback** -- if attribute value is null, the attribute name itself is tried as a URL.
3. **MIME type fixed list** -- only 5 choices in dropdown.

---

# 5. Source index

| Topic | Path |
|-------|------|
| SOAP Attachment Processor | `com/pilotfish/eip/modules/http/SOAPAttachmentProcessor.java` |

*Deep-dive -- SOAP Attachment Processor -- 26R1.11 -- August 2026.*

---
title: "PilotFish PDF To XML Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

PDF To XML is a processing step in PilotFish integration routes. It is part of the **eip.war.hs.26R1.11** WAR.

![At a glance (plain English)](../../_shared/overview-images/overview-pdf-to-xml.png){ width=95% }

\newpage

# Purpose

Deep dive into **PDF To XML** processor (`PDFToXMLProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-pdf-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.pdf.PDFToXMLProcessor` |
| Type string | `PDF To XML` |
| Description | A one-to-one mapping of PDF Fields to XML |

---

# 1. High-level behavior (`processData`)

1. Parse transaction stream as PDF via `PDFParser`.
2. Retrieve `PDAcroForm` from document catalog.
3. Create XML document with root element `<PDF>`.
4. For each non-read-only field: create XML element named after `field.getFullyQualifiedName()` (escaped), set text to field value (escaped).
5. If **Keep Empty Field Elements** is true, include elements for fields with empty values.
6. Serialize XML (indented, no XML declaration, UTF-8) and set as transaction stream.

---

# 2. Configuration reference

## 2.1 Keep Empty Field Elements

| Property | Value |
|----------|-------|
| **Tag** | `KeepEmptyFields` |
| **Type** | Boolean |
| **Default** | `true` |
| **Tooltip** | Adds fields which are empty to the XML document |

## 2.2 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 3. Known quirks and caveats

1. **Read-only fields excluded** -- silently skips read-only fields.
2. **Element name escaping** -- uses `XMLUtil.escapeXMLElementName` which may alter special characters.
3. **No XML declaration** -- `omit-xml-declaration` is set to `yes`.
4. **AcroForm required** -- throws if PDF has no form fields.
5. **Transformer errors** -- caught and logged but do not throw; transaction may get partial XML.

---

# 4. Source index

| Topic | Path |
|-------|------|
| PDF To XML Processor | `com/pilotfish/eip/modules/pdf/PDFToXMLProcessor.java` |

*Deep-dive -- PDF To XML Processor -- 26R1.11 -- August 2026.*

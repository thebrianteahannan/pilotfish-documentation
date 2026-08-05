---
title: "PilotFish eForms Filling Processor Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Fills an eForm with incoming XML data.

![At a glance (plain English)](../../_shared/overview-images/overview-eforms-filling.png){ width=95% }

- **Resolve Source PDF file path from configuration.**
- **Resolve Target PDF file path from configuration.**
- **Parse source PDF using PDFBox PDFParser.**
- **Get AcroForm from document catalog.**

\newpage

# Purpose

Deep dive into **eForms Filling Processor** (`EFormsFillingProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-imaging-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.imaging.EFormsFillingProcessor` |
| Type string | `eForms Filling Processor` |
| Categories | `PDF, FORMS` |

---

# 1. High-level behavior (`processData`)

1. Resolve Source PDF file path from configuration.
2. Resolve Target PDF file path from configuration.
3. Parse source PDF using PDFBox PDFParser.
4. Get AcroForm from document catalog.
5. Get XFA resource from AcroForm.
6. Read XFA bytes as String.
7. Read transaction data stream as replacement string.
8. Replace '<xfa:data />' placeholder in XFA with transaction content.
9. Create new COSStream with modified XFA content.
10. Set modified XFA back on the form.
11. Save document to Target PDF path.

Transaction data stream is NOT modified (pass-through).

---

# 2. Configuration reference

## 2.1 Source PDF

| Property | Value |
|----------|-------|
| **UI label** | Source PDF |
| **Tag** | `SourcePDFFile` |
| **Type** | File |
| **Default** | `empty` |
| **Nuance** | Path to the PDF template file with XFA form (required) |

## 2.2 Target PDF

| Property | Value |
|----------|-------|
| **UI label** | Target PDF |
| **Tag** | `TargetPDFFile` |
| **Type** | File |
| **Default** | `empty` |
| **Nuance** | Path where the filled PDF will be saved (required) |

## Inherited AbstractProcessor options

| Property | Value |
|----------|-------|
| **UI label** | Conditional Execution |
| **Tag** | `ExecuteProcessor` |
| **Type** | Boolean (expression-capable) |
| **Default** | `true` |
| **Tab** | Conditional Execution |
| **Nuance** | When false (or expression resolves false), processor is skipped entirely. Supports enhanced expression toggle for complex conditions. |

---

# 3. Transaction attributes

None written. Transaction stream is unchanged.

---

# 4. Known quirks and caveats

1. XFA form filling only -- does not work with standard AcroForm fields.
2. Replacement is a simple string replace of '<xfa:data />' -- requires exact placeholder.
3. Source PDF must contain an XFA form with the placeholder tag.
4. Output is written to disk (Target PDF) -- transaction stream passes through unchanged.
5. Uses PDFBox library for PDF manipulation.
6. No validation that the replacement XML matches XFA schema.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| XFA forms | Only works with XFA-based PDF forms, not standard AcroForm |
| Template | Ensure source PDF contains '<xfa:data />' placeholder in XFA |
| Output | Filled PDF is on disk at Target path -- use Static File processor to load if needed downstream) |

---

# 6. Source index

| Topic | Path |
|-------|------|
| eForms Filling Processor processor | `com/pilotfish/eip/modules/imaging/EFormsFillingProcessor.java` |
| Module JAR | `xcs-modules-imaging-1.0.1.jar` |
| AbstractProcessor | `com/pilotfish/eip/extend/AbstractProcessor.java` |

*Deep-dive -- eForms Filling Processor Processor -- 26R1.11 -- August 2026.*
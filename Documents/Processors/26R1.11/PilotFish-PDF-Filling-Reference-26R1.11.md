---
title: "PilotFish PDF Filling Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

PDF Filling is a processing step in PilotFish integration routes. It is part of the **eip.war.hs.26R1.11** WAR.

![At a glance (plain English)](../../_shared/overview-images/overview-pdf-filling.png){ width=95% }

\newpage

# Purpose

Deep dive into **PDF Filling** processor (`FillPDFProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-pdf-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.pdf.FillPDFProcessor` |
| Type string | `PDF Filling` |
| Description | A one-to-one mapping of XML elements to a fillable PDF |

---

# 1. Conceptual model

```text
PDF (AcroForm)  +  XML data  --->  Match field names to XML tags  --->  Filled PDF
```

---

# 2. High-level behavior (`processData`)

1. Load XML document from configured source (Transaction, File, or Attribute).
2. Load PDF document from configured source (Transaction, File, or Attribute) via PDFBox.
3. Retrieve `PDAcroForm` from the document catalog -- throw if null.
4. Iterate all `PDField` entries; for each, call `setFieldValue()`:
   a. Look up XML element by `field.getFullyQualifiedName()`.
   b. If found and field is not read-only, set the value.
   c. **Checkbox fields**: if regex enabled, match value against regex; otherwise match `1/true/yes/on` vs `0/false/no/off`.
   d. **Flatten** option: if enabled, mark each filled field as read-only.
5. Save PDF to `ByteArrayOutputStream` and set as transaction stream.

---

# 3. Configuration reference

## 3.1 PDF Source

| Property | Value |
|----------|-------|
| **Tag** | `PdfSource` |
| **Type** | Radio (Transaction, File, Attribute) |
| **Default** | `File` |
| **Tab** | PDF |

## 3.2 PDF File

| Property | Value |
|----------|-------|
| **Tag** | `PdfFromFile` |
| **Visible when** | PDF Source = File |
| **Tab** | PDF |

## 3.3 PDF Attribute

| Property | Value |
|----------|-------|
| **Tag** | `PdfFromAttribute` |
| **Visible when** | PDF Source = Attribute |
| **Tab** | PDF |

## 3.4 XML Source

| Property | Value |
|----------|-------|
| **Tag** | `XmlSource` |
| **Type** | Radio (Transaction, File, Attribute) |
| **Default** | `Transaction` |
| **Tab** | XML |

## 3.5 XML File / XML Attribute

| Tag | Visible when |
|-----|-------------|
| `XmlFromFile` | XML Source = File |
| `XmlFromAttribute` | XML Source = Attribute |

## 3.6 Enable Checkbox Regex

| Property | Value |
|----------|-------|
| **Tag** | `EnableCheckboxRegex` |
| **Type** | Boolean |
| **Default** | `false` |
| **Tab** | Field |

## 3.7 Regular Expression / Uncheck on Match

| Tag | Default | Visible when |
|-----|---------|-------------|
| `CheckboxRegex` | `.*` | Enable Checkbox Regex = true |
| `CheckboxRegexNot` | `false` | Enable Checkbox Regex = true |

## 3.8 Flatten the PDF

| Property | Value |
|----------|-------|
| **Tag** | `CheckboxFlattenPdf` |
| **Type** | Boolean |
| **Default** | `false` |
| **Tab** | Advanced |
| **Tooltip** | Removing the ability to fill the PDF afterwards |

## 3.9 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 4. Known quirks and caveats

1. **Apple Preview corruption** -- error message warns that opening a PDF with Apple Preview can permanently corrupt it.
2. **Read-only fields skipped** -- fields marked read-only are silently ignored.
3. **Checkbox defaults** -- without regex, only exact case-insensitive matches on `1/true/yes/on` or `0/false/no/off`.
4. **Attribute source** -- supports File, byte[], InputStream, and String attribute types.
5. **Flatten** -- makes every filled field read-only; not the same as PDFBox `flatten()` method.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Form filling | Ensure XML element names exactly match PDF field qualified names |
| Checkboxes | Use regex mode for non-standard checkbox value formats |
| Lock after fill | Enable Flatten to prevent downstream edits |
| Mac users | Never open template PDFs in Apple Preview |

---

# 6. Source index

| Topic | Path |
|-------|------|
| PDF Filling Processor | `com/pilotfish/eip/modules/pdf/FillPDFProcessor.java` |

*Deep-dive -- PDF Filling Processor -- 26R1.11 -- August 2026.*

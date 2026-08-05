---
title: "PilotFish PDF Flatten Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

PDF Flatten Processor is a processing step in PilotFish integration routes. It is part of the **eip.war.hs.26R1.11** WAR.

![At a glance (plain English)](../../_shared/overview-images/overview-pdf-flatten.png){ width=95% }

\newpage

# Purpose

Deep dive into **PDF Flatten Processor** (`PDFFlattenProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-pdf-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.pdf.PDFFlattenProcessor` |
| Type string | `PDF Flatten Processor` |
| Description | Flattens a PDF Document. |
| Categories | `MISC` |

---

# 1. Conceptual model

```text
Fillable PDF (on disk)  --->  PDFBox flatten()  --->  Flat PDF (no form fields)
```

---

# 2. High-level behavior (`processData`)

1. Resolve **Input File Path** from configuration.
2. Determine output path: if "Use Same Input Path" is true, overwrite input; otherwise use **Output File Path**.
3. Load PDF via `Loader.loadPDF(inputfile)`.
4. Call `pdDoc.getDocumentCatalog().getAcroForm().flatten()` -- converts all form fields to static content.
5. Delete output file if it already exists, then `pdDoc.save(outputfile)`.
6. Close the document.
7. Return `data` unchanged (transaction stream is **not** modified -- file I/O only).

---

# 3. Configuration reference

## 3.1 Input File Path

| Property | Value |
|----------|-------|
| **Tag** | `PDFInputFilePathTag` |
| **Type** | Path |
| **Default** | empty |
| **Required** | yes |
| **Tooltip** | The file path to the PDF you want to flatten. |

## 3.2 Use Same Input Path for Output Path?

| Property | Value |
|----------|-------|
| **Tag** | `PDFUseSameInputAndOutputPathCheckboxTag` |
| **Type** | Boolean |
| **Default** | `true` |
| **Tooltip** | Use the input file path as the output file path. The original PDF will be overwritten. |

## 3.3 Output File Path

| Property | Value |
|----------|-------|
| **Tag** | `PDFOutputFilePathTag` |
| **Visible when** | Use Same Input Path = false |
| **Required** | yes |

## 3.4 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 4. Known quirks and caveats

1. **File-based only** -- reads/writes disk files, does not touch the transaction stream.
2. **Overwrite behavior** -- output file is deleted before save; no backup.
3. **AcroForm required** -- will throw NPE if the PDF has no AcroForm.
4. **No stream output** -- transaction data is returned unchanged.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Lock forms | Use after PDF Filling to permanently flatten |
| Archival | Set a separate output path to preserve the original |
| Stream-based | Use PDF Filling with Flatten option if you need stream output |

---

# 6. Source index

| Topic | Path |
|-------|------|
| PDF Flatten Processor | `com/pilotfish/eip/modules/pdf/PDFFlattenProcessor.java` |

*Deep-dive -- PDF Flatten Processor -- 26R1.11 -- August 2026.*

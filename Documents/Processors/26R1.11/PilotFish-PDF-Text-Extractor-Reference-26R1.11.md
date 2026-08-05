---
title: "PilotFish PDF Text Extractor Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

PDF Text Extractor is a processing step in PilotFish integration routes. It is part of the **eip.war.hs.26R1.11** WAR.

![At a glance (plain English)](../../_shared/overview-images/overview-pdf-text-extractor.png){ width=95% }

\newpage

# Purpose

Deep dive into **PDF Text Extractor** (`PDFToTextProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-imaging-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.imaging.PDFToTextProcessor` |
| Type string | `PDF Text Extractor` |
| Categories | `FORMAT_CONVERSION` |

---

# 1. High-level behavior (`processData`)

1. Create `PDFTextStripper`.
2. Parse transaction data stream as PDF via `PDFParser(RandomAccessReadBuffer)`.
3. Extract text via `stripper.writeText(doc, writer)`.
4. Set extracted plain text as the new transaction data stream.
5. Close the PDF document (try-with-resources).

---

# 2. Configuration reference

No processor-specific options. Only inherited:

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 3. Known quirks and caveats

1. **Layout-dependent** -- text extraction order depends on PDF internal structure.
2. **No OCR** -- only extracts embedded text, not scanned images.
3. **Memory** -- entire PDF loaded into memory via `RandomAccessReadBuffer`.

---

# 4. Source index

| Topic | Path |
|-------|------|
| PDF Text Extractor | `com/pilotfish/eip/modules/imaging/PDFToTextProcessor.java` |

*Deep-dive -- PDF Text Extractor Processor -- 26R1.11 -- August 2026.*

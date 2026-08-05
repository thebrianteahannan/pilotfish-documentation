---
title: "PilotFish PDF Merge Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

PDF Merge Processor is a processing step in PilotFish integration routes. It is part of the **eip.war.hs.26R1.11** WAR.

![At a glance (plain English)](../../_shared/overview-images/overview-pdf-merge.png){ width=95% }

\newpage

# Purpose

Deep dive into **PDF Merge Processor** (`PDFMergeProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-pdf-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.pdf.PDFMergeProcessor` |
| Type string | `PDF Merge Processor` |
| Categories | `MISC` |

---

# 1. Conceptual model

```text
File table entries  --->  Regex file filter per entry  --->  PDFMergerUtility  --->  Output file
```

---

# 2. High-level behavior (`processData`)

1. Read the **Files To Merge** table, resolving expressions against transaction data.
2. For each table entry, determine directory and filename:
   - If **Use Same Input Path** is true: directory from config, filename from table `name`.
   - Otherwise: split full path from table `name` into directory + filename.
3. Apply `RegexFileFilter(filename)` to `dir.listFiles()`.
4. Sort matched files and add each as a source to `PDFMergerUtility`.
5. Set destination filename from **Output File Path** and call `mergeDocuments(null)`.
6. Return `data` unchanged (file I/O only, transaction stream not modified).

---

# 3. Configuration reference

## 3.1 Use Same Input Path?

| Property | Value |
|----------|-------|
| **Tag** | `PDFMergeAllSameInputPathCheckboxTag` |
| **Type** | Boolean |
| **Default** | `true` |

## 3.2 Input File Path

| Property | Value |
|----------|-------|
| **Tag** | `PDFMergeAllSameInputPathTag` |
| **Visible when** | Use Same Input Path = true |

## 3.3 Files To Merge

| Property | Value |
|----------|-------|
| **Tag** | `PDFMergeFilesInputTableTag` |
| **Type** | Table (single column: File Path) |
| **Tooltip** | Merges all files in the table, in order, into one single PDF file. |

Entries are treated as **regex patterns** against directory contents.

## 3.4 Output File Path

| Property | Value |
|----------|-------|
| **Tag** | `PDFMergeFilesOutputTag` |
| **Type** | Path |

## 3.5 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 4. Known quirks and caveats

1. **Regex filenames** -- table entries are regex patterns, not literal filenames; escape dots.
2. **Sorted** -- matched files are sorted by natural File ordering (lexicographic).
3. **File-based only** -- does not touch the transaction stream.
4. **NPE risk** -- if `dir.listFiles()` returns null (bad path), `Arrays.stream(null)` throws.

---

# 5. Source index

| Topic | Path |
|-------|------|
| PDF Merge Processor | `com/pilotfish/eip/modules/pdf/PDFMergeProcessor.java` |

*Deep-dive -- PDF Merge Processor -- 26R1.11 -- August 2026.*

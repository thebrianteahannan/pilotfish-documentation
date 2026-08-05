---
title: "PilotFish Compare to Reference XML File Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **compares the transaction XML data against a reference XML file** and outputs the differences -- either as XML or CSV -- showing missing and changed nodes.

![At a glance (plain English)](../../_shared/overview-images/overview-compare-to-reference-xml-file.png){ width=95% }

- **Parses** both transaction data and reference file as XML (JDOM2).
- **Computes** differences using XMLDiffHelper.
- **Outputs** differences in XML or CSV format.
- **Replaces** transaction body with the diff result.

\newpage

# Purpose

Deep dive into **Compare to Reference XML File** (`XMLDifferenceProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.other.XMLDifferenceProcessor` |
| Processor type string | `Compare to Reference XML File` |
| Categories | `XML` |

---

# 1. High-level behavior (`processData`)

1. Build SAXBuilder.
2. Parse reference file from configured path.
3. Parse transaction data stream as XML document.
4. Create XMLDiffHelper with (data doc, reference doc).
5. Read output type ("XML" or "CSV").
6. If XML: set data stream to `xdh.toXML().getBytes()`.
7. If CSV: set data stream to `xdh.toCSV().getBytes()`.
8. Return data.
9. On any Throwable -> EIPException("Could not parse data").

---

# 2. Configuration reference

## 3.1 Reference File

| Property | Value |
|----------|-------|
| **UI label** | Reference File |
| **Tag** | `Reference_File` |
| **Type** | String (file path) |
| **Default** | empty |
| **Tooltip** | The full file name of the XML reference file |

## 3.2 Output type

| Property | Value |
|----------|-------|
| **UI label** | Output type |
| **Tag** | `TextSubtype` |
| **Type** | Multiple choice |
| **Choices** | `CSV`, `XML` |
| **Default** | `XML` |
| **Tooltip** | Specifies the output format |

## 3.3 Inherited AbstractProcessor options

| Tag | Label | Type | Default |
|-----|-------|------|---------|
| `ExecuteProcessor` | Conditional Execution | Boolean | `true` |

---

# 3. Transaction attributes

None written by this processor.

---

# 4. Known quirks and caveats

1. **JDOM2-based** -- uses SAXBuilder, not standard DOM.
2. **Order matters** -- XMLDiffHelper(data, reference) compares data against reference as baseline.
3. **Both must be valid XML** -- non-XML input throws immediately.
4. **Reference file on disk** -- must be accessible at runtime; consider route resources.
5. **Diff algorithm** -- depends on XMLDiffHelper implementation (node-level comparison).

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Regression testing | Compare transformed output against known-good reference |
| Data validation | Check that required XML structures are present |
| CSV output | Use for spreadsheet-friendly diff reports |
| Large documents | Performance depends on document size and XMLDiffHelper |

---

# 6. Source index (this WAR)

| Topic | Path |
|-------|------|
| Compare to Reference XML File | `com/pilotfish/eip/modules/other/XMLDifferenceProcessor.java` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |

---

*Deep-dive documentation -- Compare to Reference XML File Processor -- 26R1.11 -- August 2026.*

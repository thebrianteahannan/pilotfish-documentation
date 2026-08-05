---
title: "PilotFish Excel Sheet Converter Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **converts an Excel spreadsheet** (XLS or XLSX) into a delimited text file. Rows and columns are separated by configurable delimiters (default: tab and newline).

![At a glance (plain English)](../../_shared/overview-images/overview-excel-sheet-converter.png){ width=95% }

- **Reads** Excel files using Apache POI `WorkbookFactory` (XLS and XLSX).
- **Converts** cells to text: numbers, dates (MM/dd/yyyy), strings, and blanks.
- **Configurable** column and row delimiters (supports escape sequences).
- **Supports** password-protected workbooks.
- **Selects** a specific sheet by index.

\newpage

# Purpose

Deep dive into **Excel Sheet Converter** (`ExcelSheetProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.other.ExcelSheetProcessor` |
| Type string | `Excel Sheet Converter` |
| Categories | `FORMAT_CONVERSION` |

---

# 1. Conceptual model

```text
Excel file stream (XLS/XLSX)
        |
        v
  Excel Sheet Converter
        |
        +-- WorkbookFactory.create()
        +-- iterate rows and cells
        +-- format values + delimiters
        |
        v
  Delimited text -> setDataStream
```

---

# 2. High-level behavior (`processData`)

1. Open workbook via `WorkbookFactory.create()` (with password if configured).
2. Get sheet at configured **Sheet Index**.
3. Iterate rows, then cells within each row:
   - **NUMERIC**: check if date-formatted -> `MM/dd/yyyy`; otherwise format as integer.
   - **STRING/BLANK**: output `getRichStringCellValue().getString()`.
   - **Other types**: throw `EIPException`.
4. Insert column delimiter between cells; handle gaps in cell indices.
5. Insert row delimiter between rows; append row delimiter after last row.
6. `data.setDataStream(new ByteArrayInputStream(output.getBytes()))`.
7. Close input stream quietly.

---

# 3. Configuration reference


## ColumnDelimiter

| Property | Value |
|----------|-------|
| **UI label** | ColumnDelimiter |
| **Tag** | `ColDelimiterChar` |
| **Type** | String |
| **Default** | \\t |
| **Required** | yes |

Column delimiter character(s). Supports escape sequences.

## RowDelimiter

| Property | Value |
|----------|-------|
| **UI label** | RowDelimiter |
| **Tag** | `RowDelimiterChar` |
| **Type** | String |
| **Default** | \\n |
| **Required** | yes |

Row delimiter character(s). Supports escape sequences.

## Sheet Index

| Property | Value |
|----------|-------|
| **UI label** | Sheet Index |
| **Tag** | `SheetIndex` |
| **Type** | Integer |
| **Default** | 0 |
| **Required** | yes |

Zero-based index of the sheet to convert.

## Password protected

| Property | Value |
|----------|-------|
| **UI label** | Password protected |
| **Tag** | `DocumentPassword` |
| **Type** | Boolean |
| **Default** | false |
| **Required** | no |

Whether the workbook is password-protected.

## Password

| Property | Value |
|----------|-------|
| **UI label** | Password |
| **Tag** | `Password` |
| **Type** | Password |
| **Default** | empty |
| **Required** | no |

Workbook password. Visible when Password protected is true.


## Inherited AbstractProcessor options

| Tag | Label | Default | Description |
|-----|-------|---------|-------------|
| `ExecuteProcessor` | Conditional Execution | `true` | When false (or expression evaluates false), the processor is skipped entirely. Supports PilotFish enhanced expressions. |

---

# 4. Transaction attributes

None written by this processor.

---

# 5. Known quirks and caveats

**Numeric formatting** -- all numbers formatted as integers (0 decimal places) by default.

**Date detection** -- uses POI `DateUtil.isCellDateFormatted()`; custom date formats may not be detected.

**Unsupported cell types** -- FORMULA, BOOLEAN, ERROR cells throw EIPException.

**Gap handling** -- empty cells between populated cells emit extra column delimiters.

**Escape parsing** -- uses `JavaUtil.parseEscapes()` for delimiter strings.



---

# 6. Operational recommendations

| Goal | Guidance |
|------|----------|
| CSV output | Set column delimiter to `,` and row delimiter to `\\n` |
| Multiple sheets | Use one processor instance per sheet; chain for multi-sheet extraction |
| Large files | Monitor heap; entire workbook loaded into memory by POI |


---

# 7. Source index

| Topic | Path |
|-------|------|
| Excel Sheet Converter | `com/pilotfish/eip/modules/other/ExcelSheetProcessor.java` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |

*Deep-dive -- Excel Sheet Converter Processor -- 26R1.11 -- August 2026.*

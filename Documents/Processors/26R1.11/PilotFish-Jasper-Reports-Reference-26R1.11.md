---
title: "PilotFish Jasper Reports Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **generates formatted reports** (PDF, Excel, HTML, etc.) from transaction data using a JasperReports template. You supply a `.jrxml` design file and choose input/output formats; the processor compiles, fills, and exports the report.

![At a glance (plain English)](../../_shared/overview-images/overview-jasper-reports.png){ width=95% }

- **Compiles** a JasperReports `.jrxml` template at runtime.
- **Fills** the report from XML or CSV transaction data.
- **Exports** to 12 formats: PDF, XML, HTML, XHTML, CSV, RTF, DOCX, XLS, XLSX, PPTX, ODT, ODS.
- **Stores** the output file extension as a transaction attribute.

\newpage

# Purpose

Deep dive into **Jasper Reports** (`JasperReportsProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-jasper-1.0.0.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.jasper.JasperReportsProcessor` |
| Type string | `Jasper Reports` |
| Help ID | `console.processor.jasper_reports` |
| Categories | `PILOT_FISH`, `MISC` |

---

# 1. High-level behavior (`processData`)

1. Resolve **Report Configuration File** from route resources.
2. Compile `.jrxml` via `JasperCompileManager.compileReport(fis)`.
3. Set report parameters: `REPORT_LOCALE = US`.
4. Based on **Input Data Format**:
   - XML: add `XML_DATE_PATTERN`, `XML_NUMBER_PATTERN`, `XML_LOCALE`, `XML_TIME_ZONE`; fill with `JRXmlDataSource`.
   - CSV: fill with `JRCsvDataSource`.
5. Based on **Output Data Format**: select exporter (PDF, XML, HTML, etc.).
6. Export via `ReportExporter.export(jasperPrint)` -> write to EIP cache.
7. Set attribute `com.a2aintegration.JasperReportsProcessor` to the output file extension.
8. `data.setDataStream(cache.getInputStream())`.

---

# 2. Configuration reference

## 2.1 Report Configuration File

| Property | Value |
|----------|-------|
| **Tag** | `REPORT_CONFIG_FILE` |
| **Type** | File |
| **Required** | yes |
| **Tooltip** | Jasper Reports configuration file |

## 2.2 Report Output Data Format

| Property | Value |
|----------|-------|
| **Tag** | `REPORT_OUT_FORMAT` |
| **Type** | Multiple choice |
| **Choices** | PDF, XML, HTML, XHTML, RTF, DOCX, XLS, XLSX, PPTX, CSV, ODT, ODS |
| **Default** | PDF |

## 2.3 Report Input Data Format

| Property | Value |
|----------|-------|
| **Tag** | `REPORT_IN_FORMAT` |
| **Type** | Multiple choice |
| **Choices** | `XML Data`, `CSV Data` |
| **Default** | `XML Data` |

## 2.4 Date Pattern

| **Tag** | `DATE_PATTERN` | **Default** | `yyyy-MM-dd` |

## 2.5 Number Pattern

| **Tag** | `NUMBER_PATTERN` | **Default** | `#,##0.##` |

## 2.6 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 3. Transaction attributes

| Attribute key | Type | Value |
|---------------|------|-------|
| `com.a2aintegration.JasperReportsProcessor` | String | File extension (e.g. `pdf`, `xlsx`) |

---

# 4. Known quirks and caveats

1. **Compiles at runtime** -- `.jrxml` is compiled every execution; no pre-compiled `.jasper` cache.
2. **Locale fixed to US** -- `REPORT_LOCALE` is hardcoded to `Locale.US`.
3. **XLS one-page-per-sheet** -- XLS exporter sets `onePagePerSheet = true`.
4. **Java switch on ordinal** -- output format dispatch uses enum ordinal positions.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Performance | Pre-compile `.jasper` files externally if compilation overhead is high |
| Dynamic filenames | Read the file-extension attribute downstream for naming |
| PDF delivery | Chain with Email or FTP transport |

---

# 6. Source index

| Topic | Path |
|-------|------|
| Jasper Reports processor | `com/pilotfish/eip/modules/jasper/JasperReportsProcessor.java` |
| Settings helper | `com/pilotfish/eip/modules/jasper/JasperReportsProcessorSettings.java` |
| Module JAR | `xcs-modules-jasper-1.0.0.jar` |

*Deep-dive -- Jasper Reports Processor -- 26R1.11 -- August 2026.*

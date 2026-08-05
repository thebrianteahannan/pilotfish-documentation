---
title: "PilotFish MTOM Input Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **parses an MTOM (Message Transmission Optimization Mechanism) message** -- it separates the SOAP XML body from binary attachments, writes attachment files to disk, and replaces the data stream with the clean SOAP message.

![At a glance (plain English)](../../_shared/overview-images/overview-mtom-input.png){ width=95% }

- **Parses** MTOM multipart boundaries to extract SOAP message and binary parts.
- **Two modes**: XPath (reads filenames/content IDs from the SOAP XML) or Literal (configurable names).
- **Writes** attachment files to disk.
- **Sets** attachment InputStreams as transaction attributes in Literal mode.

\newpage

# Purpose

Deep dive into **MTOM Input** (`MTOMInputProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.7.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.other.MTOMInputProcessor` |
| Type string | `MTOM Input` |
| Help ID | `console.processor.mtom_input` |
| Categories | `FORMAT_CONVERSION` |

---

# 1. Configuration reference

## 1.1 Parameter Source

| **Tag** | `XPathMode_TAG` | **Type** | Trigger (XPath/Literal) | **Default** | XPath |

## 1.2 XPath mode options

| Tag | Label | Default |
|-----|-------|---------|
| `ContentIDXPath_TAG` | Content ID XPath | (ACORD example path) |
| `FileNameXPath_TAG` | File Name XPath | (ACORD example path) |

## 1.3 Literal mode options

| Tag | Label | Default |
|-----|-------|---------|
| `UseSystemTempFilePath_TAG` | Use System TEMP folder | `true` |
| `FilePath_TAG` | File Path | `C:\temp` |
| `FileName_TAG` | File Name | `Attachment` |

## 1.4 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 2. Transaction attributes

| Attribute key | Direction | Notes |
|---------------|-----------|-------|
| `com.pilotfish.Attachment01`, `02`, ... | Write | InputStream (Literal mode only) |

---

# 3. Known quirks and caveats

1. **Files written to disk** -- attachments are saved as files; ensure disk space and permissions.
2. **Sequential numbering** -- Literal mode names files as `Attachment01`, `Attachment02`, etc.
3. **MIME extension detection** -- `MIMEUtil.fileExtension()` appends appropriate extension.
4. **CR/LF stripped from SOAP** -- carriage returns and newlines are removed from the SOAP message.
5. **MultipartInputStream** -- custom parser; not using Jakarta Mail for MTOM parsing.

---

# 4. Operational recommendations

| Goal | Guidance |
|------|----------|
| ACORD/insurance | Use XPath mode with ACORD-standard XPaths |
| General MTOM | Use Literal mode with system temp folder |
| Cleanup | Implement post-processing to delete temp files |

---

# 5. Source index

| Topic | Path |
|-------|------|
| MTOM Input processor | `com/pilotfish/eip/modules/other/MTOMInputProcessor.java` |
| MultipartInputStream | `com/pilotfish/eip/modules/other/MultipartInputStream.java` |

*Deep-dive -- MTOM Input Processor -- 26R1.11 -- August 2026.*

---
title: "PilotFish MTOM Output Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **builds an MTOM multipart message** from a SOAP XML document and file attachments. It reads attachment metadata from either XPath expressions or a literal file table, then assembles the multipart boundary structure with the SOAP body and binary file parts.

![At a glance (plain English)](../../_shared/overview-images/overview-mtom-output.png){ width=95% }

- **Reads** the SOAP body from the transaction data stream.
- **Attaches** files from disk with configured MIME types and encodings.
- **Two modes**: XPath (metadata from XML) or Literal (file table).
- **Produces** a complete MTOM-formatted multipart message.

\newpage

# Purpose

Deep dive into **MTOM Output** (`MTOMOutputProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.7.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.other.MTOMOutputProcessor` |
| Type string | `MTOM Output` |
| Help ID | `console.processor.mtom_output` |
| Categories | `FORMAT_CONVERSION` |

---

# 1. Configuration reference

## 1.1 Boundary

| **Tag** | `Boundary_TAG` | **Default** | `MIME_Boundary` |

## 1.2 Content ID

| **Tag** | `MessageContentId_TAG` | **Default** | `12345` |

## 1.3 Parameter Source

| **Tag** | `XPathMode_TAG` | **Type** | Trigger (XPath/Literal) |

## 1.4 XPath tab

| Tag | Label |
|-----|-------|
| `MimeTypeXPath_TAG` | MIME Type XPath |
| `EncodingXPath_TAG` | Encoding Type XPath |
| `ContentIdXPath_TAG` | Content ID XPath |
| `FileNameXPath_TAG` | File Name XPath |

## 1.5 Literal tab

| Tag | Label |
|-----|-------|
| `FilePath_TAG` | File Path |
| `FileTable_TAG` | File Table (name/properties pairs, tilde-separated) |

## 1.6 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 2. High-level behavior (`processData`)

1. Read SOAP body into byte array.
2. Parse as XML document.
3. Build boundary prefix with `--` + configured boundary.
4. In XPath mode: extract file names, MIME types, encodings, content IDs from XML nodes.
5. In Literal mode: read file table; properties are `mimeType~encoding~contentId` per row.
6. Build message header with SOAP body as `application/xop+xml`.
7. For each file: read from disk, optionally Base64-encode if encoding is "base64" or "4".
8. Assemble final boundary-terminated message.
9. `data.setDataStream(msgBuffer.toBytes())`.

---

# 3. Known quirks and caveats

1. **File table format** -- properties column uses tilde (`~`) as delimiter: `mimeType~encoding~contentId`.
2. **Base64 encoding** -- triggered by encoding value `"4"` or `"base64"` (case-insensitive).
3. **System line separator** -- uses `System.getProperty("line.separator")` for EOL; OS-dependent.
4. **ByteBuffer utility** -- uses PilotFish's custom `ByteBuffer` for message assembly.

---

# 4. Operational recommendations

| Goal | Guidance |
|------|----------|
| MTOM web services | Use to build outbound MTOM requests with binary attachments |
| Round-trip | Pair with MTOM Input for inbound parsing |
| File management | Ensure attachment files exist on disk before processing |

---

# 5. Source index

| Topic | Path |
|-------|------|
| MTOM Output processor | `com/pilotfish/eip/modules/other/MTOMOutputProcessor.java` |
| MultipartInputStream | `com/pilotfish/eip/modules/other/MultipartInputStream.java` |

*Deep-dive -- MTOM Output Processor -- 26R1.11 -- August 2026.*

---
title: "PilotFish MIME Configured Input Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **parses MIME multipart messages with advanced options** -- it can process attachments separately, wrap all MIME parts into an XML structure, or extract the main body. It handles `multipart/related`, `multipart/alternative`, and `multipart/mixed` subtypes.

![At a glance (plain English)](../../_shared/overview-images/overview-mime-configured-input.png){ width=95% }

- **Parses** MIME multipart messages (related, alternative, mixed).
- **Optionally** wraps all parts into `<XCSData><MIMEPart>` XML with Base64 encoding.
- **Optionally** processes attachments into `TransactionAttachments`.
- **Auto-detects** MIME headers and adds them if missing.

\newpage

# Purpose

Deep dive into **MIME Configured Input** (`MimeInputProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-email-1.0.3.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.email.MimeInputProcessor` |
| Type string | `MIME Configured Input` |
| Help ID | `console.processor.mime_configured_input` |
| Categories | `EMAIL` |

---

# 1. High-level behavior (`processData`)

1. Read full data stream to byte array.
2. If first 4 bytes are `"MIME"` -> use as-is; otherwise prepend MIME headers using boundary from first line.
3. Parse as `MimeMessage`.
4. Check for MIME-Version header.
5. If multipart (related/alternative/mixed) with > 1 part:
   - If **Store in XML Stream** = true: wrap each part as `<MIMEPart type="..." id="..." name="...">` (text/xml parts inline, others Base64-encoded).
   - If false: set data stream to main part (index 0).
   - If **Process Attachments** = true: store additional parts as `TransactionAttachments`.
6. If not multipart -> set stream from message content.
7. If no MIME headers -> restore original bytes.

---

# 2. Configuration reference

## 2.1 Process Attachments

| Property | Value |
|----------|-------|
| **Tag** | `ProcessAttachments` |
| **Type** | Boolean |
| **Default** | `false` |

## 2.2 Store in XML Stream

| Property | Value |
|----------|-------|
| **Tag** | `WrapAsXML` |
| **Type** | Boolean |
| **Default** | `false` |
| **Tooltip** | If enabled, MIME components are stored as an XML stream |

## 2.3 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 3. Transaction attributes

| Attribute key | Direction | Type |
|---------------|-----------|------|
| `com.pilotfish.eip.attachments` | Write | `TransactionAttachments` (when ProcessAttachments=true) |

---

# 4. Known quirks and caveats

1. **Auto-header injection** -- if data doesn't start with `"MIME"`, MIME headers are synthesized using the first line as the boundary.
2. **XML declaration stripped** -- when building XML output, the `<?xml?>` declaration is removed from text parts.
3. **Binary parts Base64-encoded** -- non-text/non-xml parts are Base64-encoded in the XML output.
4. **Filename parsing** -- complex logic extracts filenames from `Content-Disposition` headers.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| XML-based processing | Enable Store in XML Stream for XSLT-based MIME part handling |
| Attachment extraction | Enable Process Attachments to populate TransactionAttachments |
| Raw body only | Both options false -> just extract the main body part |

---

# 6. Source index

| Topic | Path |
|-------|------|
| MIME Configured Input processor | `com/pilotfish/eip/modules/email/MimeInputProcessor.java` |

*Deep-dive -- MIME Configured Input Processor -- 26R1.11 -- August 2026.*

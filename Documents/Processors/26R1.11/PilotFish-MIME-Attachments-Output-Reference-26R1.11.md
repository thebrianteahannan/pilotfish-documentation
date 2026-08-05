---
title: "PilotFish MIME Attachments Output Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **builds a MIME multipart/related message** from the current data stream (as the main body) and any stored `TransactionAttachments`. The resulting MIME message replaces the data stream.

![At a glance (plain English)](../../_shared/overview-images/overview-mime-attachments-output.png){ width=95% }

- **Creates** a `multipart/related` MIME message.
- **Sets** the transaction data as the main body part (`text/xml`).
- **Appends** each `TransactionAttachment` with its Content-ID, disposition, and filename.
- **No-op** if no attachments are present.

\newpage

# Purpose

Deep dive into **MIME Attachments Output** (`AttachmentOutputProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-email-1.0.3.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.email.AttachmentOutputProcessor` |
| Type string | `MIME Attachments Output` |
| Help ID | `console.processor.MIME_attachments_output` |
| Categories | `EMAIL` |

---

# 1. High-level behavior (`processData`)

1. Get `TransactionAttachments` from `com.pilotfish.eip.attachments`.
2. If attachments exist and count > 0:
   - Create `MimeMultipart("related")`.
   - Main body: `MimeBodyPart` with `InputStreamDataSource(data.getDataStream(), "text/xml")`.
   - For each attachment: create `MimeBodyPart` with Content-ID, disposition, filename, and content.
   - Wrap in `MimeMessage`, call `saveChanges()`.
   - Write to EIP cache -> `data.setDataStream(cache)`.
3. Close original input stream in finally block.

---

# 2. Configuration reference

This processor has **no module-specific options**.

## 2.1 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 3. Transaction attributes

| Attribute key | Direction | Type |
|---------------|-----------|------|
| `com.pilotfish.eip.attachments` | Read | `TransactionAttachments` |

---

# 4. Known quirks and caveats

1. **Main part always text/xml** -- the content type is hardcoded to `text/xml`.
2. **No attachments -> no-op** -- if the attribute is null or empty, data passes through.
3. **MimeMessage with null session** -- uses an anonymous inner class that suppresses `updateMessageID`.
4. **Input stream closed** -- the original data stream is closed in the finally block.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Email with attachments | Place before SMTP transport |
| SOAP with Attachments | Build SwA messages for web service endpoints |
| Round-trip | Pair with MIME Attachments Input for parse/rebuild |

---

# 6. Source index

| Topic | Path |
|-------|------|
| Attachment Output processor | `com/pilotfish/eip/modules/email/AttachmentOutputProcessor.java` |

*Deep-dive -- MIME Attachments Output Processor -- 26R1.11 -- August 2026.*

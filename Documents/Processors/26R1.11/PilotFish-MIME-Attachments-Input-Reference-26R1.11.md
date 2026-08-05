---
title: "PilotFish MIME Attachments Input Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **parses a MIME multipart/related message** and separates the main body from any attachments. Attachments are stored in the `TransactionAttachments` object; the main body part replaces the data stream.

![At a glance (plain English)](../../_shared/overview-images/overview-mime-attachments-input.png){ width=95% }

- **Detects** `multipart/related` MIME messages.
- **Extracts** the main body part as the new data stream.
- **Stores** attachment parts in `com.pilotfish.eip.attachments`.
- **Passes through** non-multipart messages unchanged.

\newpage

# Purpose

Deep dive into **MIME Attachments Input** (`AttachmentInputProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-email-1.0.3.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.email.AttachmentInputProcessor` |
| Type string | `MIME Attachments Input` |
| Help ID | `console.processor.MIME_attachments_input` |
| Categories | `EMAIL` |

---

# 1. High-level behavior (`processData`)

1. Cache the data stream via `EIPCacheManager`.
2. Parse as `MimeMessage`.
3. If `multipart/related`:
   - Create `MimeMultipart` from data source.
   - If only 1 part -> return unchanged.
   - Iterate parts: attachment-disposition parts -> `processAttachment(data, part)`.
   - Non-attachment part -> `mainPart`.
   - Set data stream to `mainPart.getInputStream()`.
4. If not multipart -> restore from cache.
5. Attachments stored at `com.pilotfish.eip.attachments` as `TransactionAttachments`.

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
| `com.pilotfish.eip.attachments` | Write | `TransactionAttachments` |

---

# 4. Known quirks and caveats

1. **Only `multipart/related`** -- other multipart subtypes (mixed, alternative) are not split.
2. **Attachment detection** -- checks `Content-Disposition` starting with `"attachment"`.
3. **No main part -> exception** -- if all parts are attachments, throws "Message body not found."
4. **Single part -> no-op** -- messages with exactly one part are returned unchanged.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Email processing | Place after Email POP3/IMAP listener to separate body from attachments |
| SOAP with attachments | Use for SwA (SOAP with Attachments) multipart/related |
| Downstream access | Read attachments from `com.pilotfish.eip.attachments` attribute |

---

# 6. Source index

| Topic | Path |
|-------|------|
| Attachment Input processor | `com/pilotfish/eip/modules/email/AttachmentInputProcessor.java` |

*Deep-dive -- MIME Attachments Input Processor -- 26R1.11 -- August 2026.*

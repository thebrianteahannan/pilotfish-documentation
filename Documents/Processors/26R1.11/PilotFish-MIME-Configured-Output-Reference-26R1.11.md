---
title: "PilotFish MIME Configured Output Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **builds a MIME message from transaction data** with configurable options for XML-formatted input, attachment inclusion, MIME text subtype, and custom headers.

![At a glance (plain English)](../../_shared/overview-images/overview-mime-configured-output.png){ width=95% }

- **Three modes**: XML format input, data-in-attachment, or simple multipart.
- **Custom headers** via a name/value table.
- **Configurable** MIME text subtype (plain, xml, html).
- **Reads** `TransactionAttachments` when attaching mode is enabled.

\newpage

# Purpose

Deep dive into **MIME Configured Output** (`MimeOutputProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-email-1.0.3.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.email.MimeOutputProcessor` |
| Type string | `MIME Configured Output` |
| Help ID | `console.processor.mimeoutput` |
| Categories | `EMAIL` |

---

# 1. High-level behavior (`processData`)

1. Create `MimeMessage` (anonymous subclass suppressing message ID).
2. Add custom headers from **Headers** table.
3. If **Use XML Format** = true:
   - Parse data as XML, select `XCSData/MIMEPart` nodes via XPath.
   - For each `MIMEPart`: create `MimeBodyPart` with content type from `type` attribute.
   - Text types: set content directly. Non-text non-XML: set `Content-Transfer-Encoding: Base64`.
4. Else if **Do attaching** = true:
   - Create `multipart/related`.
   - Main part: data stream with `text/<TextSubtype>`.
   - Append `TransactionAttachments` with Content-ID, disposition, filename.
5. Else:
   - Simple multipart with data stream as `text/<TextSubtype>`.
6. Write `MimeMessage` to EIP cache -> `data.setDataStream(cache)`.

---

# 2. Configuration reference

## 2.1 Use XML Format

| Property | Value |
|----------|-------|
| **Tag** | `WrapFromXML` |
| **Type** | Boolean |
| **Default** | `false` |

## 2.2 Do attaching

| Property | Value |
|----------|-------|
| **Tag** | `DataInAttachment` |
| **Type** | Boolean |
| **Default** | `false` |
| **Visible when** | Use XML Format = false |

## 2.3 MIME Text Subtype

| Property | Value |
|----------|-------|
| **Tag** | `TextSubtype` |
| **Choices** | `plain`, `xml`, `html` |
| **Default** | `xml` |
| **Visible when** | Use XML Format = false |

## 2.4 Headers

| Property | Value |
|----------|-------|
| **Tag** | `MimeHeaders` |
| **Type** | Table (name/value pairs) |
| **Tooltip** | Specifies any additional desired MIME headers |

## 2.5 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 3. Transaction attributes

| Attribute key | Direction | Type |
|---------------|-----------|------|
| `com.pilotfish.eip.attachments` | Read | `TransactionAttachments` (when Do attaching=true) |

---

# 4. Known quirks and caveats

1. **XPath-based XML mode** -- expects `<XCSData><MIMEPart type="..." ...>` structure from MIME Configured Input.
2. **Xerces DOMParser** -- uses Apache Xerces directly for XML parsing.
3. **MimeMessage ID suppressed** -- `updateMessageID()` is overridden as no-op.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Round-trip | Pair with MIME Configured Input (XML mode) for full MIME round-trip |
| Email building | Enable Do attaching with html subtype for rich emails |
| Custom headers | Use the Headers table for Content-Disposition, X-Custom, etc. |

---

# 6. Source index

| Topic | Path |
|-------|------|
| MIME Configured Output processor | `com/pilotfish/eip/modules/email/MimeOutputProcessor.java` |

*Deep-dive -- MIME Configured Output Processor -- 26R1.11 -- August 2026.*

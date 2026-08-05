---
title: "PilotFish Email (SMTP) Transport -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This transport **emails the transaction** through an SMTP server. You choose hosts, recipients, and whether the body is the message text or an attachment — optionally signing or encrypting with S/MIME before send.

![At a glance (plain English)](../../_shared/overview-images/overview-email-smtp-transport.png){ width=95% }

- **Connects** to a configured SMTP host (optional auth / SSL / STARTTLS).
- **Builds** a MIME message from From/To/CC/BCC/Subject and transaction data.
- **Can** place data in the email body or as a named attachment.
- **Optionally** S/MIME-signs and/or encrypts before SMTP submit.

\newpage

# Purpose

This document is a **deep dive** into the **Email (SMTP)** transport as shipped in **`eip.war.hs.26R1.11`**. The module class is a thin wrapper; all options and send logic live in `SendEmail`.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-email-1.0.1.jar` |
| Utility JAR | `xcs-core-1.2.6.jar` (`SendEmail`) |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.email.EmailTransport` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../EmailTransport.java` |
| Shared utility | `com.pilotfish.eip.util.SendEmail` |
| Transport type string | `Email (SMTP)` |
| Description | `Sends data as email through a specified SMTP server.` |
| Help ID | `console.transport.email` |

> Derived from WAR bytecode (CFR). Narrative follows `SendEmail.sendEmail` / configuration descriptor.

---

# 1. Conceptual model

```text
EmailTransport.executeTransport
        |
        v
 SendEmail.sendEmail(module, data)
        |
        +-- prepareMailProperties (host/port/auth/TLS/SSL)
        +-- MimeMessage + setHeaders (From/To/CC/BCC/Subject/Reply-To)
        +-- createContent (body vs attachment + attribute attachments)
        +-- optional SMIME sign
        +-- optional SMIME encrypt (file cert or DNS CERT)
        +-- Transport.send / authenticated Transport.connect+sendMessage
```

---

# 2. High-level behavior

1. Null module reference -> `EIPException`.
2. Build Jakarta Mail `Properties` and `Session`.
3. Create `MimeMessage`; apply headers and content.
4. If **Sign Message**: load `.p12` keystore stream; `SMIMEEncryptionUtils.signMessage`.
5. If **Encrypt Message**: resolve public cert (`lookupCertificate`) then `encryptMessage`.
6. Send with auth when both User and Password non-empty; else `Transport.send`.
7. Failures logged and wrapped as `EIPException("I/O error while performing transport: ...")`.

---

# 3. Configuration reference

## 3.1 Basic / addressing

| UI label | Tag | Type | Default | Tab | Required | Nuances |
|----------|-----|------|---------|-----|----------|---------|
| Server | `Host` | String | `""` | Basic | Yes | `mail.smtp.host` |
| From | `SendFrom` | String | `""` | Basic | Yes | Supports `{SENDER}` token |
| Reply-To | `ReplyTo` | String | `""` | Basic | No | Single InternetAddress |
| To | `SendTo` | List | `""` | Basic | Yes | Split on `,` or `;` |
| CC | `SendCC` | List | `""` | Basic | No | Same tokenizer |
| BCC | `SendBCC` | List | `""` | Basic | No | Same tokenizer |
| Subject | `Subject` | String | `""` | Basic | No | Supports `{SENDER}` |

**`{SENDER}` token:** when present in From, Subject, or a recipient token, replaced using attribute `com.pilotfish.email.FromAddress` via `parseEmail` (extracts email-looking substring around `@`).

## 3.2 Credentials

| UI label | Tag | Type | Default | Tab | Required | Nuances |
|----------|-----|------|---------|-----|----------|---------|
| User | `UserName` | String | `""` | Credentials | No | Auth only if user **and** password both non-empty |
| Password | `Password` | Password | `""` | Credentials | No | Paired with User for `useAuth` |

## 3.3 Advanced

| UI label | Tag | Type | Default | Tab | Required | Nuances |
|----------|-----|------|---------|-----|----------|---------|
| Port | `Port` | Integer | `25` | Advanced | Yes | Range 1–MAX_INT; written as string property |
| SSL Enabled | `SSLEnabled` | Boolean | `false` | Advanced | No | Sets `mail.smtp.ssl.enable` **only when auth is on** |
| Start TLS | `StartTLS` | Boolean | `false` | Advanced | No | Sets `mail.smtp.starttls.enable` **only when auth is on** |
| Put data in | `DataInAttachment` | Trigger | `false` (Email body) | Advanced | No | `true` = Attachment; `false` = Email body |
| Attachment Filename | `AttachmentFilename` | String | `data.dat` | Advanced | No | Visible when Put data in = Attachment |
| MIME type | `MIMEType` | String | `text/plain` | Advanced | No | Body content-type / message header |
| Attachments | `AttachmentsTable` | Table | `""` | Advanced | No | Attribute Name / Attachment Filename; when body mode |

**Trigger options for Put data in:** Attachment (`true`) vs Email body (`false`).

**Attachment mode:** stream becomes message data handler with disposition `attachment`.

**Body mode:** stream bytes -> `String` body; optional multipart with attribute-backed parts. Empty attachment table -> simple `setContent(body, mimeType)`.

## 3.4 Security tab

| UI label | Tag | Type | Default | Tab | Dependencies / nuances |
|----------|-----|------|---------|-----|------------------------|
| Encrypt Message | `ENCRYPT_MESSAGE` | Boolean | `false` | Security | Enables cert options |
| Find Certificate By Email | `DNS_FIND_CERT` | Boolean | `false` | Security | DNS CERT lookup (type 37); when false, file cert shown |
| Public S/MIME Certificate | `PathToCertificate` | File | `""` | Security | Used when encrypting and DNS find is false |
| Sign Message | `SIGN_MESSAGE` | Boolean | `false` | Security | Enables keystore triad |
| Private Keystore (.p12) file | `PathToPemFile` | File | `""` | Security | Tag historically named Pem but UI says `.p12` |
| Private Key Name | `PrivateKeyName` | String | `""` | Security | Alias in keystore |
| Password for Private Key | `PrivateKeyPassword` | Password | `""` | Security | Key password |

## 3.5 Test button

| UI label | Tag / action | Nuances |
|----------|--------------|---------|
| Send Test Email | `SendTestEmail` | Console button; uses configured credentials/recipients |

## 3.6 Inherited AbstractTransport

Standard `sendData` wrapper; `supportsBatchSynchronization()` = `false`. Module-local descriptor title `"Email transport"`.

---

# 4. Content and auth algorithms

### Auth gate (`useAuth`)

Authentication path runs only when **both** `UserName` and `Password` are non-empty. SSL/STARTTLS properties are applied only inside that branch — enabling SSL without credentials does **not** set the Mail session SSL flags in this code path.

### Recipient tokenization

To/CC/BCC lists are flattened then split with `StringTokenizer(..., ",;")`. If a token contains `{SENDER}`, the entire token becomes the parsed FromAddress email.

### Extra attachments table

Each table row: attribute name -> attachment filename. Attribute value may be `InputStream` or string (string wrapped in `StringInputStream`). Missing attributes are skipped silently. Content-type guessed via `MimetypesFileTypeMap` on the filename.

### DNS certificate lookup

Domain derived by `email.replaceAll("@", ".")` then `Lookup(domain, 37)` (CERT). Last CERT record wins. Failure -> `EIPException("Can't locate public SMIME certificate")`.

---

# 5. Transaction attributes

## 5.1 Consumed

| Attribute key | Usage |
|---------------|-------|
| `com.pilotfish.email.FromAddress` | `{SENDER}` substitution / parseEmail source |
| *(table-named attributes)* | Extra MIME attachments when body mode |

## 5.2 Written

None by `SendEmail` itself.

---

# 6. Worked example — body email with CC

- Server `smtp.example.com`, Port `587`, User/Password set, StartTLS `true`
- From `integrations@example.com`, To `ops@example.com`, CC `audit@example.com`
- Subject `Claim batch {DATE}` (subject tokens other than `{SENDER}` are **not** expanded by this class — use processors first)
- Put data in: Email body; MIME `text/plain`

Behavior: authenticated SMTP send; transaction stream becomes the body text.

---

# 7. Known quirks and caveats

1. **SSL/STARTTLS ignored without credentials** — session props only set inside `useAuth`.
2. **Attachment mode ignores Attachments table** — table depends on body mode (`DataInAttachment=false`).
3. **Body as `new String(bytes)`** — platform default charset, not MIME charset negotiation.
4. **Encrypt uses first TO recipient only** for DNS/email cert selection.
5. **Keystore tag** `PathToPemFile` vs UI label `.p12` — same property.
6. **No keep-alive** — each transaction opens/sends/closes transport connection.
7. **Stream consumed** when reading body/attachment bytes.

---

# 8. Operational recommendations

| Goal | Guidance |
|------|----------|
| Modern SMTP | Port 587 + StartTLS + auth; verify auth gate with both user and password |
| Sensitive payloads | Prefer S/MIME encrypt; pin public cert rather than DNS when possible |
| Multiple attachments | Body mode + Attachments table populated via Data Attribute Swapper (Use Stream) |
| Reply loops | Set Reply-To explicitly; do not rely on envelope From |

---

# 9. Source index (this WAR)

| Topic | Path under `war-pipeline/decompiled/eip-26R1.11/` |
|-------|---------------------------------------------------|
| Email transport | `com/pilotfish/eip/modules/email/EmailTransport.java` |
| Send utility | `com/pilotfish/eip/util/SendEmail.java` |
| Abstract transport | `com/pilotfish/eip/extend/AbstractTransport.java` |

---

# 10. Pipeline provenance

```text
PilotFish WARs/eip.war.hs.26R1.11
  -> xcs-modules-email-1.0.1.jar + xcs-core-1.2.6.jar
  -> CFR decompile
  -> Documents/Transports/26R1.11/PilotFish-Email-SMTP-Transport-Reference-26R1.11.(md|pdf)
```

*Deep-dive documentation from WAR decompile -- Email (SMTP) Transport -- 26R1.11 -- August 2026.*

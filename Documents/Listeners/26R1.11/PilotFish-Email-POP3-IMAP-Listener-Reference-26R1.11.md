---
title: "PilotFish Email (POP3/IMAP) Listener -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Think of this as a **mailbox watcher**. On a timer it logs into a POP3 or IMAP server, reads messages from a folder, turns each match into a PilotFish transaction, then optionally moves or flags the mail.

![At a glance (plain English)](../../_shared/overview-images/overview-email-pop3-imap-listener.png){ width=95% }

- **Polls** a mail folder on a fixed interval.
- **Filters** by subject substring and/or sender address list.
- **Extracts** message body or attachments as transaction data.
- **Post-processes** with move, flag, and delete options.

\newpage

# Purpose

Deep dive into the **Email (POP3/IMAP)** listener in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-email-1.0.1.jar` |
| Core JAR | `xcs-core-1.2.6.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.email.EmailListener` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../EmailListener.java` |
| Listener type string | `Email (POP3/IMAP)` |
| Description | `Monitors a specified POP3/IMAP account for new emails.` |
| Help ID | `console.listener.email` |

> Derived from WAR bytecode (CFR). Narrative follows executable logic in decompiled sources.


# 1. High-level behavior

1. **Engage:** single-thread scheduler runs `doListening()` every **Polling interval** (seconds), initial delay 1 second.
2. **Connect:** Jakarta Mail `Store` using POP3 (`pop3`/`pop3s`) or IMAP (`imap`/`imaps`) with optional SSL or STARTTLS.
3. **Open folder:** **Folder to poll** (default `Inbox`) opened READ_WRITE (`Folder.open(2)`).
4. **Search:** optional `SubjectTerm` and/or `FromStringTerm` (OR across senders, AND with subject).
5. **Process each message:** optional S/MIME decrypt/verify, extract body or attachments, `notifyListeners`.
6. **Post-process per message:** mark deleted/flagged/answered/unread; optional copy to **Target folder** then mark deleted.
7. **Close:** folder closed with `expunge=true`; store closed.

```text
engageListener()
  scheduleAtFixedRate(doListening, 1s, PollingInterval)
  [Restart Listener?] sleep(RestartTimeout) -> restart()

doListening()
  connect Store -> open PollingEmailFolder
  messages = search(term) or getMessages()
  for each message: processMessage()
  folder.close(true); store.close()
```

---

# 2. Configuration reference

## 2.1 Basic

| Label | Tag | Type | Default | Notes |
|-------|-----|------|---------|-------|
| Protocol | `Protocol` | Choice | POP3 | POP3 or IMAP |
| Polling interval | `PollingInterval` | Time (s) | required | Between polls |
| Server | `Host` | String | `""` | Required |
| User name | `UserName` | String | `""` | Credentials tab |
| Password | `Password` | Password | `""` | Credentials tab |
| Subject restriction | `SubjectRestrictions` | String | `""` | Exact subject match via `SubjectTerm` |
| Sender restriction | `SenderRestrictions` | List | `""` | Comma-separated; OR `FromStringTerm` |
| Folder to poll | `PollingEmailFolder` | String | `Inbox` | Required |

## 2.2 Advanced

| Label | Tag | Default | Nuances |
|-------|-----|---------|---------|
| Port | `Port` | `110` | Use 995 (POP3 SSL) or 993 (IMAP SSL) when SSL enabled |
| SSL | `SSLEnabled` | false | Switches to `pop3s`/`imaps`; sets `SSLSocketFactory` |
| STARTTLS | `StartTLS` | false | `starttls.enable` + `starttls.required` |
| Get data from | `DataInAttachment` | false (Email body) | true = Attachment mode |
| Load attachment(s) | `LoadAttachments` | false | Visible when DataInAttachment=false; loads extras to attrs |

Mail timeouts fixed at 20s: `mail.{protocol}.timeout` and `.connectiontimeout`.

## 2.3 Post-process tab

| Label | Tag | Default |
|-------|-----|---------|
| Move to target folder | `MoveToTarget` | true |
| Target folder | `TargetEmailFolder` | `Trash` |
| Mark unread | `MarkUnread` | true |
| Mark answered | `MarkAnswered` | false |
| Flag | `MarkFlagged` | false |
| Mark deleted | `MarkDeleted` | false |

**Move algorithm:** reconnect store, `copyMessages` to target, set DELETED on source. Expunge on folder close.

## 2.4 Restart

| Label | Tag | Default |
|-------|-----|---------|
| Restart Listener | `RestartListener` | false |
| Restart period | `RestartTimeout` | `3600` s | Visible when restart enabled |

Background thread disengages and re-engages listener after period (unless already stopped).

## 2.5 Security tab (S/MIME)

| Label | Tag | Default |
|-------|-----|---------|
| Decrypt Message | `DECRYPT_MESSAGE` | false |
| Private S/MIME Certificate Keystore | `PRIVATE_SMIME_KEYSTORE_FILE` | `""` |
| Keystore Password | `PRIVATE_KEYSTORE_PASSWORD` | `""` |
| Verify Signature | `VERIFY_SIGNATURE` | false |
| Throw Exception On Invalid Signature | `THROW_EXCEPTION_ON_INVALID_SIGNATURE` | false |

Decrypt requires `application/pkcs7-mime` content type.

## 2.6 Scheduling tab

Inherited scheduler descriptor (Email listener calls `getSchedulerConfigurationDescriptor()`).

---

# 3. Message processing algorithms

## 3.1 Content modes

| Message content | DataInAttachment=false | DataInAttachment=true |
|-----------------|------------------------|------------------------|
| String body | `processString` -> bytes | `processBodyPart` on message |
| Multipart | Body part 0; optional LoadAttachments | Parts 1..n with disposition attachment or null |
| InputStream | Read to bytes | N/A typical |

## 3.2 Attachments to attributes

When **Load attachment(s)** true, walks multipart tree; sets `com.pilotfish.email.attachments.{filename}` to cache streams and `com.pilotfish.email.attachments.list` semicolon list.

## 3.3 Multiple transactions per message

Attachment mode dispatches **one transaction per attachment**. Body mode dispatches once (plus attachment attrs on body tx when LoadAttachments enabled).

---

# 4. Transaction attributes

| Attribute | Type | Meaning |
|-----------|------|---------|
| `com.pilotfish.email.FromAddress` | String | From header |
| `com.pilotfish.email.SubjectLine` | String | Subject |
| `com.pilotfish.email.SentDate` | String | `yyyy-MM-dd HH:mm:ss.SSS Z` |
| `com.pilotfish.email.ReceivedDate` | String | Same format |
| `com.pilotfish.email.attachment.FileName` | String | When part has filename |
| `com.pilotfish.email.attachment.FileExtension` | String | Parsed extension |
| `com.pilotfish.email.header.{name}` | String | All MIME headers |
| `com.pilotfish.email.attachments.{name}` | InputStream | LoadAttachments mode |
| `com.pilotfish.email.attachments.list` | String | Semicolon-separated names |

Date format constant: `TRANSACTION_ATTRIBUTE_DATE_FORMAT`.

---

# 5. Worked example (body + move)

Protocol=IMAP, PollingInterval=60, Folder=Inbox, SubjectRestrictions=INVOICE, MoveToTarget=true, TargetEmailFolder=Processed, DataInAttachment=false.

Each poll: all Inbox messages with subject exactly `INVOICE` dispatch once with HTML/text body bytes and header attributes; each copied to Processed and marked deleted on source.

---

# 6. Known quirks

1. **No UNSEEN filter** -- every poll re-processes all folder messages matching search (not only new mail).
2. **Subject restriction** is exact match (`SubjectTerm`), not substring.
3. **Multipart body** uses part index 0 only for body mode.
4. **Attachment loop** starts at index 1 (`for (i=1; i<count)`), skipping part 0.
5. **Restart thread** runs independently of poll scheduler.
6. **Mark unread** sets SEEN flag false after processing.

---

# 7. Operational recommendations

- Use IMAP + move-to-folder for idempotent pickup; POP3 delete semantics vary by provider.
- Enable SSL or STARTTLS for production; align port with protocol.
- For one-attachment-per-transaction pipelines, use Attachment mode.
- Test S/MIME keystore path via route resource loader before production.

---

# 8. Source index

| Topic | Path |
|-------|------|
| EmailListener | `com/pilotfish/eip/modules/email/EmailListener.java` |
| SMIMEEncryptionUtils | `com/pilotfish/eip/util/SMIMEEncryptionUtils.java` (xcs-core) |
| AbstractListener | `com/pilotfish/eip/extend/AbstractListener.java` |

# Inherited AbstractListener options

From `AbstractListener.getBaseConfiguration()` (Advanced, Throttling, Inactivity tabs):

| Label | Tag | Default |
|-------|-----|---------|
| Initialize on trigger only | `IS_TRIGGERABLE_LISTENER` | false |
| Allow command-line invocation | `CLIAllowed` | false |
| Restart on listening error | `RESTART_ON_ERROR_TAG` | false |
| FIFO Queue Name | `FIFOQueueName` | `""` |
| FIFO Queue Delay | `FIFOQueueDelay` | `500` |
| Throttling Mode | `ThrottlingMode` | None |
| Throttling Mechanism | `ThrottlingMechanism` | Blocking |
| Max Concurrent Messages | `ThrottlingConcurrentMessages` | `1` |
| Timed Emission Interval | `ThrottlingTimedInterval` | `1` |
| Synchronous Timeout Interval | `ThrottlingSynchronousTimeout` | `60` |
| Enable Inactivity Monitor | `CheckInactivity` | false |
| Min. Transactions to Expect | `InactivityTransactionCount` | `1` |
| Monitoring Interval | `InactivityPolling` | `500` |
| Times to Monitor | `MonitoringTime` | builder default |
| Days to Exclude from Monitoring | `InactivityExcludedDays` | `""` |
| Include Errors in Transaction Count | `InactivityIncludeErrors` | false |

Scheduling (when descriptor includes scheduler): `SchedulerStartTag`, `SchedulerEndTag`, `ExcludeDaysTag`, `ExcludeDatesTag`, `TimeZone`.


*Deep-dive documentation from WAR decompile -- 26R1.11 -- August 2026.*

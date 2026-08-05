---
title: "PilotFish Email Operation Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **performs post-processing operations** on an email message identified by its Message-ID. Operations include moving, deleting, or marking messages as read/unread in the source folder.

![At a glance (plain English)](../../_shared/overview-images/overview-email-operation.png){ width=95% }

- **Connects** to an email server via IMAP/POP3 using configured credentials.
- **Searches** the source folder for a message by Message-ID.
- **Applies** post-processing operations (move, delete, mark read/unread).
- **Uses** shared `EmailUtils` for connection and post-process logic.

\newpage

# Purpose

Deep dive into **Email Operation** (`EmailOperationProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-email-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.email.EmailOperationProcessor` |
| Type string | `Email Operation` |
| Categories | `WEB, EMAIL` |

---

# 1. Conceptual model

```text
Message-ID + Source Folder
        |
        v
  Email Operation Processor
        |
        +-- connect to mail store
        +-- search source folder by Message-ID
        +-- apply post-process (move/delete/mark)
        |
        v
  Route continues (stream unchanged)
```

---

# 2. High-level behavior (`processData`)

1. Read **Message ID** and **Source Folder** from configuration.
2. Generate email connection properties via `EmailUtils.generateEmailProperties()`.
3. Create `Session`, get `Store`, connect with username/password.
4. Open source folder in read-write mode (mode 2).
5. Search folder using `MessageIDTerm`.
6. Apply post-processes to found message via `EmailUtils.applyPostProcesses()`.
7. Return `data`.

---

# 3. Configuration reference


## Message ID

| Property | Value |
|----------|-------|
| **UI label** | Message ID |
| **Tag** | `MessageId` |
| **Type** | String |
| **Default** | empty |
| **Required** | yes |

The Message-ID of the email to operate on.

## Source Folder

| Property | Value |
|----------|-------|
| **UI label** | Source Folder |
| **Tag** | `PollingEmailFolder` |
| **Type** | String |
| **Default** | empty |
| **Required** | yes |

The source folder containing the message.


## Inherited AbstractProcessor options

| Tag | Label | Default | Description |
|-----|-------|---------|-------------|
| `ExecuteProcessor` | Conditional Execution | `true` | When false (or expression evaluates false), the processor is skipped entirely. Supports PilotFish enhanced expressions. |

---

# 4. Transaction attributes

None written by this processor. Connection options inherited from EmailUtils descriptors.

---

# 5. Known quirks and caveats

**First match only** -- `messages[0]` used without checking if search returned results.

**Folder opened read-write** -- mode 2 required for move/delete operations.

**No connection close** -- store and folder not explicitly closed in finally block.

**Post-process options** -- actual operations configured via `EmailUtils.getPostprocessDescriptor()`.



---

# 6. Operational recommendations

| Goal | Guidance |
|------|----------|
| Post-listener cleanup | Use after Email POP3/IMAP Listener to move processed messages |
| Error handling | Wrap in try/catch to handle missing messages gracefully |
| IMAP folders | Ensure source folder name matches IMAP folder hierarchy exactly |


---

# 7. Source index

| Topic | Path |
|-------|------|
| Email Operation | `com/pilotfish/eip/modules/email/EmailOperationProcessor.java` |
| Module JAR | `xcs-modules-email-1.0.1.jar` |

*Deep-dive -- Email Operation Processor -- 26R1.11 -- August 2026.*

---
title: "PilotFish SMTP Server Listener -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This listener **runs an SMTP server** inside PilotFish. Mail clients connect on a TCP port, deliver a message, and the listener turns each accepted message into a route transaction while optional TLS and IP whitelisting protect the endpoint.

![At a glance (plain English)](../../_shared/overview-images/overview-smtp-server-listener.png){ width=95% }

- **Listens** on a configurable port (default 25).
- **Queues** accepted messages for background processing.
- **Dispatches** body as string stream with envelope and header attributes.
- **Supports** TLS None / Optional / Required.

\newpage

# Purpose

Deep dive into the **SMTP Server** listener in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-smtp-1.0.2.jar` |
| Core JAR | `xcs-core-1.2.6.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.smtp.SmtpListener` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../SmtpListener.java` |
| Listener type string | `SMTP Server` |
| Description | `Accepts SMTP messages as new Transactions` |
| Help ID | `(none in class)` |

> Derived from WAR bytecode (CFR). Narrative follows executable logic in decompiled sources.


# 1. High-level behavior

1. **Engage:** `startMailServer()` builds `SmtpServerConfig` and starts SubEtha `MailServer` bound to all interfaces (`0.0.0.0`).
2. **Accept:** incoming SMTP session parsed; whitelist checked via `WhiteListSocket`.
3. **Receive:** `MessageReaderFactory` callback enqueues `SmtpMessage` on `LinkedBlockingQueue` (capacity 100).
4. **Process:** on `startListening()`, fixed pool of **3** threads drain queue; each calls `dispatchListeners` with body stream.
5. **Disengage:** mail server closed; processor threads shut down (10s await, then `shutdownNow`).

```text
engageListener() -> MailServer.start()
SMTP DATA -> readerFunction -> theQueue.add(msg)
processor thread -> dispatchListeners(StringInputStream(body), attrs)
disengageListener() -> MailServer.close()
```

---

# 2. Configuration reference

| Label | Tag | Type | Default | Notes |
|-------|-----|------|---------|-------|
| Server Hostname | `ServerHostname` | String | `""` | EHLO/HELO response name; required |
| Listen Port | `ServerPort` | Integer | `25` | Required |
| White List | `WhiteList` | List | `""` | Accept connections from these hosts |
| Use TLS | `TlsSetting` | Radio | `Optional` | `None`, `Optional`, `Required` |

`TlsSetting` maps to `SmtpServerConfig.TlsOption`: None disables TLS; Required sets `isRequireTls()`.

**Not exposed in UI:** processor thread count (`procThreads = 3`) and queue size (100) are hardcoded.

---

# 3. Dispatch algorithm

For each dequeued message:

```java
attrs.setAttribute("com.pilotfish.smtp.EnvelopeFrom", msg.getFrom());
attrs.setAttribute("com.pilotfish.smtp.EnvelopeTo", Arrays.asList(msg.getEnvRecipients()));
attrs.setAttribute("com.pilotfish.smtp.MessageHeaders", msg.getHeaders());
dispatchListeners(new StringInputStream(msg.getBody()), attrs);
```

Uses `dispatchListeners` (not `notifyListeners`) -- inherits synchronous response handling from `AbstractListener` when route configured for sync.

---

# 4. Transaction attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `com.pilotfish.smtp.EnvelopeFrom` | String | SMTP MAIL FROM |
| `com.pilotfish.smtp.EnvelopeTo` | List | RCPT TO addresses |
| `com.pilotfish.smtp.MessageHeaders` | String | Parsed message headers |

Registered via `SmtpTransactionAttributes` enum in descriptor.

---

# 5. Worked example

Listen Port=2525, ServerHostname=`mail.example.com`, White List=`127.0.0.1,10.0.0.5`, TlsSetting=Optional.

Local MTA delivers to port 2525; only listed IPs connect; each message body becomes transaction input with envelope metadata on attributes.

---

# 6. Known quirks

1. **Default whitelist in constructor** includes `127.0.0.1` but UI list overrides on engage.
2. **Queue is bounded (100)** -- backpressure behavior depends on SubEtha server when full.
3. **`isTriggerable()` returns false** -- not invokable via Programmable Trigger.
4. **UnknownHostException** in config build is swallowed (empty catch).
5. **`stopListening()` stops mail server** even if called outside normal disengage path.

---

# 7. Operational recommendations

- Run on non-privileged port (>1024) unless container grants cap_net_bind_service.
- Populate White List with relay sources; empty list behavior depends on `WhiteListSocket` implementation.
- Use Required TLS when exposing beyond localhost.
- Size downstream route for 3 concurrent SMTP message processors.

---

# 8. Source index

| Topic | Path |
|-------|------|
| SmtpListener | `com/pilotfish/eip/modules/smtp/SmtpListener.java` |
| MailServer / SmtpServerConfig | `com/pilotfish/eip/modules/smtp/` |
| SmtpMessage | `com/pilotfish/eip/modules/smtp/subetha/SmtpMessage.java` |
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

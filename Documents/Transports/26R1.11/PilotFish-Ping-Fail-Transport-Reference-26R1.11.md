---
title: "PilotFish Ping / Fail Transport -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Think of this as a **watchdog with email**. Other routes (or a heartbeat listener) **ping** this transport regularly. If the pings stop for longer than the configured interval, it sends an **alert email** using full SMTP / Email (SMTP) settings.

![At a glance (plain English)](../../_shared/overview-images/overview-ping-fail-transport.png){ width=95% }

- **Accepts** ordinary transactions as heartbeats (payload is not emailed on ping).
- **Starts** a background thread on the first ping that checks every second.
- **Emails** once when the silence exceeds **Check Interval**.
- **Resets** after the next successful ping so another gap can alert again.

\newpage

# Purpose

Deep dive into the **Ping / Fail** transport in **`eip.war.hs.26R1.11`**: watchdog lifecycle, Check Interval semantics, and inherited Email (SMTP) / `SendEmail` configuration used when the alarm fires.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-email-1.0.1.jar` (extends Email transport utilities) |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.other.PingTransport` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../PingTransport.java` |
| Transport type string | `Ping / Fail` |
| Description | `Runs a background thread expecting updates on some interval which, if not received, generates a message.` |
| Extends | `EmailTransport` -> `AbstractTransport` |
| Email helper | `com.pilotfish.eip.util.SendEmail` |

> Derived from WAR bytecode (CFR). On timeout, `explode()` calls `super.executeTransport` with a fixed alert body stream.

---

# 1. Conceptual model

```text
Heartbeat transaction -> executeTransport
   - log seconds since last ping
   - start IntervalCheck thread (once)
   - lastTimestamp = now
   - alreadyExploded = false

IntervalCheck (every 1s):
   if now - lastTimestamp > CheckInterval*1000
      explode() once -> EmailTransport.executeTransport(alert body)

Next heartbeat resets alreadyExploded and lastTimestamp
```

The transport is unusual: normal `sendData` / `executeTransport` on heartbeats does **not** send mail; mail only happens on the timeout path.

---

# 2. High-level behavior

## 2.1 `executeTransport` (heartbeat)

1. Log INFO: seconds since last ping.
2. If `started` is false: set `started=true`, start `NTMThreadFactory` thread named `"Ping Transport IntervalCheck Thread"`.
3. Set `lastTimestamp = System.currentTimeMillis()`.
4. Set `alreadyExploded = false`.

The inbound transaction stream is **not** consumed for email on this path.

## 2.2 `IntervalCheck.run`

Infinite loop while `isRunning`:

1. If elapsed ms since `lastTimestamp` exceeds `manager.getIntValue("CheckInterval") * 1000`, call `explode()`.
2. Sleep 1000 ms (interrupt ignored).

Constructor seed: `lastTimestamp` initializes to construction time -- if no ping ever arrives after deploy, explode can still fire after the interval from module construction / first config load context (first successful `executeTransport` starts the thread).

## 2.3 `explode`

1. If already exploded for this silence window, return.
2. Set `alreadyExploded = true`.
3. Build new `TransactionData` with stream: `"Ping Transport has not received a transaction within the alloted time."` (note spelling **alloted**).
4. Call `EmailTransport.executeTransport` -> `SendEmail.sendEmail`.
5. On `EIPException`, log error `"Error in PingTranport executing super executeTransport()"` (typo **PingTranport**).

## 2.4 Inherited `AbstractTransport.sendData`

Still wraps `checkRequiredData` + `executeTransport` + complete/error for heartbeat transactions.

---

# 3. Configuration reference

## 3.1 Module-specific options

| UI label | Tag | Type | Default | Tab | Required | Nuances |
|----------|-----|------|---------|-----|----------|---------|
| Check Interval | `CheckInterval` | Time | `120` | (default) | No | Seconds; compared as `value * 1000` ms. Thread polls once per second. |

## 3.2 Inherited Email (SMTP) options (`SendEmail.getConfigurationDescriptor`)

These configure the **alert email** only (used when `explode` runs):

| UI label | Tag | Type | Default | Tab | Required | Nuances |
|----------|-----|------|---------|-----|----------|---------|
| Server | `Host` | String | `""` | Basic | Yes | SMTP host |
| User | `UserName` | String | `""` | Credentials | No | SMTP auth user |
| Password | `Password` | Password | `""` | Credentials | No | SMTP auth password |
| Port | `Port` | Integer | `25` | Advanced | Yes | 1..MAX |
| SSL Enabled | `SSLEnabled` | Boolean | false | Advanced | No | SMTPS-style SSL flag |
| Start TLS | `StartTLS` | Boolean | false | Advanced | No | STARTTLS property |
| From | `SendFrom` | String | `""` | Basic | Yes | From header |
| Reply-To | `ReplyTo` | String | `""` | Basic | No | Optional |
| To | `SendTo` | List | `""` | Basic | Yes | Comma/semicolon separated at send |
| CC | `SendCC` | List | `""` | Basic | No | |
| BCC | `SendBCC` | List | `""` | Basic | No | |
| Subject | `Subject` | String | `""` | Basic | No | |
| Put data in | `DataInAttachment` | Trigger | Attachment / Email body | Advanced | No | Where payload is placed |
| Attachment Filename | `AttachmentFilename` | String | `data.dat` | Advanced | No | When attachment mode |
| MIME type | `MIMEType` | String | `text/plain` | Advanced | No | Content-Type |
| Attachments | (attachments table) | Table | empty | Advanced | No | Attribute name -> filename pairs |
| Sign Message | `SIGN_MESSAGE` | Boolean | false | Security | No | S/MIME sign |
| Encrypt Message | `ENCRYPT_MESSAGE` | Boolean | false | Security | No | S/MIME encrypt |
| Find Certificate By Email | (DNS find cert) | Boolean | false | Security | No | Recipient cert discovery |
| Public S/MIME Certificate | (public cert file) | File | `""` | Security | No | Encryption cert |
| Private Keystore (.p12) file | (keystore) | File | `""` | Security | No | Signing keystore |
| Private Key Name | (key name) | String | `""` | Security | No | |
| Password for Private Key | (key pass) | Password | `""` | Security | No | |
| Test Email | (button) | Button | -- | Basic | No | Console test action |

Alert body for explode is a fixed ASCII sentence in a `ByteArrayInputStream` -- attachment vs body placement still follows **Put data in**.

## 3.3 Inherited AbstractTransport behavior

| Behavior | Detail |
|----------|--------|
| `sendData` | `checkRequiredData` -> `executeTransport` -> complete; exceptions -> error state + `EIPException` |
| `supportsBatchSynchronization` | `false` |
| `getModuleType` | `TRANSPORT` |
| Parent | `RoutingTarget` via `setParent` / `getParent` |

---

# 4. Transaction attributes

No attributes registered or written by `PingTransport` itself. Heartbeat attributes pass through unused. Alert email uses a fresh `TransactionData` instance (empty attributes aside from the fixed stream).

---

# 5. Worked example -- 2-minute silence alert

Configuration:

- Check Interval: `120`
- SMTP Server / From / To configured for ops distribution list
- Put data in: **Email body**
- Subject: `Interface heartbeat lost`

Behavior:

1. Route A posts a short transaction to Ping / Fail every 60s.
2. Background thread keeps seeing fresh timestamps -- no email.
3. Route A stops. After ~120s without a ping, one alert email is sent with the alloted-time message.
4. When pings resume, `alreadyExploded` clears; another prolonged outage can email again.

---

# 6. Known quirks and caveats

1. **One alert per silence window** -- `alreadyExploded` prevents mail spam while still silent.
2. **Thread never stops** -- `IntervalCheck.isRunning` is set true but nothing in this class sets it false on disengage; watchdog can outlive desired lifecycle if the module remains loaded.
3. **Typos in logs/messages** -- `alloted`, `PingTranport`.
4. **Heartbeat payload ignored** -- do not expect the ping body to be emailed.
5. **Email config required for utility** -- misconfigured SMTP fails only at explode time (logged), not at each ping.
6. **Uses EmailTransport type string only on parent** -- UI type remains `Ping / Fail`.

---

# 7. Operational recommendations

| Goal | Guidance |
|------|----------|
| Reliable alert | Use a dedicated heartbeat route with schedule stricter than Check Interval |
| Noise control | Prefer Check Interval slightly above expected max gap (e.g. 3x poll) |
| SMTP first | Validate Email settings with Test Email before relying on silence alerts |
| HA / multi-node | Each runtime's Ping / Fail is independent -- design for duplicate alerts |

---

# 8. Source index (this WAR)

| Topic | Path under `war-pipeline/decompiled/eip-26R1.11/` |
|-------|---------------------------------------------------|
| Ping / Fail transport | `com/pilotfish/eip/modules/other/PingTransport.java` |
| Email transport base | `com/pilotfish/eip/modules/email/EmailTransport.java` |
| SendEmail config/send | `com/pilotfish/eip/util/SendEmail.java` |
| Abstract transport | `com/pilotfish/eip/extend/AbstractTransport.java` |
| Module JAR | `war-pipeline/jars/eip-26R1.11/xcs-modules-email-1.0.1.jar` |

---

# 9. Pipeline provenance

```text
PilotFish WARs/eip.war.hs.26R1.11
  -> xcs-modules-email-1.0.1.jar (+ other module)
  -> CFR decompile
  -> Documents/Transports/26R1.11/PilotFish-Ping-Fail-Transport-Reference-26R1.11.(md|pdf)
```

*Deep-dive documentation from WAR decompile -- Ping / Fail Transport -- 26R1.11 -- August 2026.*

---
title: "PilotFish Splunk Event Logging Transport -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This transport **writes the transaction body into a Splunk index as an event**. It logs into Splunk, looks up the named index, and submits the payload text — optionally tagging the event with a host and source name for searchability.

![At a glance (plain English)](../../_shared/overview-images/overview-splunk-event-logging-transport.png){ width=95% }

- **Connects** to Splunk management API (default port **8089**) via Splunk Java SDK.
- **Submits** the full transaction body as one index event.
- **Supports** optional event **host** and **source** metadata.
- **Secures** the session with username/password and optional TLS 1.1 / 1.2.

\newpage

# Purpose

This document is a **deep dive** into the **Splunk Event Logging** transport as shipped in **`eip.war.hs.26R1.11`**: SDK login, index submit, encoding, and shared `SplunkHelper` connection options (same helper used by Splunk Search Listener).

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-splunk-1.0.2.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.splunk.SplunkTransport` |
| Helper | `com.pilotfish.eip.modules.splunk.SplunkHelper` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../SplunkTransport.java` |
| Transport type string | `Splunk Event Logging` |
| Description | `Post transaction data as an event to a running Splunk instance via HTTP` |
| Categories | `SPECIAL_PROTOCOL`, `WEB_SERVICE` |

> Derived from WAR bytecode (CFR). Narrative follows `executeTransport` + `SplunkHelper`.

---

# 1. Conceptual model

Despite the description saying “via HTTP,” the implementation uses the **Splunk SDK `Service`** against the **management port** (HTTP or HTTPS scheme), not the HTTP Event Collector (HEC) endpoint.

```text
TransactionData.dataStream
        |
        v
 SplunkHelper.configureSplunkService (host/port/user/SSL/timeouts)
        |
        v
 Read body bytes -> String with Encoding Type charset
        |
        v
 service.login()
        |
        v
 indexes.get(IndexName)  -- null => EIPException("Invalid index name.")
        |
        v
 Args += optional host / source
        |
        v
 index.submit(args, inputString)
```

---

# 2. High-level behavior (`executeTransport`)

1. `Service splunkService = SplunkHelper.configureSplunkService(manager, data)`.
2. Resolve charset from **Encoding Type** (`Charset.forName`).
3. Read entire transaction stream: `new String(DataUtil.readBytes(stream), encodingType)`.
4. Read **Index Name**, **Event Host**, **Event Source**.
5. `splunkService.login()`.
6. Lookup `Index` by name from `splunkService.getIndexes()`; missing → `EIPException("Invalid index name.")`.
7. Build `Args`: add `host` / `source` only when non-empty (`StringUtils.isEmpty`).
8. `index.submit(args, inputString)`.
9. `EIPException` or `IOException` → wrap `EIPException("Error writing to Splunk transport.", e)`.

`AbstractTransport.sendData` wraps completion / error state.

---

# 3. Configuration reference

## 3.1 Transport-specific options

| UI label | Tag | Type | Default | Tab | Required | Nuances |
|----------|-----|------|---------|-----|----------|---------|
| Index Name | `IndexName` | String | `""` | Basic | Yes | Must exist on the Splunk instance |
| Encoding Type | `EncodingType` | String | UTF-8 display name | Advanced | Yes | Passed to `Charset.forName` |
| Event Host | `EventHost` | String | `""` | Basic | No | Splunk event `host` meta |
| Event Source | `EventSource` | String | `""` | Basic | No | Splunk event `source` meta |

## 3.2 Connection options (`SplunkHelper.getServiceConfigurator`)

| UI label | Tag | Type | Default | Tab | Required | Nuances |
|----------|-----|------|---------|-----|----------|---------|
| Hostname | `Host` | String | `""` | Connection | Yes | Splunk server |
| Connection Port | `Port` | String | `8089` | Connection | Yes | Parsed with `Integer.parseInt` |
| Username | `UserName` | String | `""` | Connection | Yes | SDK login |
| Password | `Password` | Password | `""` | Connection | Yes | SDK login |
| Use SSL | `SSLEnabled` | Boolean | `true` | Advanced | No | `https` vs `http` scheme |
| SSL Protocol | `Protocol` | Choice | `TLSv1.2` (index 1) | Advanced | Yes when SSL | Choices: `TLSv1.1`, `TLSv1.2`; other → `Unaccepted SSL protocol.` |
| Read Timeout | `ReadTimeout` | Integer (sec) | `0` | Advanced | No | ×1000 for SDK; `0` = unlimited |
| Connect Timeout | `ConnectTimeout` | Integer (sec) | `0` | Advanced | No | ×1000 for SDK; `0` = unlimited |

**SSL dependency:** `Use SSL = true` shows **SSL Protocol**.

## 3.3 Inherited AbstractTransport

| Behavior | Detail |
|----------|--------|
| `sendData` | Standard check → execute → Complete / Error |
| `supportsBatchSynchronization()` | `false` |
| Help ID | Not overridden on `SplunkTransport` |

---

# 4. SplunkHelper login algorithm

`configureSplunkService`:

1. Populate `ServiceArgs`: username, password, host, port.
2. If SSL enabled: map protocol to `SSLSecurityProtocol.TLSv1_1` / `TLSv1_2`, set scheme `https`.
3. Else scheme `http`.
4. `new Service(loginArgs)`; set read/connect timeouts in **milliseconds**.

Transport then calls `login()` separately before index lookup.

---

# 5. Transaction attributes

None registered or written by `SplunkTransport`. Body is consumed for the Splunk event text only.

---

# 6. Worked example

Configuration:

- Host: `splunk.corp.local`
- Port: `8089`
- Use SSL: true / TLSv1.2
- Username / Password: indexer writer account
- Index Name: `pilotfish_integrations`
- Event Host: `eip-prod-01`
- Event Source: `claims_route`
- Encoding Type: `UTF-8`

Payload body: JSON log line or plain text.

Behavior: login → resolve index → submit one event with host/source metadata → transport completes. Search in Splunk: `index=pilotfish_integrations source=claims_route`.

---

# 7. Known quirks and caveats

1. **Not HEC** — Uses management port SDK submit (`Index.submit`), not `/services/collector` tokens.
2. **Login every transport call** — No session reuse across transactions in this class.
3. **Full body buffered** — Entire stream read into a `String` before submit (memory pressure on large payloads).
4. **Invalid index** — Fail-fast with short message `"Invalid index name."` (no list of available indexes).
5. **TLSv1.1 still offered** — Prefer TLSv1.2; older protocol retained in WAR choices.
6. **Description vs implementation** — Marketing text says HTTP; operationally it is SDK-over-management-HTTP(S).

---

# 8. Operational recommendations

| Goal | Guidance |
|------|----------|
| Secure | SSLEnabled true, TLSv1.2, least-privilege Splunk role with write to target index |
| Searchability | Set Event Host / Event Source consistently per route |
| Large bodies | Cap payload size upstream; consider Splunk HEC via HTTP transport if bodies are huge |
| Shared config | Align Host/Port/SSL with Splunk Search Listener settings in the same environment |
| Ops timeouts | Set Connect/Read timeouts > 0 in unreliable networks |

---

# 9. Source index (this WAR)

| Topic | Path under `war-pipeline/decompiled/eip-26R1.11/` |
|-------|---------------------------------------------------|
| Splunk Event Logging transport | `com/pilotfish/eip/modules/splunk/SplunkTransport.java` |
| SplunkHelper | `com/pilotfish/eip/modules/splunk/SplunkHelper.java` |
| Abstract transport | `com/pilotfish/eip/extend/AbstractTransport.java` |
| Module JAR | `war-pipeline/jars/eip-26R1.11/xcs-modules-splunk-1.0.2.jar` |

---

# 10. Pipeline provenance

```text
PilotFish WARs/eip.war.hs.26R1.11
  -> xcs-modules-splunk-1.0.2.jar
  -> CFR decompile
  -> Documents/Transports/26R1.11/PilotFish-Splunk-Event-Logging-Transport-Reference-26R1.11.(md|pdf)
```

*Deep-dive documentation from WAR decompile -- Splunk Event Logging Transport -- 26R1.11 -- August 2026.*

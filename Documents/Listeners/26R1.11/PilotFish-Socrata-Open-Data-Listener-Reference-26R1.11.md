---
title: "PilotFish Socrata Open Data Listener -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

The **Socrata Open Data Listener** periodically calls a **Socrata SODA API** dataset over HTTP, authenticates with email/password and an application token, and starts a route transaction with the response body as **JSON or CSV**. You can pull an entire resource or append a **SoQL** query string.

![At a glance (plain English)](../../_shared/overview-images/overview-socrata-open-data-listener.png){ width=95% }

- **Polls** the Socrata API on **Polling interval** (seconds).
- **GETs** `{Service URL}/resource/{Resource ID}` with optional `?{SoQL}`.
- **Authenticates** via Basic auth + `X-App-Token` header.
- **Returns** JSON (default) or CSV based on Accept/Content-Type headers.

\newpage

# Purpose

Deep dive into the **Socrata Open Data** listener in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-soda-1.0.2.jar` |
| Core JAR | `xcs-core-1.2.6.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.soda.SodaListener` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../SodaListener.java` |
| Listener type string | `Socrata Open Data` |
| Description | `Allows to query Socrata Open Data services with the custom SoQL queries.` |
| Help ID | `console.listener.soda` |
| Categories | WEB, WEB_SERVICE, SPECIAL_PROTOCOL |

---

# 1. High-level behavior

1. **`engageListener`** schedules `doListening` every **Polling interval** seconds (1 s initial delay). Invalid interval → error, no schedule.
2. **`doListening`** (synchronized):
   - Builds HTTP GET to `{SERVICE_URL}/resource/{RESOURCE_ID}`
   - If **Select All** false, appends `?` + **SoQL Query** string (raw, not URL-encoded in code)
   - Headers: `Content-Type`, `Accept` (json or csv), `X-App-Token`, `Authorization: Basic base64(email:password)`
   - Executes with Apache HttpClient default client
   - HTTP 2xx → `notifyListeners(bytes)`; else parse error body into `EIPException`
   - On any throwable: `closeConnections()` + error notification
3. **`disengageListener`** shuts down scheduler.

```text
engageListener -> scheduleAtFixedRate(doListening)

doListening()
  URI = serviceUrl + "/resource/" + resourceId [+ "?" + soql if not Select All]
  GET with Basic + App-Token
  2xx -> notifyListeners(body)
  else -> EIPException with response text
```

---

# 2. Configuration reference

| Label | Tag | Default | Tab | Notes |
|-------|-----|---------|-----|-------|
| Polling interval | `PollingInterval` | `-1` (required) | Basic | Seconds |
| Service URL | `SERVICE_URL` | `https://sandbox.demo.socrata.com` | Basic | No trailing slash assumed |
| Email | `EMAIL` | `""` | Basic | Basic auth username |
| Password | `PASSWORD` | `""` | Basic | Basic auth password |
| Application Token | `APP_TOKEN` | `""` | Basic | `X-App-Token` header |
| Resource ID | `RESOURCE_ID` | `""` | Basic | Socrata dataset identifier |
| Select All | `SELECT_ALL_DATA` | true | SoQL Query | true = full resource GET |
| SoQL Query | `SOQL_QUERY` | `""` | SoQL Query | Visible when Select All false — appended after `?` |
| Return Data Type | `RETURN_TYPE` | `JSON` | Basic | `JSON` or `CSV` |

**Dependency:** Select All false shows SoQL Query field.

---

# 3. HTTP details

| Return Data Type | Content-Type / Accept |
|------------------|----------------------|
| JSON | `application/json` |
| CSV | `text/csv` |

Authorization: `Basic Base64(email + ":" + password)`.

Debug logging (server logger): full URI and Accept type at DEBUG.

**Error responses:** body lines appended to exception message with HTTP status code.

---

# 4. Transaction attributes

None registered. Payload is raw HTTP response bytes (JSON array/object or CSV text).

---

# 5. Worked example

Configuration: Service URL `https://data.city.gov`, Resource ID `abcd-1234`, Select All false, SoQL `$limit=500&$where=updated_at>'2026-01-01'`, Return JSON, Polling 3600, credentials + app token set.

Hourly: GET filtered dataset slice as JSON transaction input.

---

# 6. Known quirks

1. **SoQL not URL-encoded** — query string concatenated literally; must include proper encoding in SoQL value if needed.
2. **`closeConnections()`** on error inherited from AbstractListener — may affect unrelated resources depending on base implementation.
3. **New HttpClient per poll** — no connection pooling configuration.
4. **Synchronized doListening** — prevents overlapping polls on same listener instance.
5. Polling interval tooltip references "Input File query" (stale copy from SQL modules).
6. **`initializeListener`** empty override.

---

# 7. Operational recommendations

| Goal | Settings |
|------|----------|
| Full dataset refresh | Select All true; consider off-peak polling |
| Incremental pull | Select All false; SoQL with `$where` on update column |
| CSV to flat file route | Return Data Type CSV |
| Sandbox testing | Default sandbox Service URL + test credentials |
| Rate limits | Increase Polling interval; use `$limit` in SoQL |

---

# 8. Inherited AbstractListener options

Standard AbstractListener base: trigger-only init, CLI, restart on error, FIFO, throttling, inactivity, scheduling.

---

# 9. Source index

| Topic | Path |
|-------|------|
| SodaListener | `com/pilotfish/eip/modules/soda/SodaListener.java` |

*Deep-dive documentation from WAR decompile — Socrata Open Data — 26R1.11 — August 2026.*

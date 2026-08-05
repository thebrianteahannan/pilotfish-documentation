---
title: "PilotFish Socrata Open Data Transport -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This transport **uploads (upserts) tabular data into a Socrata Open Data dataset**. It takes the route’s payload as JSON or CSV, authenticates to Socrata, POSTs to the resource, and records how many rows were created, updated, deleted, or failed — as transaction attributes.

![At a glance (plain English)](../../_shared/overview-images/overview-socrata-open-data-transport.png){ width=95% }

- **POSTs** to `{Service URL}/resource/{Resource ID}.json`.
- **Authenticates** with Basic auth (email/password) plus Application Token header.
- **Accepts** JSON arrays or CSV bodies (Content-Type switched accordingly).
- **Publishes** upsert result counts onto the transaction for downstream stages.

\newpage

# Purpose

This document is a **deep dive** into the **Socrata Open Data** transport as shipped in **`eip.war.hs.26R1.11`**: SODA upsert HTTP flow, encoding options, failure handling, and attributes.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-soda-1.0.2.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.soda.SodaTransport` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../SodaTransport.java` |
| Transport type string | `Socrata Open Data` |
| Description | `Allows to perform Upsert operation on the data of a remote Socrata resource` |
| Help ID | `console.transport.soda` |
| Categories | `WEB`, `WEB_SERVICE`, `SPECIAL_PROTOCOL` |

> Derived from WAR bytecode (CFR). Narrative follows `executeTransport`.

---

# 1. Conceptual model

Socrata’s SODA API upsert merges rows into a published resource. This module wraps that call as a PilotFish transport sink (and attribute producer).

```text
TransactionData.dataStream
        |
        v
 Copy to default cache (rebinding stream)
        |
        v
 [JSON mode] parse as JSONArray (must be well-formed array)
 [CSV mode]  Content-Type: text/csv
        |
        v
 HttpPost  SERVICE_URL + /resource/ + RESOURCE_ID + .json
   Headers: X-App-Token, Content-Type, Authorization: Basic ...
   Entity: InputStreamEntity(stream, stream.available())
        |
        v
 Status 200?
   yes -> parse JSON counts -> set soda.* attributes
         [Errors > 0 && ThrowException?] EIPException
   no  -> EIPException with status + body
```

---

# 2. High-level behavior (`executeTransport`)

1. Build URL: `SERVICE_URL` + `/resource/` + `RESOURCE_ID` + `.json` (URI built via `HttpUtils.createURIBuilder(url, "UTF-8")`).
2. Create default Apache `CloseableHttpClient` and **default** EIP cache; copy inbound stream into cache; rebind transaction stream to cache input.
3. Determine body type from **Input Data Type** (`RETURN_TYPE`):
   - `CSV` → Content-Type `text/csv`.
   - Else (`JSON`, default) → Content-Type `application/json`; re-read cached bytes with **Input Encoding**; require parseable `JSONArray` or throw `EIPException("JSON input must be well-formed JSON array...")`.
4. Headers:
   - `X-App-Token` = Application Token
   - `Content-Type` as above
   - `Authorization: Basic ` + Base64(email + `:` + password) using `authString.getBytes()` (platform default charset)
5. Entity: `InputStreamEntity(cache.getInputStream(), stream.available())`.
6. Execute POST; read response body with **Response Encoding** into string; parse as `JSONObject`.
7. **HTTP 200**:
   - Read ints: `Rows Updated`, `Rows Deleted`, `Rows Created`, `Errors`
   - Set attributes (section 5)
   - If `Errors > 0`: log error; if **Throw Exception on Failure** → throw
8. **Non-200**: log body; throw `EIPException("Socrata upsert failed. Status: ... Message: ...")`.
9. Any other exception → wrap `EIPException("Error executing Socrata upsert", e)`.
10. `finally`: `post.releaseConnection()`.

Standard `AbstractTransport.sendData` completes/errors the transaction around `executeTransport`.

---

# 3. Configuration reference

## 3.1 Module-specific options

| UI label | Tag | Type | Default | Tab | Required | Nuances |
|----------|-----|------|---------|-----|----------|---------|
| Service URL | `SERVICE_URL` | String | `https://sandbox.demo.socrata.com` | Basic | Yes | No trailing slash assumed; concatenated as-is |
| Email | `EMAIL` | String | `""` | Basic | Yes | Basic-auth username |
| Password | `PASSWORD` | Password | `""` | Basic | Yes | Basic-auth password |
| Application Token | `APP_TOKEN` | String | `""` | Basic | Yes | `X-App-Token` header |
| Resource ID | `RESOURCE_ID` | String | `""` | Basic | Yes | Dataset 4x4 id segment in path |
| Input Encoding | `InputEncoding` | String | `UTF-8` | Encoding | Yes | Used when validating/reading JSON payload |
| Respose Encoding | `ResponseEncoding` | String | `UTF-8` | Encoding | Yes | UI typo in label (“Respose”); response body charset |
| Input Data Type | `RETURN_TYPE` | Choice | `JSON` | Basic | No | Choices: `CSV`, `JSON` (default) |
| Throw Exception on Failure | `ThrowExceptionForFailedOp` | Boolean | `false` | Basic | No | Only when HTTP 200 and `Errors` count > 0 |

### Dependency / visibility

None beyond tab placement. Immediate-save descriptor.

## 3.2 Inherited AbstractTransport

| Behavior | Detail |
|----------|--------|
| `sendData` | `checkRequiredData` → `executeTransport` → Complete / Error |
| `supportsBatchSynchronization()` | `false` |
| Config UI from base | None |

---

# 4. Runtime algorithms and quirks in depth

### URL always ends with `.json`

Even when sending CSV (`text/csv`), the path is still `.../resource/{id}.json`. That matches SODA upsert conventions (format negotiated by Content-Type).

### Content-Length from `available()`

Entity length is `stream.available()`. For some stream/cache implementations this can under-report true length if not fully buffered — prefer payloads that fit the default cache rebinding path used here (full copy beforehand partially mitigates this).

### JSON validation only for JSON mode

CSV payload is not structurally validated in-module. JSON must be a top-level **array**, not a single object.

### Success-with-errors

HTTP 200 with `Errors > 0` still sets all attributes including the error count. Exception is optional via `ThrowExceptionForFailedOp`.

### Auth encoding

Basic auth bytes use default platform charset, not `InputEncoding`. Prefer ASCII credentials.

---

# 5. Transaction attributes

| Attribute key | Type | When set |
|---------------|------|----------|
| `com.pilotfish.soda.rowsUpdated` | `Integer` | HTTP 200 |
| `com.pilotfish.soda.rowsCreated` | `Integer` | HTTP 200 |
| `com.pilotfish.soda.rowsDeleted` | `Integer` | HTTP 200 |
| `com.pilotfish.soda.errors` | `Integer` | HTTP 200 |
| `com.pilotfish.soda.response` | `String` | HTTP 200 — raw JSON response body |

Constants in source: `SODA_UPDATED_ATTR`, `SODA_CREATED_ATTR`, `SODA_DELETED_ATTR`, `SODA_ERRORS_ATTR`, `SODA_RESPONSE_ATTR`.

On non-200 failure, attributes are not set (exception thrown first).

---

# 6. Worked example — JSON upsert with hard fail on row errors

Configuration:

- Service URL: `https://data.example.org`
- Resource ID: `abcd-1234`
- Input Data Type: `JSON`
- Throw Exception on Failure: `true`
- Email / Password / App Token: service account values

Payload:

```json
[
  {"row_id": "1", "status": "open"},
  {"row_id": "2", "status": "closed"}
]
```

Behavior:

1. Transport POSTs to `https://data.example.org/resource/abcd-1234.json`.
2. On 200, attributes reflect Socrata counts.
3. If Socrata reports any row-level Errors, transport throws and marks transaction Error.

---

# 7. Known quirks and caveats

1. **UI typo** — Label “Respose Encoding” (tag `ResponseEncoding`).
2. **Tag name RETURN_TYPE** — Historically named like a “return” type; it is the **input** payload type.
3. **Default HttpClient** — `HttpClients.createDefault()` with no custom timeouts/SSL config in this class.
4. **No response stream replacement** — Result counts go to attributes; transaction body is the original/copied request payload (not replaced with response JSON).
5. **Sandbox default URL** — Ready for Socrata demo sandbox; change for production domains.
6. **JSONArray requirement** — Object-shaped JSON fails before HTTP.

---

# 8. Operational recommendations

| Goal | Guidance |
|------|----------|
| Production datasets | Set Service URL to org domain; never leave sandbox URL |
| Strict pipelines | Enable Throw Exception on Failure |
| Soft audit | Leave Throw false; branch on `com.pilotfish.soda.errors` |
| CSV sources | Set Input Data Type CSV; ensure Socrata accepts CSV upsert for that resource |
| Secrets | Store password via eiPlatform secret practices; rotate app tokens |

---

# 9. Source index (this WAR)

| Topic | Path under `war-pipeline/decompiled/eip-26R1.11/` |
|-------|---------------------------------------------------|
| Socrata transport | `com/pilotfish/eip/modules/soda/SodaTransport.java` |
| Abstract transport | `com/pilotfish/eip/extend/AbstractTransport.java` |
| Module JAR | `war-pipeline/jars/eip-26R1.11/xcs-modules-soda-1.0.2.jar` |

---

# 10. Pipeline provenance

```text
PilotFish WARs/eip.war.hs.26R1.11
  -> xcs-modules-soda-1.0.2.jar
  -> CFR decompile
  -> Documents/Transports/26R1.11/PilotFish-Socrata-Open-Data-Transport-Reference-26R1.11.(md|pdf)
```

*Deep-dive documentation from WAR decompile -- Socrata Open Data Transport -- 26R1.11 -- August 2026.*

#!/usr/bin/env python3
"""Generate deep-dive Markdown for HTTP/API/SOAP/Redis listeners (26R1.11)."""
from pathlib import Path

DOCS = Path(__file__).resolve().parents[2] / "Documents" / "Listeners" / "26R1.11"
DATE = "August 4, 2026"
WAR = "eip.war.hs.26R1.11"

INHERITED = """
# Inherited AbstractListener options

From `AbstractListener.getBaseConfiguration()` (Advanced, Throttling, Inactivity, Scheduling tabs):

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
| Excluded Days / Dates | `InactivityExcludedDays`, `InactivityExcludedDates` | `""` |
| Start / End schedule | Scheduler items | — |

Scheduling uses Quartz cron when configured; polling listeners also honor engage/disengage lifecycle.
"""

EVALXML_SHARED = """
## EvalXML base options (AbstractEvalXmlListener + EvalXmlModuleUtil)

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| Polling Interval | `PollingInterval` | `5` | Seconds between executions; first run delayed 1s |
| Input File | `InputFile` | `""` | Required; API XL / Redis-XML document |
| Validate XML | `ValidateXml` | false | Validates against module XSD before execute |
| Cache Schema | `CacheSchema` | false | Visible when Validate XML true |
| Evaluation Logging | `EvaluationLogging` | false | Debug tab; may log sensitive data |
| Cache Type | `CacheType` | Default Cache | Default / Memory / File / Segment |

**Polling nuance:** `AbstractEvalXmlListener.engageListener` multiplies interval by 1000 and schedules in **milliseconds** (unlike `HttpGetListener` which uses seconds directly).

**Dispatch:** If evaluation produces no output (`hasOutput` false), no transaction is emitted (DEBUG log only).
"""

HTTP_POST_BASE = """
## Shared HTTP Post servlet behavior

All servlet-based POST listeners register with `HttpPostServlet.addPostListener`. Duplicate path → error logged, listener does not start.

**Synchronous response protocol (`%CODE`):** When route sets `com.pilotfish.HTTPResponseCode`, response stream may be prefixed with `%CODE:NNN%` + body bytes; outer servlet layer strips prefix and sets HTTP status.

**Async acknowledgment:** Many paths return UTF-8 `pf:default` or `POST Received` when not waiting for route output.

**WSDL:** Listeners implementing `ExpandedWSDLPostListener` serve configured WSDL when request ends with `?wsdl`.
"""


def front(title, slug, plain, bullets):
    img = slug.lower().replace(" ", "-")
    if not img.startswith("overview-"):
        img = f"overview-{img}-listener"
    b = "\n".join(f"- **{x.split('**')[0].strip(' -')}**{x[x.find('**')+2:] if '**' in x else x}" if False else f"- {x}" for x in bullets)
    return f"""---
title: "{title} -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled {WAR}"
date: "{DATE}"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

{plain}

![At a glance (plain English)](../../_shared/overview-images/{img}.png){{ width=95% }}

{b}

\\newpage
"""


def write(name, body):
    path = DOCS / name
    path.write_text(body.replace("–", "-").replace("—", "--").replace(""", '"').replace(""", '"').replace("→", "->"), encoding="utf-8")
    print(f"Wrote {path}")


def main():
    DOCS.mkdir(parents=True, exist_ok=True)

    # 1. API XL
    write("PilotFish-API-XL-Listener-Reference-26R1.11.md", front(
        "PilotFish API XL Listener",
        "overview-api-xl-listener",
        "Think of this as a **scheduled API caller**. On a timer, it reads an API XL document (PilotFish's XML language for HTTP/API orchestration), executes the HTTP steps inside it, and starts a route transaction with the combined result.",
        [
            "**Polls** on a configured interval and runs an API XL input file.",
            "**Executes** outbound HTTP/REST calls, JSON transforms, and XML logic defined in the document.",
            "**Emits** one transaction per poll when the evaluation produces output.",
            "**Supports** schema validation, proxy settings, and JSON transformer version selection.",
        ],
    ) + f"""
# Purpose

Deep dive into the **API XL** listener in **`{WAR}`**: EvalXML polling lifecycle, HTTP execution options, and configuration.

| Provenance | Value |
|------------|-------|
| WAR | `{WAR}` |
| Module JAR | `xcs-modules-httpxml-1.0.1.jar` |
| Core JAR | `xcs-core-1.2.6.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.httpxml.HttpXmlListener` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../HttpXmlListener.java` |
| Listener type string | `API XL` |
| Description | `A listener that executes an API XL document at specific intervals.` |
| Help ID | `console.listener.http_xml` |
| Categories | WEB, HTTP |
| Schema | `com/pilotfish/eip/modules/httpxml/httpxml-final.xsd` |

**Related classes:** `HttpXmlListener`, `AbstractEvalXmlListener`, `HttpXmlModuleUtil`, `HttpXmlEvaluationBuilder`, `EvalXmlModuleUtil`.

---

# 1. High-level behavior

1. **`engageListener`** schedules `doListening()` at **Polling Interval** (seconds × 1000 ms); first execution after 1 second.
2. Each poll: load **Input File** → optional **Validate XML** against `httpxml-final.xsd` → `evaluateXml()`.
3. **`evaluateXml`:** builds `HttpXmlEvaluationBuilder`, applies `HttpXmlModuleUtil.configureBuilder`, runs `XMLExecutionEvaluator` with JSON converter (Saxon transformer pool).
4. If builder reports output (`hasOutput`), **`dispatchListeners`** with result stream; else DEBUG log only.
5. **`disengageListener`** shuts down scheduler.

```text
engageListener -> scheduleAtFixedRate(doListening)
doListening()
  getContents(InputFile)
  [ValidateXml?] validateSchema
  evaluateXml -> HTTP/API XL execution
  [hasOutput?] dispatchListeners : skip
```

---

# 2. Configuration reference

{EVALXML_SHARED}

## Module-specific (HttpXmlModuleUtil)

| Label | Tag | Default | Tab | Notes |
|-------|-----|---------|-----|-------|
| Timeout | `Timeout` | `300` | Advanced | HTTP connection timeout (seconds) |
| Handle Bad Response | `HandleBadResponse` | false | Advanced | 4xx/5xx returned in XML Response section instead of exception |
| Normalize Response Stream | `NormalizeStream` | false | Advanced | Strip invalid encoding bytes from HTTP bodies |
| JSON Transformer Version | `JsonTransformer` | `2.0` | Advanced | `1.0` or `2.0`; legacy routes without tag load as **1.0** |
| Use Proxy | `UseProxy` | false | Proxy | Gates proxy fields |
| Proxy Host | `ProxyHost` | `""` | Proxy | Required when Use Proxy true |
| Proxy Port | `ProxyPort` | `0` | Proxy | Required when Use Proxy true |
| Proxy User | `ProxyUser` | `""` | Proxy | Optional credentials |
| Proxy Password | `ProxyPassword` | `""` | Proxy | Optional credentials |

---

# 3. Runtime algorithms

- **JSON handling:** Uses pooled Saxon `ProfessionalTransformerFactory` + `JSONConverter` for JSON↔XML during evaluation.
- **Error path:** Any evaluation failure → `notifyListenersOnError` with message `"Unable to evaluate API XL"`.
- **Validation:** When enabled, invalid documents fail before HTTP execution begins.
- **Legacy migration:** `readConfiguration` calls `HttpXmlModuleUtil.readConfigJsonTransformerFix` — missing `JsonTransformer` element defaults to **1.0**.

---

# 4. Transaction attributes

No design-time registered attributes. Transaction **data stream** is evaluation output XML/bytes. Inherited listener attributes loaded on dispatch via `AbstractListener.loadTransactionAttributes`.

---

# 5. Worked example

Input File `poll-orders.apixml`, Polling Interval 60s, Handle Bad Response true, JSON Transformer 2.0.

1. Every 60s listener loads API XL defining GET to `/api/orders`.
2. HTTP 404 still produces eval output (not exception) because Handle Bad Response enabled.
3. Route receives XML containing response metadata; checks status element before mapping.

---

# 6. Known quirks

1. **Polling units:** UI label says seconds; scheduler uses milliseconds internally (`PollingInterval * 1000`).
2. **No output = no transaction** — silent skip except DEBUG log.
3. **JSON transformer default mismatch:** UI default 2.0; legacy XML without element forces 1.0 on load.
4. **Supports validation + eval logging** flags true on this module (unlike some EvalXML modules).

---

# 7. Operational recommendations

| Goal | Settings |
|------|----------|
| Reliable polling | Set Timeout above slowest upstream SLA |
| Debug failing API XL | Evaluation Logging true (disable in prod) |
| Strict inputs | Validate XML true + Cache Schema true |
| Legacy API XL docs | JSON Transformer 1.0 |
| Corporate proxy | Use Proxy with credentials |

{INHERITED}

---

# 8. Source index

| Topic | Path |
|-------|------|
| HttpXmlListener | `com/pilotfish/eip/modules/httpxml/HttpXmlListener.java` |
| HttpXmlModuleUtil | `com/pilotfish/eip/modules/httpxml/HttpXmlModuleUtil.java` |
| AbstractEvalXmlListener | `com/pilotfish/eip/evalxml/AbstractEvalXmlListener.java` |
| EvalXmlModuleUtil | `com/pilotfish/eip/evalxml/EvalXmlModuleUtil.java` |

*Deep-dive documentation from WAR decompile — 26R1.11 — August 2026.*
""")

    # 2. SOAP Web Service
    write("PilotFish-SOAP-Web-Service-Listener-Reference-26R1.11.md", front(
        "PilotFish SOAP Web Service Listener",
        "overview-soap-web-service-listener",
        "Think of this as an **HTTP Post listener with SOAP unpacking**. Clients POST SOAP envelopes to your configured path; the listener strips the SOAP wrapper and passes the body payload into your route. It inherits synchronous HTTP response, WSDL, and authentication from HTTP Post.",
        [
            "**Receives** SOAP 1.1, 1.2, or autodetected envelopes over HTTP POST.",
            "**Unwraps** the SOAP Body via XSLT into the inner XML payload.",
            "**Inherits** HTTP Post options: sync response, Basic auth, SSL, WSDL.",
            "**Returns** route output as HTTP/SOAP response when synchronous.",
        ],
    ) + f"""
# Purpose

| Provenance | Value |
|------------|-------|
| WAR | `{WAR}` |
| Module JAR | `xcs-modules-http-1.0.3.jar` |
| Implementation class | `com.pilotfish.eip.modules.http.SoapHttpPostListener` |
| Extends | `HttpPostListener` |
| Listener type string | `SOAP Web Service` |
| Description | `Monitors a specified local HTTP path for POST requests with SOAP wrappers.` |
| Help ID | `console.listener.soapwebservice` |
| Categories | WEB, WEB_SERVICE |

**Related:** `SoapCommon`, `HttpPostServlet`, `HttpPostListener`.

---

# 1. High-level behavior

1. HTTP POST arrives at **Request path** via `HttpPostServlet`.
2. **`postReceived(InputStream)`** (SOAP override): copies body → `SoapCommon.soapMessageToData(byte[], SoapVersion, false)`.
3. Unwrapped payload passed to **`HttpPostListener.postReceived`** (auth, SSL, validation, dispatch).
4. On SOAP processing error: `notifyListenersOnError`; falls back to passing original stream to super.

```text
POST -> copy body -> soapMessageToData (XSLT unwrap Body)
     -> HttpPostListener.postReceived (SSL, auth, WSDL validate, sync/async)
```

---

# 2. Configuration reference

## 2.1 SOAP-specific

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| Soap Version | `SoapVersion` | Autodetect SOAP Version | Choices: Autodetect, SOAP Version 1.2, SOAP Version 1.1 |

**Autodetect:** Reads envelope namespace from incoming document. Fixed 1.1/1.2 validates namespace matches expected URI.

## 2.2 Inherited from HttpPostListener

| Label | Tag | Default |
|-------|-----|---------|
| Request path | `RequestPath` | `""` (required) |
| Timeout | `Timeout` | `600` |
| Synchronous | `Synchronous` | false |
| Require SSL | `RequireSSL` | false |
| Timeout handling | `TimeoutHandlingMechanism` | Send timeout message |
| HTTP Headers | `HTTPHeaders` | Content-Type default pair |
| WSDL file | `WsdlFile` | — |
| WSDL Content Type | `WsdlContentType` | `application/wsdl+xml` |
| Validate At The Listener Level | `ValidateAtListenerLevel` | false |
| Use Basic Authentication | `USE_BASIC_AUTH` | false |
| Authentication File | `AUTH_FILE` | — |
| Authentication Realm | `REALM` | `PilotFish` |
| Additional Resources | `AdditionalResources` | — |

Timeout handling choices: **Send timeout message**, **Return original request**, **Throw listener exception**.

{HTTP_POST_BASE}

---

# 3. SOAP unwrapping algorithm (SoapCommon)

1. **`set_SOAP_NAMESPACE(data, choice)`** determines SOAP namespace (autodetect or fixed).
2. Builds runtime XSLT template matching `/soap:Envelope/soap:Body` → copy-of child nodes; Header stripped.
3. Transform via `TransformerFactory`; result bytes become transaction input.
4. Invalid envelope namespace → `EIPException`.

Outbound SOAP wrapping (transport) uses separate `transporter_choices` (1.2 / 1.1 only).

---

# 4. Transaction attributes

Same as **HTTP Post** (registered): `com.pilotfish.RequestPath`, `ServerName`, `ServerPort`, `RemoteAddr`, `RemoteHost`, `RequestURL`, `Protocol`, `Locale`.

Runtime also sets: all HTTP headers as `com.pilotfish.{{HeaderName}}`, query params as `com.pilotfish.http.parameter.*`, `com.pilotfish.Content-Type`, `com.pilotfish.Synchronous`, `com.pilotfish.eip.modules.http.StoredHeaders`.

---

# 5. Known quirks

1. **SOAP error fallback:** Throwable in unwrap calls super with **original** data (not unwrapped).
2. **Validate At Listener Level** validates **unwrapped** payload against WSDL schema (inherited).
3. **Autodetect tooltip** notes behavior on non-SOAP messages is unspecified.
4. **Duplicate Request path** prevents listener start (inherited).

---

# 6. Operational recommendations

| Goal | Settings |
|------|----------|
| Strict SOAP version | Fixed 1.1 or 1.2 instead of Autodetect |
| Contract testing | WSDL file + Validate At Listener Level |
| Sync SOAP response | Synchronous true + HTTP Headers for SOAP content-type |
| HTTPS only | Require SSL true |

{INHERITED}

---

# 7. Source index

| Topic | Path |
|-------|------|
| SoapHttpPostListener | `com/pilotfish/eip/modules/http/SoapHttpPostListener.java` |
| SoapCommon | `com/pilotfish/eip/modules/http/SoapCommon.java` |
| HttpPostListener | `com/pilotfish/eip/modules/http/HttpPostListener.java` |

*Deep-dive documentation from WAR decompile — 26R1.11 — August 2026.*
""")

    # Continue in part 2 - remaining 6 modules
    _write_remaining()


def _write_remaining():
    # 3. HTTP Post
    write("PilotFish-HTTP-Post-Listener-Reference-26R1.11.md", front(
        "PilotFish HTTP Post Listener",
        "overview-http-post-listener",
        "Think of this as a **simple HTTP POST endpoint** on your PilotFish server. External systems POST a payload to a URL path you configure; each request starts an integration transaction. Optionally the listener waits for your route to finish and returns the response body over HTTP.",
        [
            "**Listens** on a configurable HTTP path via HttpPostServlet.",
            "**Supports** synchronous responses, Basic auth, SSL requirement, and WSDL.",
            "**Maps** request metadata and headers to transaction attributes.",
            "**Validates** inbound XML against WSDL schema when enabled.",
        ],
    ) + f"""
# Purpose

| Provenance | Value |
|------------|-------|
| WAR | `{WAR}` |
| Module JAR | `xcs-modules-http-1.0.3.jar` |
| Implementation class | `com.pilotfish.eip.modules.http.HttpPostListener` |
| Listener type string | `HTTP Post` |
| Help ID | `console.listener.httppost` |

---

# 1. High-level behavior

1. **`startListening`:** normalizes Request path (leading `/`), registers additional resource paths, `HttpPostServlet.addPostListener`.
2. **`postReceived(event)`:** Require SSL check → Basic auth → read body → inner processing.
3. **Inner `postReceived(data, request)`:** optional WSDL validation → build attributes → async `notifyListeners` or sync `dispatchForSynchronousResponseTransactionData`.
4. **Sync response:** route stream returned; optional `%CODE:NNN%` prefix for custom status.
5. **`setResponseHeaders`:** applies configured HTTP Headers table + `StoredHeaders` from route.

---

# 2. Configuration reference

| Label | Tag | Default | Tab | Notes |
|-------|-----|---------|-----|-------|
| Request path | `RequestPath` | `""` | Basic | Required; leading `/` added if missing |
| Timeout | `Timeout` | `600` | Basic | Sync wait seconds |
| Synchronous | `Synchronous` | false | Advanced | Shows HTTP Headers when true |
| Require SSL | `RequireSSL` | false | Advanced | Non-secure → 405 |
| Timeout handling | `TimeoutHandlingMechanism` | Send timeout message | Advanced | See choices below |
| HTTP Headers | `HTTPHeaders` | Content-Type pair | Advanced | Sync response headers |
| WSDL file | `WsdlFile` | — | WSDL | Served on `?wsdl` |
| WSDL Content Type | `WsdlContentType` | `application/wsdl+xml` | WSDL | |
| Validate At The Listener Level | `ValidateAtListenerLevel` | false | WSDL | RPC or document style validation |
| Use Basic Authentication | `USE_BASIC_AUTH` | false | Authentication | |
| Authentication File | `AUTH_FILE` | — | Authentication | Java properties user=password |
| Authentication Realm | `REALM` | `PilotFish` | Authentication | |
| Additional Resources | `AdditionalResources` | — | Resources | URL fragment, file, content-type |

**Timeout handling:** Send timeout message (default body), Return original request, Throw listener exception.

{HTTP_POST_BASE}

---

# 3. WSDL validation algorithm

When **Validate At Listener Level** true and WSDL loaded in `initializeListener`:

- **RPC style:** root element QName must match operation input message; required parts must exist as child elements.
- **Document style:** validates against embedded XSD from WSDL via `Validator`.
- Validation failure → returns **null** stream (error logged); request does not dispatch.

---

# 4. Transaction attributes

**Registered:** `com.pilotfish.RequestPath`, `ServerName`, `ServerPort`, `RemoteAddr`, `RemoteHost`, `RequestURL`, `Protocol`, `Locale`.

**Runtime:** `com.pilotfish.{{Header}}`, `com.pilotfish.Content-Type`, `com.pilotfish.http.parameter.{{name}}`, `com.pilotfish.Synchronous`, `com.pilotfish.eip.modules.http.StoredHeaders`.

**Sync response:** `com.pilotfish.HTTPResponseCode`, `StoredHeaders` map.

---

# 5. Synchronous `%CODE` protocol

Outer wrapper detects body starting with `%CODE` (length ≥ 10): extracts 3-digit code at positions 6-9, sets servlet status, returns remainder as body. Inner sync path builds this when `HTTPResponseCode` attribute set.

---

# 6. Known quirks

1. **Async returns** `pf:default` bytes (not business payload).
2. **Auth password split** uses `[:\\s+]` regex — unusual delimiters accepted.
3. **Require SSL** uses HTTP 405 (not 403).
4. **Validation null return** may yield empty/error HTTP response depending on servlet layer.
5. **`setImmediateSave(true)`** on descriptor.

---

# 7. Worked example

Request path `/ingress/order`, Synchronous true, Timeout 120, HTTP Headers Content-Type `application/json`.

1. Client POSTs JSON body to `https://host/eip/http-post/ingress/order`.
2. Attributes include headers, RemoteAddr, body stream.
3. Route sets HTTPResponseCode=201 and JSON body.
4. Client receives 201 with route output.

{INHERITED}

---

# 8. Source index

| Topic | Path |
|-------|------|
| HttpPostListener | `com/pilotfish/eip/modules/http/HttpPostListener.java` |
| HttpPostServlet | `com/pilotfish/eip/modules/http/HttpPostServlet.java` |
| WSDLUtils | `com/pilotfish/eip/modules/http/wsdl/WSDLUtils.java` |

*Deep-dive documentation from WAR decompile — 26R1.11 — August 2026.*
""")

    # 4. HTTP Get
    write("PilotFish-HTTP-Get-Listener-Reference-26R1.11.md", front(
        "PilotFish HTTP Get Listener",
        "overview-http-get-listener",
        "Think of this as a **scheduled web page fetcher**. Unlike HTTP Post, this listener acts as an HTTP **client**: on each polling interval it GETs a URL you provide and starts a transaction with the response body.",
        [
            "**Polls** a full URL (including query parameters) on an interval.",
            "**Captures** response body and HTTP status as transaction input.",
            "**Maps** response headers to `com.pilotfish.GETResponseHeaders.*` attributes.",
            "**Supports** Basic auth, proxy, and SSL trust options.",
        ],
    ) + f"""
# Purpose

| Provenance | Value |
|------------|-------|
| WAR | `{WAR}` |
| Module JAR | `xcs-modules-http-1.0.3.jar` |
| Implementation class | `com.pilotfish.eip.modules.http.HttpGetListener` |
| Listener type string | `HTTP Get` |
| Help ID | `console.listener.get` |

---

# 1. High-level behavior

1. **`engageListener`:** schedules `doListening` at **Polling interval** (seconds); first run after 1 second.
2. Each poll: build Apache HttpClient GET to **Request path** URL.
3. Apply proxy, Basic auth (preemptive), SSL trust/hostname options.
4. Status 200-399 → copy entity body to cache → `dispatchListeners` with attributes.
5. Status ≥400 → `IOException` with error message built from response → `notifyListenersOnError`.

---

# 2. Configuration reference

| Label | Tag | Default | Tab | Notes |
|-------|-----|---------|-----|-------|
| Request path | `RequestPath` | `""` | Basic | Full URL to GET; required |
| Polling interval | `PollingInterval` | `10` | Basic | Seconds between polls |
| Use Basic Authentication | `USE_BASIC_AUTH` | false | Authentication | Shows user/pass/realm |
| Username | `UserName` | `""` | Authentication | Required when auth on |
| Password | `Password` | `""` | Authentication | Required when auth on |
| Authentication Realm | `REALM` | `""` | Authentication | Empty → `AuthScope.ANY_REALM` |
| Proxy Host | `Proxy` | `""` | Proxy | |
| Proxy Port | `ProxyPort` | `80` | Proxy | |
| Proxy User | `ProxyUser` | `""` | Proxy | NTCredentials when set |
| Proxy Password | `ProxyPassword` | `""` | Proxy | |
| URL Param Encoding | `UrlParamEncoding` | `UTF-8` | Encoding | For URIBuilder params |
| Error Response Encoding | `ErrorResponseEncoding` | `UTF-8` | Encoding | Error body serialization |
| Trust self-signed certs | `TrustSelfSignedCerts` | false | Advanced | TrustSelfSignedStrategy |
| Validate SSL Hostnames | `ValidateHostname` | true | Advanced | false → NoopHostnameVerifier |

---

# 3. Response header attributes

Each response header → `com.pilotfish.GETResponseHeaders.{{Name}}`. Duplicate header names get indexed: `com.pilotfish.GETResponseHeaders.1.{{Name}}`, etc.

Also sets `com.pilotfish.HTTPResponseCode` and registered `com.pilotfish.RequestPath`.

---

# 4. Known quirks

1. **Polling in seconds** (unlike EvalXML listeners using ms internally).
2. **Only 2xx-3xx succeed** — 404 throws error (no "handle bad response" option).
3. **Preemptive Basic auth** via `HttpUtils.PreemptiveAuthInterceptor`.
4. **SSLAuthUtil.adjustForBackwardsCompatibility** on `readConfiguration`.
5. **No synchronous HTTP response** — this is outbound-only; no servlet registration.

---

# 5. Operational recommendations

| Goal | Settings |
|------|----------|
| Internal HTTPS with self-signed | Trust self-signed certs true; validate hostname as needed |
| Authenticated API poll | USE_BASIC_AUTH + credentials |
| Corporate egress | Proxy Host/Port/User |
| High-frequency poll | Tune Polling interval + throttling (base listener) |

{INHERITED}

---

# 6. Source index

| Topic | Path |
|-------|------|
| HttpGetListener | `com/pilotfish/eip/modules/http/HttpGetListener.java` |
| HttpUtils | `com/pilotfish/eip/modules/http/HttpUtils.java` |

*Deep-dive documentation from WAR decompile — 26R1.11 — August 2026.*
""")

    # 5-8 abbreviated structure - full content
    _write_form_and_rest()


def _write_form_and_rest():
    write("PilotFish-HTTP-Form-POST-Listener-Reference-26R1.11.md", front(
        "PilotFish HTTP Form/POST Listener",
        "overview-http-form-post-listener",
        "Think of this as a **web form receiver**. Browsers or apps POST form fields (urlencoded or multipart) to your path; the listener converts them to XML and starts a route. It can wait and return an HTML or multipart response.",
        [
            "**Listens** at Servlet path + Request path (default servlet `/http-post`).",
            "**Converts** application/x-www-form-urlencoded bodies to XML via HTTPUtil.",
            "**Parses** multipart fields into `com.pilotfish.multipart.*` attributes when enabled.",
            "**Optional** synchronous wait (`Wait for response`) with multipart reply support.",
        ],
    ) + f"""
# Purpose

| Provenance | Value |
|------------|-------|
| WAR | `{WAR}` |
| Module JAR | `xcs-modules-http-1.0.3.jar` |
| Implementation class | `com.pilotfish.eip.modules.http.HttpFormListener` |
| Listener type string | `HTTP Form/POST` |
| Help ID | `console.listener.httpformpost` |

---

# 1. High-level behavior

1. **`startListening`:** full path = **Servlet path** + **Request path** (each normalized with `/`).
2. On POST: detect multipart via `ProcessMultipartBody` or Content-Type containing `boundary=`.
3. **Non-multipart:** read body → `HTTPUtil.convertPostToXML` → XML transaction stream (default `<XCSData />` shell).
4. **Multipart:** parse with Jakarta FileUpload; field bytes → `com.pilotfish.multipart.{{fieldName}}` attributes.
5. **Wait for response** true → sync dispatch with Timeout; can build multipart response from attributes prefixed `com.pilotfish.multipart.`.
6. Async → `POST Received` acknowledgment bytes.

**Effective URL:** `{{ServletPath}}{{RequestPath}}` e.g. `/http-post/default`.

---

# 2. Configuration reference

| Label | Tag | Default | Tab | Notes |
|-------|-----|---------|-----|-------|
| Request Path | `RequestPath` | `/default` | Basic | Appended to servlet path |
| Servlet path | `ServletPath` | `/http-post` | Advanced | HttpPostServlet prefix |
| Wait for response | `WaitResponse` | false | Basic | Sync mode |
| Timeout (Seconds) | `Timeout` | `120` | Basic | Sync wait |
| Process Multipart Body | `ProcessMultipartBody` | false | Advanced | Shows response/debug options |
| Respond with Multipart Body | `ResponseMultipartBody` | true | Advanced | Sync multipart reply |
| Keep Message Body | `DebugMultipartBody` | false | Advanced | Transaction body = raw multipart |
| WSDL file | `WsdlFile` | — | WSDL | |
| WSDL Content Type | `WsdlContentType` | `application/wsdl+xml` | WSDL | |

---

# 3. Multipart algorithms

- Temp directory: HttpSession `jakarta.servlet.context.tempdir` or `java.io.tmpdir`.
- **DebugMultipartBody:** stores attributes but transaction stream is raw request body (UTF-8).
- **Sync multipart response:** random GUID boundary; rebuilds form parts from response attributes matching `com.pilotfish.multipart.*`.
- **setResponseHeaders:** always sets `Content-Type: text/html` then merges StoredHeaders.

---

# 4. Transaction attributes

Registered HTTP metadata (RequestPath, ServerName, ServerPort, RemoteAddr, RemoteHost, RequestURL, Protocol, Locale).

Runtime: all request headers as `com.pilotfish.{{header}}`, `com.pilotfish.Synchronous`, multipart fields as `com.pilotfish.multipart.{{name}}`.

Sync: `com.pilotfish.HTTPResponseCode`, `com.pilotfish.SyncResponseError`, StoredHeaders.

---

# 5. Known quirks

1. **`isListening` flag never set true** in startListening (always false from field default).
2. **Fallback `postReceived(InputStream)`** uses hardcoded sync timeout **10** seconds (not configured Timeout).
3. **Error path** returns HTTP 500 with error message body.
4. **Invalid HTTPResponseCode** (non-numeric) throws EIPException in sync path.

{INHERITED}

---

# 6. Source index

| Topic | Path |
|-------|------|
| HttpFormListener | `com/pilotfish/eip/modules/http/HttpFormListener.java` |

*Deep-dive documentation from WAR decompile — 26R1.11 — August 2026.*
""")

    write("PilotFish-HTTP-Form-File-Post-Listener-Reference-26R1.11.md", front(
        "PilotFish HTTP Form File Post Listener",
        "overview-http-form-file-post-listener",
        "Think of this as a **file upload endpoint**. Clients POST multipart forms with file attachments; the listener Base64-encodes each file into an `<XCSData>` XML document and starts a transaction. Form field values become transaction attributes.",
        [
            "**Accepts** multipart POST with file and form field parts.",
            "**Builds** XML with `<File encoding=\"Base64\" number=\"N\" name=\"...\" fieldName=\"...\">` elements.",
            "**Inherits** HTTP Post sync/async, auth, SSL, and WSDL configuration.",
            "**Maps** non-file form fields to `com.pilotfish.{{fieldName}}` attributes.",
        ],
    ) + f"""
# Purpose

| Provenance | Value |
|------------|-------|
| WAR | `{WAR}` |
| Module JAR | `xcs-modules-http-1.0.3.jar` |
| Implementation class | `com.pilotfish.eip.modules.http.HttpPostAttachmentListener` |
| Extends | `HttpPostListener` |
| Listener type string | `HTTP Form File Post` |
| Help ID | `console.listener.HTTP_form_file_post` |

---

# 1. High-level behavior

1. Overrides **`postReceived(HttpPostEvent)`** entirely (does not use parent SSL/auth wrapper first — auth handled only if caller uses inherited path; **note:** this override bypasses parent event-level SSL/auth checks).
2. Parses multipart via Jakarta FileUpload.
3. **`buildTransactionAttributes`** + **`addFormFieldsToTransactionAttributes`** (form fields only).
4. **`buildXMLDocumentFromFiles`:** non-form items → File elements with Base64 content.
5. Async: `notifyListeners` → `pf:default`. Sync: `dispatchForSynchronousResponseTransactionData` with Timeout; applies HTTPResponseCode to servlet status.

**XML shape:**

```xml
<XCSData>
  <File encoding="Base64" number="1" name="upload.pdf" fieldName="document">...</File>
</XCSData>
```

---

# 2. Configuration reference

Inherits full **HttpPostListener** descriptor (Request path, Timeout, Synchronous, Require SSL, auth, WSDL, Additional Resources, etc.). No module-specific items beyond type/description.

---

# 3. Transaction attributes

Form fields: `com.pilotfish.{{fieldName}}`.

HTTP metadata same as HttpPostListener. Files are in transaction **data stream** as XML (not separate attributes).

---

# 4. Known quirks

1. **Overrides postReceived(event)** without duplicating parent's Require SSL / Basic auth checks in the override path — security relies on servlet container or upstream config.
2. **Sync timeout** returns literal `"Transaction Timeout"` bytes (no TimeoutHandlingMechanism branching in override).
3. **Legacy XMLSerializer** used for output (Apache `org.apache.xml.serialize.XMLSerializer`).
4. **File numbering** starts at 1; form-field items skipped in XML.

{INHERITED}

---

# 5. Source index

| Topic | Path |
|-------|------|
| HttpPostAttachmentListener | `com/pilotfish/eip/modules/http/HttpPostAttachmentListener.java` |
| HttpPostListener | `com/pilotfish/eip/modules/http/HttpPostListener.java` |

*Deep-dive documentation from WAR decompile — 26R1.11 — August 2026.*
""")

    write("PilotFish-HTTP-Generic-Post-Listener-Reference-26R1.11.md", front(
        "PilotFish HTTP Generic Post Listener",
        "overview-http-generic-post-listener",
        "Think of this as a **content-type-aware HTTP Post**. It accepts POST bodies of various MIME types, routes parsing through pluggable content handlers (XML by default, multipart/related when registered), and dispatches the normalized payload.",
        [
            "**Routes** request parsing by Content-Type via AbstractContentHandler.",
            "**Defaults** to XML handler when no specific handler matches.",
            "**Supports** synchronous response with handler-specific response formatting.",
            "**Shares** HTTP Post auth, SSL, WSDL, and resource options.",
        ],
    ) + f"""
# Purpose

| Provenance | Value |
|------------|-------|
| WAR | `{WAR}` |
| Module JAR | `xcs-modules-http-1.0.3.jar` |
| Implementation class | `com.pilotfish.eip.modules.http.HttpGenericPostListener` |
| Listener type string | `HTTP Generic Post` |
| Help ID | `console.listener.http_generic_post` |

**Related:** `AbstractContentHandler`, `XMLContentHandler`, `MultipartRelatedContentHandler`.

---

# 1. High-level behavior

1. Same servlet registration pattern as HttpPostListener (path, additional resources, WSDL init).
2. **`postReceived(data, event)`:** build attributes → create `TransactionData`.
3. **`AbstractContentHandler.handleRequest(request, transactionData)`** selects handler:
   - Match registered handler by Content-Type root
   - Else first handler where `acceptRequest` true
   - Else **XMLContentHandler** (Content-Type contains `XML`)
4. Handler populates `transactionData` data stream.
5. Async: `notifyListeners` with processed bytes. Sync: dispatch then **`AbstractContentHandler.handleResponse`**.

---

# 2. Configuration reference

Same table as **HTTP Post** (Request path, Timeout, Synchronous, Require SSL, Timeout handling, HTTP Headers, WSDL, auth, Additional Resources). **No** Validate At Listener Level option (unlike HttpPostListener).

---

# 3. Content handler registry

Static `loadedOperations` map populated at class load (`MultipartRelatedContentHandler.registerThis()`).

**XMLContentHandler:** copies request input stream to cache when Content-Type contains `XML`.

**getHeaderProperties:** parses Content-Type parameters (boundary, action, etc.).

---

# 4. Known quirks

1. **`postReceived(InputStream)` returns null** — only event-based entry supported.
2. **Basic auth invalid credentials** may send 401 without early return in some branches (differs from HttpPostListener).
3. **No WSDL validation** at listener level.
4. Sync timeout uses same three Timeout handling choices as HttpPostListener.

{INHERITED}

---

# 5. Source index

| Topic | Path |
|-------|------|
| HttpGenericPostListener | `com/pilotfish/eip/modules/http/HttpGenericPostListener.java` |
| AbstractContentHandler | `com/pilotfish/eip/modules/http/content/AbstractContentHandler.java` |
| XMLContentHandler | `com/pilotfish/eip/modules/http/content/handlers/XMLContentHandler.java` |

*Deep-dive documentation from WAR decompile — 26R1.11 — August 2026.*
""")

    write("PilotFish-Redis-Listener-Reference-26R1.11.md", front(
        "PilotFish Redis Listener",
        "overview-redis-listener",
        "Think of this as a **scheduled Redis command runner**. On each polling interval it reads a Redis-XML document, connects to your Redis server, executes the commands defined in the XML, and starts a transaction with the output.",
        [
            "**Polls** on interval and executes a Redis-XML input file.",
            "**Connects** to Redis host/port with optional password and SSL.",
            "**Validates** document against `redis_schema.xsd` when enabled.",
            "**Emits** one transaction per poll when evaluation produces output.",
        ],
    ) + f"""
# Purpose

| Provenance | Value |
|------------|-------|
| WAR | `{WAR}` |
| Module JAR | `xcs-modules-redis-1.0.2.jar` |
| Implementation class | `com.pilotfish.eip.modules.redis.RedisXmlListener` |
| Extends | `AbstractEvalXmlListener` |
| Listener type string | `Redis` |
| Description | `Parse the Redis XML and execute the commands against a Redis system.` |
| Schema | `com/pilotfish/eip/modules/redis/redis_schema.xsd` |

**Related:** `RedisModuleUtil`, `RedisXmlEvaluationBuilder`, `AbstractEvalXmlListener`.

---

# 1. High-level behavior

Same EvalXML polling lifecycle as API XL:

1. Schedule at **Polling Interval** (seconds × 1000 ms).
2. Load **Input File** → optional validate → **`evaluateXml`**.
3. Build `RedisXmlEvaluationBuilder`, configure via `RedisModuleUtil.configureBuilder`.
4. Execute Redis commands; copy result to cache; dispatch if `hasOutput`.

---

# 2. Configuration reference

{EVALXML_SHARED}

## Module-specific (RedisModuleUtil)

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| Redis Host | `RedisHost` | `""` | Required |
| Redis Port | `RedisPort` | `6379` | Required (stored as string, parsed int) |
| Database Number | `DatabaseNum` | `0` | Valid 0-15 per tooltip |
| Password | `RedisPassword` | `""` | Optional |
| Use SSL | `UseRedisSSL` | false | SSL connection |

---

# 3. Runtime algorithms

- **Port parsing:** `Integer.parseInt` on RedisPort string — invalid port throws on poll.
- **Evaluation logging** passed to builder from `EvaluationLogging` config.
- **Error message:** `"Error parsing and evaluating Redis-XML contents"` on failure.

---

# 4. Transaction attributes

No registered design-time attributes. Output stream contains Redis command results as XML/bytes from evaluator.

---

# 5. Known quirks

1. **Same silent skip** when no output produced (EvalXML pattern).
2. **Database number** UI says 0-15 (Redis default DB count); cluster deployments may differ.
3. **supportsValidation** and **supportsEvalLogging** both true.
4. No Help ID in decompiled class (console help may use type name).

---

# 6. Operational recommendations

| Goal | Settings |
|------|----------|
| Secure Redis | Use SSL + password |
| Debug commands | Evaluation Logging true (short-lived) |
| Strict documents | Validate XML + Cache Schema |
| Separate logical DBs | Database Number per listener |

{INHERITED}

---

# 7. Source index

| Topic | Path |
|-------|------|
| RedisXmlListener | `com/pilotfish/eip/modules/redis/RedisXmlListener.java` |
| RedisModuleUtil | `com/pilotfish/eip/modules/redis/RedisModuleUtil.java` |
| AbstractEvalXmlListener | `com/pilotfish/eip/evalxml/AbstractEvalXmlListener.java` |

*Deep-dive documentation from WAR decompile — 26R1.11 — August 2026.*
""")


if __name__ == "__main__":
    main()

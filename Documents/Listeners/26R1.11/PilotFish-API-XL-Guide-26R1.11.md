---
title: "PilotFish API XL Guide -- Deep Dive (26R1.11)"
author: "Derived from decompiled eip.war.hs.26R1.11 + httpxml-final.xsd"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

**API XL is PilotFish's XML dialect for calling HTTP APIs.** Instead of hard-coding a single HTTP Post transport, you hand the engine a playbook: set variables, call `GET`/`POST`/…, capture the response, branch on conditions, then **`<Output>`** the pieces you want as the route transaction. Listener, Processor, and Transport API XL modules all share the same EvalXML interpreter (`HttpXmlEvaluationBuilder`).

![At a glance (plain English)](../../_shared/overview-images/overview-api-xl.png){ width=95% }

- **Not** OpenAPI, curl scripts, or generic "any XML over HTTP" -- it is PilotFish EvalXML + HTTP method nodes.
- Scripts run **top to bottom** under `<Execution>` (with If/While/For/TryCatch).
- HTTP happens when a method node's **`<Request>`** ends; results live in variables via **`<Response as="…">`**.
- **`<Output>`** is what becomes the route payload -- calls alone do not emit a transaction body.

\newpage

# Purpose

This guide explains **how API XL documents work** in **`eip.war.hs.26R1.11`**: document shape, namespaces, configuration vs execution, HTTP method nodes, encodings/serializers, expressions, control flow, quirks, and patterns. Companion to:

- `PilotFish-API-XL-Listener-Reference-26R1.11.md`
- `PilotFish-API-XL-Transport-Reference-26R1.11.md`
- Processor type string **`API XL`** (`HttpXmlProcessor`) when documented

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-httpxml-1.0.1.jar` |
| Builder | `com.pilotfish.eip.modules.httpxml.HttpXmlEvaluationBuilder` |
| Schema | `com/pilotfish/eip/modules/httpxml/httpxml-final.xsd` |
| Namespaces | `http://www.pilotfishtechnology.com/schemas/apixl` (preferred), `…/httpxml` (legacy alias) |
| Root elements | `<APIXL>` (current), `<HttpXml>` (deprecated root class) |
| Engine | EvalXML (`XMLExecutionEvaluator` + registered HTTP nodes) |

> Derived from CFR decompile of the httpxml module, core EvalXML nodes, and the shipped `httpxml-final.xsd` annotations.

---

# 1. Mental model

```text
API XL document (Input File and/or transaction stream)
        |
        v
  optional schema validate (httpxml-final.xsd)
        |
        v
  HttpXmlEvaluationBuilder + XmlExecutionEvaluator
        |
        +-- Configuration: auth, certs, header groups, XPath NS
        +-- Execution: SetVariable / Condition / loops / GET|POST|…
        |       Request builds headers/query/body -> HttpClient.execute
        |       Response stores body (+ status) in variables
        |
        v
  <Output name="…"/>  --serializes-->  result XML stream
        |
        v
  Listener / Processor / Transport replaces or emits transaction body
```

**Key idea:** Method nodes talk to the network. **Only `<Output>` (and `hasOutput`) publish a route payload.** Empty Execution with no Output means the Listener often **skips dispatch** (DEBUG only).

---

# 2. Document root

Prefer the modern root and namespace:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<APIXL xmlns="http://www.pilotfishtechnology.com/schemas/apixl"
       version="1.0">
  <Configuration>
    <!-- optional: Authentications, Certificates, HeaderGroups, XPathNamespaces -->
  </Configuration>
  <Execution>
    <!-- control flow + HTTP methods + Output -->
  </Execution>
</APIXL>
```

| Piece | Role |
|-------|------|
| `@version` | Optional EvalXML implementation version (default `1.0`) |
| `<Configuration>` | Reusable auth, TLS stores, named header groups, XPath prefixes |
| `<Execution>` | Imperative script: variables, branches, loops, HTTP, output |

**Legacy:** class `HttpXml` is `@Deprecated` but the builder still registers it; namespace `…/schemas/httpxml` remains accepted (`HttpXmlEvaluationBuilder.NAMESPACES`). Prefer `<APIXL>` + `apixl` namespace for new playbooks.

---

# 3. Expressions (`ognl:` / `xpath:`)

From the schema appinfo (applies across attributes/`value` fields):

| Prefix | Variable syntax | Typical use |
|--------|-----------------|-------------|
| `ognl:` | `#varName` | Java/OGNL over EvalXML variable stack |
| `xpath:` | `$varName` | XPath against an XML variable (after `formatAs="xml"` etc.) |

Examples:

```xml
<SetVariable name="base" value="https://api.example.com"/>
<GET url="ognl:#base + '/v1/patients/' + #id">…</GET>
<Header name="Authorization" value="ognl:'Bearer ' + #token"/>
```

Without a prefix, values are treated as literals (still subject to module enhanced-resolution depending on context).

---

# 4. Configuration section

## 4.1 Authentications

Named basic-auth profiles referenced by method `@auth`:

```xml
<Authentications>
  <BasicAuthentication name="svc" username="user" password="secret"/>
</Authentications>
…
<POST url="https://…" auth="svc">…</POST>
```

## 4.2 Certificates

Named `<Certificate>` with `<KeyStore>` / `<TrustStore>` (`path`, optional `password`). Methods reference via `@cert`. Optional TLS `@protocol` on the method (`TLS`, `TLSv1.2`, … per schema `protocolTypes`). Host/cert validation flags: `@validateCert`, `@validateHost` (default validate).

## 4.3 HeaderGroups

Reusable header packs; Request uses `<HeaderGroupRef ref="name"/>`. Local `<Header>` overrides same-name group headers (local-first).

## 4.4 XPathNamespaces

Declare prefixes for `xpath:` expressions against XML responses.

---

# 5. HTTP methods

Supported method elements (all share `methodType`): **GET, POST, PUT, PATCH, DELETE, HEAD, OPTIONS, TRACE**.

### Method attributes

| Attribute | Required | Meaning |
|-----------|----------|---------|
| `url` | yes | Target URL (literals or expressions) |
| `auth` | no | Name of Configuration BasicAuthentication |
| `cert` | no | Name of Configuration Certificate |
| `paramEncoding` | no | Query param charset (default `UTF-8`) |
| `validateCert` / `validateHost` | no | TLS validation toggles |
| `rawURL` | no | If true, skip automatic URL encoding of the full URL |
| `protocol` | no | TLS protocol constant |

### Children

1. **`<Request>` (required)** -- build the call; **HTTP executes at Request end** (`Request.nodeEnd`).
2. **`<Response>` (optional)** -- map status/body into variables; **must follow a successful Request** for the same method.

### Request body builders

Under `<Body>` (entity-enclosing methods), exclusive choice:

| Child | Use |
|-------|-----|
| `<JSON>` / `<XML>` | Structured body helpers |
| `<Expression value="…"/>` | Raw string/stream body from expression text |
| `<FormUrlEncoded>` + `<FormParam>` | `application/x-www-form-urlencoded` |
| `<Multipart>` + `StringPart` / `FilePart` / `BinaryPart` | MIME multipart |
| `<Tokens>` + `<Token>` | Tokenized body construction |

Plus `<Headers>` / `<QueryParams>` as siblings under Request.

### Response attributes

| Attribute | Required | Meaning |
|-----------|----------|---------|
| `encoding` | yes | Expected body type: `string`, `xml`, `json`, `cache`, `stream`, `base64` |
| `as` | yes | Variable name for body / formatted value |
| `formatAs` | no | Convert before store; use `response` only here for full `ResponseType` container |
| `status` | no | Variable name for integer HTTP status |

**Important:** `encoding="response"` is **illegal** on Response; put `response` in **`formatAs`** instead (bytecode check in `Response.nodeStart`).

---

# 6. Encodings and serializers

Registered logical types (`contentTypeRestriction` + builder encoding map):

| Token | Meaning |
|-------|---------|
| `string` | Plain text |
| `xml` | DOM/XML |
| `json` | `org.json.JSONObject` (+ JSON converter 1.0/2.0 from module config) |
| `cache` | PilotFish `Cache` blob |
| `stream` | `InputStream` |
| `base64` | Base64 wrapper |
| `response` | Full response container (**formatAs only** on `<Response>`) |

HTTP module registers many serializers (response/json/cache/stream/DOM/base64). Wrong `encoding`/`formatAs` pairs fail at runtime when no serializer exists.

Module option **Normalize Response Stream** wraps the entity stream through `StreamNormalizer` before decode -- useful for mangled charset bytes.

---

# 7. Execution control flow (EvalXML core)

Available under `<Execution>` / nested scopes (schema `executionType`):

| Element | Role |
|---------|------|
| `SetVariable` | Put a value on the variable stack |
| `Condition` / `If` / `Else` | Branching |
| `Scope` | Nested variable scope |
| `Iterate` / `While` / `For` | Loops |
| `TryCatch` / `Try` / `Catch` / `Finally` | Structured errors |
| `ThrowException` | Fail fast with message |
| `Log` | TRACE…FATAL log lines (`message`, optional `exception` var) |
| `Output` | Emit route XML (required attribute `name`; optional `value`, `formatAs`) |
| HTTP methods | GET/POST/… as above |

**Output hierarchy:** nested `<Output>` elements build nested result XML; `name` becomes the element name. Textual `value` should pair with an appropriate `formatAs`.

---

# 8. Worked examples

## 8.1 Minimal GET + emit JSON field as XML

```xml
<APIXL xmlns="http://www.pilotfishtechnology.com/schemas/apixl">
  <Execution>
    <GET url="https://httpbin.org/get">
      <Request>
        <Headers>
          <Header name="Accept" value="application/json"/>
        </Headers>
      </Request>
      <Response encoding="json" formatAs="json" as="body" status="code"/>
    </GET>
    <Output name="HttpBin">
      <Output name="Status" value="ognl:#code" formatAs="string"/>
      <Output name="Url" value="ognl:#body.getString('url')" formatAs="string"/>
    </Output>
  </Execution>
</APIXL>
```

## 8.2 POST JSON body via Expression

```xml
<POST url="https://api.example.com/v1/orders">
  <Request>
    <Headers>
      <Header name="Content-Type" value="application/json"/>
    </Headers>
    <Body>
      <Expression value="ognl:#orderJsonString"/>
    </Body>
  </Request>
  <Response encoding="json" as="createResult" status="httpStatus"/>
</POST>
```

## 8.3 Handle 4xx without aborting the playbook

Module **Handle Bad Response** = true (Listener/Processor/Transport advanced option). Then non-2xx still populate `<Response>`; branch with `Condition` on `#httpStatus` instead of catching `EIPException("Received error response…")`.

---

# 9. Modules that run API XL

| Module | When the document is loaded | Typical role |
|--------|----------------------------|--------------|
| **API XL Listener** | Polled **Input File** | Scheduled outbound API fetch -> route |
| **API XL Processor** | Stream and/or Input File | Mid-route enrichment / multi-call |
| **API XL Transport** | Stream and/or Input File | Terminal outbound API submission |

Shared HTTP module options (via `HttpXmlModuleUtil`): **Timeout** (seconds), **Handle Bad Response**, **Normalize Response Stream**, **JSON Transformer** (`1.0`/`2.0`), **Use Proxy** + host/port/user/password, EvalXML validate/logging/cache settings.

Listener nuance: no `<Output>` / `hasOutput` false -> **no transaction emitted** that poll.

---

# 10. Quirks and traps

1. **Deprecated root** -- Prefer `<APIXL>`; `<HttpXml>` remains registered but legacy.
2. **Request order** -- Response without a prior Request for that method -> `HTTP Response is null…`.
3. **Default fail on 4xx/5xx** -- Unless Handle Bad Response, Request path throws after reading error body.
4. **`formatAs="response"` vs `encoding="response"`** -- Only `formatAs` accepts `response`.
5. **No Output, no payload** -- Especially important for Listener polling.
6. **JSON Transformer version** -- Module config chooses converter 1 vs 2; mismatches show up as parse/serialize errors, not XSD failures.
7. **Proxy / TLS** -- Corporate proxies and self-signed endpoints need proxy block and/or `validateCert`/`cert` profiles.
8. **rawURL** -- Disables automatic encoding; easy to break query strings if misused.
9. **Schema vs runtime** -- XSD may accept Body children that runtime still rejects if they disagree with encoding assumptions.
10. **Logging** -- Evaluation Logging can print URLs and bodies; disable in production noise/PII paths.

---

# 11. Operational recommendations

| Goal | Guidance |
|------|----------|
| New playbooks | `<APIXL>` + `apixl` NS + Validate XML against `httpxml-final.xsd` |
| Idempotent polls | Listener + Output only when useful data; avoid empty Outputs |
| APIs with business 4xx | Handle Bad Response + status variables + Condition |
| JSON APIs | `encoding="json"` + JSON Transformer 2.0 unless locked to 1.0 |
| Secrets | Prefer Configuration auth + eiConsole secret handling; avoid literals in shared files |
| Debugging | Evaluation Logging + `<Log>` nodes; then turn off |

---

# 12. Source index

| Topic | Path under `war-pipeline/decompiled/eip-26R1.11/` |
|-------|------|
| Builder / namespaces | `…/httpxml/HttpXmlEvaluationBuilder.java` |
| Listener / Transport / Processor | `…/httpxml/HttpXml{Listener,Transport,Processor}.java` |
| Request execute | `…/httpxml/nodes/Request.java` |
| Response decode | `…/httpxml/nodes/Response.java` |
| Output emit | `…/evalxml/node/core/Output.java` |
| Schema (extracted JAR) | `xcs-modules-httpxml-1.0.1.jar!/…/httpxml-final.xsd` |

---

# 13. See also

- `Documents/Listeners/26R1.11/PilotFish-API-XL-Listener-Reference-26R1.11.md`
- `Documents/Transports/26R1.11/PilotFish-API-XL-Transport-Reference-26R1.11.md`
- `Documents/Listeners/26R1.11/PilotFish-SQL-XML-Guide-26R1.11.md`
- `Documents/Processors/26R1.11/PilotFish-EDI-XML-Guide-26R1.11.md`
- `Documents/Listeners/26R1.11/PilotFish-CSV-XML-Guide-26R1.11.md`

---

*Guide derived from WAR decompile and httpxml-final.xsd -- API XL -- 26R1.11 -- August 2026.*

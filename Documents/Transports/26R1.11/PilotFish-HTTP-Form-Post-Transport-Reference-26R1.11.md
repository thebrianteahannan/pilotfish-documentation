---
title: "PilotFish HTTP Form Post Transport -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This transport expects an **XML description of a web form**, turns its fields into an **HTML form POST** (`application/x-www-form-urlencoded`), sends that to a URL, and stores the HTTP response body back on the transaction.

![At a glance (plain English)](../../_shared/overview-images/overview-http-form-post-transport.png){ width=95% }

- **Parses** the transaction body as XML (JDOM).
- **Optionally** reads `<Header>` and `<Form>` children for headers/parameters.
- **POSTs** form pairs (or falls back to configured HTTP headers table).
- **Follows** 3xx redirects similarly to HTTP Post.

\newpage

# Purpose

Deep dive into the **HTTP Form Post** transport in **`eip.war.hs.26R1.11`**: XML form model, Include Form Parameters / Include Header Information flags, certificate JVM properties, and response handling (subset of HTTP Post without Pass Through).

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-http-1.0.3.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.http.HttpFormPostTransport` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../HttpFormPostTransport.java` |
| Transport type string | `HTTP Form Post` |
| Description | `Sends data to a specified remote server/URL via an HTTP form POST request.` |
| Categories | (inherits HTTP module packaging) |

---

# 1. Conceptual model

```text
XML body (root)
  +- Header[@name,@value]...     [if Include Header Information]
  +- Form
       +- fieldElement (text)    [if Include Form Parameters]
        |
        v
 UrlEncodedFormEntity / configured headers
        |
        v
 Apache HttpClient POST -> response body cache
        |
        v
 optional Response Listener + setDataStream
```

If Include Form Parameters is false, code still parses XML but may send a POST **without** a form entity (headers only) -- partner may receive empty body.

---

# 2. High-level behavior

## 2.1 `sendData`

Overrides AbstractTransport: cache inbound stream with `copyAndClose`, `executeTransport`, complete/error with `"Error in HTTP Transport"`.

## 2.2 `executeTransport`

1. Optionally build SSLContext via local `reloadKeystore` (Certificate tab fields) + hostname verifier from SSLAuthUtil.
2. Read all bytes; parse XML with JDOM `SAXBuilder`.
3. **Headers**
   - If Include Header Information: for each `root/Header`, add `name`/`value` attributes as HTTP headers.
   - Else: HTTP Headers table + `StoredHeaders` attribute map.
4. **Form**: If Include Form Parameters: find `root/Form`, for each child add `BasicNameValuePair(childName, childText)`, set `UrlEncodedFormEntity`.
5. Debug-log entire payload as string.
6. Proxy / Basic auth (same AuthScope style as HTTP Post; **no** preemptive auth flag).
7. Execute; on `resultIsError` throw IOException with error message.
8. On 3xx with Location: reconnect POST original **raw XML bytes** as InputStreamEntity (not re-encoded form).
9. Copy response entity to cache; finally close input / release connection.
10. Trigger Response Listener if named; set data stream from cache (listener failures only ERROR-logged, may not fail transport).

### Expected XML shape (when includes enabled)

```xml
<root>
  <Header name="X-Custom" value="1"/>
  <Form>
    <customerId>123</customerId>
    <amount>10.00</amount>
  </Form>
</root>
```

---

# 3. Configuration reference

## 3.1 Module-specific options

| UI label | Tag | Type | Default | Tab | Required | Nuances |
|----------|-----|------|---------|-----|----------|---------|
| Target URL | `TargetURL` | String | `""` | Basic | Yes | |
| Include Form Parameters | `IncludeParams` | Boolean | false | Basic | No | Read Form children |
| Include Header Information | `IncludeHeaders` | Boolean | false | Basic | No | Read Header children |
| User Name | `UserName` | String | `""` | Credentials | No | |
| Auth Host | `AUTH_HOST_TAG` | String | `""` | Credentials | No | |
| Auth Post | `AUTH_PORT_TAG` | String | `""` | Credentials | No | Label typo **Post** (means Port) |
| Password | `Password` | Password | `""` | Credentials | No | |
| Response Listener | `ResponseListener` | Listener | `""` | Advanced | No | |
| Response Code Handling | `ResponseCodeHandling` | Choice | Default | Advanced | No | Default / Error Only... / Succeed Only... (**no Pass Through**) |
| Response Codes | `ResponseCodeList` | String | `""` | Advanced | No | Depends on listed modes |
| Form Element | `FormElement` | String | `""` | Advanced | No | Present in UI; **not referenced** in executeTransport body |
| HTTP Headers | `HTTPHeaders` | Table | Content-Type text/xml... | Advanced | No | Used when Include Headers false |
| Use Proxy | `useProxy` | Boolean | false | Proxy | No | |
| Proxy Host | `proxyHost` | String | `127.0.0.1` | Proxy | No | Via empty TransactionData |
| Proxy Port | `ProxyPort` | Integer | `8080` | Proxy | No | |
| Proxy Authentication Username | `proxyUsername` | String | `""` | Proxy | No | |
| Proxy Authentication Password | `ProxyPassword` | String | `""` | Proxy | No | |
| Key File | `KeyStoreFilePath` | File | `""` | Certificate | No | Also sets `javax.net.ssl.*` when `initKeyStoreParameters` used |
| Key Type | `KeyStoreFileType` | String | `""` | Certificate | No | `NONE` short-circuits init props |
| Key Password | `KeyStoreFilePassword` | Password | `""` | Certificate | No | |
| TrustStore | `TrustStoreFilePath` | File | `""` | Certificate | No | |
| TrustStorePassword | `TrustStoreFilePassword` | Password | `""` | Certificate | No | |
| URL Param Encoding | `UrlParamEncoding` | String | `UTF-8` | Encoding | Yes | |
| Error Response Encoding | `ErrorResponseEncoding` | String | `UTF-8` | Encoding | Yes | |

`reloadKeystore` also references `TrustStoreFileType` though not on this descriptor -- relies on defaults/legacy XML.

## 3.2 Inherited AbstractTransport

Default execute unused; custom sendData. `supportsBatchSynchronization=false`. Parent RoutingTarget accessors only.

---

# 4. Transaction attributes

## 4.1 Written

| Attribute | When |
|-----------|------|
| `com.pilotfish.HTTPPostRedirectResponseCode` | After redirect handling |

Primary status is logged, not always written as `HTTPResponseCode` (unlike HTTP Post).

## 4.2 Consumed

| Attribute | Usage |
|-----------|-------|
| `com.pilotfish.eip.modules.http.StoredHeaders` | Map of extra request headers when Include Headers false |

---

# 5. Worked example

Include Form Parameters true, Include Header Information true, Target URL partner form endpoint. Body:

```xml
<Request>
  <Header name="Accept" value="text/html"/>
  <Form>
    <user>jdoe</user>
    <action>submit</action>
  </Form>
</Request>
```

POST body becomes `user=jdoe&action=submit` (URL-encoded). Response HTML/XML becomes new stream.

---

# 6. Known quirks and caveats

1. **Form Element unused** at runtime despite Advanced option.
2. **Auth Port labeled "Auth Post"**.
3. **Redirect drops form encoding** -- resends original XML bytes.
4. **JVM SSL system properties** method `initKeyStoreParameters` / `setProxy` exist with broken property names (`proxyUser ` spaces) and appear **unused** by execute path (execute uses HttpClient SSLContext/RequestConfig instead).
5. **Must be valid XML** even if you only want configured headers -- parse always runs.
6. **Listener errors swallowed** after successful HTTP (ERROR log only).
7. **No Pass Through** response mode.

---

# 7. Operational recommendations

| Goal | Guidance |
|------|----------|
| Classic HTML forms | Enable both Include flags; design XML schema for Header/Form |
| Header-table-only | Include Headers false; supply HTTP Headers table |
| HTTPS mutual TLS | Prefer Certificate tab Key/Trust files that `reloadKeystore` loads |
| Prefer HTTP Post | Use HTTP Post when you need Pass Through, sync keys, or raw bodies |

---

# 8. Source index (this WAR)

| Topic | Path under `war-pipeline/decompiled/eip-26R1.11/` |
|-------|---------------------------------------------------|
| HTTP Form Post | `com/pilotfish/eip/modules/http/HttpFormPostTransport.java` |
| SSL util (hostname) | `com/pilotfish/eip/modules/http/SSLAuthUtil.java` |
| Abstract transport | `com/pilotfish/eip/extend/AbstractTransport.java` |
| Module JAR | `war-pipeline/jars/eip-26R1.11/xcs-modules-http-1.0.3.jar` |

---

# 9. Pipeline provenance

```text
PilotFish WARs/eip.war.hs.26R1.11
  -> xcs-modules-http-1.0.3.jar
  -> CFR decompile
  -> Documents/Transports/26R1.11/PilotFish-HTTP-Form-Post-Transport-Reference-26R1.11.(md|pdf)
```

*Deep-dive documentation from WAR decompile -- HTTP Form Post Transport -- 26R1.11 -- August 2026.*

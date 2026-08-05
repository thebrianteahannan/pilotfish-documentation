---
title: "AS2 Listener -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This listener **receives AS2 EDI payloads over HTTP POST** at a configured path on the eiPlatform server. It decrypts and verifies incoming MIME messages using your keystore and partner certificate, exposes AS2 headers as transaction attributes, and returns an MDN message ID to the sender. It registers on the shared HttpPostServlet.

![At a glance (plain English)](../../_shared/overview-images/overview-as2-listener.png){ width=95% }

- **HTTP POST endpoint** at **Request Path** (leading `/` added if missing).
- **Decrypt** with private key from keystore; **verify signature** with partner cert (optional).
- **Decompress** zlib-compressed SMIME when present.
- **Optional Require SSL** rejects non-HTTPS with HTTP 405.

\newpage

# Purpose

Deep dive into **AS2** listener: HttpPostServlet integration, crypto pipeline, headers/MDN handling, and synchronous HTTP response headers.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-as2-1.0.2.jar` |
| Core JAR | `xcs-core-1.2.6.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.as2.As2Listener` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../As2Listener.java` |
| Listener type string | `AS2` |
| Description | `Listen for AS2 messages received via HTTP Post at the specified URL` |


---

# 1. High-level behavior

1. **Registration:** `ServletDependencyRegistry` ties listener to `HttpPostServlet`.
2. **POST at Request Path:** copy HTTP headers to attributes (`com.pilotfish.as2.header.*`).
3. **Require SSL:** if enabled and request not secure -> HTTP 405.
4. **Load keystore** -> private key + cert for decryption alias.
5. **Optional partner cert** for signature verification when **Verify Signature** enabled.
6. **Parse MIME body**; build AS2Message/MDN; decrypt, verify, decompress as needed.
7. **notifyListeners** with payload bytes; return MDN message ID string as POST response body.
8. **Synchronous mode:** merge configured HTTP response headers + route-provided headers via `setResponseHeaders`.

```text
HttpPostServlet -> postReceived(event)
  [RequireSSL?] reject plain HTTP
  load keys/certs -> MimeBodyPart
  decrypt -> verify -> decompress
  notifyListeners(payload)
  return MDN message ID stream
```

---

# 2. Configuration reference

## 2.1 Basic

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| Request Path | `RequestPath` | `""` | HTTP path (required); `/` prepended if omitted |

## 2.2 Advanced

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| Require SSL | `RequireSSL` | false | Rejects non-HTTPS |

## 2.3 Keystore

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| KeyStore Path | `KeyStoreFilePath` | `""` | Certificate keystore file |
| KeyStore Type | `KeyStoreFileType` | *(first SSL type)* | JKS/PKCS12 etc. |
| KeyStore Password | `KeyStoreFilePassword` | `""` | |
| Decryption Key Alias | `PrivateKeyAlias` | `""` | Private key for decrypt |
| Decryption Key Password | `PrivateKeyPassword` | `""` | Defaults to keystore password when empty |

## 2.4 Signature

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| Verify Signature | `Signature` | false | |
| Signature Certificate | `PublicKeyFile` | `""` | Partner signing cert (when verify enabled) |

## 2.5 Inherited synchronous HTTP options

From base configuration when **Synchronous** enabled: HTTP response headers table (`HTTPHeaders`) and route-driven response header ThreadLocal.

---

# 3. Runtime algorithms

### Crypto pipeline order

1. Build MimeBodyPart from raw POST body + Internet headers.
2. If encrypted and keystore configured -> decrypt with private key.
3. If signed and partner cert configured -> verify signature.
4. If content type is compressed -> SMIME decompress via BouncyCastle ZlibExpander.

### MDN response

Generates MDN message ID via `AS2MessageMDN.generateMessageID()`; stored on attribute keyed by MDN tab name; returned as StringInputStream response to servlet.

### Partnership placeholders

AS2-To / AS2-From headers populate placeholder partnership on AS2Message.

---

# 4. Transaction attributes

| Attribute | Meaning |
|-----------|---------|
| `com.pilotfish.as2.header.{HeaderName}` | Each incoming HTTP header |
| `com.pilotfish.as2.header.{MDN}` | Generated MDN message ID (key uses ConfigurationTab.MDN constant) |

---

# 5. Worked example

Request Path `as2/inbound`, Require SSL true, Verify Signature true:

Partner POSTs encrypted/signed payload to `https://host/as2/inbound`. Listener decrypts with **PrivateKeyAlias**, verifies with **Signature Certificate**, dispatches EDI payload to route, returns MDN ID in HTTP response body.

---

# 6. Known quirks

1. **`postReceived(InputStream)` returns null** -- only HttpPostEvent overload processes AS2.
2. **requestAsyncMDN** flag hard-coded false in decompile.
3. Compressed path duplicates header enumeration into attrs twice.
4. Empty private key password falls back to keystore password.
5. Missing keystore still attempts parse; decrypt skipped when not encrypted.
6. Uses Helger as2lib + BouncyCastle SMIME utilities.

---

# 7. Operational recommendations

| Goal | Settings |
|------|----------|
| Production B2B | Require SSL + Verify Signature + partner cert |
| Encrypted-only partners | Keystore with decryption alias |
| Sync MDN/custom HTTP | Synchronous listener + HTTP Headers table |
| Debug partner issues | Log `com.pilotfish.as2.header.*` attributes |

---

# 8. Inherited AbstractListener options

Same base set as other listeners: Initialize on trigger only (`IS_TRIGGERABLE_LISTENER`), CLI (`CLIAllowed`), Restart on error, FIFO queue, throttling (None/Timed/Concurrent), inactivity monitor, scheduling tabs. See Directory Listener reference for dependency details.

---

# 9. Source index

| Topic | Path |
|-------|------|
| As2Listener | `com/pilotfish/eip/modules/as2/As2Listener.java` |
| As2Constants | `com/pilotfish/eip/modules/as2/As2Constants.java` |
| HttpPostServlet | `com/pilotfish/eip/modules/http/HttpPostServlet.java` |

*Deep-dive documentation from WAR decompile -- 26R1.11 -- August 2026.*

---
title: "PilotFish AS2 Transport -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This is the **secure EDI mailbox sender**. It wraps the transaction body as an **AS2** message, optionally signs / encrypts / compresses it, POSTs it to your trading partner's AS2 URL, and stores the **MDN** (or a success note) back in the transaction stream.

![At a glance (plain English)](../../_shared/overview-images/overview-as2-transport.png){ width=95% }

- **Sends** the current payload as an AS2 client request (text/plain content type).
- **Applies** partnership crypto settings from keystore + receiver certificate.
- **Supports** synchronous or asynchronous MDN.
- **Optionally** routes through an HTTP proxy.

\newpage

# Purpose

Deep dive into the **AS2** transport in **`eip.war.hs.26R1.11`**: helger AS2 client settings, crypto/MDN options, SSL keystore fields, and `executeTransport` response handling.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-as2-1.0.2.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.as2.As2Transport` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../As2Transport.java` |
| Transport type string | `AS2` |
| Description | `Transport for sending AS2 messages` |
| Categories | WEB, SPECIAL_PROTOCOL, EDI, ENCRYPTION, HTTP |
| Client library | helger AS2 (`AS2Client`, `AS2ClientSettings`) |

---

# 1. Conceptual model

```text
TransactionData.dataStream
        |
        v
 Build AS2ClientSettings
   (keystore, sender/receiver, cert, crypto, MDN, timeouts)
        |
        v
 AS2ClientRequest(subject) + setData(stream, charset)
        |
        v
 sendSynchronous(settings, request) [optional HTTP proxy]
        |
        v
 MDN text/data -> new data stream
   OR placeholder success text when async MDN
```

---

# 2. High-level behavior (`executeTransport`)

1. Read partnership, keystore path/type/password, sender/receiver IDs and aliases, receiver URL, receiver cert file, encoding, subject, MDN method/URL, proxy flag.
2. If Use Proxy: build `java.net.Proxy` HTTP to host:port (credentials fields exist but proxy auth is **not** applied on the `Proxy` object in this method).
3. Load keystore bytes; `setKeyStore(EKeyStoreType, bytes, password)`.
4. `setSenderData` / `setReceiverData`; load X.509 receiver cert from file; `setReceiverCertificate`.
5. `checkSigningAndEncryption` -- map UI strings to helger enums; `setEncryptAndSign`.
6. Optional ZLIB compress (`compressionRequired`).
7. Retry count; connect + response timeouts = `timeoutLength` seconds as milliseconds via `Timeout.ofMilliseconds`.
8. If MDN method Asynchronous: require non-empty Async MDN URL or throw.
9. Build request: subject, data stream with charset, content-type `text/plain`.
10. `new AS2Client().setHttpProxy(proxy).sendSynchronous(...)`.
11. If response has exception -> wrap EIPException.
12. If MDN present: put MDN text bytes or MDN data stream onto transaction; else set ASCII success note referencing async URL.
13. Other errors -> `EIPException("Error creating AS2 Response", ...)`.

`AbstractTransport.sendData` wraps with required-data check and complete/error states.

---

# 3. Configuration reference

## 3.1 Sender / receiver / partnership

| UI label | Tag | Type | Default | Tab | Required | Nuances |
|----------|-----|------|---------|-----|----------|---------|
| Message Subject | `MessageSubject` | String | `PilotFish AS2 Transport Message` | Sender | Yes | Informational AS2 subject |
| Sender ID | `senderId` | String | `""` | Sender | Yes | AS2-From style ID |
| Sender Email | `senderEmail` | String | `""` | Sender | Yes | Used when MDN requires sender email |
| Sender Key Alias | `senderKeyAlias` | String | `""` | Sender | Yes | Alias inside keystore |
| Receiver ID | `receiverId` | String | `""` | Receiver | Yes | Partner ID |
| Receiver URL | `receiverUrl` | String | `""` | Receiver | Yes | Partner AS2 URL |
| Receiver Key Alias | `receiverKeyAlias` | String | `""` | Receiver | Yes | Partner key alias in local KS |
| Receiver Certificate File | `receiverCertPath` | File | `""` | Receiver | No* | **Loaded always** in execute -- practically required |
| Partnership Name | `partnershipName` | String | `""` | Basic | Yes | Partnership identifier |

\* UI marks not required; runtime always `FileInputStream`s the path.

## 3.2 Crypto / transport options

| UI label | Tag | Type | Default | Tab | Required | Nuances |
|----------|-----|------|---------|-----|----------|---------|
| Encryption Algorithm | `encryptionType` | Choice | None (index 0) | Basic | No | None, 3DES, CAST5, IDEA, RC2 |
| Signing Algorithm | `signingType` | Choice | None | Basic | No | None, MD5, SHA-1, SHA-224/256/384/512 |
| Compress Message | `compressionRequired` | Boolean | false | Basic | No | ZLIB via helger |
| Timeout Length | `timeoutLength` | Integer | `60` | Basic | No | Seconds for connect **and** response |
| Retry Count | `retryCount` | Integer | `0` | Basic | No | Client retries |
| Encoding Type | `EncodingType` | String | `UTF-8` | Advanced | No | Charset for request data and MDN text bytes |
| MDN Response Method | `MDNResponseMethod` | Choice | Synchronous | MDN | No | Synchronous / Asynchronous |
| Asynchronous MDN URL | `AsyncMDNUrl` | String | `""` | MDN | Yes* | Required when Asynchronous |

Encryption/signing: values lowercased then `ECryptoAlgorithm*.getFromIDOrNull` -- **"None" becomes null** (no alg).

## 3.3 Proxy

| UI label | Tag | Type | Default | Tab | Required | Nuances |
|----------|-----|------|---------|-----|----------|---------|
| Use Proxy | `useProxy` | Boolean | false | Proxy | No | Gates host/port fields |
| Proxy Host | `proxyHost` | String | `127.0.0.1` | Proxy | No | |
| Proxy Port | `proxyPort` | Integer | `8080` | Proxy | No | |
| Proxy Authentication Username | `proxyUsername` | String | `""` | Proxy | No | **Not applied** in executeTransport proxy build |
| Proxy Authentication Password | `proxyPassword` | String | `""` | Proxy | No | Same -- collected but unused for `java.net.Proxy` |

## 3.4 SSL / KeyStore (`SSLAuthUtil.getSSLConfigItems`, Advanced SSL flags excluded)

AS2 passes `excludedSslTabs = [ADVANCED]`, so Advanced SSL toggles (trust self-signed, hostname validate, specify TLS) are **omitted**. Keystore/Truststore tabs remain:

| UI label | Tag | Type | Default | Tab | Nuances |
|----------|-----|------|---------|-----|---------|
| KeyStore Path | `KeyStoreFilePath` | File | `""` | Keystore | Loaded as bytes for AS2 client |
| KeyStore Type | `KeyStoreFileType` | Choice | PKCS12 (index 0) | Keystore | PKCS12, JKS, JCEKS (`EKeyStoreType`) |
| KeyStore Password | `KeyStoreFilePassword` | Password | `""` | Keystore | |
| Use KeyStore Attribute | `UseCertificateAttribute` | Boolean | false | Keystore | SSL util option; AS2 path uses file stream primarily |
| KeyStore Attribute | `CertificateAttribute` | String | `""` | Keystore | When Use Attribute true |
| TrustStore Source | `TrustStoreSource` | Choice | JVM | Truststore | JVM / OS / TrustStore File / Transaction Attribute |
| TrustStore Type/Password/File/Attribute | `TrustStoreFileType` etc. | ... | ... | Truststore | Standard SSLAuthUtil dependents |

Note: AS2 client crypto primarily uses **KeyStorePath** + **receiverCertPath**; TrustStore settings from SSLAuthUtil still appear on the descriptor for HTTPS/proxy integration consistency but MDN/server TLS trust follows helger/client stack.

## 3.5 Inherited AbstractTransport

Standard `sendData` -> `checkRequiredData` -> `executeTransport` -> complete; `supportsBatchSynchronization=false`.

---

# 4. Transaction attributes

No AS2-specific attributes written by this transport class. Constants define header prefix `com.pilotfish.as2.header.` for related AS2 listener processing; transport replaces **data stream** with MDN or success text.

---

# 5. Worked example -- sync MDN

1. Configure Sender ID / Receiver ID / Receiver URL / partnership name.
2. KeyStore PKCS12 with sender private key alias; Receiver Certificate File = partner cert.
3. Signing SHA-256, Encryption 3DES, Compress true, Timeout 60, MDN Synchronous.
4. Transaction body = EDI payload.
5. On success, stream becomes MDN text; on helger exception, transport fails.

---

# 6. Known quirks and caveats

1. **Receiver cert always opened** even if UI allows empty.
2. **Content-Type fixed** to `text/plain` regardless of EDI payload type.
3. **Proxy credentials unused** for `java.net.Proxy`.
4. **Async path without MDN** writes success string mentioning async URL (placeholder).
5. **Encryption list uses older alg names** (3DES, IDEA, RC2) -- confirm partner support.
6. **Timeout applied twice** (connect + response) with same seconds value.

---

# 7. Operational recommendations

| Goal | Guidance |
|------|----------|
| Partner onboarding | Exchange certs; validate sync MDN before enabling async |
| Crypto | Prefer SHA-256 + modern partner options; avoid MD5 when possible |
| Ops | Alert on transport exceptions; log MDN body for non-repudiation archives |
| Proxy | Prefer network proxy without auth, or ensure product updates apply credentials |

---

# 8. Source index (this WAR)

| Topic | Path under `war-pipeline/decompiled/eip-26R1.11/` |
|-------|---------------------------------------------------|
| AS2 transport | `com/pilotfish/eip/modules/as2/As2Transport.java` |
| AS2 constants | `com/pilotfish/eip/modules/as2/As2Constants.java` |
| SSL config | `com/pilotfish/eip/modules/http/SSLAuthUtil.java` |
| Abstract transport | `com/pilotfish/eip/extend/AbstractTransport.java` |
| Module JAR | `war-pipeline/jars/eip-26R1.11/xcs-modules-as2-1.0.2.jar` |

---

# 9. Pipeline provenance

```text
PilotFish WARs/eip.war.hs.26R1.11
  -> xcs-modules-as2-1.0.2.jar
  -> CFR decompile
  -> Documents/Transports/26R1.11/PilotFish-AS2-Transport-Reference-26R1.11.(md|pdf)
```

*Deep-dive documentation from WAR decompile -- AS2 Transport -- 26R1.11 -- August 2026.*

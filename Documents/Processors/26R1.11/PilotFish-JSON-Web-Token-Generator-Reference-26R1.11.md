---
title: "PilotFish JSON Web Token Generator Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **creates and signs a JSON Web Token (JWT)** using configurable claims and a choice of RSASSA, HMAC, or ECDSA signature algorithms. The token can be written to the data stream or stored in a transaction attribute.

![At a glance (plain English)](../../_shared/overview-images/overview-jwt-generator.png){ width=95% }

- **Builds** a JWT with issuer, subject, audience, expiration, and custom claims.
- **Signs** with HMAC-SHA256, RSA-SHA256, or ECDSA-P256.
- **Outputs** the serialized token to the data stream or a named attribute.

\newpage

# Purpose

Deep dive into **JSON Web Token Generator** (`JWTGeneratorProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-oauth2-1.0.2.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.oauth2.JWTGeneratorProcessor` |
| Type string | `JSON Web Token Generator` |

---

# 1. High-level behavior (`processData`)

1. Build `JWTClaimsSet`: subject, issuer, issueTime (now), optional expiration, audience (comma-split), custom claims from table, jwtID (custom or UUID).
2. Select algorithm family:
   - **HMAC** -> `HS256` with `MACSigner(secret)`.
   - **RSASSA** -> `RS256` with `RSASSASigner(privateKey)` from KeyStore.
   - **ECDSA** -> `ES256` with `ECDSASigner(privateKey, P-256)` from KeyStore.
3. Create `SignedJWT(header, claims)` and `sign(signer)`.
4. Serialize token string.
5. If output = **Data Stream** -> `data.setDataStream(token)`.
6. If output = **Attribute** -> `data.getAttributes().setAttribute(attrName, token)`.

---

# 2. Configuration reference

## 2.1 Output As

| Property | Value |
|----------|-------|
| **Tag** | `OutputAs` |
| **Choices** | `Data Stream`, `Attribute` |
| **Default** | `Data Stream` |

## 2.2 Output Attribute Name

| **Tag** | `OutputAttr` | **Visible when** | Output As = Attribute |

## 2.3 Claims tab

| Tag | Label | Default | Notes |
|-----|-------|---------|-------|
| `Expiration` | Expires In | 300 (seconds) | 0 = no expiration |
| `TokenId` | Custom Token ID | empty | GUID if blank |
| `Issuer` | Issuer Claim | empty | |
| `Subject` | Subject Claim | empty | |
| `Audience` | Audience Claim | empty | Comma-separated list |
| `OtherClaims` | Other Claims | empty | Name/Value table |

## 2.4 Signature tab

| Tag | Label | Default | Notes |
|-----|-------|---------|-------|
| `SignatureAlgorithm` | Algorithm Family | `RSASSA` | RSASSA, HMAC, ECDSA |
| `HmacSecret` | HMAC Secret | empty | Visible for HMAC |
| `KeyStorePath` | KeyStore File | empty | Visible for RSA/EC |
| `KeyStoreType` | KeyStore Type | empty | e.g. JKS, PKCS12 |
| `KeyStorePass` | KeyStore Password | empty | |
| `KeyAlias` | Key Alias | empty | |
| `CacheKeyStore` | Cache KeyStore | `false` | |

## 2.5 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 3. Transaction attributes

| Attribute key | Direction | Notes |
|---------------|-----------|-------|
| (configured name) | Write | Only when Output As = Attribute |

---

# 4. Known quirks and caveats

1. **Fixed algorithms** -- always HS256, RS256, or ES256; no 384/512 variants exposed.
2. **KeyStore cached globally** -- `CacheKeyStore` uses a volatile field with synchronized block; safe for concurrent routes.
3. **Audience splitting** -- commas in audience values are not escaped; each comma creates a separate audience entry.
4. **Expiration in seconds** -- the `TimeConfigurationItem` stores seconds; converted to millis internally.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Service-to-service auth | Output to attribute, set in HTTP Authorization header downstream |
| Short-lived tokens | Use 60-300s expiration |
| Key rotation | Disable CacheKeyStore; update KeyStore file on disk |

---

# 6. Source index

| Topic | Path |
|-------|------|
| JWT Generator processor | `com/pilotfish/eip/modules/oauth2/JWTGeneratorProcessor.java` |
| Module JAR | `xcs-modules-oauth2-1.0.2.jar` |

*Deep-dive -- JSON Web Token Generator Processor -- 26R1.11 -- August 2026.*

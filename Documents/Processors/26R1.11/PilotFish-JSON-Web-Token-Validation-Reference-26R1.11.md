---
title: "PilotFish JSON Web Token Validation Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **validates an incoming JWT** -- checking its cryptographic signature and expiration -- and either allows the transaction to continue or rejects it with an HTTP 401 status. All token claims are extracted into transaction attributes for downstream use.

![At a glance (plain English)](../../_shared/overview-images/overview-jwt-validation.png){ width=95% }

- **Extracts** the Bearer token from headers or a configured source.
- **Verifies** the signature using RSASSA, HMAC, or ECDSA keys.
- **Checks** token expiration against current time.
- **Sets** authorization attributes and `com.pilotfish.HTTPResponseCode` on failure.

\newpage

# Purpose

Deep dive into **JSON Web Token Validation** (`OAuth2JWTValidationProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-oauth2-1.0.2.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.oauth2.OAuth2JWTValidationProcessor` |
| Base class | `AbstractOAuth2TokenValidationProcessor` |
| Delegate | `JWTValidationModule` |
| Type string | `JSON Web Token Validation` |
| Categories | `WEB`, `HTTP` |

---

# 1. High-level behavior

1. `AbstractOAuth2TokenValidationProcessor.processData`:
   - Set `com.pilotfish.security.performedAuth = true`.
   - Call `doSecurityCheck(data)` (delegated to `JWTValidationModule`).
   - On internal error: set `HTTPResponseCode = "500"`, `WWW-Authenticate: Bearer error="invalid_request"`.
   - On rejection: set `HTTPResponseCode = "401"`, `WWW-Authenticate: Bearer error="invalid_token"`.
   - If `ThrowException` = true, throw `EIPException` on rejection.
2. `JWTValidationModule.doSecurityCheck`:
   - Extract token via `AuthCheckUtil.getToken(...)`.
   - If missing -> return unauthorized with `jwt.status = Missing`.
   - Parse `SignedJWT`; extract all claims into `com.pilotfish.security.token.*` attributes.
   - Validate signature (RSASSA/HMAC/ECDSA); on failure -> `jwt.status = Invalid Signature`.
   - Validate expiration via Joda `LocalDateTime`; on failure -> `jwt.status = Expired`.
   - On success -> `jwt.status = Valid`.

---

# 2. Configuration reference

## 2.1 Throw Exception on Rejection

| Property | Value |
|----------|-------|
| **Tag** | `ThrowException` |
| **Type** | Boolean |
| **Default** | `true` |

## 2.2 Token Signature Validation tab

| Tag | Label | Default | Notes |
|-----|-------|---------|-------|
| `SignatureAlgorithm` | Algorithm Family | `RSASSA` | RSASSA, HMAC, ECDSA |
| `HmacSecret` | HMAC Secret | empty | Visible for HMAC |
| `KeyStorePath` | KeyStore File | empty | Visible for RSA/EC |
| `KeyStoreType` | KeyStore Type | empty | |
| `KeyStorePass` | KeyStore Password | empty | |
| `KeyAlias` | Key Alias | empty | |
| `CacheKeyStore` | Cache KeyStore | `false` | |

## 2.3 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 3. Transaction attributes

| Attribute key | Type | Notes |
|---------------|------|-------|
| `com.pilotfish.security.performedAuth` | Boolean | Always `true` |
| `com.pilotfish.security.isAuthorized` | Boolean | Result |
| `com.pilotfish.security.jwt.status` | String | Missing, Valid, Expired, Invalid Signature |
| `com.pilotfish.HTTPResponseCode` | String | 401 or 500 on failure |
| `com.pilotfish.security.token.*` | Object | Each JWT claim |

---

# 4. Known quirks and caveats

1. **Expiration uses Joda Time** -- `LocalDateTime.now()` compared to token exp; timezone-sensitive.
2. **All claims extracted** -- list claims are indexed as `token.aud[0]`, `token.aud[1]`, etc.
3. **No issuer/audience validation** -- only signature and expiry are checked by default.
4. **WWW-Authenticate header** -- set via `AuthCheckUtil.setWWWAuthHeader` on rejection.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| REST API auth | Place as first processor on HTTP listener routes |
| Custom claim checks | Read `com.pilotfish.security.token.*` attributes in downstream conditional logic |
| Key rotation | Disable CacheKeyStore for immediate KeyStore reload |

---

# 6. Source index

| Topic | Path |
|-------|------|
| OAuth2JWTValidationProcessor | `com/pilotfish/eip/modules/oauth2/OAuth2JWTValidationProcessor.java` |
| AbstractOAuth2TokenValidationProcessor | `com/pilotfish/eip/modules/oauth2/AbstractOAuth2TokenValidationProcessor.java` |
| JWTValidationModule | `com/pilotfish/eip/modules/oauth2/JWTValidationModule.java` |

*Deep-dive -- JSON Web Token Validation Processor -- 26R1.11 -- August 2026.*

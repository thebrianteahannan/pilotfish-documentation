---
title: "PilotFish Token Introspection Validation Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Validates an access token using Token Introspection, which calls an authorization server API to perform the validation.

![At a glance (plain English)](../../_shared/overview-images/overview-token-introspection-validation.png){ width=95% }

- **Read ThrowException config (from AbstractOAuth2TokenValidationProcessor).**
- **Set com.pilotfish.security.performedAuth = true on transaction.**
- **Delegate to TokenIntrospectionModule.doSecurityCheck(data):**
- **a. Extract Bearer token from transaction attributes/headers.**

\newpage

# Purpose

Deep dive into **Token Introspection Validation** (`OAuth2TokenIntrospectionProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-oauth2-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.oauth2.OAuth2TokenIntrospectionProcessor` |
| Type string | `Token Introspection Validation` |
| Categories | `WEB, HTTP` |

---

# 1. High-level behavior (`processData`)

1. Read ThrowException config (from AbstractOAuth2TokenValidationProcessor).
2. Set com.pilotfish.security.performedAuth = true on transaction.
3. Delegate to TokenIntrospectionModule.doSecurityCheck(data):
   a. Extract Bearer token from transaction attributes/headers.
   b. POST to configured introspection endpoint with token.
   c. Parse JSON response for 'active' field.
4. Set com.pilotfish.security.isAuthorized based on result.
5. If not authorized: set HTTPResponseCode=401, WWW-Authenticate header.
6. If ThrowException=true and not authorized: throw EIPException.
7. Merge any result attributes into transaction attributes.

---

# 2. Configuration reference

## 2.1 Throw Exception on Rejection

| Property | Value |
|----------|-------|
| **UI label** | Throw Exception on Rejection |
| **Tag** | `ThrowException` |
| **Type** | Boolean |
| **Default** | `true` |
| **Nuance** | Throw EIPException when token is invalid (vs. setting attributes only) |

## Inherited AbstractProcessor options

| Property | Value |
|----------|-------|
| **UI label** | Conditional Execution |
| **Tag** | `ExecuteProcessor` |
| **Type** | Boolean (expression-capable) |
| **Default** | `true` |
| **Tab** | Conditional Execution |
| **Nuance** | When false (or expression resolves false), processor is skipped entirely. Supports enhanced expression toggle for complex conditions. |

---

# 3. Transaction attributes

Sets: com.pilotfish.security.performedAuth, com.pilotfish.security.isAuthorized, com.pilotfish.HTTPResponseCode (on failure)

---

# 4. Known quirks and caveats

1. Token extraction depends on HTTP listener setting Bearer token in attributes.
2. Introspection endpoint config comes from TokenIntrospectionModule (URL, client credentials).
3. HTTP 500 from introspection server sets HTTPResponseCode to 500.
4. Non-exception mode allows downstream processors to inspect isAuthorized attribute.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Security | Always use HTTPS for the introspection endpoint |
| Performance | Token introspection makes an HTTP call per request -- consider JWT validation for high-throughput |
| Error handling | Set ThrowException=false if you want custom error response formatting downstream |

---

# 6. Source index

| Topic | Path |
|-------|------|
| Token Introspection Validation processor | `com/pilotfish/eip/modules/oauth2/OAuth2TokenIntrospectionProcessor.java` |
| Module JAR | `xcs-modules-oauth2-1.0.1.jar` |
| AbstractProcessor | `com/pilotfish/eip/extend/AbstractProcessor.java` |

*Deep-dive -- Token Introspection Validation Processor -- 26R1.11 -- August 2026.*
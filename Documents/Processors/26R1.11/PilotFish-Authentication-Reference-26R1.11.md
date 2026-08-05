---
title: "PilotFish Authentication Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **performs authentication** by instantiating a configurable Authenticator class that validates credentials from the transaction data against an environment settings file or custom backend.

![At a glance (plain English)](../../_shared/overview-images/overview-authentication.png){ width=95% }

- **Loads** a named Authenticator class at runtime.
- **Delegates** authentication logic to the loaded class.
- **Default** uses PropertyAuthenticator against a properties file.
- **Throws** EIPException on authentication failure.

\newpage

# Purpose

Deep dive into **Authentication** (`AuthenticationProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-security-1.0.1.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.security.AuthenticationProcessor` |
| Processor type string | `Authentication` |
| Categories | `SECURITY` |

---

# 1. High-level behavior (`processData`)

1. Read Authenticator class name from config.
2. Load class via `Class.forName(className)`.
3. Instantiate via `clazz.newInstance()`.
4. Set configuration manager on the authenticator.
5. Call `authenticator.performAuthentication(data)`.
6. On any Throwable -> wrap in EIPException.
7. Return data unchanged.

---

# 2. Configuration reference

## 3.1 Authenticator class name

| Property | Value |
|----------|-------|
| **UI label** | Authenticator class name |
| **Tag** | `AuthenticatorClass` |
| **Type** | String |
| **Default** | `com.pilotfish.eip.modules.security.PropertyAuthenticator` |
| **Required** | yes |
| **Tooltip** | Specifies authenticator class that will be used for performing authentication |

## 3.2 Inherited AbstractProcessor options

| Tag | Label | Type | Default |
|-----|-------|------|---------|
| `ExecuteProcessor` | Conditional Execution | Boolean | `true` |

---

# 3. Transaction attributes

Depends on Authenticator implementation. PropertyAuthenticator may read username/password from attributes.

---

# 4. Known quirks and caveats

1. **Reflection-based** -- class must be on classpath and have no-arg constructor.
2. **Deprecated newInstance()** -- uses legacy instantiation (Java reflection).
3. **All errors caught** -- any Throwable wraps to EIPException.
4. **No data stream change** -- body passes through.
5. **Pluggable** -- custom authenticators can implement any validation logic.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Simple auth | Use default PropertyAuthenticator with properties file |
| Custom auth | Implement Authenticator interface with custom validation |
| LDAP/AD | Write custom authenticator or use LDAP processor |

---

# 6. Source index (this WAR)

| Topic | Path |
|-------|------|
| Authentication | `com/pilotfish/eip/modules/security/AuthenticationProcessor.java` |
| Module JAR | `xcs-modules-security-1.0.1.jar` |

---

*Deep-dive documentation -- Authentication Processor -- 26R1.11 -- August 2026.*

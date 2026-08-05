---
title: "PilotFish LDAP Search Listener -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

On a schedule this listener **queries an LDAP directory**, authenticates with JNDI, runs your search filter, and delivers **all matching entries as one XML document** (`<XCSData>`) to the route.

![At a glance (plain English)](../../_shared/overview-images/overview-ldap-search-listener.png){ width=95% }

- **Polls** LDAP on **Polling interval**.
- **JNDI** `InitialDirContext` with configurable auth.
- **Serializes** each entry to `<SearchResult>` XML elements.
- **One transaction** per poll (combined results).

\newpage

# Purpose

Deep dive into the **LDAP Search** listener in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-security-1.0.1.jar` |
| Core JAR | `xcs-core-1.2.6.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.ldap.LDAPSearchListener` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../LDAPSearchListener.java` |
| Listener type string | `LDAP Search` |
| Description | `Executes a query against an LDAP directory and provides any results as XML` |
| Help ID | `console.listener.ldap_search` |

> Derived from WAR bytecode (CFR). Narrative follows executable logic in decompiled sources.


# 1. High-level behavior

1. **Engage:** scheduler with 1s initial delay, then **Polling interval** seconds.
2. **Connect:** build JNDI env (`LdapCtxFactory`), bind with principal/password.
3. **Search:** `SearchControls` scope from **Scope** choice; `ctx.search(base, filter, controls)`.
4. **Serialize:** `printResults` writes `<XCSData>` with nested attribute elements (multi-value attributes get `index` attribute).
5. **Dispatch:** entire XML string as single `notifyListeners` byte array.
6. **Close** context in finally block.

```text
doListening()
  ctx = InitialDirContext(env)
  results = ctx.search(SearchBase, SearchFilter, controls)
  xml = printResults(results)
  notifyListeners(xml.getBytes())
```

---

# 2. Configuration reference

## 2.1 Connection tab

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| URL | `URL` | `ldap://localhost:389` | Provider URL |
| Use SSL | `UseSSL` | false | Sets `java.naming.security.protocol=ssl` |
| User Name (Principal) | `Username` | `""` | Required |
| Password | `Password` | `""` | Required |
| Authentication Type | `AuthType` | `(None)` | `(None)`, Simple, DIGEST-MD5 |
| Polling interval | `PollingInterval` | required | Seconds |

## 2.2 Search tab

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| Search Base | `SearchBase` | `""` | May be empty |
| Search Filter | `SearchFilter` | `objectClass=*` | LDAP filter |
| Scope | `SearchScope` | One-Level | Object / Subtree / One-Level |
| Max Results | `SearchMaxResults` | 1000 | **Not applied in code** |

Scope mapping: Object=0, One-Level=1, Subtree=2 (default branch when unmatched is Subtree=2).

## 2.3 Advanced tab

| Label | Tag | Default |
|-------|-----|---------|
| Additional Properties | `AdditionalProperties` | table | Extra JNDI env key/value pairs |

---

# 3. XML output format

```xml
<XCSData>
  <SearchResult>
    <cn>value</cn>
    <member index="0">a</member>
    <member index="1">b</member>
  </SearchResult>
</XCSData>
```

Attribute names become element names; values are stringified with `String.valueOf` (no XML escaping in decompiled code).

---

# 4. Transaction attributes

None registered. Entire result is transaction data stream.

---

# 5. Worked example

PollingInterval=300, URL=`ldaps://dir.example.com:636`, UseSSL=true, SearchBase=`ou=users,dc=example,dc=com`, SearchFilter=`(mail=*)`, Scope=Subtree.

Every 5 minutes one transaction containing XML of all matching entries.

---

# 6. Known quirks

1. **Max Results (`SearchMaxResults`) is never passed to `SearchControls.setCountLimit`** -- UI value ignored.
2. **No pagination** -- large directories produce large single transactions.
3. **XML not escaped** -- special characters in LDAP values may break downstream XML parsers.
4. **Default scope index 1** = One-Level in descriptor but else-branch sets Subtree if string unrecognized.

---

# 7. Operational recommendations

- Use narrow filters and Subtree scope carefully on large DNs.
- Prefer SSL (`ldaps://`) for credentials in production.
- Add downstream validation/repair if attribute values contain `<` or `&`.

---

# 8. Source index

| Topic | Path |
|-------|------|
| LDAPSearchListener | `com/pilotfish/eip/modules/ldap/LDAPSearchListener.java` |
| LdapConstants | `com/pilotfish/eip/modules/ldap/LdapConstants.java` |

# Inherited AbstractListener options

From `AbstractListener.getBaseConfiguration()` (Advanced, Throttling, Inactivity tabs):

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
| Times to Monitor | `MonitoringTime` | builder default |
| Days to Exclude from Monitoring | `InactivityExcludedDays` | `""` |
| Include Errors in Transaction Count | `InactivityIncludeErrors` | false |

Scheduling (when descriptor includes scheduler): `SchedulerStartTag`, `SchedulerEndTag`, `ExcludeDaysTag`, `ExcludeDatesTag`, `TimeZone`.


*Deep-dive documentation from WAR decompile -- 26R1.11 -- August 2026.*

---
title: "PilotFish LDAP Transport -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This transport **creates directory entries** on an LDAP server from the transaction payload. Feed it LDIF (or XML that is flattened into LDIF-like attribute lines), and it binds each parsed distinguished name into the directory.

![At a glance (plain English)](../../_shared/overview-images/overview-ldap-transport.png){ width=95% }

- **Connects** with JNDI (`LdapCtxFactory`) using URL, SSL, user, password, and auth type.
- **Accepts** LDIF in the transaction stream, or optionally translates simple XML first.
- **Binds** each DN/attributes map from `LdifReader`.
- **Rolls back** already-bound entries with `unbind` if a later bind fails.

\newpage

# Purpose

Deep dive into the **LDAP** transport in **`eip.war.hs.26R1.11`**: environment setup, LDIF parsing, XML-to-LDIF transform, bind/unbind rollback.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-security-1.0.1.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.ldap.LdapTransport` |
| Helpers | `LdifReader`, `LdapConstants` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../LdapTransport.java` |
| Transport type string | `LDAP` |
| Description | `Stores data to LDAP server using LDIF file from Transaction Data` |
| Help ID | `console.transport.ldap` |
| Categories | `MISC`, `WEB` |

---

# 1. Conceptual model

```text
Transaction stream
        |
        v
 [XML Input Expected?] --> SAX flatten to attr lines (see quirks)
        |
        v
 LdifReader.parse() -> Map<DN, Attributes>
        |
        v
 InitialLdapContext.bind(dn, null, attrs) for each entry
        |
        v
 on failure: unbind keys already successfully bound
        |
        v
 close context
```

Uses `ldapContext.bind` only -- **create**, not modify/replace.

---

# 2. High-level behavior (`executeTransport`)

1. If **XML Input Expected** (`XML_INPUT_EXPECTED` tag) is true -> `transformXMLToLDIF(data)` replaces the stream (failures wrap as `Unable to transform XML data to LDIF format` without original cause chained).
2. Build JNDI `Hashtable` via `populateEnvironmentProperties`.
3. `new InitialLdapContext(env, null)`.
4. `new LdifReader(stream).parse()` -> ordered map.
5. For each entry: `bind(key, null, attributes)`; increment success count.
6. On throwable: unbind the first `entryCount` keys already bound; throw `EIPException`.
7. Finally close context.

---

# 3. LDIF parsing (`LdifReader`)

- Blank line separates entries.
- First non-blank line of an entry must be `dn: <value>` (case-insensitive key).
- Subsequent `key: value` lines append to `BasicAttributes` (multi-value via repeated keys).
- Colon required; first `split(":")` pair only -- values containing `:` truncate incorrectly.
- Duplicate DN in same file throws.

---

# 4. Configuration reference

## 4.1 Module-specific options

| UI label | Tag | Type | Default | Tab | Required | Nuances |
|----------|-----|------|---------|-----|----------|---------|
| URL | `URL` | String | `ldap://localhost:389` | Connection | Yes | JNDI `provider.url` |
| Use SSL | `UseSSL` | Boolean | `false` | Connection | No | Sets `java.naming.security.protocol=ssl` |
| User Name | `Username` | String | `""` | Connection | Yes | Principal (note capital `N` in tag is `Username`) |
| Password | `Password` | Password | `""` | Connection | Yes | Credentials |
| Authentication Type | `AuthType` | Choice | `(None)` (index 0) | Connection | Yes | `(None)`, `Simple`, `DIGEST-MD5` -- stored string passed raw to JNDI |
| XML Input Expected | `XML_INPUT_EXPECTED` | Boolean | `true` | Input | No | When true, run SAX transform before LDIF parse |

## 4.2 Inherited AbstractTransport

Standard `sendData` -> `checkRequiredData` -> `executeTransport` -> complete/error. No batch synchronization.

---

# 5. Environment properties set

| JNDI key | Source |
|----------|--------|
| `java.naming.factory.initial` | always `com.sun.jndi.ldap.LdapCtxFactory` |
| `java.naming.provider.url` | `URL` |
| `java.naming.security.authentication` | `AuthType` string as configured |
| `java.naming.security.principal` | `Username` |
| `java.naming.security.credentials` | `Password` |
| `java.naming.security.protocol` | `ssl` when Use SSL |

---

# 6. XML transform algorithm (`transformXMLToLDIF`)

SAX handler:

- Tracks element nesting `level`.
- At `level == 2`, element name becomes current attribute name.
- Character data (trimmed, non-empty) writes `name: value\n` to an internal `ByteArrayOutputStream` via `BufferedWriter`.

**Quirk (bytecode):** after parse, code copies from a fresh EIP cache input stream into that `ByteArrayOutputStream`, then **returns `cache.getInputStream()`** -- not the BAOS content. The writer is also never explicitly flushed/closed. Treat XML mode as fragile; prefer raw LDIF with **XML Input Expected** = false unless validated in your environment.

Intended XML sketch (level-2 attributes under a single parent under root):

```xml
<root>
  <entryish>
    <dn>cn=jane,ou=people,o=example</dn>
    <objectClass>inetOrgPerson</objectClass>
    <cn>jane</cn>
  </entryish>
</root>
```

(Exact usability depends on the stream quirk above and missing blank-line separators between entries.)

---

# 7. Transaction attributes

None written. Stream is consumed for LDIF/XML input.

---

# 8. Worked example -- LDIF bind

Configuration: URL `ldap://dir.example:389`, Auth Type `Simple`, username/password for bind DN, **XML Input Expected** = false.

Payload:

```text
dn: cn=widget,ou=apps,o=example
objectClass: applicationProcess
cn: widget

dn: cn=gadget,ou=apps,o=example
objectClass: applicationProcess
cn: gadget
```

Both entries bind; if the second fails, the first is unbound during rollback.

---

# 9. Known quirks and caveats

1. **XML path stream bug** -- see section 6; BAOS LDIF may never become the returned stream.
2. **Auth `(None)`** -- literal string including parentheses is sent to JNDI (not necessarily `"none"`).
3. **bind only** -- existing DN typically fails; no modify path.
4. **LdifReader colon split** -- binary/`::` LDIF and values with colons are not supported correctly.
5. **Rollback incomplete on nested failure** -- unbind errors are logged only.
6. **Default XML Input Expected is true** -- surprises operators expecting raw LDIF.

---

# 10. Operational recommendations

| Goal | Guidance |
|------|----------|
| Reliable loads | Disable XML Input Expected; ship validated LDIF |
| TLS | Use `ldaps://` URL and/or **Use SSL** per directory docs |
| Auth | Prefer `Simple` over `(None)` for production binds |
| Idempotency | Pre-delete or use modify-capable tooling; this transport creates only |
| Partial failure | Design for unbind rollback of earlier entries in the same file |

---

# 11. Source index

| Topic | Path under `war-pipeline/decompiled/eip-26R1.11/` |
|-------|---------------------------------------------------|
| LDAP transport | `com/pilotfish/eip/modules/ldap/LdapTransport.java` |
| LdifReader | `com/pilotfish/eip/modules/ldap/LdifReader.java` |
| Constants | `com/pilotfish/eip/modules/ldap/LdapConstants.java` |
| AbstractTransport | `com/pilotfish/eip/extend/AbstractTransport.java` |
| Module JAR | `war-pipeline/jars/eip-26R1.11/xcs-modules-security-1.0.1.jar` |

---

# 12. Pipeline provenance

```text
PilotFish WARs/eip.war.hs.26R1.11
  -> xcs-modules-security-1.0.1.jar
  -> CFR decompile
  -> Documents/Transports/26R1.11/PilotFish-LDAP-Transport-Reference-26R1.11.(md|pdf)
```

*Deep-dive documentation from WAR decompile -- LDAP Transport -- 26R1.11 -- August 2026.*

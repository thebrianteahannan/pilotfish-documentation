---
title: "PilotFish HttpResponse to Stored Headers Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **copies HTTP response headers** from the `com.pilotfish.http.ResponseHeaders` attribute into the `StoredHeaders` map so that downstream processors or transports can access them. You can filter which headers pass through or allow all with the `ALL` keyword.

![At a glance (plain English)](../../_shared/overview-images/overview-httpresponse-stored-headers.png){ width=95% }

- **Reads** the `HttpResponse` object from transaction attributes.
- **Filters** headers by a comma-separated allow list (or `ALL`).
- **Writes** matching headers into the `StoredHeaders` HashMap.
- **Does not** modify the data stream.

\newpage

# Purpose

Deep dive into **HttpResponse to Stored Headers** (`HttpResponseToStoredHeadersProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-http-1.0.3.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.http.HttpResponseToStoredHeadersProcessor` |
| Type string | `HttpResponse to Stored Headers` |
| Categories | `HTTP`, `WEB` |

---

# 1. High-level behavior (`processData`)

1. Get existing `StoredHeaders` map from attribute `com.pilotfish.eip.modules.http.StoredHeaders`; create empty `HashMap` if absent.
2. Read **HeaderFilter** string; split on `,` and trim each entry.
3. Check if list contains `"ALL"` -> `allowAll = true`.
4. Get `HttpResponse` from attribute `com.pilotfish.http.ResponseHeaders`.
5. If response exists, iterate header names:
   - If `allowAll` or header name is in filter list -> `storedHeaders.put(name, firstValue)`.
6. Return `data`.

---

# 2. Configuration reference

## 2.1 Header Filter

| Property | Value |
|----------|-------|
| **UI label** | Header Filter |
| **Tag** | `HeaderFilter` |
| **Type** | List (comma-separated) |
| **Default** | empty |
| **Tooltip** | Defines which headers to allow through |

**Nuances:**

- Enter `ALL` to pass every response header.
- Multiple header names separated by commas: `Content-Type, X-Request-Id`.
- Matching is **case-sensitive** (exact header name match).
- Only the **first** value per header name is stored (`getFirst`).

## 2.2 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 3. Transaction attributes

| Attribute key | Direction | Type |
|---------------|-----------|------|
| `com.pilotfish.eip.modules.http.StoredHeaders` | Read/Write | `HashMap<String,String>` |
| `com.pilotfish.http.ResponseHeaders` | Read | `HttpResponse` |

---

# 4. Known quirks and caveats

1. **Case-sensitive filter** -- `content-type` will not match `Content-Type`.
2. **First value only** -- multi-valued headers lose all but the first.
3. **Creates map if absent** -- safe to use without prior StoredHeaders population.
4. **No response headers -> no-op** -- silently returns if the response attribute is null.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Forward auth tokens | Filter on `Authorization` or `Set-Cookie` |
| Debug | Use `ALL` in test; restrict in production |
| Downstream access | Read `StoredHeaders` attribute in XSLT or Attribute Population |

---

# 6. Source index

| Topic | Path |
|-------|------|
| HttpResponse to Stored Headers | `com/pilotfish/eip/modules/http/HttpResponseToStoredHeadersProcessor.java` |
| Module JAR | `xcs-modules-http-1.0.3.jar` |

*Deep-dive -- HttpResponse to Stored Headers Processor -- 26R1.11 -- August 2026.*

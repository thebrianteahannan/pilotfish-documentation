---
title: "PilotFish Transformation Service Processor Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Processor to offload input handling and processing to cloud transformation service.

![At a glance (plain English)](../../_shared/overview-images/overview-transformation-service.png){ width=95% }

- **Get list of available transformation services from TransformationServiceLister s**...
- **Resolve selected processor name to its URL endpoint.**
- **Read entire transaction stream into byte array.**
- **Build multipart POST with file1 body part containing the data.**

\newpage

# Purpose

Deep dive into **Transformation Service Processor** (`TransformationServiceProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-imaging-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.imaging.TransformationServiceProcessor` |
| Type string | `Transformation Service Processor` |
| Categories | `IMAGING` |

---

# 1. High-level behavior (`processData`)

1. Get list of available transformation services from TransformationServiceLister singleton.
2. Resolve selected processor name to its URL endpoint.
3. Read entire transaction stream into byte array.
4. Build multipart POST with file1 body part containing the data.
5. Send POST to service URL.
6. If response != 200: throw EIPException.
7. Parse response body for an href link.
8. Send GET to extracted link URL.
9. If GET response != 200: throw EIPException.
10. Set transaction data stream to GET response entity stream.

---

# 2. Configuration reference

## 2.1 Transformation Service Processor

| Property | Value |
|----------|-------|
| **UI label** | Transformation Service Processor |
| **Tag** | `TransformationServiceProcessor` |
| **Type** | Multiple Choice (dynamic) |
| **Default** | `first available` |
| **Nuance** | The transformation processor to utilize (populated from service registry) |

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

None written.

---

# 4. Known quirks and caveats

1. Service list is populated dynamically from TransformationServiceLister -- must be configured at server level.
2. Response parsing uses regex to extract href link -- fragile if response format changes.
3. Full transaction is loaded into memory as byte[] for multipart upload.
4. HTTP client is created fresh per invocation (no connection reuse).
5. Two HTTP round-trips per invocation (POST + GET).

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Setup | Ensure transformation services are registered in server configuration |
| Network | Service must be reachable from the EIP server at runtime |
| Payload size | Consider memory impact for large files (full byte[] load) |

---

# 6. Source index

| Topic | Path |
|-------|------|
| Transformation Service Processor processor | `com/pilotfish/eip/modules/imaging/TransformationServiceProcessor.java` |
| Module JAR | `xcs-modules-imaging-1.0.1.jar` |
| AbstractProcessor | `com/pilotfish/eip/extend/AbstractProcessor.java` |

*Deep-dive -- Transformation Service Processor Processor -- 26R1.11 -- August 2026.*
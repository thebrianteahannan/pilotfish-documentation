---
title: "PilotFish OCI Object Storage Transport -- Complete Reference (Custom Sandbox Module)"
author: "Derived from Sandbox custom module source (not in 26R1.11 WAR)"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

**Custom module (Sandbox)** — not shipped in the standard eiPlatform WAR. This transport **uploads the transaction body as one object** to Oracle Cloud Infrastructure Object Storage using a signed **PutObject** call (OCI Java SDK). Useful for cloud archival or feeding bucket-triggered downstream systems.

![At a glance (plain English)](../../_shared/overview-images/overview-oci-object-storage-transport.png){ width=95% }

- **Uploads** payload bytes to a configured bucket and object name (OGNL supported).
- **Authenticates** with API Key (tenancy, user, fingerprint, PEM private key).
- **Supports** optional **Service Endpoint Override** for local emulators (e.g. floci-oci).
- **Records** opc-request-id, ETag, and object metadata on the transaction.

> **Provenance:** Sandbox demo module at `PilotFish Sandbox/Clients/Demos/edi-835-oci-bucket/custom-modules/oci-object-storage-transport/`. Deploy as a custom JAR — not present in `eip.war.hs.26R1.11`.

\newpage

# Purpose

This document is a **deep dive** into the **OCI Object Storage** custom transport: PutObject execution, credential resolution, registered attributes, and configuration — authored from source because the module is **not** in the 26R1.11 WAR decompile tree.

| Provenance | Value |
|------------|-------|
| WAR | **N/A — custom module** |
| Source | `.../oci-object-storage-transport/src/main/java/com/pilotfish/eip/modules/oci/OciObjectStorageTransport.java` |
| Sandbox context | `PilotFish Sandbox/Clients/Demos/edi-835-oci-bucket/` |
| Transport type string | `OCI Object Storage` |
| Description | `Put objects to Oracle Cloud Infrastructure Object Storage (signed PutObject via OCI Java SDK).` |
| Categories | `WEB`, `SPECIAL_PROTOCOL` |
| Dependencies | Oracle OCI Java SDK (`ObjectStorageClient`, `SimpleAuthenticationDetailsProvider`) |

---

# 1. Conceptual model

Unlike filesystem or JDBC transports in the core WAR, this module is a **thin PutObject wrapper**: read entire transaction stream to memory, sign request with API key material, upload, stamp response metadata as attributes.

```text
Transaction payload (bytes)
        |
        v
 Resolve config (region, namespace, bucket, object name, content type)
        |
        v
 Build SimpleAuthenticationDetailsProvider (API key PEM)
        |
        v
 ObjectStorageClient [optional setEndpoint override]
        |
        v
 PutObjectRequest -> putObject
        |
        v
 Set com.pilotfish.oci.* attributes
```

No download/list/delete operations in this demo module.

---

# 2. High-level behavior (`executeTransport`)

From `OciObjectStorageTransport.executeTransport`:

1. **Required strings:** Region, Namespace, Bucket, Object Name, Tenancy OCID, User OCID, Fingerprint (trimmed; blank → `EIPException`).
2. **Content-Type:** default `application/octet-stream` if blank; config default in descriptor is `application/json`.
3. **Private key:** inline PEM (`OciPrivateKeyPem`, `\n` escape supported) **or** read file from `OciPrivateKeyPath`; both empty → error.
4. **Read body:** `IOUtils.toByteArray(data.getDataStream())`.
5. **Auth builder:** tenancy, user, fingerprint, `StringPrivateKeySupplier`, `Region.fromRegionId`.
6. **Client:** build, optionally `setEndpoint` when override non-blank (emulator / dedicated endpoint).
7. **PutObject** with content length, content type, body stream.
8. **Attributes:** opc-request-id, ETag, object name, bucket, namespace.
9. **Errors:** `BmcException` includes HTTP status in message; client closed in `finally`.

Standard `AbstractTransport.sendData` wraps with complete/error states.

---

# 3. Configuration reference

| UI label | Tag | Type | Default | Tab | Required |
|----------|-----|------|---------|-----|----------|
| Region | `OciRegion` | String | `us-ashburn-1` | Basic | Yes |
| Namespace | `OciNamespace` | String | `""` | Basic | Yes |
| Bucket | `OciBucket` | String | `""` | Basic | Yes |
| Object Name | `OciObjectName` | String | `""` | Basic | Yes (OGNL) |
| Content Type | `OciContentType` | String | `application/json` | Advanced | No |
| Service Endpoint Override | `OciEndpoint` | String | `""` | Advanced | No |
| Auth Mode | `OciAuthMode` | Choice | `API Key` | Credentials | — |
| Tenancy OCID | `OciTenancyOcid` | String | `""` | Credentials | Yes |
| User OCID | `OciUserOcid` | String | `""` | Credentials | Yes |
| Fingerprint | `OciFingerprint` | String | `""` | Credentials | Yes |
| Private Key File | `OciPrivateKeyPath` | Path | `""` | Credentials | No* |
| Private Key PEM (inline) | `OciPrivateKeyPem` | String | `""` | Credentials | No* |

\* One of private key file or inline PEM required at runtime.

**Auth Mode** currently offers only `API Key` in the demo module.

## 3.1 Registered transaction attributes

| Attribute key | Type | Description |
|---------------|------|-------------|
| `com.pilotfish.oci.requestId` | `String` | OCI opc-request-id |
| `com.pilotfish.oci.eTag` | `String` | ETag from PutObject |
| `com.pilotfish.oci.objectName` | `String` | Object written |
| `com.pilotfish.oci.bucket` | `String` | Bucket written |
| `com.pilotfish.oci.namespace` | `String` | Namespace written |

Metadata registered with `TransactionAttributesMetadata.LISTENER` scope in source.

## 3.2 Inherited AbstractTransport

Uses standard transport lifecycle; no additional inherited options beyond base module.

---

# 4. Worked example — emulator upload

Demo configuration (from source comment):

- **Service Endpoint Override:** `http://floci-oci:4599`
- **Region:** `us-ashburn-1`
- **Namespace / Bucket / Object Name:** from sandbox bucket setup
- **Private Key File:** path to API signing key PEM

Transaction JSON payload uploads to emulator; attributes capture request id for correlation in logs.

---

# 5. Known quirks and caveats

1. **Custom / not in WAR** — must build and install JAR via eiPlatform custom module path.
2. **PutObject only** — no multipart, append, or server-side encryption options in source.
3. **Full memory read** — entire transaction loaded to byte array before upload.
4. **Inline PEM in config** — demo/dev convenience; prefer file path in production.
5. **Single auth mode** — resource principals / instance principals not implemented.
6. **Object name OGNL** — resolved via standard configuration manager string evaluation.

---

# 6. Operational recommendations

| Goal | Guidance |
|------|----------|
| Deployment | Package with OCI SDK dependencies aligned to sandbox POM |
| Secrets | Use **Private Key File** on secured volume, not inline PEM |
| Testing | Point **Service Endpoint Override** at floci-oci or compatible emulator |
| Monitoring | Log `com.pilotfish.oci.requestId` for OCI support correlation |
| Versioning | Treat as **Custom** doc; PDF stored under `Documents/Transports/26R1.11/` for library consistency |

---

# 7. Source index (Sandbox)

| Topic | Path |
|-------|------|
| OCI Object Storage transport | `PilotFish Sandbox/Clients/Demos/edi-835-oci-bucket/custom-modules/oci-object-storage-transport/src/main/java/com/pilotfish/eip/modules/oci/OciObjectStorageTransport.java` |
| Related demo doc | `PilotFish Sandbox/Clients/Demos/edi-835-oci-bucket/documents/Connect_OciObjectStorageTransport_To_Real_Oracle_OCI.pdf` |

---

# 8. Pipeline provenance

```text
PilotFish Sandbox custom module (NOT eip.war.hs.26R1.11)
  -> source-level documentation
  -> Documents/Transports/26R1.11/PilotFish-OCI-Object-Storage-Transport-Reference-Custom.(md|pdf)
```

*Deep-dive documentation from Sandbox custom source -- OCI Object Storage Transport -- August 2026.*

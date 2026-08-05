---
title: "PilotFish DICOM Operation Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **executes DICOM network operations** (C-STORE, C-FIND, C-MOVE, C-GET) against a remote PACS or modality. It connects as an SCU, sends the configured DIMSE command, and returns response XML on the transaction stream.

![At a glance (plain English)](../../_shared/overview-images/overview-dicom-operation.png){ width=95% }

- **C-STORE** sends a DICOM object from the transaction stream to a remote AE.
- **C-FIND** queries a remote AE using Patient Root, Study Root, or Composite Root models.
- **C-MOVE** instructs a remote AE to send objects to a specified destination AET.
- **C-GET** retrieves objects directly, accepting them via an inline C-STORE SCP.
- **Outputs** structured XML with response status, datasets, and retrieved instances.

\newpage

# Purpose

Deep dive into **DICOM Operation** (`DICOMOperationProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-dicom-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.dicom.DICOMOperationProcessor` |
| Type string | `DICOM Operation` |
| Categories | `SPECIAL_PROTOCOL, WEB_SERVICE` |

---

# 1. Conceptual model

```text
Transaction Data (DICOM binary or XML query)
        |
        v
  DICOM Operation Processor
        |
        +-- C-STORE -> send object, get status
        +-- C-FIND  -> query, collect response datasets
        +-- C-MOVE  -> instruct move, track progress
        +-- C-GET   -> retrieve objects via sub-SCP
        |
        v
  Response XML on stream + status attributes
```

---

# 2. High-level behavior (`processData`)

1. Read configured **Operation** (C-STORE, C-FIND, C-MOVE, C-GET).
2. **C-STORE**: parse DICOM payload from stream, extract SOP Class/Instance/Transfer Syntax UIDs,
   open association, send via `association.cstore()`, collect response.
3. **C-FIND/C-MOVE/C-GET**: parse request dataset (binary DICOM or legacy XML),
   resolve information model UID from configured model + operation, open association.
   - C-FIND: `association.cfind()` with max results.
   - C-MOVE: `association.cmove()` with destination AET.
   - C-GET: configure inline storage SCP, `association.cget()`, collect stored instances.
4. Build operation XML with response status, datasets, and instance details.
5. Set response XML as transaction stream (for query ops) and as attribute.
6. Set status attributes (`finalStatus`, `finalStatusText`, `responseCount`, `retrievedInstanceCount`).
7. Release association, unbind connections, shutdown executors.

---

# 3. Configuration reference


## Operation

| Property | Value |
|----------|-------|
| **UI label** | Operation |
| **Tag** | `Operation` |
| **Type** | Multiple choice |
| **Default** | C-STORE |
| **Required** | yes |

DIMSE operation: C-STORE, C-FIND, C-MOVE, C-GET.

## Remote Host

| Property | Value |
|----------|-------|
| **UI label** | Remote Host |
| **Tag** | `RemoteHost` |
| **Type** | String |
| **Default** | empty |
| **Required** | yes |

DNS name or IP of the remote DICOM AE.

## Remote Port

| Property | Value |
|----------|-------|
| **UI label** | Remote Port |
| **Tag** | `RemotePort` |
| **Type** | Integer |
| **Default** | 104 |
| **Required** | yes |

TCP port of the remote DICOM AE (1-65535).

## Called AET

| Property | Value |
|----------|-------|
| **UI label** | Called AET |
| **Tag** | `CalledAET` |
| **Type** | String |
| **Default** | empty |
| **Required** | yes |

AE title of the remote endpoint.

## Calling AET

| Property | Value |
|----------|-------|
| **UI label** | Calling AET |
| **Tag** | `CallingAET` |
| **Type** | String |
| **Default** | XCS |
| **Required** | yes |

Local AE title presented by this processor.

## Information Model

| Property | Value |
|----------|-------|
| **UI label** | Information Model |
| **Tag** | `QueryModel` |
| **Type** | Multiple choice |
| **Default** | Study Root |
| **Required** | no |

Query/Retrieve model: Patient Root, Study Root, Composite Root. Visible for C-FIND/C-MOVE/C-GET.

## Move Destination AET

| Property | Value |
|----------|-------|
| **UI label** | Move Destination AET |
| **Tag** | `MoveDestinationAET` |
| **Type** | String |
| **Default** | empty |
| **Required** | yes |

Destination AE for C-MOVE. Visible only for C-MOVE.

## Storage SOP Class UIDs

| Property | Value |
|----------|-------|
| **UI label** | Storage SOP Class UIDs |
| **Tag** | `StorageSOPClasses` |
| **Type** | String |
| **Default** | empty |
| **Required** | yes |

Comma-separated SOP Class UIDs to accept for C-GET. Visible only for C-GET.

## Transfer Syntax UIDs

| Property | Value |
|----------|-------|
| **UI label** | Transfer Syntax UIDs |
| **Tag** | `TransferSyntaxes` |
| **Type** | String |
| **Default** | 1.2.840.10008.1.2.1,1.2.840.10008.1.2 |
| **Required** | no |

Comma-separated transfer syntax UIDs to negotiate.

## Connect Timeout (ms)

| Property | Value |
|----------|-------|
| **UI label** | Connect Timeout (ms) |
| **Tag** | `ConnectTimeoutMs` |
| **Type** | Integer |
| **Default** | 30000 |
| **Required** | no |

Socket connect timeout.

## Response Timeout (ms)

| Property | Value |
|----------|-------|
| **UI label** | Response Timeout (ms) |
| **Tag** | `ResponseTimeoutMs` |
| **Type** | Integer |
| **Default** | 30000 |
| **Required** | no |

DIMSE response timeout.

## Retrieve Timeout (ms)

| Property | Value |
|----------|-------|
| **UI label** | Retrieve Timeout (ms) |
| **Tag** | `RetrieveTimeoutMs` |
| **Type** | Integer |
| **Default** | 30000 |
| **Required** | no |

Retrieve timeout for C-MOVE/C-GET.

## Send Timeout (ms)

| Property | Value |
|----------|-------|
| **UI label** | Send Timeout (ms) |
| **Tag** | `SendTimeoutMs` |
| **Type** | Integer |
| **Default** | 30000 |
| **Required** | no |

DIMSE send timeout.

## Include Response Datasets

| Property | Value |
|----------|-------|
| **UI label** | Include Response Datasets |
| **Tag** | `IncludeResponseDatasets` |
| **Type** | Boolean |
| **Default** | true |
| **Required** | no |

Serialize response/retrieved datasets into output XML.


## Inherited AbstractProcessor options

| Tag | Label | Default | Description |
|-----|-------|---------|-------------|
| `ExecuteProcessor` | Conditional Execution | `true` | When false (or expression evaluates false), the processor is skipped entirely. Supports PilotFish enhanced expressions. |

---

# 4. Transaction attributes

| Attribute key | Type | Description |
|---------------|------|-------------|
| `com.pilotfish.dicom.operation.responseXml` | String | Full operation response XML |
| `com.pilotfish.dicom.operation.finalStatus` | int | DIMSE final status code |
| `com.pilotfish.dicom.operation.finalStatusText` | String | Human-readable status |
| `com.pilotfish.dicom.operation.responseCount` | int | Number of DIMSE responses |
| `com.pilotfish.dicom.operation.retrievedInstanceCount` | int | Instances retrieved (C-GET) |

---

# 5. Known quirks and caveats

**Per-invocation device** -- creates a new dcm4che Device per transaction; no connection pooling.

**Inline SCP for C-GET** -- starts a temporary C-STORE SCP to receive retrieved objects.

**Legacy XML transform** -- uses an embedded XSLT to convert NativeDicomModel to legacy format.

**Composite Root** -- not valid for C-FIND; throws EIPException.

**Association cleanup** -- releases, aborts on failure, then shuts down executor services.



---

# 6. Operational recommendations

| Goal | Guidance |
|------|----------|
| PACS queries | Use C-FIND with Study Root for most clinical queries |
| Image routing | C-MOVE to a configured destination AET is typical for PACS-to-viewer workflows |
| Timeouts | Increase Retrieve Timeout for large study retrievals |
| Debugging | Enable Include Response Datasets to inspect returned attributes |


---

# 7. Source index

| Topic | Path |
|-------|------|
| DICOM Operation | `com/pilotfish/eip/modules/dicom/DICOMOperationProcessor.java` |
| Module JAR | `xcs-modules-dicom-1.0.1.jar` |

*Deep-dive -- DICOM Operation Processor -- 26R1.11 -- August 2026.*

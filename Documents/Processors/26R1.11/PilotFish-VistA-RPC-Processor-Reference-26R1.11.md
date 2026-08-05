---
title: "PilotFish VistA RPC Processor Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Sends RPC messages to a VistA system and sets the transaction data from the response.

![At a glance (plain English)](../../_shared/overview-images/overview-vista-rpc-processor.png){ width=95% }

- **Resolve Host, Port, Access Code, Verify Code, Procedure name, and Parameters lis**...
- **Create RemoteProcedure with configured procedure name.**
- **Add each parameter from Parameters list as LiteralParameter.**
- **Create RPCClient with host:port.**

\newpage

# Purpose

Deep dive into **VistA RPC Processor** (`VistaRpcProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-vista-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.vista.VistaRpcProcessor` |
| Type string | `VistA RPC Processor` |
| Categories | `HEALTHCARE` |

---

# 1. High-level behavior (`processData`)

1. Resolve Host, Port, Access Code, Verify Code, Procedure name, and Parameters list.
2. Create RemoteProcedure with configured procedure name.
3. Add each parameter from Parameters list as LiteralParameter.
4. Create RPCClient with host:port.
5. Login with access/verify codes.
6. Set context to 'OR CPRS GUI CHART'.
7. Execute the remote procedure call.
8. Set transaction data stream to the RPC response string.

NOTE: This class is @Deprecated.

---

# 2. Configuration reference

## 2.1 VistA RPC Host

| Property | Value |
|----------|-------|
| **UI label** | VistA RPC Host |
| **Tag** | `VISTA_RPC_HOST_TAG` |
| **Type** | String |
| **Default** | `empty` |
| **Nuance** | VistA system hostname |

## 2.2 VistA RPC Port

| Property | Value |
|----------|-------|
| **UI label** | VistA RPC Port |
| **Tag** | `VISTA_RPC_PORT_TAG` |
| **Type** | String |
| **Default** | `9430` |
| **Nuance** | VistA RPC Broker port |

## 2.3 VistA RPC Access Code

| Property | Value |
|----------|-------|
| **UI label** | VistA RPC Access Code |
| **Tag** | `VISTA_RPC_ACCESS_CODE_TAG` |
| **Type** | String |
| **Default** | `empty` |
| **Nuance** | Access code for VistA login |

## 2.4 VistA RPC Verify Code

| Property | Value |
|----------|-------|
| **UI label** | VistA RPC Verify Code |
| **Tag** | `VISTA_RPC_VERIFY_CODE_TAG` |
| **Type** | Password |
| **Default** | `empty` |
| **Nuance** | Verify code for VistA login |

## 2.5 Remote Procedure

| Property | Value |
|----------|-------|
| **UI label** | Remote Procedure |
| **Tag** | `VISTA_RPC_PROCEDURE_TAG` |
| **Type** | String |
| **Default** | `empty` |
| **Nuance** | Name of the RPC to call |

## 2.6 Parameters

| Property | Value |
|----------|-------|
| **UI label** | Parameters |
| **Tag** | `VISTA_RPC_PARAMETERS_TAG` |
| **Type** | List |
| **Default** | `empty` |
| **Nuance** | Ordered list of literal parameters |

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

None written (response replaces transaction data).

---

# 4. Known quirks and caveats

1. Class is @Deprecated -- may be removed in future releases.
2. Context is hardcoded to 'OR CPRS GUI CHART'.
3. Connection is opened and closed per transaction (no pooling).
4. LoginException and IOException both wrapped as EIPException.
5. Response is converted to InputStream via IOUtils.toInputStream (platform default charset).

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Deprecation | Consider using VistA RPC Listener/Transport for newer integrations |
| Security | Store access/verify codes securely; use expression resolution |
| Context | Hardcoded context limits to CPRS GUI Chart -- cannot be overridden |

---

# 6. Source index

| Topic | Path |
|-------|------|
| VistA RPC Processor processor | `com/pilotfish/eip/modules/vista/VistaRpcProcessor.java` |
| Module JAR | `xcs-modules-vista-1.0.1.jar` |
| AbstractProcessor | `com/pilotfish/eip/extend/AbstractProcessor.java` |

*Deep-dive -- VistA RPC Processor Processor -- 26R1.11 -- August 2026.*
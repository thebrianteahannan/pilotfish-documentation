---
title: "PilotFish Generic Socket Transport -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This transport **talks TCP with a custom scripted protocol**. It opens a socket (or reuses one stored on the transaction), runs your configured socket-script steps (read/write framing), caches the response as the new message body, and can invoke a **Response Listener** with that result.

![At a glance (plain English)](../../_shared/overview-images/overview-generic-socket-transport.png){ width=95% }

- **Connects** to Host:Port, or reuses a socket from a transaction attribute.
- **Encodes** I/O with a configurable character set.
- **Executes** a visual socket script (`SocketRootNode`) as the protocol.
- **Optionally triggers** a Programmable listener with the response.

\newpage

# Purpose

This document is a **deep dive** into the **Generic Socket** transport as shipped in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-socket-1.0.1.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.socket.SocketTransport` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../SocketTransport.java` |
| Script model | `com.pilotfish.eip.modules.socket.lang.*` |
| Transport type string | `Generic Socket` |
| Description | `Communicate with a socket via script (kind of custom communication protocol) and connect to remote socket.` |
| Help ID | `console.transport.genericsocket` |
| Category | `WEB` |

> Derived from WAR bytecode (CFR). Narrative follows `executeTransport` / `executeLanguage`.

---

# 1. Conceptual model

```text
sendData (synchronized on transport instance)
      |
      v
 Host non-blank? -> new Socket(Host, Port)
      else       -> (Socket) attribute[ExistingSocketName]
      |
      v
 PrintWriter / BufferedReader with CharSet
      |
      v
 rootNode.execute(ScriptDataStorage) -> result TransactionData
      |
      v
 copy response stream into EIPCache; data.setDataStream(cache)
      |
      +-- CallbackListenerName set?
              -> TriggerableListenerUtils.trigger(callback, response, result, this)
      |
      finally: close in, out, socket  (always)
```

Implements `AbstractConfiguration` and `AbstractReferencedListeners`. Configuration completeness requires a non-null `rootNode` with `isConfigurationComplete() == true`.

---

# 2. High-level behavior

1. **Socket acquisition**
   - If **Host** trimmed length > 0 -> `new Socket(host, port)`.
   - Else cast attribute named by **Existing Socket** (`ExistingSocketName`, default `com.pilotfish.eip.socket.CurrentSocket`) to `Socket`.
2. Wrap streams with **Char Set**.
3. `executeLanguage`: `ScriptDataStorage(in, out, socket, data)` then `rootNode.execute(storage)`.
4. Cache response via `EIPCacheManager.getDefaultCache(response.available())` + `DataUtil.copyAndClose`; set on original `data`.
5. Optional callback trigger with **result** `TransactionData` (not always identical to original).
6. **Always closes** reader, writer, and socket in `finally` — including when an existing shared socket was used.
7. Any `Throwable` -> `EIPException("Error executing Socket transport", e)`.

`sendData` is `synchronized` on the transport instance (serializes concurrent use of one module instance).

---

# 3. Configuration reference

## 3.1 Module-specific options

| UI label | Tag | Type | Default | Tab | Required | Nuances |
|----------|-----|------|---------|-----|----------|---------|
| Host | `Host` | String | `""` | Basic | No* | When blank, Existing Socket path is used |
| Port | `Port` | Integer | `1` | Basic | No* | Used only when Host set; min 1 |
| Existing Socket | `ExistingSocketName` | String | `com.pilotfish.eip.socket.CurrentSocket` | Basic | No | Attribute key holding a live `Socket` |
| Char Set | `CharSet` | String | `US-ASCII` | Basic | Yes | Applied to InputStreamReader / OutputStreamWriter |
| Response Listener | `CallbackListenerName` | Listener | `""` | Basic | No | Programmable listener; rename-tracked |
| *(Socket script)* | *(embedded XML `Root`)* | SocketModules | empty Root | UI panel | Yes | Completeness from `rootNode` |

\* Host/Port are not marked required in the descriptor (both `false`); runtime needs either Host or a valid Existing Socket attribute.

### Persistence

- `readConfiguration`: locates child element `Root`, builds `SocketRootNode` via `SocketNodeFactory.createNodeInstance`; paints UI; default empty `SocketRootNode` if missing.
- `writeConfiguration`: appends `rootNode.getConfigurationElement(parent)`.
- `getConfigurationHash`: base hash + `rootNode.generateHash()` when present.

## 3.2 Socket scripting language (summary)

Nodes under `com.pilotfish.eip.modules.socket.lang` implement a tree of protocol steps (send literals / transaction data, read until delimiter, loops, etc.). Execution context is `ScriptDataStorage` holding Reader, Writer, Socket, and the live `TransactionData`. Deep node catalog is shared conceptually with the Generic Socket **listener**; the transport drives the same root executor after client connect.

## 3.3 Inherited AbstractTransport

Standard complete/error wrapping around `executeTransport`. Batch sync `false`. Listener rename methods update `CallbackListenerName`.

---

# 4. Transaction attributes

## 4.1 Consumed

| Attribute key (configurable) | Usage |
|------------------------------|-------|
| Value of `ExistingSocketName` (default `com.pilotfish.eip.socket.CurrentSocket`) | Must be a `java.net.Socket` when Host is blank |
| Script-defined attributes | May be read/written by socket language nodes |

## 4.2 Written / mutated

| Effect | Detail |
|--------|--------|
| `data` stream | Replaced with cached response bytes |
| Callback | Separate trigger with `result` transaction from script storage |

---

# 5. Worked example — connect and scripted request/response

- Host: `hl7.partner.local`
- Port: `2575`
- CharSet: `UTF-8`
- Existing Socket: unused (Host set)
- Response Listener: `HL7-Ack-Handler`
- Script: write transaction payload, read until `</HL7>` (or protocol-specific terminator nodes)

Behavior: TCP connect, script I/O, body becomes response, ack handler listener fires with response stream.

---

# 6. Known quirks and caveats

1. **Closes Existing Socket** — `finally` always closes the socket, so “reuse” lasts only for this transport execution unless callers reopen.
2. **Null Host vs empty** — uses string null/trim checks; whitespace-only Host falls through to attribute path.
3. **`response.available()` for cache sizing** — may under-allocate hints for some streams; copy still drains fully.
4. **Synchronization** — instance-level lock can bottleneck high concurrency; scale with multiple transport instances/routes.
5. **Incomplete script** — `isConfigurationComplete()` false blocks activation in console validation.
6. **Callback + error** — response copy failures throw before callback; partial close errors in finally are ignored.

---

# 7. Operational recommendations

| Goal | Guidance |
|------|----------|
| Protocols with sessions | Prefer Host:Port per call unless a prior stage explicitly sets a socket attribute **and** you accept forced close |
| Character data | Match CharSet to peer encoding (HL7, XML APIs) |
| Response branching | Use Response Listener for ack/error fan-out |
| Debugging | Dump incomplete Root XML from route config; verify node completeness flags |

---

# 8. Source index (this WAR)

| Topic | Path under `war-pipeline/decompiled/eip-26R1.11/` |
|-------|---------------------------------------------------|
| Generic Socket transport | `com/pilotfish/eip/modules/socket/SocketTransport.java` |
| Script language package | `com/pilotfish/eip/modules/socket/lang/` |
| Abstract transport | `com/pilotfish/eip/extend/AbstractTransport.java` |
| Module JAR | `war-pipeline/jars/eip-26R1.11/xcs-modules-socket-1.0.1.jar` |

---

# 9. Pipeline provenance

```text
PilotFish WARs/eip.war.hs.26R1.11
  -> xcs-modules-socket-1.0.1.jar
  -> CFR decompile
  -> Documents/Transports/26R1.11/PilotFish-Generic-Socket-Transport-Reference-26R1.11.(md|pdf)
```

*Deep-dive documentation from WAR decompile -- Generic Socket Transport -- 26R1.11 -- August 2026.*

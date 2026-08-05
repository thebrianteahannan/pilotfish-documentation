---
title: "PilotFish Generic Socket Listener -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This is a **TCP server with a visual protocol script**. Clients connect to a port; the listener runs a tree of Read, Write, and Switch nodes to handshake, read payload bytes into a transaction, and optionally keep the socket open for a synchronous reply from the route.

![At a glance (plain English)](../../_shared/overview-images/overview-generic-socket-listener.png){ width=95% }

- **Accepts** TCP connections on a configured port.
- **Executes** a socket script (Root -> Read/Write/Switch nodes).
- **Dispatches** script result cache as transaction data.
- **Optional** keep-open mode stores `Socket` on an attribute.

\newpage

# Purpose

Deep dive into the **Generic Socket** listener in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-socket-1.0.1.jar` |
| Core JAR | `xcs-core-1.2.6.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.socket.SocketListener` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../SocketListener.java` |
| Listener type string | `Generic Socket` |
| Description | `Listen with a socket via script (kind of custom communication protocol)` |
| Help ID | `console.listener.generic_socket` |

> Derived from WAR bytecode (CFR). Narrative follows executable logic in decompiled sources.


# 1. High-level behavior

1. **Engage / startListening:** background thread calls `openSocketForConnections()`.
2. **Bind:** `ServerSocket` on **Port** with 5-second accept timeout (allows clean shutdown polling).
3. **Accept loop:** while `listening`, accept client; on timeout continue loop.
4. **handleRequest:** wrap streams with **Char Set**; build `ScriptDataStorage`; execute `SocketRootNode`.
5. **Dispatch:** `dispatchListeners` with result stream and attributes from storage.
6. **Close:** unless **Keep Socket Open for Response**, close writer, reader, socket.

```text
openSocketForConnections()
  while listening:
    accept (5s timeout)
    handleRequest(socket)
      rootNode.execute(storage)
      [KeepConnection?] set CurrentSocket attr
      dispatchListeners(dataStream, attrs)
      [else] close socket
```

**Sequential processing:** one client is fully handled before next accept returns.

---

# 2. Configuration reference

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| Port | `Port` | required | 1..MAX_INT |
| Char Set | `CharSet` | `US-ASCII` | Reader/Writer encoding |
| Keep Socket Open for Response | `KeepConnection` | false | Advanced tab |

**Socket script:** configured via `SocketModulesConfigurationItem` (visual editor). Persisted as `<Root>` child element in route XML. Default empty `SocketRootNode` if missing.

`isConfigurationComplete()` requires Port, CharSet, and complete root script tree.

---

# 3. Socket script language

Root supports children: **Read**, **Write**, **Switch** (`SocketRootNode`).

## Read node (`SocketReadNode`)

| Attribute | Purpose |
|-----------|---------|
| `timeout` | Socket read timeout ms (default 1000) |
| `actionType` | `ReadBefore`, `ReadWith`, or `ReadLength` |
| `matchString` | Delimiter for Before/With |
| `length` | Byte count for ReadLength |
| `destination` | `TransactionData`, `TransactionAttribute`, `TransactionDataXPath`, or `variable` |

## Write node

Sends literal or variable-bound data to client (see `SocketWriteNode`).

## Switch node

Branches script on matched read content (`SocketSwitchNode` / `SocketCaseNode`).

`ScriptDataStorage` maintains variable hashtable, data cache (transaction payload), and optional original transaction data clone.

---

# 4. Transaction attributes

| Attribute | Type | When |
|-----------|------|------|
| `com.pilotfish.eip.socket.CurrentSocket` | `Socket` | KeepConnection=true after script |

Registered in descriptor. Destination nodes may set additional attributes per script configuration.

---

# 5. Worked example (length-prefix read)

Port=9000, CharSet=UTF-8, script: ReadLength 256 -> destination TransactionData, KeepConnection=false.

Client connects, sends 256 bytes; listener dispatches those bytes as one transaction and closes socket.

---

# 6. Known quirks

1. **Single-threaded accept handling** -- no thread pool for concurrent clients.
2. **5s accept timeout** -- normal; not an error.
3. **Errors in handleRequest** logged but socket may stay open if KeepConnection true without explicit close on error.
4. **Help ID** `console.listener.generic_socket` (class name is `SocketListener`).
5. **Configuration hash** includes script tree hash for change detection.

---

# 7. Operational recommendations

- Keep scripts minimal; test Read timeouts against slow clients.
- Use KeepConnection only with synchronous response transports that write back to `CurrentSocket`.
- Prefer dedicated protocol listeners (HL7 LLP) when standard framing exists.

---

# 8. Source index

| Topic | Path |
|-------|------|
| SocketListener | `com/pilotfish/eip/modules/socket/SocketListener.java` |
| SocketRootNode / Read / Write / Switch | `com/pilotfish/eip/modules/socket/lang/` |
| ScriptDataStorage | `com/pilotfish/eip/modules/socket/lang/ScriptDataStorage.java` |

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

---
title: "PilotFish UDP Transport -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This transport **fires the message as a single UDP packet** to a host and port. There is no TCP handshake, no acknowledgment from the peer in this module, and a hard size ceiling — think “best-effort datagram outbox,” not a reliable file drop.

![At a glance (plain English)](../../_shared/overview-images/overview-udp-transport.png){ width=95% }

- **Buffers** the entire transaction body into memory.
- **Rejects** payloads larger than **65507** bytes (max practical UDP payload).
- **Sends** one `DatagramPacket` to the configured host/port.
- **Closes** the ephemeral `DatagramSocket` afterward.

\newpage

# Purpose

This document is a **deep dive** into the **UDP** transport as shipped in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-socket-1.0.1.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.socket.UDPTransport` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../UDPTransport.java` |
| Transport type string | `UDP` |
| Description | `Sends transaction contents as a UDP packet` |
| Help ID | `console.transport.udp` |
| Category | `WEB` |

> Derived from WAR bytecode (CFR). Narrative follows executable logic in `executeTransport`.

---

# 1. Conceptual model

```text
TransactionData.dataStream
        |
        v
 IOUtils.toByteArray
        |
        +-- length > 65507? -> EIPException
        |
        v
 DatagramPacket(bytes, InetAddress(host), port)
        |
        v
 new DatagramSocket().send(packet)
        |
        v
 socket.close() (finally; warn on close failure)
```

Implements `AbstractConfiguration`.

---

# 2. High-level behavior (`executeTransport`)

1. Read **Destination Host/IP** (`DestHost`) and **Destination Port** (`DestPort`).
2. Buffer entire stream with `IOUtils.toByteArray`.
3. If `contents.length > 65507` throw `EIPException` with sizes.
4. Resolve `InetAddress.getByName(dsthost)`; build `DatagramPacket`.
5. Open unbound client `DatagramSocket`, `send(packet)`.
6. `IOException` -> `EIPException("Error executing UDP transport", e)`.
7. `finally`: close socket; log warn if close throws.

Success completes the transaction. No response is waited for or written back.

---

# 3. Configuration reference

## 3.1 Module-specific options

| UI label | Tag | Type | Default | Tab | Required | Nuances |
|----------|-----|------|---------|-----|----------|---------|
| Destination Host/IP | `DestHost` | String | `""` | Basic | Yes | DNS or IP; lookup failure surfaces as I/O/EIP error |
| Destination Port | `DestPort` | Integer | `-1` | Basic | Yes | UI range **1–65535**; default `-1` is invalid until configured |

Constants in class: `MAX_UDP_PAYLOAD_SIZE = 65507`, `MAX_UDP_PORT = 65535` (port max used in config item constructor).

## 3.2 Inherited AbstractTransport / AbstractEIPModule

| Behavior | Detail |
|----------|--------|
| Lifecycle | Standard `sendData` / complete / error wrap |
| Batch sync | `false` |
| Extra tabs | None beyond module items |

---

# 4. Transaction attributes

## 4.1 Written

None.

## 4.2 Consumed

None specifically. OGNL/enhanced values on host/port may still be resolved by `ConfigurationManager` when the model enables them.

---

# 5. Worked example — HL7 ADT snip over UDP

- DestHost: `10.0.5.20`
- DestPort: `5140`
- Payload: ER7 ADT string under 64 KB

Behavior: one datagram sent; if the receiver is down, UDP still “succeeds” from the transport’s perspective unless the local send path throws (e.g. network unreachable).

---

# 6. Known quirks and caveats

1. **Default port `-1`** — incomplete configs fail at runtime rather than with a friendly “port not set” before send.
2. **Full memory buffer** — no streaming datagram fragmentation; oversize fails hard.
3. **No ACK** — success only means the OS accepted the send, not that an application received it.
4. **IPv6/DNS** — dependent on JVM `InetAddress` resolution.
5. **Close errors swallowed** to warn logs — do not mask send failures (those still throw).
6. **Null socket on early fail** — finally still calls `socket.close()`; NPE risk is caught as `Throwable` and logged.

---

# 7. Operational recommendations

| Goal | Guidance |
|------|----------|
| Reliable delivery | Prefer TCP Generic Socket / HL7 MLLP / HTTP when loss is unacceptable |
| Size | Keep payloads well under 65507; watch MTU/path fragmentation for large packets |
| Monitoring | Pair with application-level ACK if the protocol provides one |
| Firewall | Allow egress UDP to DestPort from eiPlatform hosts |

---

# 8. Source index (this WAR)

| Topic | Path under `war-pipeline/decompiled/eip-26R1.11/` |
|-------|---------------------------------------------------|
| UDP transport | `com/pilotfish/eip/modules/socket/UDPTransport.java` |
| Abstract transport | `com/pilotfish/eip/extend/AbstractTransport.java` |
| Module JAR | `war-pipeline/jars/eip-26R1.11/xcs-modules-socket-1.0.1.jar` |

---

# 9. Pipeline provenance

```text
PilotFish WARs/eip.war.hs.26R1.11
  -> xcs-modules-socket-1.0.1.jar
  -> CFR decompile
  -> Documents/Transports/26R1.11/PilotFish-UDP-Transport-Reference-26R1.11.(md|pdf)
```

*Deep-dive documentation from WAR decompile -- UDP Transport -- 26R1.11 -- August 2026.*

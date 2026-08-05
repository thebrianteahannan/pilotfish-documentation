---
title: "PilotFish UDP Listener -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

A **UDP datagram receiver**. It binds to a port, waits for packets, and starts one PilotFish transaction per datagram with the sender host, ports, and payload size on attributes.

![At a glance (plain English)](../../_shared/overview-images/overview-udp-listener.png){ width=95% }

- **Binds** to **Listen Port** on engage.
- **One transaction** per received datagram.
- **Payload** up to 65507 bytes (max UDP size).
- **Connectionless** -- no session state between packets.

\newpage

# Purpose

Deep dive into the **UDP** listener in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-socket-1.0.1.jar` |
| Core JAR | `xcs-core-1.2.6.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.socket.UDPListener` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../UDPListener.java` |
| Listener type string | `UDP` |
| Description | `Listens for UDP messages on a given port` |
| Help ID | `console.listener.udp` |

> Derived from WAR bytecode (CFR). Narrative follows executable logic in decompiled sources.


# 1. High-level behavior

1. **Engage:** validate config; start `UDPConsumeThread` on NTM thread factory.
2. **Bind:** `new DatagramSocket(listen_port)`.
3. **Loop:** while `listening`, `socket.receive(packet)`.
4. **Dispatch:** copy payload bytes; set four UDP attributes; `notifyListeners`.
5. **Disengage:** `setListening(false)`; close datagram socket (unblocks receive).

```text
engageListener()
  UDPConsumeThread(port).start()
    setListening(true)
    while listening:
      receive -> notifyListeners(payload, attrs)
disengageListener() -> consumeThread.close()
```

---

# 2. Configuration reference

| Label | Tag | Type | Default | Notes |
|-------|-----|------|---------|-------|
| Listen Port | `ListenPort` | Integer | required | 1-65535 |

No scheduler, throttling overrides beyond inherited base, or advanced tabs in module descriptor.

---

# 3. Transaction attributes

| Attribute | Type | Meaning |
|-----------|------|---------|
| `com.pilotfish.udp.LocalPort` | Integer | Local bound port |
| `com.pilotfish.udp.RemoteHost` | String | `packet.getAddress().toString()` |
| `com.pilotfish.udp.RemotePort` | Integer | Sender port |
| `com.pilotfish.udp.PayloadLength` | Integer | `packet.getLength()` |

Payload is raw byte array (not decoded to string).

---

# 4. Worked example

Listen Port=5140. Syslog-style senders emit UDP packets; each packet triggers one route with sender metadata on attributes.

---

# 5. Known quirks

1. **Buffer size 65507** -- larger datagrams truncated by OS/stack.
2. **Remote host** uses `InetAddress.toString()` (may include slash prefix).
3. **No explicit socket reuse** options exposed.
4. **IOException while listening** raises listener error unless shutting down.
5. **Single consumer thread** -- high packet rates may backlog in OS buffer.

---

# 6. Operational recommendations

- Pair with **UDP Transport** for reply datagrams using attribute host/port.
- Monitor OS UDP buffer drops under burst load.
- Do not expect ordering or delivery guarantees.

---

# 7. Source index

| Topic | Path |
|-------|------|
| UDPListener | `com/pilotfish/eip/modules/socket/UDPListener.java` |
| UDPTransport | `com/pilotfish/eip/modules/socket/UDPTransport.java` |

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

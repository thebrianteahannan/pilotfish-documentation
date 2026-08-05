---
title: "PilotFish Serial Listener -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Connects to a **serial port** (RS-232, USB-serial, etc.) and emits a transaction whenever data arrives -- by available bytes, fixed packet size, or delimiter-terminated messages.

![At a glance (plain English)](../../_shared/overview-images/overview-serial-listener.png){ width=95% }

- **Opens** port via jSerialComm (`SerialPort.getCommPort`).
- **Three listening methods:** Available, Packet, Message.
- **Configurable** baud, data bits, stop bits, parity, flow control.
- **Each chunk** calls `notifyListeners(bytes)` with no extra attributes.

\newpage

# Purpose

Deep dive into the **Serial** listener in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-serialcomm-1.0.1.jar` |
| Core JAR | `xcs-core-1.2.6.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.serialcomm.SerialPortListener` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../SerialPortListener.java` |
| Listener type string | `Serial` |
| Description | `Listens for data via specified serial device` |
| Help ID | `(none in class)` |

> Derived from WAR bytecode (CFR). Narrative follows executable logic in decompiled sources.


# 1. High-level behavior

1. **Engage:** `JSerialCommImpl.startListening()` validates parameters and opens port.
2. **Listener attachment:** based on **Listening Method**, registers `JSerialCommDataListener`, `JSerialCommPacketListener`, or `JSerialCommMessageListener`.
3. **Data event:** implementation calls `SerialPortListener.handleBytes(byte[])`.
4. **Dispatch:** `notifyListeners(bytes)` -- no transaction attributes registered.
5. **Disengage:** remove data listener; `closePort()`.

Implementation class: `JSerialCommImpl` (all configuration in its descriptor).

---

# 2. Configuration reference

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| Serial Port Descriptor | `SerialPortDescriptor_jSerialComm` | `/dev/ttyS0` | OS port name (e.g. COM3) |
| Baud Rate | `SerialPortBaudRate_jSerialComm` | 9600 | |
| Data Bits | `SerialPortNumDataBits_jSerialComm` | 8 | |
| Stop Bits | `SerialPortStopBits_jSerialComm` | 1 Bit | 1 / 1.5 / 2 Bits |
| Parity | `SerialPortParityBits_jSerialComm` | None | None, Odd, Even, Mark, Space |
| Flow Control | `SerialPortFlowControl_jSerialComm` | None | RTS/CTS/DSR/DTR/XONXOFF flags |
| Listening Method | `SerialPortListeningMethod_jSerialComm` | Available | Available / Packet / Message |
| Packet Size | `SerialPortEventPacketSize_jSerialComm` | 8 | When Packet |
| Message Delimiter | `SerialPortMessageDelimiter_jSerialComm` | `""` | When Message |
| Message Delimiter Encoding | `SerialPortMessageDelimiterEncoding_jSerialComm` | UTF-8 | When Message |

---

# 3. Listening method algorithms

| Method | Behavior |
|--------|----------|
| **Available** | Fire when any bytes available (`JSerialCommDataListener`) |
| **Packet** | Accumulate until packet size bytes received |
| **Message** | Read until delimiter byte sequence (encoded) seen |

Invalid baud, data bits, stop/parity/flow mapping, packet size <1, or bad delimiter encoding logs error and aborts engage.

---

# 4. Transaction attributes

None registered. Payload is raw bytes only.

---

# 5. Worked example

COM4, 115200 baud, Message method, delimiter `\r\n`, UTF-8.

Each line-terminated message from device becomes one transaction with line bytes as input.

---

# 6. Known quirks

1. **Default descriptor `/dev/ttyS0`** -- change for Windows (`COMx`) or macOS (`/dev/cu.*`).
2. **Duplicate null/empty check** for message delimiter (same error message).
3. **No scheduling tab** in serial descriptor.
4. **Stop bits mapping** uses jSerialComm integer codes (1.5 -> 2, etc.).

---

# 7. Operational recommendations

- Use Message method for line-oriented devices; Packet for fixed-frame hardware.
- Match flow control with device (often None for simple RS-232).
- Ensure exclusive port access (no other terminal programs).

---

# 8. Source index

| Topic | Path |
|-------|------|
| SerialPortListener | `com/pilotfish/eip/modules/serialcomm/SerialPortListener.java` |
| JSerialCommImpl | `com/pilotfish/eip/modules/serialcomm/impl/JSerialCommImpl.java` |
| JSerialComm*Listener | `com/pilotfish/eip/modules/serialcomm/impl/` |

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

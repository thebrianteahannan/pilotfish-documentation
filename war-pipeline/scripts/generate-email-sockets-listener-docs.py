#!/usr/bin/env python3
"""Generate deep-dive MD + PDF for email/sockets/protocol listeners (26R1.11 batch)."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "Documents" / "Listeners" / "26R1.11"
VERSION = "26R1.11"
DATE = "August 4, 2026"

INHERITED = """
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
"""

DOCS = [
    {
        "slug": "Email-POP3-IMAP",
        "overview": "overview-email-pop3-imap-listener",
        "title": "PilotFish Email (POP3/IMAP) Listener -- Complete Reference (26R1.11 WAR)",
        "type": "Email (POP3/IMAP)",
        "jar": "xcs-modules-email-1.0.1.jar",
        "class": "com.pilotfish.eip.modules.email.EmailListener",
        "path": "com/pilotfish/eip/modules/email/EmailListener.java",
        "desc": "Monitors a specified POP3/IMAP account for new emails.",
        "help": "console.listener.email",
        "plain": "Think of this as a **mailbox watcher**. On a timer it logs into a POP3 or IMAP server, reads messages from a folder, turns each match into a PilotFish transaction, then optionally moves or flags the mail.",
        "bullets": [
            "**Polls** a mail folder on a fixed interval.",
            "**Filters** by exact subject and/or sender address list.",
            "**Extracts** message body or attachments as transaction data.",
            "**Post-processes** with move, flag, and delete options.",
        ],
        "body": """
# 1. High-level behavior

1. **Engage:** single-thread scheduler runs `doListening()` every **Polling interval** (seconds), initial delay 1 second.
2. **Connect:** Jakarta Mail `Store` using POP3 (`pop3`/`pop3s`) or IMAP (`imap`/`imaps`) with optional SSL or STARTTLS.
3. **Open folder:** **Folder to poll** (default `Inbox`) opened READ_WRITE (`Folder.open(2)`).
4. **Search:** optional `SubjectTerm` and/or `FromStringTerm` (OR across senders, AND with subject).
5. **Process each message:** optional S/MIME decrypt/verify, extract body or attachments, `notifyListeners`.
6. **Post-process per message:** mark deleted/flagged/answered/unread; optional copy to **Target folder** then mark deleted.
7. **Close:** folder closed with `expunge=true`; store closed.

```text
engageListener()
  scheduleAtFixedRate(doListening, 1s, PollingInterval)
  [Restart Listener?] sleep(RestartTimeout) -> restart()

doListening()
  connect Store -> open PollingEmailFolder
  messages = search(term) or getMessages()
  for each message: processMessage()
  folder.close(true); store.close()
```

---

# 2. Configuration reference

## 2.1 Basic

| Label | Tag | Type | Default | Notes |
|-------|-----|------|---------|-------|
| Protocol | `Protocol` | Choice | POP3 | POP3 or IMAP |
| Polling interval | `PollingInterval` | Time (s) | required | Between polls |
| Server | `Host` | String | `""` | Required |
| User name | `UserName` | String | `""` | Credentials tab |
| Password | `Password` | Password | `""` | Credentials tab |
| Subject restriction | `SubjectRestrictions` | String | `""` | Exact subject match via `SubjectTerm` |
| Sender restriction | `SenderRestrictions` | List | `""` | Comma-separated; OR `FromStringTerm` |
| Folder to poll | `PollingEmailFolder` | String | `Inbox` | Required |

## 2.2 Advanced

| Label | Tag | Default | Nuances |
|-------|-----|---------|---------|
| Port | `Port` | `110` | Use 995 (POP3 SSL) or 993 (IMAP SSL) when SSL enabled |
| SSL | `SSLEnabled` | false | Switches to `pop3s`/`imaps`; sets `SSLSocketFactory` |
| STARTTLS | `StartTLS` | false | `starttls.enable` + `starttls.required` |
| Get data from | `DataInAttachment` | false (Email body) | true = Attachment mode |
| Load attachment(s) | `LoadAttachments` | false | Visible when DataInAttachment=false; loads extras to attrs |

Mail timeouts fixed at 20s: `mail.{protocol}.timeout` and `.connectiontimeout`.

## 2.3 Post-process tab

| Label | Tag | Default |
|-------|-----|---------|
| Move to target folder | `MoveToTarget` | true |
| Target folder | `TargetEmailFolder` | `Trash` |
| Mark unread | `MarkUnread` | true |
| Mark answered | `MarkAnswered` | false |
| Flag | `MarkFlagged` | false |
| Mark deleted | `MarkDeleted` | false |

**Move algorithm:** reconnect store, `copyMessages` to target, set DELETED on source. Expunge on folder close.

## 2.4 Restart

| Label | Tag | Default |
|-------|-----|---------|
| Restart Listener | `RestartListener` | false |
| Restart period | `RestartTimeout` | `3600` s | Visible when restart enabled |

Background thread disengages and re-engages listener after period (unless already stopped).

## 2.5 Security tab (S/MIME)

| Label | Tag | Default |
|-------|-----|---------|
| Decrypt Message | `DECRYPT_MESSAGE` | false |
| Private S/MIME Certificate Keystore | `PRIVATE_SMIME_KEYSTORE_FILE` | `""` |
| Keystore Password | `PRIVATE_KEYSTORE_PASSWORD` | `""` |
| Verify Signature | `VERIFY_SIGNATURE` | false |
| Throw Exception On Invalid Signature | `THROW_EXCEPTION_ON_INVALID_SIGNATURE` | false |

Decrypt requires `application/pkcs7-mime` content type.

## 2.6 Scheduling tab

Inherited scheduler descriptor (Email listener calls `getSchedulerConfigurationDescriptor()`).

---

# 3. Message processing algorithms

## 3.1 Content modes

| Message content | DataInAttachment=false | DataInAttachment=true |
|-----------------|------------------------|------------------------|
| String body | `processString` -> bytes | `processBodyPart` on message |
| Multipart | Body part 0; optional LoadAttachments | Parts 1..n with disposition attachment or null |
| InputStream | Read to bytes | N/A typical |

## 3.2 Attachments to attributes

When **Load attachment(s)** true, walks multipart tree; sets `com.pilotfish.email.attachments.{filename}` to cache streams and `com.pilotfish.email.attachments.list` semicolon list.

## 3.3 Multiple transactions per message

Attachment mode dispatches **one transaction per attachment**. Body mode dispatches once (plus attachment attrs on body tx when LoadAttachments enabled).

---

# 4. Transaction attributes

| Attribute | Type | Meaning |
|-----------|------|---------|
| `com.pilotfish.email.FromAddress` | String | From header |
| `com.pilotfish.email.SubjectLine` | String | Subject |
| `com.pilotfish.email.SentDate` | String | `yyyy-MM-dd HH:mm:ss.SSS Z` |
| `com.pilotfish.email.ReceivedDate` | String | Same format |
| `com.pilotfish.email.attachment.FileName` | String | When part has filename |
| `com.pilotfish.email.attachment.FileExtension` | String | Parsed extension |
| `com.pilotfish.email.header.{name}` | String | All MIME headers |
| `com.pilotfish.email.attachments.{name}` | InputStream | LoadAttachments mode |
| `com.pilotfish.email.attachments.list` | String | Semicolon-separated names |

Date format constant: `TRANSACTION_ATTRIBUTE_DATE_FORMAT`.

---

# 5. Worked example (body + move)

Protocol=IMAP, PollingInterval=60, Folder=Inbox, SubjectRestrictions=INVOICE, MoveToTarget=true, TargetEmailFolder=Processed, DataInAttachment=false.

Each poll: all Inbox messages with subject exactly `INVOICE` dispatch once with HTML/text body bytes and header attributes; each copied to Processed and marked deleted on source.

---

# 6. Known quirks

1. **No UNSEEN filter** — every poll re-processes all folder messages matching search (not only new mail).
2. **Subject restriction** is exact match (`SubjectTerm`), not substring.
3. **Multipart body** uses part index 0 only for body mode.
4. **Attachment loop** starts at index 1 (`for (i=1; i<count)`), skipping part 0.
5. **Restart thread** runs independently of poll scheduler.
6. **Mark unread** sets SEEN flag false after processing.

---

# 7. Operational recommendations

- Use IMAP + move-to-folder for idempotent pickup; POP3 delete semantics vary by provider.
- Enable SSL or STARTTLS for production; align port with protocol.
- For one-attachment-per-transaction pipelines, use Attachment mode.
- Test S/MIME keystore path via route resource loader before production.

---

# 8. Source index

| Topic | Path |
|-------|------|
| EmailListener | `com/pilotfish/eip/modules/email/EmailListener.java` |
| SMIMEEncryptionUtils | `com/pilotfish/eip/util/SMIMEEncryptionUtils.java` (xcs-core) |
| AbstractListener | `com/pilotfish/eip/extend/AbstractListener.java` |
""",
    },
    {
        "slug": "SMTP-Server",
        "overview": "overview-smtp-server-listener",
        "title": "PilotFish SMTP Server Listener -- Complete Reference (26R1.11 WAR)",
        "type": "SMTP Server",
        "jar": "xcs-modules-smtp-1.0.2.jar",
        "class": "com.pilotfish.eip.modules.smtp.SmtpListener",
        "path": "com/pilotfish/eip/modules/smtp/SmtpListener.java",
        "desc": "Accepts SMTP messages as new Transactions",
        "help": "(none in class)",
        "plain": "This listener **runs an SMTP server** inside PilotFish. Mail clients connect on a TCP port, deliver a message, and the listener turns each accepted message into a route transaction while optional TLS and IP whitelisting protect the endpoint.",
        "bullets": [
            "**Listens** on a configurable port (default 25).",
            "**Queues** accepted messages for background processing.",
            "**Dispatches** body as string stream with envelope and header attributes.",
            "**Supports** TLS None / Optional / Required.",
        ],
        "body": """
# 1. High-level behavior

1. **Engage:** `startMailServer()` builds `SmtpServerConfig` and starts SubEtha `MailServer` bound to all interfaces (`0.0.0.0`).
2. **Accept:** incoming SMTP session parsed; whitelist checked via `WhiteListSocket`.
3. **Receive:** `MessageReaderFactory` callback enqueues `SmtpMessage` on `LinkedBlockingQueue` (capacity 100).
4. **Process:** on `startListening()`, fixed pool of **3** threads drain queue; each calls `dispatchListeners` with body stream.
5. **Disengage:** mail server closed; processor threads shut down (10s await, then `shutdownNow`).

```text
engageListener() -> MailServer.start()
SMTP DATA -> readerFunction -> theQueue.add(msg)
processor thread -> dispatchListeners(StringInputStream(body), attrs)
disengageListener() -> MailServer.close()
```

---

# 2. Configuration reference

| Label | Tag | Type | Default | Notes |
|-------|-----|------|---------|-------|
| Server Hostname | `ServerHostname` | String | `""` | EHLO/HELO response name; required |
| Listen Port | `ServerPort` | Integer | `25` | Required |
| White List | `WhiteList` | List | `""` | Accept connections from these hosts |
| Use TLS | `TlsSetting` | Radio | `Optional` | `None`, `Optional`, `Required` |

`TlsSetting` maps to `SmtpServerConfig.TlsOption`: None disables TLS; Required sets `isRequireTls()`.

**Not exposed in UI:** processor thread count (`procThreads = 3`) and queue size (100) are hardcoded.

---

# 3. Dispatch algorithm

For each dequeued message:

```java
attrs.setAttribute("com.pilotfish.smtp.EnvelopeFrom", msg.getFrom());
attrs.setAttribute("com.pilotfish.smtp.EnvelopeTo", Arrays.asList(msg.getEnvRecipients()));
attrs.setAttribute("com.pilotfish.smtp.MessageHeaders", msg.getHeaders());
dispatchListeners(new StringInputStream(msg.getBody()), attrs);
```

Uses `dispatchListeners` (not `notifyListeners`) — inherits synchronous response handling from `AbstractListener` when route configured for sync.

---

# 4. Transaction attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `com.pilotfish.smtp.EnvelopeFrom` | String | SMTP MAIL FROM |
| `com.pilotfish.smtp.EnvelopeTo` | List | RCPT TO addresses |
| `com.pilotfish.smtp.MessageHeaders` | String | Parsed message headers |

Registered via `SmtpTransactionAttributes` enum in descriptor.

---

# 5. Worked example

Listen Port=2525, ServerHostname=`mail.example.com`, White List=`127.0.0.1,10.0.0.5`, TlsSetting=Optional.

Local MTA delivers to port 2525; only listed IPs connect; each message body becomes transaction input with envelope metadata on attributes.

---

# 6. Known quirks

1. **Default whitelist in constructor** includes `127.0.0.1` but UI list overrides on engage.
2. **Queue is bounded (100)** — backpressure behavior depends on SubEtha server when full.
3. **`isTriggerable()` returns false** — not invokable via Programmable Trigger.
4. **UnknownHostException** in config build is swallowed (empty catch).
5. **`stopListening()` stops mail server** even if called outside normal disengage path.

---

# 7. Operational recommendations

- Run on non-privileged port (>1024) unless container grants cap_net_bind_service.
- Populate White List with relay sources; empty list behavior depends on `WhiteListSocket` implementation.
- Use Required TLS when exposing beyond localhost.
- Size downstream route for 3 concurrent SMTP message processors.

---

# 8. Source index

| Topic | Path |
|-------|------|
| SmtpListener | `com/pilotfish/eip/modules/smtp/SmtpListener.java` |
| MailServer / SmtpServerConfig | `com/pilotfish/eip/modules/smtp/` |
| SmtpMessage | `com/pilotfish/eip/modules/smtp/subetha/SmtpMessage.java` |
| AbstractListener | `com/pilotfish/eip/extend/AbstractListener.java` |
""",
    },
    {
        "slug": "Generic-Socket",
        "overview": "overview-generic-socket-listener",
        "title": "PilotFish Generic Socket Listener -- Complete Reference (26R1.11 WAR)",
        "type": "Generic Socket",
        "jar": "xcs-modules-socket-1.0.1.jar",
        "class": "com.pilotfish.eip.modules.socket.SocketListener",
        "path": "com/pilotfish/eip/modules/socket/SocketListener.java",
        "desc": "Listen with a socket via script (kind of custom communication protocol)",
        "help": "console.listener.generic_socket",
        "plain": "This is a **TCP server with a visual protocol script**. Clients connect to a port; the listener runs a tree of Read, Write, and Switch nodes to handshake, read payload bytes into a transaction, and optionally keep the socket open for a synchronous reply from the route.",
        "bullets": [
            "**Accepts** TCP connections on a configured port.",
            "**Executes** a socket script (Root -> Read/Write/Switch nodes).",
            "**Dispatches** script result cache as transaction data.",
            "**Optional** keep-open mode stores `Socket` on an attribute.",
        ],
        "body": """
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

1. **Single-threaded accept handling** — no thread pool for concurrent clients.
2. **5s accept timeout** — normal; not an error.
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
""",
    },
    {
        "slug": "UDP",
        "overview": "overview-udp-listener",
        "title": "PilotFish UDP Listener -- Complete Reference (26R1.11 WAR)",
        "type": "UDP",
        "jar": "xcs-modules-socket-1.0.1.jar",
        "class": "com.pilotfish.eip.modules.socket.UDPListener",
        "path": "com/pilotfish/eip/modules/socket/UDPListener.java",
        "desc": "Listens for UDP messages on a given port",
        "help": "console.listener.udp",
        "plain": "A **UDP datagram receiver**. It binds to a port, waits for packets, and starts one PilotFish transaction per datagram with the sender host, ports, and payload size on attributes.",
        "bullets": [
            "**Binds** to **Listen Port** on engage.",
            "**One transaction** per received datagram.",
            "**Payload** up to 65507 bytes (max UDP size).",
            "**Connectionless** — no session state between packets.",
        ],
        "body": """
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

1. **Buffer size 65507** — larger datagrams truncated by OS/stack.
2. **Remote host** uses `InetAddress.toString()` (may include slash prefix).
3. **No explicit socket reuse** options exposed.
4. **IOException while listening** raises listener error unless shutting down.
5. **Single consumer thread** — high packet rates may backlog in OS buffer.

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
""",
    },
    {
        "slug": "Serial",
        "overview": "overview-serial-listener",
        "title": "PilotFish Serial Listener -- Complete Reference (26R1.11 WAR)",
        "type": "Serial",
        "jar": "xcs-modules-serialcomm-1.0.1.jar",
        "class": "com.pilotfish.eip.modules.serialcomm.SerialPortListener",
        "path": "com/pilotfish/eip/modules/serialcomm/SerialPortListener.java",
        "desc": "Listens for data via specified serial device",
        "help": "(none in class)",
        "plain": "Connects to a **serial port** (RS-232, USB-serial, etc.) and emits a transaction whenever data arrives — by available bytes, fixed packet size, or delimiter-terminated messages.",
        "bullets": [
            "**Opens** port via jSerialComm (`SerialPort.getCommPort`).",
            "**Three listening methods:** Available, Packet, Message.",
            "**Configurable** baud, data bits, stop bits, parity, flow control.",
            "**Each chunk** calls `notifyListeners(bytes)` with no extra attributes.",
        ],
        "body": """
# 1. High-level behavior

1. **Engage:** `JSerialCommImpl.startListening()` validates parameters and opens port.
2. **Listener attachment:** based on **Listening Method**, registers `JSerialCommDataListener`, `JSerialCommPacketListener`, or `JSerialCommMessageListener`.
3. **Data event:** implementation calls `SerialPortListener.handleBytes(byte[])`.
4. **Dispatch:** `notifyListeners(bytes)` — no transaction attributes registered.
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

COM4, 115200 baud, Message method, delimiter `\\r\\n`, UTF-8.

Each line-terminated message from device becomes one transaction with line bytes as input.

---

# 6. Known quirks

1. **Default descriptor `/dev/ttyS0`** — change for Windows (`COMx`) or macOS (`/dev/cu.*`).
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
""",
    },
    {
        "slug": "LDAP-Search",
        "overview": "overview-ldap-search-listener",
        "title": "PilotFish LDAP Search Listener -- Complete Reference (26R1.11 WAR)",
        "type": "LDAP Search",
        "jar": "xcs-modules-security-1.0.1.jar",
        "class": "com.pilotfish.eip.modules.ldap.LDAPSearchListener",
        "path": "com/pilotfish/eip/modules/ldap/LDAPSearchListener.java",
        "desc": "Executes a query against an LDAP directory and provides any results as XML",
        "help": "console.listener.ldap_search",
        "plain": "On a schedule this listener **queries an LDAP directory**, authenticates with JNDI, runs your search filter, and delivers **all matching entries as one XML document** (`<XCSData>`) to the route.",
        "bullets": [
            "**Polls** LDAP on **Polling interval**.",
            "**JNDI** `InitialDirContext` with configurable auth.",
            "**Serializes** each entry to `<SearchResult>` XML elements.",
            "**One transaction** per poll (combined results).",
        ],
        "body": """
# 1. High-level behavior

1. **Engage:** scheduler with 1s initial delay, then **Polling interval** seconds.
2. **Connect:** build JNDI env (`LdapCtxFactory`), bind with principal/password.
3. **Search:** `SearchControls` scope from **Scope** choice; `ctx.search(base, filter, controls)`.
4. **Serialize:** `printResults` writes `<XCSData>` with nested attribute elements (multi-value attributes get `index` attribute).
5. **Dispatch:** entire XML string as single `notifyListeners` byte array.
6. **Close** context in finally block.

```text
doListening()
  ctx = InitialDirContext(env)
  results = ctx.search(SearchBase, SearchFilter, controls)
  xml = printResults(results)
  notifyListeners(xml.getBytes())
```

---

# 2. Configuration reference

## 2.1 Connection tab

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| URL | `URL` | `ldap://localhost:389` | Provider URL |
| Use SSL | `UseSSL` | false | Sets `java.naming.security.protocol=ssl` |
| User Name (Principal) | `Username` | `""` | Required |
| Password | `Password` | `""` | Required |
| Authentication Type | `AuthType` | `(None)` | `(None)`, Simple, DIGEST-MD5 |
| Polling interval | `PollingInterval` | required | Seconds |

## 2.2 Search tab

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| Search Base | `SearchBase` | `""` | May be empty |
| Search Filter | `SearchFilter` | `objectClass=*` | LDAP filter |
| Scope | `SearchScope` | One-Level | Object / Subtree / One-Level |
| Max Results | `SearchMaxResults` | 1000 | **Not applied in code** |

Scope mapping: Object=0, One-Level=1, Subtree=2 (default branch when unmatched is Subtree=2).

## 2.3 Advanced tab

| Label | Tag | Default |
|-------|-----|---------|
| Additional Properties | `AdditionalProperties` | table | Extra JNDI env key/value pairs |

---

# 3. XML output format

```xml
<XCSData>
  <SearchResult>
    <cn>value</cn>
    <member index="0">a</member>
    <member index="1">b</member>
  </SearchResult>
</XCSData>
```

Attribute names become element names; values are stringified with `String.valueOf` (no XML escaping in decompiled code).

---

# 4. Transaction attributes

None registered. Entire result is transaction data stream.

---

# 5. Worked example

PollingInterval=300, URL=`ldaps://dir.example.com:636`, UseSSL=true, SearchBase=`ou=users,dc=example,dc=com`, SearchFilter=`(mail=*)`, Scope=Subtree.

Every 5 minutes one transaction containing XML of all matching entries.

---

# 6. Known quirks

1. **Max Results (`SearchMaxResults`) is never passed to `SearchControls.setCountLimit`** — UI value ignored.
2. **No pagination** — large directories produce large single transactions.
3. **XML not escaped** — special characters in LDAP values may break downstream XML parsers.
4. **Default scope index 1** = One-Level in descriptor but else-branch sets Subtree if string unrecognized.

---

# 7. Operational recommendations

- Use narrow filters and Subtree scope carefully on large DNs.
- Prefer SSL (`ldaps://`) for credentials in production.
- Add downstream validation/repair if attribute values contain `<` or `&`.

---

# 8. Source index

| Topic | Path |
|-------|------|
| LDAPSearchListener | `com/pilotfish/eip/modules/ldap/LDAPSearchListener.java` |
| LdapConstants | `com/pilotfish/eip/modules/ldap/LdapConstants.java` |
""",
    },
    {
        "slug": "Execute-Command-Line",
        "overview": "overview-execute-command-line-listener",
        "title": "PilotFish Execute Command Line Listener -- Complete Reference (26R1.11 WAR)",
        "type": "Execute Command Line",
        "jar": "xcs-modules-commandline-1.0.1.jar",
        "class": "com.pilotfish.eip.modules.other.ExecuteCommandLineListener",
        "path": "com/pilotfish/eip/modules/other/ExecuteCommandLineListener.java",
        "desc": "A listener that executes commands on the command line and passes the results along as a new transaction.",
        "help": "(none in class)",
        "plain": "On a timer this listener **runs an operating-system command** (executable plus arguments), captures stdout/stderr, and sends the output to your route — the same engine used by the Execute Command Line transport, but triggered by polling instead of mid-route.",
        "bullets": [
            "**Polls** on **Polling interval** (default 30s).",
            "**Command source:** Simple Config or Script File.",
            "**Timeout** and **Allow Failure** control error handling.",
            "**Sets** command string and exit code on attributes.",
        ],
        "body": """
# 1. High-level behavior

1. **Engage:** scheduler every **Polling interval** (default 30), 1s initial delay.
2. **Poll:** `CommandLineUtil.executeCommand(loader, manager, transactionData)`.
3. **Build command array** from Simple Config (command + comma-split params) or Script File path + params.
4. **Execute:** `Runtime.exec(command)` with stream reader threads; optional stdin pipe from transaction data (listener has empty input — pipe rarely used).
5. **Output:** stdout (or error text on failure) copied to new `StringInputStream` on transaction data.
6. **Dispatch:** `notifyListeners(byteStream, attributes)`.

Includes inherited **Scheduling** tab via `getSchedulerConfigurationDescriptor()`.

---

# 2. Configuration reference

## 2.1 Listener-specific

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| Polling interval | `PollingInterval` | 30 | Seconds |

## 2.2 Command (from CommandLineUtil)

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| Command Source | `CmdSrc` | Simple Config | Simple Config or Script File (no Transaction Data option) |
| Command | `Cmd` | `""` | When Simple Config |
| Script | `Script` | `""` | File path when Script File |
| Params | `Params` | `""` | Comma-separated args (Simple Config splits `,`; config builder uses `, ` in generateXML) |
| Command timeout | `CommandTimeout` | 30 | Seconds |
| Allow Failure | `AllowFail` | false | Continue with error text in data |
| Pipe Data | `Data` | false | Hidden for listener (noData descriptor) |

---

# 3. Execution algorithm

1. Set `com.pilotfish.commandLine.command` to logged command string.
2. Start stdout/stderr reader threads; CountDownLatch (2 or 3 if pipe).
3. Await latch up to **Command timeout**; interrupt readers on timeout.
4. `process.waitFor(timeout)`.
5. Set `com.pilotfish.commandLine.exitCode`.
6. Non-zero exit or stderr: if !AllowFail throw; else put error text in output.
7. Empty output -> `"Command Succeeded\\nNO OUTPUT"` or stdout text.

---

# 4. Transaction attributes

| Attribute | Type | Meaning |
|-----------|------|---------|
| `com.pilotfish.commandLine.command` | String | Full command for logging |
| `com.pilotfish.commandLine.exitCode` | Integer | Process exit code |

---

# 5. Worked example

PollingInterval=60, CmdSrc=Simple Config, Cmd=`/opt/scripts/export.sh`, Params=``, CommandTimeout=120, AllowFail=false.

Every minute script runs; stdout becomes transaction body; non-zero exit raises listener error.

---

# 6. Known quirks

1. **Tooltip on Polling interval** mentions "directory" (copied from file listener template).
2. **Params split** uses comma without trim in execute path (`split(",")`) vs trim in getCommandFromConfig.
3. **Process destroyed in finally** regardless of completion state.
4. **No Transaction Data command source** for listener variant.

---

# 7. Operational recommendations

- Run with least-privilege OS user for eiPlatform.
- Set CommandTimeout above worst-case script runtime.
- Use Allow Failure only when route handles error text intentionally.

---

# 8. Source index

| Topic | Path |
|-------|------|
| ExecuteCommandLineListener | `com/pilotfish/eip/modules/other/ExecuteCommandLineListener.java` |
| CommandLineUtil | `com/pilotfish/eip/util/CommandLineUtil.java` |
""",
    },
    {
        "slug": "VistA-RPC",
        "overview": "overview-vista-rpc-listener",
        "title": "PilotFish VistA RPC Listener -- Complete Reference (26R1.11 WAR)",
        "type": "VistA RPC",
        "jar": "xcs-modules-vistarpc-1.0.1.jar",
        "class": "com.pilotfish.eip.modules.vistaxml.VistARPCXmlListener",
        "path": "com/pilotfish/eip/modules/vistaxml/VistARPCXmlListener.java",
        "desc": "Parse the VistA RPC XML and execute the commands against a VistA RPC system.",
        "help": "(none in class)",
        "plain": "This **scheduled VistA broker client** loads an RPC XML document, optionally validates it against the VistA RPC XSD, executes remote procedures against a configured host, and passes the result XML to your route.",
        "bullets": [
            "**Polls** on **Polling Interval** (seconds; internally x1000 ms).",
            "**Input File** supplies RPC XML when stream empty.",
            "**Validates** against `vista-rpc-final.xsd` when enabled.",
            "**Connection** host, port, access/verify, context from Connection tab.",
        ],
        "body": """
# 1. High-level behavior

Extends `AbstractEvalXmlListener`:

1. **Engage:** scheduler — initial delay 1s, period **PollingInterval * 1000 ms** (note: milliseconds unlike most listeners).
2. **Load content:** transaction stream or **Input File** via `EvalXmlModuleUtil.getContents`.
3. **Validate:** optional XSD validation (`ValidateXml`, `CacheSchema`).
4. **Evaluate:** `VistARPCXmlEvaluationBuilder` + `XMLExecutionEvaluator` connect to VistA RPC broker; execute XML-defined RPCs.
5. **Dispatch:** if output produced, `dispatchListeners` with result cache stream.

```text
doListening()
  contents = getContents(data)
  [ValidateXml?] validateSchema (vista-rpc-final.xsd)
  cache = evaluateXml(contents)  // VistARPC broker calls
  dispatchListeners(cache.getInputStream())
```

---

# 2. Configuration reference

## 2.1 Eval-XML (inherited)

| Label | Tag | Default | Notes |
|-------|-----|---------|-------|
| Polling Interval | `PollingInterval` | 5 | Seconds (converted to ms for scheduler) |
| Input File | `InputFile` | `""` | Required when no inbound stream |
| Validate XML | `ValidateXml` | false | Against module XSD |
| Cache Schema | `CacheSchema` | false | When Validate true |
| Evaluation Logging | `EvaluationLogging` | false | Debug tab |
| Cache Type | `CacheType` | Default Cache | Default / Memory / File / Segment |

## 2.2 VistA connection (`VistARPCModuleUtil`)

| Label | Tag | Default |
|-------|-----|---------|
| Host | `RpcHost` | `""` |
| Port | `RpcPort` | 9430 |
| Access Code | `RpcAccessCode` | `""` |
| Verify Code | `RpcVerifyCode` | password |
| Context | `Context` | OR CPRS GUI CHART | Hidden when Use Custom Context |
| Use Custom Context | `UseCustomContext` | false |
| Custom Context | `CustomContext` | `""` |

**Context choices:** ACKQROES3, ACKQROES3E, DVBA CAPRI GUI, OR CPRS GUI CHART, XOBE ESIG USER, EC GUI CONTEXT, XQAL GUI ALERTS, YS BROKER1, VEJD PCE RECORD MANAGER, VEJD VG FOR QM MEDREC, XUS SIGNON.

XML `<Context>` elements override configured context per Eval-XML rules.

---

# 3. Schema and validation

- XSD path: `com/pilotfish/eip/modules/vistaxml/vista-rpc-final.xsd`
- `supportsValidation()` and `supportsEvalLogging()` both true.

---

# 4. Transaction attributes

None registered on listener. Output is Eval-XML result stream (typically XML).

`hasOutput` ThreadLocal can suppress dispatch when evaluation produces no output (inherited Eval-XML behavior).

---

# 5. Worked example

PollingInterval=10, InputFile=`rpc/patient-lookup.xml`, RpcHost=`vista.example.va.gov`, RpcPort=9430, ValidateXml=true.

Every 10 seconds listener loads XML, validates, runs RPCs, dispatches result XML once per poll.

---

# 6. Known quirks

1. **Polling uses milliseconds** in scheduler (`* 1000`) while label says seconds — same tag as other listeners but different unit handling than LDAP/Email.
2. **Context list** is fixed enum in code; custom only via Use Custom Context or XML.
3. **Sensitive logging** possible when Evaluation Logging enabled.

---

# 7. Operational recommendations

- Protect access/verify codes; rotate per VA policy.
- Enable Validate XML in production after XSD-stable payloads.
- Keep Input File RPC definitions under version control.

---

# 8. Source index

| Topic | Path |
|-------|------|
| VistARPCXmlListener | `com/pilotfish/eip/modules/vistaxml/VistARPCXmlListener.java` |
| VistARPCModuleUtil | `com/pilotfish/eip/modules/vistaxml/VistARPCModuleUtil.java` |
| AbstractEvalXmlListener | `com/pilotfish/eip/evalxml/AbstractEvalXmlListener.java` |
| EvalXmlModuleUtil | `com/pilotfish/eip/evalxml/EvalXmlModuleUtil.java` |
""",
    },
]


def front_matter(doc):
    bullets = "\n".join(f"- {b}" for b in doc["bullets"])
    return f"""---
title: "{doc['title']}"
author: "Derived from decompiled eip.war.hs.{VERSION}"
date: "{DATE}"
geometry: margin=1in
fontsize: 11pt
---

<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

{doc['plain']}

![At a glance (plain English)](../../_shared/overview-images/{doc['overview']}.png){{ width=95% }}

{bullets}

\\newpage

# Purpose

Deep dive into the **{doc['type']}** listener in **`eip.war.hs.{VERSION}`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.{VERSION}` |
| Module JAR | `{doc['jar']}` |
| Core JAR | `xcs-core-1.2.6.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `{doc['class']}` |
| Decompiled path | `war-pipeline/decompiled/eip-{VERSION}/.../{doc['path'].split('/')[-1]}` |
| Listener type string | `{doc['type']}` |
| Description | `{doc['desc']}` |
| Help ID | `{doc['help']}` |

> Derived from WAR bytecode (CFR). Narrative follows executable logic in decompiled sources.

"""


def normalize(text):
    for a, b in {"–": "-", "—": "--", """: '"', """: '"', "'": "'", "'": "'", "→": "->", "×": "x", "≠": "!="}.items():
        text = text.replace(a, b)
    return text


def build_pdf(md_path, pdf_path):
    docs_root = ROOT / "Documents"
    listener_dir = md_path.parent
    resource_path = f"{listener_dir}:{docs_root}:{ROOT}"
    cmd = [
        "pandoc", str(md_path), "-o", str(pdf_path),
        "--pdf-engine=xelatex", "-V", "geometry:margin=1in",
        f"--resource-path={resource_path}",
    ]
    subprocess.run(cmd, check=True)


def main():
    slugs = [d["slug"] for d in DOCS]
    if len(sys.argv) > 1:
        slugs = sys.argv[1:]

    OUT.mkdir(parents=True, exist_ok=True)
    results = {"ok": [], "fail": []}

    for doc in DOCS:
        if doc["slug"] not in slugs:
            continue
        name = f"PilotFish-{doc['slug']}-Listener-Reference-{VERSION}"
        md_path = OUT / f"{name}.md"
        pdf_path = OUT / f"{name}.pdf"
        try:
            content = front_matter(doc) + doc["body"] + INHERITED + f"\n\n*Deep-dive documentation from WAR decompile — {VERSION} — August 2026.*\n"
            md_path.write_text(normalize(content), encoding="utf-8")
            build_pdf(md_path, pdf_path)
            results["ok"].append(str(md_path))
            results["ok"].append(str(pdf_path))
            print(f"OK {name}")
        except Exception as e:
            results["fail"].append((doc["slug"], str(e)))
            print(f"FAIL {doc['slug']}: {e}", file=sys.stderr)

    print("\n=== Summary ===")
    for p in results["ok"]:
        print(p)
    for slug, err in results["fail"]:
        print(f"FAILED {slug}: {err}", file=sys.stderr)
    return 1 if results["fail"] else 0


if __name__ == "__main__":
    raise SystemExit(main())

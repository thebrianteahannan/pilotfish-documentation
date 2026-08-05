---
title: "PilotFish CLI Response Transport -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

When a command-line process starts a route and **waits for an answer**, this transport is the **hand-back**. At the end of the route it returns the current message body to that waiting CLI process and closes the invocation.

![At a glance (plain English)](../../_shared/overview-images/overview-cli-response-transport.png){ width=95% }

- **Finds** the CLI invocation handle placed on the transaction by the CLI trigger.
- **Sends** the transaction payload back via `CLIInvocation.respond`.
- **Closes** the invocation so the CLI side can finish.
- **Has no configuration options** -- behavior is driven entirely by the invocation attribute.

\newpage

# Purpose

This document is a **deep dive** into the **CLI Response** transport as shipped in **`eip.war.hs.26R1.11`**: how it validates the CLI invocation attribute, returns the payload, and completes the synchronous CLI cycle.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | (core / CLI packaging within WAR; class in `com.pilotfish.eip.cli`) |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.cli.CLIResponseTransport` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../CLIResponseTransport.java` |
| Transport type string | `CLI Response` |
| Description | `Sends a synchronous response back to the command line process that triggered this transaction.` |
| Categories | (none declared on class) |

> Derived from WAR bytecode (CFR). This transport defines **no module-specific configuration items**. It overrides `sendData` directly rather than `executeTransport`.

---

# 1. Conceptual model

CLI-triggered routes register a `CLIManager.CLIInvocation` on the transaction. Processing may transform the payload through stages; this transport **delivers** the final body back to the waiting CLI and closes the session.

```text
CLI process / CLIManager creates invocation
        |
        v
 Route stages (transform, branch, ...)
        |
        v
 CLI Response Transport
   - read com.pilotfish.cli.invocation
   - cli.respond(data)
   - cli.close()
        |
        v
 CLI process receives output and continues
```

Without a valid open invocation, the transport fails fast.

---

# 2. High-level behavior (`sendData`)

From decompiled `CLIResponseTransport.sendData` (overrides `AbstractTransport.sendData`):

1. **`checkRequiredData(data)`** -- standard transport precondition checks.
2. **Allocate default cache** via `EIPCacheManager.getInstance().getDefaultCache()` (cache object obtained but not used for stream copy in this class).
3. **Locate invocation**
   - Read attribute `com.pilotfish.cli.invocation`
   - `null` -> `EIPException("No CLI invocation found in transaction, unable to send response.")`
   - Not a `CLIManager.CLIInvocation` -> `EIPException` citing actual class (message text says "synchronous response ticket" -- copy from sibling transport)
   - `cli.isClosed()` -> `EIPException("Cannot generate CLI response, CLI invocation closed.")`
4. **`cli.respond(data)`** then **`cli.close()`**
5. **`data.setTransactionStateComplete()`**

On any exception: `data.setTransactionStateError()` then `EIPException("Error while loading transaction content", cause)`.

---

# 3. Configuration reference

## 3.1 Module-specific options

**None.** `CLIResponseTransport` does not override `getConfigurationDescriptor()`.

## 3.2 Inherited AbstractTransport behavior

Because `sendData` is fully overridden, the default `AbstractTransport` path is **not** used:

| Step | Default AbstractTransport | This transport |
|------|---------------------------|----------------|
| Entry | `sendData` | Overridden |
| Precheck | `checkRequiredData` | Same |
| Work | `executeTransport` (empty default) | Inline `respond`/`close` |
| Success | `setTransactionStateComplete` | Same |
| Failure | `setTransactionStateError` + wrap | Same pattern |
| Batch sync | `supportsBatchSynchronization()` = false | Unchanged |

There is no `RoutingTarget`-level config on `AbstractTransport` itself -- only `parent` accessors for the owning target.

---

# 4. Transaction attributes

## 4.1 Required input

| Attribute key | Type | Source |
|---------------|------|--------|
| `com.pilotfish.cli.invocation` | `CLIManager.CLIInvocation` | Set by CLI trigger / CLIManager when the CLI starts the route |

## 4.2 Output / side effects

- Response payload is whatever `CLIInvocation.respond(TransactionData)` consumes from the transaction (typically the data stream).
- Invocation is closed after respond; subsequent CLI Response stages on the same invocation will fail with "closed".

---

# 5. Worked example -- CLI-triggered sync route

1. Operator runs an eiPlatform CLI command that starts a route with a synchronous response expectation.
2. Processors build the reply body in the transaction stream.
3. **CLI Response** transport:
   - Reads `com.pilotfish.cli.invocation`
   - Calls `respond` then `close`
4. CLI stdout / process result receives the payload.

If stage 3 is missing, the CLI caller may hang or time out even when intermediate stages succeeded.

---

# 6. Known quirks and caveats

1. **No UI configuration** -- timeouts and formatting are owned by CLIManager / listener side.
2. **Type check message** -- error text refers to "synchronous response ticket" although the attribute is a CLI invocation.
3. **Cache unused** -- default cache is fetched but this class does not copy the stream into it before respond.
4. **Closed invocations** -- double delivery or late transport after close fails explicitly.
5. **No `executeTransport`** -- subclass hooks on execute are irrelevant for this class.

---

# 7. Operational recommendations

| Goal | Guidance |
|------|----------|
| Route design | Place as the **last transport** on CLI sync routes |
| Testing | Assert `com.pilotfish.cli.invocation` is present before this stage |
| Error routes | On failure prior to this transport, ensure CLI side releases/closes the invocation |
| Do not reuse | Avoid pairing with HTTP Synchronous Response ticket flows |

---

# 8. Source index (this WAR)

| Topic | Path under `war-pipeline/decompiled/eip-26R1.11/` |
|-------|---------------------------------------------------|
| CLI Response transport | `com/pilotfish/eip/cli/CLIResponseTransport.java` |
| Abstract transport | `com/pilotfish/eip/extend/AbstractTransport.java` |
| CLI manager | `com/pilotfish/eip/cli/CLIManager.java` |

---

# 9. Pipeline provenance

```text
PilotFish WARs/eip.war.hs.26R1.11
  -> CFR decompile
  -> Documents/Transports/26R1.11/PilotFish-CLI-Response-Transport-Reference-26R1.11.(md|pdf)
```

*Deep-dive documentation from WAR decompile -- CLI Response Transport -- 26R1.11 -- August 2026.*

---
title: "PilotFish Execute Command Line Transport -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This transport **runs an OS command** with the current transaction, captures stdout/stderr, and puts that output back as the new message body. Optionally it can hand the response to a **programmatically invoked** listener. It is the mid-route sibling of the Execute Command Line listener.

![At a glance (plain English)](../../_shared/overview-images/overview-execute-command-line-transport.png){ width=95% }

- **Builds** a command from Transaction Data XML, Simple Config, or a Script File.
- **Optionally pipes** the transaction bytes to the process stdin.
- **Times out** after **Command timeout** seconds.
- **Can callback** a named Programmable (Trigger) listener with the result stream.

\newpage

# Purpose

This document is a **deep dive** into the **Execute Command Line** transport as shipped in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-commandline-1.0.1.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.other.ExecuteCommandLineTransport` |
| Shared utility | `com.pilotfish.eip.util.CommandLineUtil` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../ExecuteCommandLineTransport.java` |
| Transport type string | `Execute Command Line` |
| Description | `Converts incoming XML message to command line and executes it.` |
| Help ID | `console.transport.commandline` |
| Category | `FILESYSTEM` |

> Derived from WAR bytecode (CFR). Narrative follows `executeTransport` + `CommandLineUtil`.

---

# 1. Conceptual model

```text
executeTransport
      |
      v
 CommandLineUtil.executeCommand(loader, manager, data)
      |   (resolve CmdSrc -> String[] command)
      v
 Runtime.exec(command) + stream readers
      |
      v
 data.setDataStream(stdout or error text)
      |
      +-- CallbackListenerName non-empty?
              -> TriggerableListenerUtils.trigger(callback, stream, data, this)
```

Implements `AbstractReferencedListeners` so renaming Programmable listeners updates `CallbackListenerName`.

---

# 2. High-level behavior

1. `CommandLineUtil.executeCommand` resolves the command array from **Command Source**.
2. Sets attribute `com.pilotfish.commandLine.command` to a space-joined log string.
3. Starts stdout/stderr reader threads (and stdin pipe thread when **Pipe Data**).
4. Awaits latch up to **Command timeout**; on timeout interrupts readers (throws unless **Allow Failure**).
5. `process.waitFor(timeout)`; records `com.pilotfish.commandLine.exitCode`.
6. Non-zero exit **or** non-empty stderr: throw unless Allow Failure (error text becomes output).
7. Empty success output -> `"Command Succeeded\nNO OUTPUT"`; else stdout text.
8. Replaces transaction stream with `StringInputStream(output)`.
9. Transport: if callback listener name non-empty, `TriggerableListenerUtils.trigger(...)`.
10. `finally` always `process.destroy()`.

---

# 3. Configuration reference

## 3.1 Command options (`CommandLineUtil`, data-source enabled)

| UI label | Tag | Type | Default | Tab | Required | Nuances |
|----------|-----|------|---------|-----|----------|---------|
| Command Source | `CmdSrc` | Choice | first choice | Basic | Yes | **Transaction Data**, **Simple Config**, **Script File** |
| Command | `Cmd` | String | `""` | Basic | Yes* | Visible for Simple Config |
| Script File | `Script` | Path | `""` | Basic | Yes* | Visible for Script File |
| Params | `Params` | List | `""` | Basic | No | Comma-separated; trim on split |
| Pipe Data | `Data` | Boolean | `false` | Advanced | No | Stdin from transaction stream |
| Command timeout | `CommandTimeout` | Integer | `30` | Basic | Yes | Seconds for latch + waitFor |
| Allow Failure | `AllowFail` | Boolean | `false` | Advanced | No | Continue with failure text in body |

\* When the corresponding source mode is active.

### Command Source behaviors

| Source | Resolution |
|--------|------------|
| Transaction Data (default branch) | `parseXML(data.getDataStream())` — namespace `http://www.pilotfishtechnology.com/eip/modules/ExecuteCommandLineTransport`, root `CmdXML`, child `Exe`, optional `Param` |
| Simple Config | `Cmd` + Params (`split(",")` then trim) |
| Script File | Absolute/path-resolved script file as argv[0] + Params |

Empty Simple Config command yields null command array -> `EIPException("Command not found, cannot execute")`.

## 3.2 Transport-only callback

| UI label | Tag | Type | Default | Tab | Required | Nuances |
|----------|-----|------|---------|-----|----------|---------|
| CallBack listener | `CallbackListenerName` | Listener | `""` | Advanced | No | Programmatically invoked listener; rename-safe |

## 3.3 Inherited AbstractTransport

Standard lifecycle; batch sync `false`. `referencedProgramListenerNameIsUsed` / `replaceProgramListenerName` operate on raw `CallbackListenerName`.

---

# 4. XML command schema (Transaction Data)

```xml
<CmdXML xmlns="http://www.pilotfishtechnology.com/eip/modules/ExecuteCommandLineTransport">
  <Exe>/usr/bin/python3</Exe>
  <Param index="1">/opt/eip/scripts/post.py</Param>
  <Param index="2">--claim</Param>
</CmdXML>
```

`generateXML` (utility) builds the same structure when assembling from config+params (params split on `", "` with space — note inconsistency with execute-time `split(",")`).

---

# 5. Transaction attributes

## 5.1 Written

| Attribute key | Type | When |
|---------------|------|------|
| `com.pilotfish.commandLine.command` | String | Before exec |
| `com.pilotfish.commandLine.exitCode` | Integer | After wait (defaults toward `1` if exitValue unavailable) |

## 5.2 Stream replacement

Output text replaces `data` stream regardless of success/failure-with-allow.

---

# 6. Worked example — Simple Config with pipe

- CmdSrc: Simple Config
- Cmd: `/usr/local/bin/validate-claim`
- Params: `--strict`
- Pipe Data: `true`
- CommandTimeout: `60`
- AllowFail: `false`
- CallbackListenerName: empty

Behavior: process receives transaction bytes on stdin; stdout becomes new body; non-zero exit fails the transport.

---

# 7. Known quirks and caveats

1. **Description says “XML message”** but Simple Config / Script File bypass XML.
2. **Params split inconsistency** — UI XML generation uses `", "` vs runtime `","` with trim.
3. **Stderr non-empty counts as failure** even when exit code is 0.
4. **Timeout still waitFor** after latch timeout — then destroy in finally.
5. **Callback uses post-exec stream** — if trigger fails, outer transport errors.
6. **Security** — equivalent to remote command execution as the eiPlatform OS user.
7. **Classpath location** — util class ships in the commandline module JAR with the transport.

---

# 8. Operational recommendations

| Goal | Guidance |
|------|----------|
| Production hardening | Whitelist scripts under a fixed directory; avoid shell metacharacters (exec is argv array, not `/bin/sh -c`, unless your Exe is a shell) |
| Timeouts | Set CommandTimeout above worst-case runtime |
| Failure handling | Use Allow Failure only when downstream interprets error text |
| Fan-out response | Configure Callback listener for asynchronous secondary routes |

---

# 9. Source index (this WAR)

| Topic | Path under `war-pipeline/decompiled/eip-26R1.11/` |
|-------|---------------------------------------------------|
| Transport | `com/pilotfish/eip/modules/other/ExecuteCommandLineTransport.java` |
| Shared util | `com/pilotfish/eip/util/CommandLineUtil.java` |
| Abstract transport | `com/pilotfish/eip/extend/AbstractTransport.java` |
| Module JAR | `war-pipeline/jars/eip-26R1.11/xcs-modules-commandline-1.0.1.jar` |

---

# 10. Pipeline provenance

```text
PilotFish WARs/eip.war.hs.26R1.11
  -> xcs-modules-commandline-1.0.1.jar
  -> CFR decompile
  -> Documents/Transports/26R1.11/PilotFish-Execute-Command-Line-Transport-Reference-26R1.11.(md|pdf)
```

*Deep-dive documentation from WAR decompile -- Execute Command Line Transport -- 26R1.11 -- August 2026.*

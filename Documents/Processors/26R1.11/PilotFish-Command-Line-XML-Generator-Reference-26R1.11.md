---
title: "PilotFish Command Line XML Generator Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **generates the XML wrapper document** needed by the Execute Command Line Transport -- it takes a command and parameters and builds the XML structure that the transport expects.

![At a glance (plain English)](../../_shared/overview-images/overview-command-line-xml-generator.png){ width=95% }

- **Builds** the XML command wrapper for Execute Command Line Transport.
- **Supports** inline command text or external script file.
- **Replaces** the transaction body with the generated XML.
- **Accepts** command parameters as a separate field.

\newpage

# Purpose

Deep dive into **Command Line XML Generator** (`CommandLineXmlGeneratorProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.other.CommandLineXmlGeneratorProcessor` |
| Processor type string | `Command Line XML Generator` |
| Categories | `FILES, XML` |

---

# 1. High-level behavior (`processData`)

1. Read command source (CmdSrc) from config.
2. If source is "Script File":
   a. Resolve script file path; verify exists.
   b. Command = file path string.
3. Else: command = configured Cmd string.
4. If command is empty -> EIPException.
5. Read Params string from config.
6. Call CommandLineUtil.generateXML(command, params) to build DOM Document.
7. If document is null -> EIPException.
8. Serialize DOM to cache via Transformer.
9. Set transaction data stream to serialized XML.
10. On IOException/TransformerException -> EIPException.

---

# 2. Configuration reference

## 3.1 Command Line Configuration (shared)

Provided by `CommandLineUtil.getCommandLineConfigDescriptor()`. Includes:
- **Command Source** (`CmdSrc`): inline or Script File
- **Command** (`Cmd`): the command string (inline mode)
- **Script** (`Script`): path to script file
- **Parameters** (`Params`): command parameters

## 3.2 Inherited AbstractProcessor options

| Tag | Label | Type | Default |
|-----|-------|------|---------|
| `ExecuteProcessor` | Conditional Execution | Boolean | `true` |

---

# 3. Transaction attributes

None written by this processor.

---

# 4. Known quirks and caveats

1. **Replaces data stream** -- previous transaction body is discarded.
2. **Paired with transport** -- output XML is consumed by Execute Command Line Transport.
3. **Script file must exist** -- throws immediately if file not found.
4. **CommandLineUtil** -- shared utility also used by the listener/transport.
5. **No direct execution** -- this only generates the XML; execution happens at the transport.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Command execution | Use this processor -> Execute Command Line Transport |
| Dynamic commands | Use expressions in Command field |
| Script files | Store scripts in route resources for portability |

---

# 6. Source index (this WAR)

| Topic | Path |
|-------|------|
| Command Line XML Generator | `com/pilotfish/eip/modules/other/CommandLineXmlGeneratorProcessor.java` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |

---

*Deep-dive documentation -- Command Line XML Generator Processor -- 26R1.11 -- August 2026.*

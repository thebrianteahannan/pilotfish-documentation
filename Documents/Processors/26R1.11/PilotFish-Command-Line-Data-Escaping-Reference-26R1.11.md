---
title: "PilotFish Command Line Data Escaping Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This step **escapes the transaction body** so it can be safely passed to a command-line process via standard input -- adding OS-appropriate escape characters before spaces and/or newlines.

![At a glance (plain English)](../../_shared/overview-images/overview-command-line-data-escaping.png){ width=95% }

- **Escapes** spaces and/or newlines with OS-specific escape character.
- **Windows** uses `^` as escape; **Linux/Mac** use `\`.
- **Configurable** -- choose which characters to escape.
- **Does nothing** if both options are disabled.

\newpage

# Purpose

Deep dive into **Command Line Data Escaping** (`CommandLineEscapingProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.other.CommandLineEscapingProcessor` |
| Processor type string | `Command Line Data Escaping` |
| Categories | `FILES` |

---

# 1. High-level behavior (`processData`)

1. Determine escape character based on OS choice (Windows: ^, Linux/Mac: \\).
2. Read Escape Newlines and Escape Spaces booleans.
3. If both false -> return data unchanged.
4. Read transaction data line-by-line.
5. For each line:
   a. If escaping spaces: prepend escape char before each space.
   b. If escaping newlines: append escape char at end of line.
   c. Append system line separator.
6. Set transaction data stream to escaped output.
7. On IOException -> EIPException.

---

# 2. Configuration reference

## 3.1 OS

| Property | Value |
|----------|-------|
| **UI label** | OS |
| **Tag** | `OS` |
| **Type** | Multiple choice |
| **Choices** | `Windows`, `Mac`, `Linux` |
| **Default** | `Windows` |
| **Tooltip** | The operating system this is running on, so the proper escape character can be used |

## 3.2 Escape Newlines

| Property | Value |
|----------|-------|
| **UI label** | Escape Newlines |
| **Tag** | `Newline` |
| **Type** | Boolean |
| **Default** | `false` |
| **Tooltip** | Escape newlines for command line input |

## 3.3 Escape Spaces

| Property | Value |
|----------|-------|
| **UI label** | Escape Spaces |
| **Tag** | `Spaces` |
| **Type** | Boolean |
| **Default** | `false` |
| **Tooltip** | Escape spaces for command line input. |

## 3.4 Inherited AbstractProcessor options

| Tag | Label | Type | Default |
|-----|-------|------|---------|
| `ExecuteProcessor` | Conditional Execution | Boolean | `true` |

---

# 3. Transaction attributes

None written by this processor.

---

# 4. Known quirks and caveats

1. **Mac treated as Linux** -- both use backslash.
2. **Line separator is system-dependent** -- uses `System.lineSeparator()` at runtime.
3. **Only spaces and newlines** -- does not escape other special chars (quotes, ampersand, etc.).
4. **Fast exit** -- returns immediately if both flags are false.
5. **Pairs with Execute Command Line** -- prepare data before passing to command.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Command piping | Use before Execute Command Line transport |
| Full escaping | For complex shell escaping, consider a custom script |
| Cross-platform | Match OS setting to deployment environment |

---

# 6. Source index (this WAR)

| Topic | Path |
|-------|------|
| Command Line Data Escaping | `com/pilotfish/eip/modules/other/CommandLineEscapingProcessor.java` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |

---

*Deep-dive documentation -- Command Line Data Escaping Processor -- 26R1.11 -- August 2026.*

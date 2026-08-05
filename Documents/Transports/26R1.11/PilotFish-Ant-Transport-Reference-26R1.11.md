---
title: "PilotFish Ant Transport -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

This transport treats the **message body as an Apache Ant build script**. When the transaction arrives, PilotFish loads that XML as a project and runs its **default target** — useful for scripted file, zip, copy, or custom Ant tasks at the end of a route.

![At a glance (plain English)](../../_shared/overview-images/overview-ant-transport.png){ width=95% }

- **Reads** the full transaction stream into memory as bytes.
- **Parses** it as an Ant project via a stream-backed helper.
- **Runs** `project.executeTarget(project.getDefaultTarget())`.
- **Has no** UI configuration options (payload *is* the configuration).

\newpage

# Purpose

This document is a **deep dive** into the **Ant** transport as shipped in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-file-1.0.1.jar` |
| Decompiler | CFR 0.152 |
| Implementation class | `com.pilotfish.eip.modules.file.AntTransport` |
| Decompiled path | `war-pipeline/decompiled/eip-26R1.11/.../AntTransport.java` |
| Helper | `com.pilotfish.eip.modules.file.StreamProjectHelperImpl` |
| Transport type string | `Ant` |
| Description | `Executes XML data as an Ant script.` |
| Help ID | `console.transport.ant` |
| Category | `MISC` |

> Derived from WAR bytecode (CFR). Narrative follows executable logic in `executeTransport`.

---

# 1. Conceptual model

```text
TransactionData.dataStream
        |
        v
 DataUtil.readBytes (full buffer)
        |
        v
 new Project(); project.init()
        |
        v
 StreamProjectHelperImpl.parse(project, ByteArrayInputStream)
        |
        v
 project.executeTarget(project.getDefaultTarget())
```

Implements `AbstractConfiguration` but exposes an empty module-local options panel (descriptor title `"AntTransport"` only).

---

# 2. High-level behavior (`executeTransport`)

1. Copy entire input stream to `byte[]` via `DataUtil.readBytes`.
2. Create Apache Ant `Project`, call `init()`.
3. Construct `StreamProjectHelperImpl` and `parse(project, new ByteArrayInputStream(copy))`.
4. Execute `project.getDefaultTarget()` (requires a `default=` on the Ant `<project>` root).
5. Any `Exception` -> `EIPException("Could not execute ant script:", ex)`.

On success, `AbstractTransport.sendData` marks the transaction complete. The transaction stream is consumed (read into bytes); it is **not** rewritten with Ant output.

---

# 3. Configuration reference

## 3.1 Module-specific options

| UI label | Tag | Type | Default | Tab | Required | Nuances |
|----------|-----|------|---------|-----|----------|---------|
| *(none)* | — | — | — | — | — | Build file content must arrive as transaction XML |

The “configuration” is the Ant XML itself, for example:

```xml
<project name="drop" default="copy-out" basedir=".">
  <target name="copy-out">
    <copy file="/data/in/a.txt" todir="/data/out"/>
  </target>
</project>
```

## 3.2 Inherited AbstractTransport / AbstractEIPModule

| Behavior | Detail |
|----------|--------|
| Lifecycle | `sendData` -> `checkRequiredData` -> `executeTransport` -> complete |
| Batch sync | `supportsBatchSynchronization()` = `false` |
| Completeness | Empty descriptor; module considered complete when base rules pass |

---

# 4. Runtime algorithm notes (`StreamProjectHelperImpl`)

`StreamProjectHelperImpl` is a specialized Ant `ProjectHelper` that feeds XML from an `InputStream` rather than a filesystem `build.xml`. Downstream tasks that expect a real `basedir` or relative file paths still resolve against Ant/`basedir` semantics in the script — prepare the payload (or prior processors) accordingly.

---

# 5. Transaction attributes

## 5.1 Written by this transport

None in `AntTransport` itself.

## 5.2 Consumed

None required. Tasks inside the Ant script may use environment/system properties independently of PilotFish attributes.

---

# 6. Worked example — zip then leave route

Configuration: transport type **Ant**; upstream XSLT/processor produces:

```xml
<project name="pkg" default="zipit" basedir="/var/eip">
  <target name="zipit">
    <zip destfile="out/claim.zip" basedir="staging"/>
  </target>
</project>
```

Behavior:

1. Bytes loaded; Ant initializes.
2. Default target `zipit` runs.
3. Transaction completes; original Ant XML stream is still what was read (not replaced with zip contents).

---

# 7. Known quirks and caveats

1. **Full buffering** — large Ant scripts or huge inlined payloads are held entirely in memory.
2. **Default target required** — missing/invalid `default` causes Ant to throw, wrapped as EIPException.
3. **No option to pick a non-default target** — only `getDefaultTarget()` is invoked.
4. **Stream not restored** — consumers after this transport (unusual) will not see unread stream content.
5. **Security** — Ant can delete/copy/exec; treat as remote code execution relative to the eiPlatform OS user.

---

# 8. Operational recommendations

| Goal | Guidance |
|------|----------|
| Safer automation | Prefer Directory File / FTP transports for simple copies; reserve Ant for multi-step scripts |
| Harden runtime | Run eiPlatform under least privilege; validate Ant XML before this stage |
| Debugging | Capture failing payload; Ant stack traces appear under wrapped EIPException |
| Basedir | Set explicit `basedir` in `<project>` to avoid cwd surprises |

---

# 9. Source index (this WAR)

| Topic | Path under `war-pipeline/decompiled/eip-26R1.11/` |
|-------|---------------------------------------------------|
| Ant transport | `com/pilotfish/eip/modules/file/AntTransport.java` |
| Stream Ant helper | `com/pilotfish/eip/modules/file/StreamProjectHelperImpl.java` |
| Abstract transport | `com/pilotfish/eip/extend/AbstractTransport.java` |
| Module JAR | `war-pipeline/jars/eip-26R1.11/xcs-modules-file-1.0.1.jar` |

---

# 10. Pipeline provenance

```text
PilotFish WARs/eip.war.hs.26R1.11
  -> xcs-modules-file-1.0.1.jar
  -> CFR decompile
  -> Documents/Transports/26R1.11/PilotFish-Ant-Transport-Reference-26R1.11.(md|pdf)
```

*Deep-dive documentation from WAR decompile -- Ant Transport -- 26R1.11 -- August 2026.*

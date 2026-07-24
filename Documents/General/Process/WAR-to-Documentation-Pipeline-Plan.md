---
title: "Plan: Generate PilotFish Documentation from Any eiPlatform WAR"
author: "PilotFish Documentation"
date: "July 24, 2026"
geometry: margin=1in
fontsize: 11pt
---

# Purpose

This document answers: **Can we take an eiPlatform / PilotFish WAR for any version, decompile it, and produce documentation of the same quality as the XCS-source-based docs (framework concepts, Directory Listener options, etc.)?**

**Short answer: Yes.** A WAR is a deployable packaging of the same Java bytecode that the XCS tree compiles to. Decompilation recovers enough structure -- class names, method bodies, configuration descriptors, attribute registrations, string constants -- to drive the same documentation process we already use against source.

This is a **plan**, not an implemented pipeline yet. It defines stages, tools, outputs, limits, and a recommended first build.

---

# 1. Feasibility

| Question | Answer |
|----------|--------|
| Is the product logic inside the WAR? | Yes -- listeners, transports, NTM, `TransactionData`, modules, etc. live in nested JARs under `WEB-INF/lib` (and sometimes `WEB-INF/classes`). |
| Can we recover readable Java? | Usually yes with modern decompilers (CFR, Vineflower/Fernflower, Procyon). Quality varies by compiler/debug info, but PilotFish modules are typically not heavy-obfuscated in customer WARs. |
| Can we find configuration UI options without the console? | Yes -- modules build `ConfigurationDescriptor` / `ConfigurationItem` trees in Java (labels, tags, defaults, tabs, dependencies). That is exactly how the Directory Listener doc was authored from XCS. |
| Can we match "this version" of docs to "this WAR"? | Yes -- treat the WAR filename / embedded version / `MANIFEST.MF` as the doc version key. |
| Do we still want eiConsole screenshots? | Optional enhancement. Code-derived docs stand alone; UI screenshots remain a separate freeform-capture track. |

**What this does *not* require:** access to the XCS Git tree for that version. The WAR becomes the source of truth for that release.

---

# 2. Target outcomes (parity with current docs)

For any input WAR version `V`, the pipeline should be able to produce:

1. **Framework reference** -- threads/pools, transactions, `TransactionData`, `TransactionAttributes` (well-known keys, clone behavior, NTM vs sync walker).
2. **Per-module deep dives** -- starting with Directory Listener; later any `AbstractListener` / transport / processor.
3. **Option catalogs** -- every configuration item: label, property tag, default, tab, dependencies, tooltip text when present in bytecode strings.
4. **Attribute catalogs** -- `registerTransactionAttribute(...)` calls.
5. **Version stamp** -- "Derived from `eip-V.war`, decompiled YYYY-MM-DD."

Optional later:

- Diff docs between WAR `V1` and `V2` (new options, removed tags, default changes).
- Auto PDF via Pandoc (same as today).

---

# 3. High-level pipeline

```text
                    +------------------+
  eip-VERSION.war ->| 1. Unpack WAR    |
                    +--------+---------+
                             |
                    +--------v---------+
                    | 2. Inventory     |
                    |    JARs/classes  |
                    +--------+---------+
                             |
                    +--------v---------+
                    | 3. Select scope  |
                    |    (core+modules)|
                    +--------+---------+
                             |
                    +--------v---------+
                    | 4. Decompile     |
                    +--------+---------+
                             |
                    +--------v---------+
                    | 5. Index/extract |
                    |    (rg + AST)    |
                    +--------+---------+
                             |
                    +--------v---------+
                    | 6. Doc generate  |
                    |    (MD -> PDF)   |
                    +------------------+
```

Work directory convention:

```text
work/
  wars/
    eip-24R1.80.war                 # input (immutable)
  extract/
    eip-24R1.80/                    # unzipped WAR
  jars/
    eip-24R1.80/                    # copied / exploded module JARs of interest
  decompiled/
    eip-24R1.80/                    # .java tree
  index/
    eip-24R1.80/                    # JSON/CSV catalogs
  docs/
    eip-24R1.80/                    # Markdown + PDF outputs
```

---

# 4. Stage details

## Stage 1 -- Unpack the WAR

```bash
VERSION=24R1.80
WAR=wars/eip-$VERSION.war
ROOT=extract/eip-$VERSION
mkdir -p "$ROOT"
unzip -q "$WAR" -d "$ROOT"
```

Inspect:

- `META-INF/MANIFEST.MF` -- Implementation-Version, Build-Jdk, etc.
- `WEB-INF/web.xml` / Spring contexts -- confirms app identity.
- `WEB-INF/lib/*.jar` -- primary code payload.
- `WEB-INF/classes/` -- any unpacked classes.

**Record** version metadata into `index/.../war-meta.json`.

## Stage 2 -- Inventory JARs

Produce a manifest of every JAR with size and a coarse role guess:

| Pattern (examples) | Likely role |
|--------------------|-------------|
| `*xcs*`, `*eip*core*`, `*server*` | Core runtime / NTM |
| `*modules-file*`, `*file*` | Directory Listener family |
| `*modules-*` | Feature modules |
| Third-party (`spring*`, `log4j*`, ...) | Skip decompile by default |

Automated approach:

```bash
# list jars
find "$ROOT/WEB-INF/lib" -name '*.jar' | sort > index/.../jars.txt
# optional: jar tf + grep for com.pilotfish package presence
```

**Include set (default):** any JAR containing `com/pilotfish/` classes.  
**Exclude set:** known third-party coordinates, unsigned huge deps unless needed.

## Stage 3 -- Select documentation scope

For the first pipeline implementation, hard-scope to what we already documented well:

| Scope ID | Classes / packages of interest |
|----------|--------------------------------|
| `framework` | `com.pilotfish.eip.TransactionData`, `TransactionAttributes`, `TransactionAttributesMetadata`, `com.pilotfish.eip.transact.Transaction`, `com.pilotfish.eip.server.ntm.**`, `NTMThreadPool`, `StageTransactionRunner`, `AbstractListener` (dispatch) |
| `directory-listener` | `com.pilotfish.eip.modules.file.DirectoryListener`, `AutoDeleteFileInputStream`, related `AbstractConfiguration` tags |

Later: discover all classes extending `AbstractListener` / implementing `Listener` and generate one stub doc per type.

## Stage 4 -- Decompile

**Recommended primary decompiler: CFR** (CLI-friendly, good on modern Java).  
Fallbacks: Vineflower, Procyon.

Example:

```bash
# Pseudo -- wrap in scripts/decompile-war.sh
DECOMP=decompiled/eip-$VERSION
mkdir -p "$DECOMP"
for jar in jars/eip-$VERSION/*.jar; do
  java -jar tools/cfr.jar "$jar" --outputdir "$DECOMP" --silent true
done
```

**Practices:**

- Pin decompiler version in the repo/tools dir for reproducibility.
- Keep original JARs; never overwrite the WAR.
- If a class fails to decompile, log it and continue (partial docs > none).
- Prefer decompiling **only** PilotFish JARs first (hours vs days of CPU; cleaner trees).

**Legal / policy note:** Decompilation of proprietary PilotFish binaries should only be done under your license rights (internal engineering, support, documentation). Do not redistribute decompiled trees externally. Treat `decompiled/` as sensitive build output (gitignore).

## Stage 5 -- Index and extract (the important stage)

Decompiled Java is an input to **structured extraction**, not something humans read end-to-end.

### 5a. Configuration catalog

Search decompiled sources for:

- `new ConfigurationDescriptor`
- `addConfigurationItem(`
- `TimeConfigurationItem`, `PathConfigurationItem`, `BooleanConfigurationItem`, `IntegerConfigurationItem`, `MultipleChoiceConfigurationItem`, `StringConfigurationItem`, `ListConfigurationItem`, ...
- `addDependingItems(`
- `ConfigurationTab.`
- `setUnconfiguredValue(`
- Builder-style `.setLabel(.setPropertyName(.setDefaultValue(`

Emit JSON per module, e.g.:

```json
{
  "module": "com.pilotfish.eip.modules.file.DirectoryListener",
  "typeString": "Directory / File",
  "description": "Monitors a specified directory for new files.",
  "items": [
    {
      "label": "Polling interval",
      "tag": "PollingInterval",
      "kind": "Time",
      "default": 30,
      "tab": "BASIC",
      "tooltip": "How often the directory is polled for new files.",
      "dependsOn": null
    }
  ]
}
```

### 5b. Attribute catalog

Grep / parse:

- `registerTransactionAttribute(`
- `TX_ATTR_` / `public static final String` attribute key constants
- `TransactionAttributes.` well-known constants in core

### 5c. Behavior notes (heuristic + LLM assist)

Static extraction gets options tables. Nuances (e.g. "delete happens on stream close, not route success") need method-body reading:

- Prefer targeted reads of `doListening`, `accept`, `sendTransactions`, `engageListener`, `getMovedDir`, etc.
- Optional: feed decompiled method bodies + extracted catalog into an LLM with the **same prompt style** used for the XCS Directory Listener doc, requiring citations of class/method names from the decompiled tree.

### 5d. Framework extraction

For framework docs, extract from decompiled core:

- `TransactionData` fields and clone methods
- `TransactionAttributes` constant list
- `NTMThreadPool` rejection handler / pause behavior (method summaries)
- Call graph sketches: `notifyListeners` -> `dispatchListeners` -> `NTMTransactionManager` -> `startTransaction`

## Stage 6 -- Documentation generation

Template-driven Markdown (Pandoc -> PDF), versioned:

```text
docs/eip-24R1.80/
  PilotFish-Framework-Threads-Transactions.md
  PilotFish-Framework-Threads-Transactions.pdf
  PilotFish-Directory-Listener-Reference.md
  PilotFish-Directory-Listener-Reference.pdf
  catalogs/
    directory-listener-options.json
    directory-listener-attributes.json
    framework-attribute-constants.json
```

Each PDF front matter must state:

> Derived from decompiled bytecode in `eip-VERSION.war` (not Guaranteed identical to original source formatting). Verify critical behavior against runtime testing when needed.

Reuse the structure of the existing hand-authored docs so readers see continuity across versions.

---

# 5. Tooling bill of materials

| Tool | Role |
|------|------|
| `unzip` / `jar` | Unpack WAR/JARs |
| **CFR** (or Vineflower) | Java decompiler |
| `ripgrep` (`rg`) | Fast symbol/string search over decompiled tree |
| Python 3 | Orchestration, JSON catalogs, Markdown assembly |
| Optional: JavaParser / tree-sitter-java | More reliable AST extraction than regex |
| Pandoc + XeLaTeX | MD -> PDF (already proven in this workspace) |
| Cursor / LLM agent | Turn catalogs + selected method bodies into narrative "nuances" sections |
| Git LFS or artifact store | Store WARs; do not commit decompiled trees |

Suggested repo layout for the process itself:

```text
PilotFish Documentation/
  war-pipeline/
    README.md
    scripts/
      01-unpack-war.sh
      02-inventory-jars.py
      03-decompile.sh
      04-extract-config-catalog.py
      05-extract-attributes.py
      06-render-directory-listener-md.py
      07-render-framework-md.py
      08-build-pdfs.sh
    templates/
      directory-listener.md.j2
      framework.md.j2
    tools/
      cfr.jar
```

---

# 6. Operator workflow (human)

1. Drop `eip-VERSION.war` into `war-pipeline/wars/`.
2. Run `./scripts/run-all.sh VERSION`.
3. Review generated Markdown (especially nuance sections).
4. Optionally enrich with eiConsole freeform screenshots for that same version.
5. Publish PDFs under `docs/eip-VERSION/`.

**One-command happy path (goal):**

```bash
./war-pipeline/scripts/run-all.sh 24R1.80
# -> docs/eip-24R1.80/*.pdf
```

---

# 7. Version-to-version documentation

Once two WARs are processed:

```bash
diff -u \
  index/eip-24R1.80/directory-listener-options.json \
  index/eip-25R1.0/directory-listener-options.json
```

Generate a **changelog doc**:

- Added / removed configuration tags
- Default value changes
- New transaction attributes
- Renamed UI labels (same tag, new label string)

This is high value for support and upgrades and is hard to do from memory.

---

# 8. Risks and mitigations

| Risk | Mitigation |
|------|------------|
| Decompiler garbles control flow | Prefer catalogs from constructors/descriptors; manually spot-check critical methods; try alternate decompiler |
| Obfuscation / missing names | Unlikely for PilotFish customer WARs; if seen, abort with clear error |
| Options built dynamically / XML-only | Fall back to searching module XML, help IDs, resource bundles |
| Huge WAR / long decompile | Decompile only `com.pilotfish` JARs; cache by JAR checksum |
| Legal / redistribution | Internal use only; gitignore decompiled output; do not ship decompiled source to customers |
| Docs claim absolute truth | Banner: "from bytecode"; recommend runtime validation for edge cases |
| Screenshot mismatch vs WAR version | Tag screenshot sessions with console build that matches WAR |
| Inner classes / lambdas hard to read | Extraction focuses on configuration APIs first |

---

# 9. Accuracy expectations vs XCS Git source

| Aspect | From XCS Git | From WAR decompile |
|--------|--------------|--------------------|
| Option labels / defaults / tags | Excellent | Excellent (same strings in bytecode) |
| Method nuance commentary | Excellent | Good -- depends on decompile clarity + review |
| Comments / Javadoc | Available | Often lost |
| Exact original formatting | N/A | No |
| Matching a *shipping* version | Only if Git tag == WAR | **Best** -- WAR *is* the ship artifact |
| Speed to onboard unknown old release | Need that tag/branch | Only need the WAR file |

**Conclusion:** For historical or customer-matched versions, **WAR decompile is often better than hunting Git**. For active development, Git remains nicer. Ideal world: support **both** inputs with the same render templates.

---

# 10. Implementation phases

## Phase 0 -- Spike (1-2 days)

- Obtain one known WAR (same generation as current docs if possible).
- Unpack; confirm `DirectoryListener` class exists in some JAR.
- Decompile that JAR only; regenerate Directory Listener options table automatically.
- Diff table against hand-authored `PilotFish-Directory-Listener-Reference.md`.
- Go/no-go on full pipeline.

## Phase 1 -- MVP pipeline

- Scripts 01-05 + Directory Listener Markdown template.
- PDF build for Directory Listener only.
- Versioned output folders.

## Phase 2 -- Framework pack

- Extractors for `TransactionData` / `TransactionAttributes` / NTM pool classes.
- Framework PDF template.

## Phase 3 -- Discovery + coverage

- Auto-list all Listener types in the WAR.
- Stub module pages + prioritized deep dives.
- WAR-to-WAR changelog.

## Phase 4 -- Polish

- Optional LLM nuance pass with mandatory code citations.
- CI job: "given WAR URL/artifact, publish docs."
- Screenshot inbox correlation by version.

---

# 11. Success criteria

The pipeline is successful when, for a WAR the author has never opened in Git:

1. `run-all.sh` completes without manual classpath archaeology.
2. Directory Listener PDF lists **all** configuration items present in that WAR's `getConfigurationDescriptor()` with correct defaults/tags.
3. Framework PDF lists well-known `TransactionAttributes` constants and explains `TransactionData` fields from decompiled core.
4. Output clearly identifies WAR version and decompiler used.
5. Re-running on the same WAR is deterministic (same catalogs).

---

# 12. Immediate next actions

1. Place a representative `eip-*.war` into the documentation workspace (or point the pipeline at a known artifact path).
2. Run Phase 0 spike: unpack + find + decompile `DirectoryListener`.
3. Implement `04-extract-config-catalog.py` against the decompiled class.
4. Compare to the existing hand-written Directory Listener doc; fix gaps.
5. Only then expand to framework + full automation.

---

# 13. Bottom line

**Yes -- we can build a repeatable process that turns any PilotFish / eiPlatform WAR into the same class of documentation**, by unpacking, selectively decompiling PilotFish JARs, extracting configuration/attribute catalogs, and rendering versioned Markdown/PDFs.

The XCS Git workflow and the WAR workflow should share **templates and catalog schemas**. Git is convenient for current development; **WAR is the ground truth for shipped versions**.

---

*Plan document -- July 2026. Not yet implemented as an automated pipeline.*

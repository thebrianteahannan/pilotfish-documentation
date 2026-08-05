---
title: "PilotFish RTF Text Extractor Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

RTF Text Extractor is a processing step in PilotFish integration routes. It is part of the **eip.war.hs.26R1.11** WAR.

![At a glance (plain English)](../../_shared/overview-images/overview-rtf-text-extractor.png){ width=95% }

\newpage

# Purpose

Deep dive into **RTF Text Extractor** (`RTFToTextProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-transform-1.0.2.jar` |
| Implementation class | `com.pilotfish.eip.modules.transform.RTFToTextProcessor` |
| Type string | `RTF Text Extractor` |
| Categories | `FORMAT_CONVERSION` |

---

# 1. High-level behavior (`processData`)

1. Create `RTFEditorKit` and default `Document`.
2. Read transaction data stream via `BufferedReader` into the RTF document model.
3. Extract plain text via `doc.getText(0, doc.getLength()).trim()`.
4. Set plain text as the new transaction data stream via `StringInputStream`.

---

# 2. Configuration reference

No processor-specific options. Only inherited:

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 3. Known quirks and caveats

1. **Swing dependency** -- uses `javax.swing.text.rtf.RTFEditorKit` (may not be available on headless servers without proper configuration).
2. **Trim** -- output is trimmed of leading/trailing whitespace.
3. **No formatting** -- all RTF formatting is stripped.

---

# 4. Source index

| Topic | Path |
|-------|------|
| RTF Text Extractor | `com/pilotfish/eip/modules/transform/RTFToTextProcessor.java` |

*Deep-dive -- RTF Text Extractor Processor -- 26R1.11 -- August 2026.*

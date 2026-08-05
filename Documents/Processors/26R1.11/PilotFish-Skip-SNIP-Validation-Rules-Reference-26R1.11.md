---
title: "PilotFish Skip SNIP Validation Rules Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Skip SNIP Validation Rules is a processing step in PilotFish integration routes. It is part of the **eip.war.hs.26R1.11** WAR.

![At a glance (plain English)](../../_shared/overview-images/overview-skip-snip-validation-rules.png){ width=95% }

\newpage

# Purpose

Deep dive into **Skip SNIP Validation Rules** processor in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-transform-1.0.2.jar` |
| Implementation class | `com.pilotfish.eip.modules.transform.edi.SkipSNIPValidationResultProcessor` |
| Type string | `Skip SNIP Validation Rules` |
| Description | Transform SNIP Validation results by removing results that match Rule ID in skip rule file. |

---

# 1. High-level behavior (`processData`)

1. Check if attribute `com.pilotfish.edi.validation.results` exists; if so, use it as input; otherwise use the transaction stream.
2. Load the skip rule file path and store it as an attribute.
3. Apply an internal XSLT (`skipSNIPValidationResult.xslt`) via Saxon transformer, passing the skip rule file path as a parameter.
4. If using the transaction stream, replace it with the transformed result.
5. If using the attribute, update the attribute with the transformed result.

---

# 2. Configuration reference

## 2.1 Skip Rule ID File

| **Tag** | `SkipSnipRuleFile` | **Type** | File | **Required** | yes |
| **Tooltip** | Select an XML File that contains Rule IDs that need to be ignored from SNIP Validation Results |

A **Show Sample File** button is available in the UI.

## 2.2 Inherited AbstractProcessor options

| Tag | Label | Default |
|-----|-------|---------|
| `ExecuteProcessor` | Conditional Execution | `true` |

---

# 3. Known quirks and caveats

1. **Static XSLT source** -- the internal XSLT is cached statically and reset after each use.
2. **Dual input** -- operates on either the transaction stream or a specific attribute.
3. **Saxon required** -- uses `XSLTTransformer.saxonXsltTransform`.
4. **Synchronized file load** -- skip rule file loading is synchronized on the class.

---

# 4. Source index

| Topic | Path |
|-------|------|
| Skip SNIP Validation | `com/pilotfish/eip/modules/transform/edi/SkipSNIPValidationResultProcessor.java` |

*Deep-dive -- Skip SNIP Validation Rules Processor -- 26R1.11 -- August 2026.*

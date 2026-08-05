---
title: "PilotFish Text RegEx Processor Processor -- Complete Reference (26R1.11 WAR)"
author: "Derived from decompiled eip.war.hs.26R1.11"
date: "August 4, 2026"
geometry: margin=1in
fontsize: 11pt
---


<!-- PLAIN_ENGLISH_OVERVIEW -->
# At a glance (plain English)

Runs a set of regular expression (RegEx) replacements on incoming data.

![At a glance (plain English)](../../_shared/overview-images/overview-text-regex.png){ width=95% }

- **Read entire transaction stream into byte array (cloneAndCloseFileInputStream).**
- **Convert to String.**
- **Build regex flags from config: MULTILINE(8) if Span Multiple Lines, CASE_INSENSI**...
- **For each Tag/Pattern pair from the table:**

\newpage

# Purpose

Deep dive into **Text RegEx Processor** (`TextRegExProcessor`) in **`eip.war.hs.26R1.11`**.

| Provenance | Value |
|------------|-------|
| WAR | `eip.war.hs.26R1.11` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |
| Implementation class | `com.pilotfish.eip.modules.other.TextRegExProcessor` |
| Type string | `Text RegEx Processor` |
| Categories | `MISC` |

---

# 1. High-level behavior (`processData`)

1. Read entire transaction stream into byte array (cloneAndCloseFileInputStream).
2. Convert to String.
3. Build regex flags from config: MULTILINE(8) if Span Multiple Lines, CASE_INSENSITIVE(2) if not Case Sensitive, DOTALL(32) if Dot Includes Line Ends.
4. For each Tag/Pattern pair from the table:
   a. Compile pattern with flags.
   b. Find all matches in the input string.
   c. For each match: create XML element named by Tag.
      - If groupCount > 1: create <group> child per group.
      - Else: set element text to group(1).
5. Build XML document: <XCSData><original-text>...</original-text><tags>...</tags></XCSData>.
6. Serialize XML to bytes, replace transaction stream.

NOTE: This extracts matches into XML -- it does NOT do find/replace.

---

# 2. Configuration reference

## 2.1 Tags and Patterns

| Property | Value |
|----------|-------|
| **UI label** | Tags and Patterns |
| **Tag** | `REGEX_TABLE_TAG` |
| **Type** | Table (Tag, Pattern) |
| **Default** | `empty` |
| **Nuance** | Defines tag names and RegEx search patterns |

## 2.2 Include Original Text

| Property | Value |
|----------|-------|
| **UI label** | Include Original Text |
| **Tag** | `INCLUDE_ORIGINAL_TEXT_TAG` |
| **Type** | Boolean |
| **Default** | `false` |
| **Nuance** | Include the original source text in output |

## 2.3 Case Sensitive

| Property | Value |
|----------|-------|
| **UI label** | Case Sensitive |
| **Tag** | `CASE_SENSITIVE_TAG` |
| **Type** | Boolean |
| **Default** | `false` |
| **Nuance** | Use case-sensitive matching |

## 2.4 Dot Includes Line Ends

| Property | Value |
|----------|-------|
| **UI label** | Dot Includes Line Ends |
| **Tag** | `DOT_INCLUDES_LINE_END_TAG` |
| **Type** | Boolean |
| **Default** | `false` |
| **Nuance** | Dots match line terminators (DOTALL) |

## 2.5 Span Multiple Lines

| Property | Value |
|----------|-------|
| **UI label** | Span Multiple Lines |
| **Tag** | `SPAN_MULTIPLE_LINES_TAG` |
| **Type** | Boolean |
| **Default** | `true` |
| **Nuance** | Allow patterns to span multiple lines (MULTILINE) |

## Inherited AbstractProcessor options

| Property | Value |
|----------|-------|
| **UI label** | Conditional Execution |
| **Tag** | `ExecuteProcessor` |
| **Type** | Boolean (expression-capable) |
| **Default** | `true` |
| **Tab** | Conditional Execution |
| **Nuance** | When false (or expression resolves false), processor is skipped entirely. Supports enhanced expression toggle for complex conditions. |

---

# 3. Transaction attributes

None written.

---

# 4. Known quirks and caveats

1. Despite the name, this is NOT a find-replace processor -- it extracts regex matches into XML.
2. Entire stream is loaded into memory as a String.
3. Pattern compilation errors at runtime throw EIPException.
4. Group(1) is used even for single-group patterns -- pattern must have at least one capture group.
5. Options tab houses Case Sensitive, Dot Includes Line Ends, and Span Multiple Lines.

---

# 5. Operational recommendations

| Goal | Guidance |
|------|----------|
| Use case | Best for parsing unstructured text into structured XML tags |
| Memory | Not suitable for very large streams (full in-memory load) |
| Capture groups | Always include at least one capture group in patterns |

---

# 6. Source index

| Topic | Path |
|-------|------|
| Text RegEx Processor processor | `com/pilotfish/eip/modules/other/TextRegExProcessor.java` |
| Module JAR | `xcs-modules-other-1.0.1.jar` |
| AbstractProcessor | `com/pilotfish/eip/extend/AbstractProcessor.java` |

*Deep-dive -- Text RegEx Processor Processor -- 26R1.11 -- August 2026.*
#!/usr/bin/env python3
"""Render Directory Listener Markdown/PDF-ready doc from WAR decompile catalog + nuance notes."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS_ROOT = ROOT.parent


def md_escape(s: str) -> str:
    return s.replace("|", "\\|")


def render(catalog: dict) -> str:
    v = catalog["version"]
    war = catalog.get("war", f"eip.war.hs.{v}")
    items = catalog["configuration_items"]
    attrs = catalog["transaction_attributes"]
    inherited = catalog.get("inherited_items", [])

    # Dedupe items by label+tag
    seen = set()
    uniq = []
    for it in items:
        key = (it.get("label"), it.get("tag"))
        if key in seen:
            continue
        seen.add(key)
        uniq.append(it)
    items = uniq

    by_tab: dict[str, list] = {}
    for it in items:
        by_tab.setdefault(it.get("tab") or "BASIC", []).append(it)

    lines: list[str] = []
    a = lines.append

    a("---")
    a(f'title: "PilotFish Directory Listener -- Reference ({v} from WAR)"')
    a('author: "Derived from decompiled eiPlatform WAR"')
    a('date: "July 24, 2026"')
    a("geometry: margin=1in")
    a("fontsize: 11pt")
    a("---")
    a("")
    a("# Purpose")
    a("")
    a(
        f"This document is a deep dive into the **Directory / File** listener as shipped in "
        f"**`{war}`** (version **{v}**). It was produced by unpacking the WAR, decompiling "
        f"`{catalog.get('jar', 'xcs-modules-file')}` and `xcs-core` with **{catalog.get('decompiler', 'CFR')}**, "
        "then extracting configuration descriptors, transaction attributes, and runtime behavior "
        "from the recovered Java."
    )
    a("")
    a(
        f"**Compare with:** the earlier hand-authored doc from the XCS Git tree remains at "
        f"`PilotFish-Directory-Listener-Reference.pdf` (not overwritten)."
    )
    a("")
    a("| Field | Value |")
    a("|-------|-------|")
    a(f"| WAR | `{war}` |")
    a(f"| Module class | `{catalog['module_class']}` |")
    a(f"| Module JAR | `{catalog.get('jar')}` |")
    a(f"| Listener type string | `{catalog.get('type')}` |")
    a(f"| Description | {catalog.get('description')} |")
    a(f"| Help ID | `console.listener.directory` |")
    a(f"| Decompiler | {catalog.get('decompiler')} |")
    a(f"| Decompiled source | `war-pipeline/decompiled/eip-{v}/.../DirectoryListener.java` |")
    a("")
    a(
        "> Banner: behavior is recovered from bytecode. Formatting differs from original source; "
        "critical edge cases should be validated at runtime when upgrading."
    )
    a("")
    a("---")
    a("")
    a("# 1. High-level behavior (from decompiled methods)")
    a("")
    a("1. **`engageListener`:** reads `PollingInterval`; starts a **single-thread** "
      "`ScheduledExecutor` via `NTMThreadFactory`; `scheduleAtFixedRate(doListening, 1s, interval SECONDS)`.")
    a("2. **`doListening`:** `initializeData` / `checkRequiredData`; enforces Synchronous => Max Transactions Per Run == 1; "
      "either processes `FullPathToFile` when `UseFullFilePath=Enabled`, or polls `PollingDirectory`.")
    a("3. **`listenOnDirectory`:** applies `FileFilter.accept`, optional modified-time sort, caps file count by "
      "`SerializedTransactionsTag`, optional combine/header, optional sub-folder recursion.")
    a("4. **`processFile`:** builds attributes; wraps file in `AutoDeleteFileInputStream` for Delete/Move/Keep; "
      "copies into EIP cache; `sendTransactions`.")
    a("5. **`sendTransactions`:** optional Tokenizers (not with sync); else sync `dispatchForSynchronousResponse` or async `dispatchListeners`.")
    a("6. **`disengageListener`:** shuts down the scheduler.")
    a("")
    a("**Critical design point (unchanged in 26R1 bytecode):** Post-process Delete/Move runs in "
      "`AutoDeleteFileInputStream.close()` after the listener copies bytes into the transaction cache -- "
      "**not** after the full route/transport succeeds.")
    a("")
    a("---")
    a("")
    a("# 2. Configuration items extracted from `getConfigurationDescriptor()`")
    a("")
    a(f"Extracted **{len(items)}** DirectoryListener-owned items (heuristic parse of decompiled descriptor).")
    a("")

    tab_order = ["BASIC", "POST_PROCESS", "ADVANCED", "CRITERIA", "SORTING", "SCHEDULING", "THROTTLING", "INACTIVITY"]
    # also any other tabs
    for t in list(by_tab.keys()):
        if t not in tab_order:
            tab_order.append(t)

    for tab in tab_order:
        if tab not in by_tab:
            continue
        a(f"## 2.{tab_order.index(tab)+1} Tab: {tab}")
        a("")
        a("| Label | Property tag | Kind | Default | Tooltip |")
        a("|-------|--------------|------|---------|---------|")
        for it in by_tab[tab]:
            tip = md_escape((it.get("tooltip") or "")[:120])
            a(
                f"| {md_escape(it.get('label',''))} | `{it.get('tag','')}` | {it.get('kind','')} | "
                f"`{md_escape(str(it.get('default','')))}` | {tip} |"
            )
        a("")

    a("### Notable dependencies (from descriptor)")
    a("")
    a("| When | Shows / enables |")
    a("|------|-----------------|")
    a("| Specify full file path = Disabled | Polling directory, name restriction, extension restriction |")
    a("| Specify full file path = Enabled | Path to file/folder |")
    a("| Postprocess operation = Move | Target directory, Use Pre-19R1 Relative Path Behavior |")
    a("| Combine files = true | Number of header lines |")
    a("| Synchronous = false | Tokenizers |")
    a("| Synchronous = true | Synchronous Timeout |")
    a("| Max Transactions Per Run = 1 | Synchronous controls available (PLIT-4807) |")
    a("")
    a("---")
    a("")
    a("# 3. Inherited AbstractListener options (from `xcs-core`)")
    a("")
    if inherited:
        a("| Label | Property tag | Kind | Default | Tab |")
        a("|-------|--------------|------|---------|-----|")
        seen_i = set()
        for it in inherited:
            key = (it.get("label"), it.get("tag"))
            if key in seen_i:
                continue
            seen_i.add(key)
            a(
                f"| {md_escape(it.get('label',''))} | `{it.get('tag','')}` | {it.get('kind','')} | "
                f"`{md_escape(str(it.get('default','')))}` | {it.get('tab','')} |"
            )
        a("")
        a("Throttling / Inactivity / Scheduling tabs are also contributed by `AbstractListener` "
          "(Throttling Mode/Mechanism, Max Concurrent Messages, Timed Emission Interval, "
          "Inactivity monitor fields, Scheduler start/end, exclusions, Time Zone).")
    else:
        a("_AbstractListener not decompiled; see pipeline jars._")
    a("")
    a("---")
    a("")
    a("# 4. Transaction attributes registered")
    a("")
    a("| Attribute key | Description | Type |")
    a("|---------------|-------------|------|")
    for at in attrs:
        a(f"| `{at['key']}` | {md_escape(at['description'])} | `{at['type']}` |")
    a("")
    a("Tokenizer batches additionally set `com.pilotfish.BatchId` and `com.pilotfish.BatchSize` at runtime.")
    a("")
    a("---")
    a("")
    a("# 5. Runtime nuances recovered from 26R1 bytecode")
    a("")
    a("## 5.1 Polling and engage")
    a("")
    a("- Invalid polling interval -> module error log + `notifyListenersOnError`; no schedule started.")
    a("- Initial delay **1 second**; period in **seconds**.")
    a("- Single-thread executor: overlapping polls cannot run concurrently on this scheduler.")
    a("")
    a("## 5.2 File acceptance (`accept` / `gpmAccept`)")
    a("")
    a("1. Hidden files rejected unless Include hidden files.")
    a("2. Directories always accepted (for recursion discovery).")
    a("3. Name restriction: substring **or** full-string regex (`matches`).")
    a("4. Full folder path restriction: regex `Matcher.find` on absolute path.")
    a("5. Extension list: comma-separated, trimmed, lowercased.")
    a("6. Min/max days since modified (`-1` disables).")
    a("7. Must be writable; must be older than Min seconds since file modified (default **10**).")
    a("8. Skips fingerprints in `failedDeleteFiles`.")
    a("")
    a("Unreadable/unwritable candidates during listing log an error and **`return`** from `listenOnDirectory` (abort that pass).")
    a("")
    a("## 5.3 Sorting and pickup order")
    a("")
    a("- System Default: `File.listFiles` order.")
    a("- Modified Time + Ascending/Descending: Apache Commons `LastModifiedFileComparator`.")
    a("- Accepted files are then iterated **from end to start** (`size-1 .. 0`), so effective order is reversed relative to the sorted list.")
    a("")
    a("## 5.4 Post-process and CompatModeMoved")
    a("")
    a("- Operations: Delete / Move / Keep; unconfigured empty string is the unset sentinel.")
    a("- Move target: if `CompatModeMoved=true`, `new File(stringValue)`; else route-aware `manager.getFile(...)`.")
    a("- **`readConfiguration`:** if XML lacks `CompatModeMoved` element, forces **true** (pre-19R1 path behavior preserved for old routes).")
    a("- Move may `mkdirs()` the target; failure respects Stop if directory not found.")
    a("")
    a("## 5.5 Combine / Tokenizers / Synchronous")
    a("")
    a("- Combine: one dispatch for the batch; attributes from first file; header lines skipped on subsequent files when header count > 0.")
    a("- Tokenizers: `NEWLINE` => `\\r\\n`; `LENGTH n` fixed width; otherwise delimiter chars. Incompatible with Synchronous.")
    a("- Synchronous timeout in seconds (`Timeout`); null response => error notification.")
    a("")
    a("## 5.6 Property tag strings (XML keys)")
    a("")
    a("Constant **names** in Java are often plural (`FileNameRestrictions_TAG`) while stored XML/property **values** are singular:")
    a("")
    a("| Constant name | Stored tag value |")
    a("|---------------|------------------|")
    a("| `FileNameRestrictions_TAG` | `FileNameRestriction` |")
    a("| `FileExtensionRestrictions_TAG` | `FileExtensionRestriction` |")
    a("| `FullFilePath_TAG` | `FullPathToFile` |")
    a("")
    a("---")
    a("")
    a("# 6. Constants snapshot")
    a("")
    a("| Name | Value |")
    a("|------|-------|")
    for k in sorted(catalog.get("constants", {})):
        if k.endswith("_TAG") or k in (
            "DELETE_AFTER_PROCESSING",
            "MOVE_AFTER_PROCESSING",
            "KEEP_AFTER_PROCESSING",
            "YES_OPTION",
            "NO_OPTION",
            "COMBINE_FILES",
            "HEADER_LINES",
        ) or k.startswith("TX_ATTR"):
            a(f"| `{k}` | `{catalog['constants'][k]}` |")
    a("")
    a("---")
    a("")
    a("# 7. Pipeline provenance")
    a("")
    a("```text")
    a(f"PilotFish WARs/{war}")
    a(f"  -> war-pipeline/extract/eip-{v}/")
    a(f"  -> war-pipeline/jars/eip-{v}/xcs-modules-file-*.jar + xcs-core-*.jar")
    a(f"  -> war-pipeline/decompiled/eip-{v}/ (CFR)")
    a(f"  -> war-pipeline/index/eip-{v}/directory-listener-catalog.json")
    a(f"  -> this document")
    a("```")
    a("")
    a(f"*Generated from WAR decompile pipeline for {v}.*")
    a("")
    return "\n".join(lines)


def main() -> None:
    version = sys.argv[1] if len(sys.argv) > 1 else "26R1.11"
    catalog_path = ROOT / "index" / f"eip-{version}" / "directory-listener-catalog.json"
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    md = render(catalog)

    # Thin catalog summary ONLY -- never overwrite the deep-dive Reference doc.
    filename = f"PilotFish-Directory-Listener-CatalogSummary-{version}.md"
    out_dirs = [
        ROOT / "docs" / f"eip-{version}",
        DOCS_ROOT / "docs" / f"eip-{version}",
    ]
    written = []
    for d in out_dirs:
        d.mkdir(parents=True, exist_ok=True)
        p = d / filename
        p.write_text(md, encoding="utf-8")
        written.append(str(p))
    for w in written:
        print("Wrote", w)
    print("NOTE: Deep-dive lives at PilotFish-Directory-Listener-Reference-{version}.md (author to DEEP_DIVE_STANDARD).")


if __name__ == "__main__":
    main()
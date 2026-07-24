#!/usr/bin/env python3
"""Extract Directory Listener (+ AbstractListener base) config catalog from decompiled Java."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(version: str) -> Path:
    p = ROOT / "decompiled" / f"eip-{version}" / "com" / "pilotfish" / "eip" / "modules" / "file" / "DirectoryListener.java"
    if not p.exists():
        raise SystemExit(f"Missing {p}")
    return p


def extract_string_constants(text: str) -> dict[str, str]:
    consts = {}
    for m in re.finditer(
        r'public static final String\s+(\w+)\s*=\s*"([^"]*)"', text
    ):
        consts[m.group(1)] = m.group(2)
    for m in re.finditer(
        r'private static final String\s+(\w+)\s*=\s*"([^"]*)"', text
    ):
        consts[m.group(1)] = m.group(2)
    return consts


def resolve(expr: str, consts: dict[str, str]) -> str:
    expr = expr.strip()
    if expr.startswith('"') and expr.endswith('"'):
        return expr[1:-1]
    # strip casts like (Object)false
    return consts.get(expr, expr)


def extract_items_from_descriptor(text: str, consts: dict[str, str]) -> list[dict]:
    """Heuristic parse of getConfigurationDescriptor body for DirectoryListener."""
    items: list[dict] = []

    # TimeConfigurationItem("label", "tag"|CONST, default, "tooltip", required?)
    for m in re.finditer(
        r'new TimeConfigurationItem\(\s*"([^"]+)"\s*,\s*([^,]+)\s*,\s*([^,]+)\s*,\s*"([^"]*)"',
        text,
    ):
        items.append(
            {
                "label": m.group(1),
                "tag": resolve(m.group(2), consts),
                "kind": "Time",
                "default": m.group(3).strip(),
                "tooltip": m.group(4),
                "tab": "BASIC",
            }
        )

    for m in re.finditer(
        r'new PathConfigurationItem\(\s*"([^"]+)"\s*,\s*([^,]+)\s*,\s*([^,]+)\s*,\s*([^,]+)\s*,\s*"([^"]*)"',
        text,
    ):
        label, tag, default, path_mode, tip = m.groups()
        tab = "POST_PROCESS" if "Target directory" in label else "BASIC"
        items.append(
            {
                "label": label,
                "tag": resolve(tag, consts),
                "kind": "Path",
                "default": resolve(default, consts),
                "tooltip": tip,
                "tab": tab,
            }
        )

    for m in re.finditer(
        r'new StringConfigurationItem\(\s*"([^"]+)"\s*,\s*([^,]+)\s*,\s*([^,]+)\s*,\s*"([^"]*)"',
        text,
    ):
        label, tag, default, tip = m.groups()
        tab = "ADVANCED" if "folder path restriction" in label.lower() else "BASIC"
        items.append(
            {
                "label": label,
                "tag": resolve(tag, consts),
                "kind": "String",
                "default": resolve(default, consts),
                "tooltip": tip,
                "tab": tab,
            }
        )

    for m in re.finditer(
        r'new ListConfigurationItem\(\s*"([^"]+)"\s*,\s*([^,]+)\s*,\s*([^,]+)\s*,\s*"([^"]*)"',
        text,
    ):
        items.append(
            {
                "label": m.group(1),
                "tag": resolve(m.group(2), consts),
                "kind": "List",
                "default": resolve(m.group(3), consts),
                "tooltip": m.group(4),
                "tab": "BASIC",
            }
        )

    for m in re.finditer(
        r'new BooleanConfigurationItem\(\s*"([^"]+)"\s*,\s*([^,]+)\s*,\s*([^,]+)\s*,\s*"([^"]*)"(?:\s*,\s*ConfigurationTab\.(\w+))?',
        text,
    ):
        items.append(
            {
                "label": m.group(1),
                "tag": resolve(m.group(2), consts),
                "kind": "Boolean",
                "default": m.group(3).strip(),
                "tooltip": m.group(4),
                "tab": m.group(5) or "BASIC",
            }
        )

    for m in re.finditer(
        r'new MultipleChoiceConfigurationItem\(\s*"([^"]+)"\s*,\s*([^,]+)\s*,\s*Arrays\.asList\(([^)]+)\)\s*,\s*([^,]+)\s*,\s*"([^"]*)"(?:\s*,\s*ConfigurationTab\.(\w+))?',
        text,
    ):
        items.append(
            {
                "label": m.group(1),
                "tag": resolve(m.group(2), consts),
                "kind": "MultipleChoice",
                "choices_raw": m.group(3),
                "default": resolve(m.group(4), consts),
                "tooltip": m.group(5),
                "tab": m.group(6) or "BASIC",
            }
        )

    for m in re.finditer(
        r'new IntegerConfigurationItem\(\s*"([^"]+)"\s*,\s*([^,]+)\s*,\s*([^,]+)\s*,\s*([^,]+)\s*,\s*([^,]+)\s*,\s*"([^"]*)"(?:\s*,\s*ConfigurationTab\.(\w+))?',
        text,
    ):
        items.append(
            {
                "label": m.group(1),
                "tag": resolve(m.group(2), consts),
                "kind": "Integer",
                "default": m.group(3).strip(),
                "min": m.group(4).strip(),
                "max": m.group(5).strip(),
                "tooltip": m.group(6),
                "tab": m.group(7) or "BASIC",
            }
        )

    # Builder-style Synchronous / Timeout / Sorting
    for m in re.finditer(
        r'setLabel\("([^"]+)"\).*?setPropertyName\(([^)]+)\).*?setDefaultValue\((?:\(Object\))?([^)]+)\).*?setToolTip\("([^"]*)"\).*?setTabName\(ConfigurationTab\.(\w+)\)',
        text,
        re.DOTALL,
    ):
        label = m.group(1)
        # avoid duplicates if already captured
        if any(i["label"] == label for i in items):
            continue
        items.append(
            {
                "label": label,
                "tag": resolve(m.group(2).strip().strip('"'), consts),
                "kind": "Builder",
                "default": resolve(m.group(3).strip().strip('"'), consts),
                "tooltip": m.group(4),
                "tab": m.group(5),
            }
        )

    return items


def extract_attributes(text: str, consts: dict[str, str]) -> list[dict]:
    attrs = []
    for m in re.finditer(
        r'registerTransactionAttribute\(\s*([^,]+)\s*,\s*"([^"]*)"\s*,\s*([^,]+)\s*,',
        text,
    ):
        attrs.append(
            {
                "key": resolve(m.group(1), consts),
                "description": m.group(2),
                "type": m.group(3).strip(),
            }
        )
    return attrs


def extract_base_listener(version: str) -> list[dict]:
    p = (
        ROOT
        / "decompiled"
        / f"eip-{version}"
        / "com"
        / "pilotfish"
        / "eip"
        / "extend"
        / "AbstractListener.java"
    )
    if not p.exists():
        return []
    text = p.read_text(encoding="utf-8", errors="replace")
    consts = extract_string_constants(text)
    items = []
    # Simple Boolean/String/Time in getBaseConfiguration
    for m in re.finditer(
        r'new BooleanConfigurationItem\(\s*"([^"]+)"\s*,\s*([^,]+)\s*,\s*([^,]+)\s*,\s*"([^"]*)"(?:\s*,\s*ConfigurationTab\.(\w+))?',
        text,
    ):
        items.append(
            {
                "label": m.group(1),
                "tag": resolve(m.group(2), consts),
                "kind": "Boolean",
                "default": m.group(3).strip(),
                "tooltip": m.group(4),
                "tab": m.group(5) or "ADVANCED",
                "source": "AbstractListener",
            }
        )
    for m in re.finditer(
        r'new StringConfigurationItem\(\s*"([^"]+)"\s*,\s*([^,]+)\s*,\s*([^,]+)\s*,\s*"([^"]*)"',
        text,
    ):
        items.append(
            {
                "label": m.group(1),
                "tag": resolve(m.group(2), consts),
                "kind": "String",
                "default": resolve(m.group(3), consts),
                "tooltip": m.group(4),
                "tab": "ADVANCED",
                "source": "AbstractListener",
            }
        )
    for m in re.finditer(
        r'new TimeConfigurationItem\(\s*"([^"]+)"\s*,\s*([^,]+)\s*,\s*([^,]+)\s*,\s*"([^"]*)"',
        text,
    ):
        items.append(
            {
                "label": m.group(1),
                "tag": resolve(m.group(2), consts),
                "kind": "Time",
                "default": m.group(3).strip(),
                "tooltip": m.group(4),
                "tab": "ADVANCED",
                "source": "AbstractListener",
            }
        )
    return items


def main() -> None:
    version = sys.argv[1] if len(sys.argv) > 1 else "26R1.11"
    path = load(version)
    text = path.read_text(encoding="utf-8", errors="replace")
    consts = extract_string_constants(text)

    # Also load AbstractConfiguration string constants for tag resolution
    ac = (
        ROOT
        / "decompiled"
        / f"eip-{version}"
        / "com"
        / "pilotfish"
        / "eip"
        / "extend"
        / "AbstractConfiguration.java"
    )
    if ac.exists():
        consts.update(extract_string_constants(ac.read_text(encoding="utf-8", errors="replace")))

    type_m = re.search(r'return\s+"([^"]+)";\s*\n\s*\}?\s*\n\s*public String getDescription', text)
    desc_m = re.search(r'public String getDescription\(\)\s*\{\s*return\s+"([^"]+)";', text)

    catalog = {
        "version": version,
        "war": (ROOT / "index" / f"eip-{version}" / "war-name.txt").read_text().strip()
        if (ROOT / "index" / f"eip-{version}" / "war-name.txt").exists()
        else f"eip.war.hs.{version}",
        "module_class": "com.pilotfish.eip.modules.file.DirectoryListener",
        "jar": "xcs-modules-file-1.0.1.jar",
        "decompiler": "CFR 0.152",
        "type": type_m.group(1) if type_m else "Directory / File",
        "description": desc_m.group(1) if desc_m else "",
        "constants": consts,
        "configuration_items": extract_items_from_descriptor(text, consts),
        "transaction_attributes": extract_attributes(text, consts),
        "inherited_items": extract_base_listener(version),
        "source_file": str(path),
    }

    out_dir = ROOT / "index" / f"eip-{version}"
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / "directory-listener-catalog.json"
    out.write_text(json.dumps(catalog, indent=2), encoding="utf-8")
    print(f"Wrote {out}")
    print(f"  config items: {len(catalog['configuration_items'])}")
    print(f"  attributes: {len(catalog['transaction_attributes'])}")
    print(f"  inherited: {len(catalog['inherited_items'])}")


if __name__ == "__main__":
    main()

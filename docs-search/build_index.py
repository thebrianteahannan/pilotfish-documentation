#!/usr/bin/env python3
"""Extract text from Documents/**/*.pdf into data/corpus.json for the search app."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
DOCS = REPO / "Documents"
OUT = ROOT / "data" / "corpus.json"


def rel_doc(path: Path) -> str:
    return path.relative_to(DOCS).as_posix()


def title_from_name(name: str) -> str:
    base = Path(name).stem
    base = re.sub(r"-Reference(-\d+R\d+(?:\.\d+)?)?$", "", base)
    base = re.sub(r"-Guide(-\d+R\d+(?:\.\d+)?)?$", "", base)
    return base.replace("-", " ").replace("_", " ").strip()


def category_of(rel: str, filename: str = "") -> str:
    """Folder-based kind, except dialect Guides which group under Transformations."""
    name = filename or Path(rel).name
    if "-Guide-" in name or name.endswith("-Guide.pdf") or re.search(r"-Guide\.pdf$", name):
        return "Transformations"
    # XCS Directory Listener reference is not a Guide
    return rel.split("/", 1)[0] if "/" in rel else "Other"


def version_of(rel: str) -> str:
    parts = rel.split("/")
    return parts[1] if len(parts) > 2 else ""


def extract_pages(pdf: Path) -> list[str]:
    raw = subprocess.check_output(["pdftotext", "-q", str(pdf), "-"], stderr=subprocess.DEVNULL)
    pages = []
    for part in raw.split(b"\x0c"):
        text = part.replace(b"\r\n", b"\n").decode("utf-8", "replace").strip()
        if text:
            pages.append(text)
    return pages


def main() -> int:
    if not DOCS.is_dir():
        print(f"Missing Documents dir: {DOCS}", file=sys.stderr)
        return 1
    pdfs = sorted(DOCS.rglob("*.pdf"))
    docs = []
    pages = []
    errors = []
    for pdf in pdfs:
        rel = rel_doc(pdf)
        title = title_from_name(pdf.name)
        doc = {
            "id": rel,
            "title": title,
            "filename": pdf.name,
            "path": rel,
            "category": category_of(rel, pdf.name),
            "version": version_of(rel),
            "bytes": pdf.stat().st_size,
        }
        try:
            page_texts = extract_pages(pdf)
        except Exception as exc:  # noqa: BLE001
            errors.append({"path": rel, "error": str(exc)})
            doc["pageCount"] = 0
            docs.append(doc)
            continue
        doc["pageCount"] = len(page_texts)
        docs.append(doc)
        for i, text in enumerate(page_texts, start=1):
            # Keep pages lean for fast browser load
            if len(text) > 12000:
                text = text[:12000]
            pages.append(
                {
                    "id": f"{rel}#p{i}",
                    "docId": rel,
                    "page": i,
                    "title": title,
                    "filename": pdf.name,
                    "path": rel,
                    "category": doc["category"],
                    "version": doc["version"],
                    "text": text,
                }
            )
        print(f"  {rel} ({len(page_texts)} pages)")

    payload = {
        "builtAt": datetime.now(timezone.utc).isoformat(),
        "documentRoot": "Documents",
        "pdfCount": len(docs),
        "pageCount": len(pages),
        "errors": errors,
        "docs": docs,
        "pages": pages,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    size_mb = OUT.stat().st_size / 1e6
    print(f"Wrote {OUT} — {len(docs)} PDFs, {len(pages)} pages, {size_mb:.2f} MB")
    if errors:
        print(f"Errors: {len(errors)}", file=sys.stderr)
    return 0 if not errors else 2


if __name__ == "__main__":
    raise SystemExit(main())

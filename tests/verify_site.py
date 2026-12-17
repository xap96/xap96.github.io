#!/usr/bin/env python3
"""
Deterministic quality, SEO, DSGVO, and link-integrity gate for consult.by-adrian.de.
Run locally or in CI:
  python3 tests/verify_site.py [--strict-imprint]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from typing import Dict, List, Set

ROOT = Path(__file__).resolve().parent.parent
HTML_FILES = ["index.html", "impressum.html", "datenschutz.html", "rechtliches.html"]

FORBIDDEN_EXTERNAL_PATTERNS = [
    r"fonts\.googleapis\.com",
    r"fonts\.gstatic\.com",
    r"googletagmanager\.com",
    r"google-analytics\.com",
    r"connect\.facebook\.net",
    r"cdn\.tailwindcss\.com",
]


class PageInspector(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.ids: List[str] = []
        self.h1_count = 0
        self.has_title = False
        self.in_title = False
        self.title_text = ""
        self.has_meta_description = False
        self.links: List[str] = []
        self.srcs: List[str] = []
        self.inline_styles: List[str] = []
        self.json_ld_blocks: List[str] = []
        self.in_json_ld = False
        self._current_json_ld: List[str] = []

    def handle_starttag(self, tag: str, attrs: List[tuple[str, str | None]]) -> None:
        attr_map: Dict[str, str] = {k: (v or "") for k, v in attrs}

        if "id" in attr_map and attr_map["id"]:
            self.ids.append(attr_map["id"])

        if "style" in attr_map:
            self.inline_styles.append(f"<{tag} style=\"{attr_map['style']}\">")

        if tag == "h1":
            self.h1_count += 1

        if tag == "title":
            self.in_title = True

        if tag == "meta" and attr_map.get("name", "").lower() == "description":
            if attr_map.get("content", "").strip():
                self.has_meta_description = True

        if tag in ("a", "link") and attr_map.get("href"):
            self.links.append(attr_map["href"])

        if tag in ("img", "script") and attr_map.get("src"):
            self.srcs.append(attr_map["src"])

        if tag == "script" and attr_map.get("type") == "application/ld+json":
            self.in_json_ld = True
            self._current_json_ld = []

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self.in_title = False
            if self.title_text.strip():
                self.has_title = True
        if tag == "script" and self.in_json_ld:
            self.in_json_ld = False
            self.json_ld_blocks.append("".join(self._current_json_ld))

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title_text += data
        if self.in_json_ld:
            self._current_json_ld.append(data)


def check_site(strict_imprint: bool = False) -> List[str]:
    errors: List[str] = []
    page_ids: Dict[str, Set[str]] = {}

    # 1. Inspect every HTML page
    for rel_path in HTML_FILES:
        file_path = ROOT / rel_path
        if not file_path.exists():
            errors.append(f"Missing required HTML file: {rel_path}")
            continue

        content = file_path.read_text(encoding="utf-8")
        inspector = PageInspector()
        inspector.feed(content)

        if not inspector.has_title:
            errors.append(f"{rel_path}: Missing non-empty <title>")
        if not inspector.has_meta_description:
            errors.append(f"{rel_path}: Missing <meta name=\"description\">")
        if inspector.h1_count != 1:
            errors.append(f"{rel_path}: Expected exactly 1 <h1>, found {inspector.h1_count}")

        # Unique IDs
        seen: Set[str] = set()
        for el_id in inspector.ids:
            if el_id in seen:
                errors.append(f"{rel_path}: Duplicate element id '{el_id}'")
            seen.add(el_id)
        page_ids[rel_path] = seen

        # Strict CSP check (no inline style attributes)
        for inline in inspector.inline_styles:
            errors.append(f"{rel_path}: Disallowed inline style under CSP: {inline}")

        # JSON-LD validation
        for idx, block in enumerate(inspector.json_ld_blocks, start=1):
            try:
                json.loads(block)
            except json.JSONDecodeError as exc:
                errors.append(f"{rel_path}: Invalid JSON-LD block #{idx}: {exc}")

        # DSGVO external tracker / CDN font check
        for pat in FORBIDDEN_EXTERNAL_PATTERNS:
            if re.search(pat, content, re.IGNORECASE):
                errors.append(f"{rel_path}: Forbidden external reference matched '{pat}'")

        # Local asset / href validation
        for src in inspector.srcs:
            if src.startswith(("http://", "https://", "data:")):
                errors.append(f"{rel_path}: Unexpected external src '{src}'")
                continue
            target = (file_path.parent / src.split("#")[0]).resolve()
            if not target.exists():
                errors.append(f"{rel_path}: Missing local asset '{src}'")

        if strict_imprint and "TODO_IMPRESSUM" in content:
            errors.append(
                f"{rel_path}: Contains unresolved TODO_IMPRESSUM placeholder (strict mode)"
            )

    # 2. Cross-page link & anchor validation
    for rel_path in HTML_FILES:
        file_path = ROOT / rel_path
        if not file_path.exists():
            continue
        inspector = PageInspector()
        inspector.feed(file_path.read_text(encoding="utf-8"))

        for href in inspector.links:
            if href.startswith(("http://", "https://", "mailto:", "tel:")):
                continue
            if href.startswith("#"):
                anchor = href[1:]
                if anchor and anchor not in page_ids.get(rel_path, set()):
                    errors.append(f"{rel_path}: Broken same-page anchor '#{anchor}'")
                continue
            path_part, _, anchor = href.partition("#")
            target_file = (file_path.parent / path_part).resolve()
            if not target_file.exists():
                errors.append(f"{rel_path}: Broken internal link '{href}'")
            elif anchor:
                target_rel = str(target_file.relative_to(ROOT))
                if anchor not in page_ids.get(target_rel, set()):
                    errors.append(f"{rel_path}: Broken anchor '{href}' in {target_rel}")

    # 3. Verify CSS references only existing local fonts
    css_path = ROOT / "styles" / "main.css"
    if not css_path.exists():
        errors.append("Missing styles/main.css")
    else:
        css_text = css_path.read_text(encoding="utf-8")
        for pat in FORBIDDEN_EXTERNAL_PATTERNS:
            if re.search(pat, css_text, re.IGNORECASE):
                errors.append(f"styles/main.css: Forbidden external URL matched '{pat}'")
        for font_ref in re.findall(r'url\(["\']?([^"\')]+)["\']?\)', css_text):
            resolved = (css_path.parent / font_ref).resolve()
            if not resolved.exists():
                errors.append(f"styles/main.css: Missing referenced asset '{font_ref}'")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify consult.by-adrian.de static site.")
    parser.add_argument(
        "--strict-imprint",
        action="store_true",
        help="Fail if TODO_IMPRESSUM placeholders are still present.",
    )
    args = parser.parse_args()

    errors = check_site(strict_imprint=args.strict_imprint)
    if errors:
        print("VERIFICATION FAILED:")
        for err in errors:
            print(f"  - {err}")
        return 1

    print(
        f"VERIFICATION PASSED: {len(HTML_FILES)} HTML pages, local fonts, CSP & internal links OK."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())

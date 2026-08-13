#!/usr/bin/env python3
"""Dependency-free validation for the Forge & Field static site."""

from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
REQUIRED = (
    "index.html", "styles.css", "script.js", "favicon.svg", "amplify.yml",
    ".gitignore", ".github/workflows/validate.yml", "README.md",
)


class SiteParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.errors = []
        self.refs = []
        self.ids = set()
        self.has_title = False
        self.has_main = False
        self.has_lang = False
        self.stack = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.stack.append(tag)
        if tag == "html":
            self.has_lang = bool(attrs.get("lang"))
        if tag == "main":
            self.has_main = True
        if tag == "title":
            self.has_title = True
        if attrs.get("id"):
            if attrs["id"] in self.ids:
                self.errors.append(f"duplicate id #{attrs['id']}")
            self.ids.add(attrs["id"])
        for key in ("href", "src"):
            if key in attrs:
                value = (attrs[key] or "").strip()
                if not value:
                    self.errors.append(f"<{tag}> has empty {key}")
                else:
                    self.refs.append((tag, key, value))
        if tag == "img" and not ("alt" in attrs and attrs["alt"] is not None):
            self.errors.append("<img> is missing alt text")

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if self.stack and self.stack[-1] == tag:
            self.stack.pop()

    def handle_endtag(self, tag):
        if tag in self.stack:
            while self.stack:
                opened = self.stack.pop()
                if opened == tag:
                    break


def main():
    errors = []
    for item in REQUIRED:
        if not (ROOT / item).is_file():
            errors.append(f"missing required file: {item}")

    html_path = ROOT / "index.html"
    if html_path.is_file():
        source = html_path.read_text(encoding="utf-8")
        parser = SiteParser()
        try:
            parser.feed(source)
            parser.close()
        except Exception as exc:
            errors.append(f"HTML parser error: {exc}")
        errors.extend(parser.errors)
        if not source.lstrip().lower().startswith("<!doctype html>"):
            errors.append("index.html is missing the HTML5 doctype")
        if not parser.has_lang:
            errors.append("<html> is missing a lang attribute")
        if not parser.has_title:
            errors.append("index.html is missing a title")
        if not parser.has_main:
            errors.append("index.html is missing a main landmark")

        for tag, attr, value in parser.refs:
            lowered = value.lower()
            if "localhost" in lowered or "127.0.0.1" in lowered:
                errors.append(f"accidental local URL in {tag}[{attr}]: {value}")
            parsed = urlsplit(value)
            if parsed.scheme in {"http", "https", "mailto", "tel", "data"} or value.startswith("//"):
                continue
            if value.startswith("#"):
                if value[1:] and unquote(value[1:]) not in parser.ids:
                    errors.append(f"broken fragment link: {value}")
                continue
            target = unquote(parsed.path)
            if target and not (ROOT / target).is_file():
                errors.append(f"missing internal file referenced by {tag}[{attr}]: {target}")

        if re.search(r"<(?:img|script|link)\b[^>]*(?:src|href)\s*=\s*['\"]\s*['\"]", source, re.I):
            errors.append("obvious empty asset reference found")

    for name in ("index.html", "styles.css", "script.js", "favicon.svg", "amplify.yml"):
        path = ROOT / name
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        if re.search(r"https?://(?:localhost|127\.0\.0\.1)(?::\d+)?", text, re.I):
            errors.append(f"localhost URL found in {name}")

    if errors:
        print("Static site validation failed:")
        for error in sorted(set(errors)):
            print(f"  - {error}")
        return 1

    payload = sum((ROOT / name).stat().st_size for name in ("index.html", "styles.css", "script.js", "favicon.svg"))
    print(f"Static site validation passed. Deployable payload: {payload:,} bytes ({payload / 1024:.1f} KiB).")
    return 0


if __name__ == "__main__":
    sys.exit(main())

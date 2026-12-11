#!/usr/bin/env python3
"""Check wafi/sources.json before it reaches every Wafi install.

The app downloads this file about once a week, so one broken commit breaks
the source directory for all users. Run: python3 tools/validate_sources.py
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

PATH = Path(__file__).resolve().parent.parent / "wafi" / "sources.json"
REQUIRED = {
    "id": str, "name": str, "nameAr": str, "homepage": str, "color": str,
    "language": str, "categories": list, "region": str, "description": str,
    "descriptionAr": str, "feeds": list, "hidden": bool, "allowReader": bool,
}
LANGUAGES = {"ar", "en"}
COLOR = re.compile(r"#[0-9A-Fa-f]{6}")


def main() -> int:
    try:
        data = json.loads(PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        print(f"{PATH}: cannot read JSON: {e}")
        return 1

    errors = []
    for key, kind in (("version", int), ("updatedAt", str), ("categories", list), ("sources", list)):
        if not isinstance(data.get(key), kind):
            errors.append(f"top level: '{key}' missing or not {kind.__name__}")
    if errors:
        print("\n".join(errors))
        return 1

    categories = {c.get("id") for c in data["categories"]}
    for c in data["categories"]:
        if not c.get("id") or not c.get("name") or not c.get("nameAr"):
            errors.append(f"category {c!r}: needs id, name and nameAr")

    ids = Counter()
    feed_urls = Counter()
    for i, s in enumerate(data["sources"]):
        where = f"source {s.get('id', i)!r}"
        ids[s.get("id")] += 1
        for key, kind in REQUIRED.items():
            if not isinstance(s.get(key), kind):
                errors.append(f"{where}: '{key}' missing or not {kind.__name__}")
        if not str(s.get("homepage", "")).startswith("https://"):
            errors.append(f"{where}: homepage is not https")
        logo = s.get("logo")
        if logo is not None and not str(logo).startswith("https://"):
            errors.append(f"{where}: logo is not https")
        if not COLOR.fullmatch(str(s.get("color", ""))):
            errors.append(f"{where}: color is not #RRGGBB")
        if s.get("language") not in LANGUAGES:
            errors.append(f"{where}: unknown language {s.get('language')!r}")
        unknown = set(s.get("categories") or []) - categories
        if unknown:
            errors.append(f"{where}: unknown categories {sorted(unknown)}")
        feeds = s.get("feeds") or []
        if not feeds:
            errors.append(f"{where}: has no feeds")
        for f in feeds:
            url = f.get("url") if isinstance(f, dict) else None
            if not str(url).startswith("https://"):
                errors.append(f"{where}: feed url is not https: {url!r}")
            feed_urls[url] += 1

    errors += [f"duplicate source id {k!r}" for k, n in ids.items() if n > 1]
    errors += [f"feed url used twice: {k}" for k, n in feed_urls.items() if n > 1]

    if errors:
        print(f"{len(errors)} problem(s) in {PATH.name}:")
        print("\n".join(errors[:200]))
        return 1
    print(f"OK: {len(data['sources'])} sources, {sum(feed_urls.values())} feeds, version {data['version']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

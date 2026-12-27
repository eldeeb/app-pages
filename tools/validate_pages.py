"""Check local page links, assets and public navigation without network access."""

import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ("nidaa", "sanad", "wafi", "salis", "sirb", "qeyas", "sari", "hudu", "jabr", "wasm", "rawi")
LANDINGS = ("index.html", "ar.html")


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = set()
        self.links = []
        self.family = []
        self.in_family = False
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if tag == "nav":
            self.in_family = "family" in attrs.get("class", "").split()
        for key in ("href", "src", "poster"):
            if key in attrs:
                self.links.append(attrs[key])
        if self.in_family and tag == "a":
            self.family.append(attrs.get("href"))

    def handle_endtag(self, tag):
        if tag == "nav":
            self.in_family = False


def main():
    pages = {p: Page(p) for p in ROOT.rglob("*.html")}
    refs = {p: page.links for p, page in pages.items()}
    for css in ROOT.rglob("*.css"):
        refs[css] = [s.strip(" \"'") for s in re.findall(
            r"url\(([^)]+)\)", css.read_text(encoding="utf-8"))]

    errors = []
    for source, links in refs.items():
        name = source.relative_to(ROOT)
        for link in links:
            url = urlsplit(link)
            if url.scheme or url.netloc:
                continue
            path = unquote(url.path)
            base = ROOT if path.startswith("/") else source.parent
            target = (base / path.lstrip("/")).resolve() if path else source
            if target.is_dir():
                target /= "index.html"
            if not target.is_relative_to(ROOT) or not target.is_file():
                errors.append(f"{name}: missing local target {link}")
                continue
            if target in pages and url.fragment and unquote(url.fragment) not in pages[target].ids:
                errors.append(f"{name}: missing anchor {link}")
            if source.parent == ROOT or source.parent.name in PUBLIC:
                if source.name == "ar.html" and target.name == "privacy-policy.html" and url.fragment != "ar":
                    errors.append(f"{name}: expected Arabic policy for {link}")

    for filename in LANDINGS:
        home = ROOT / filename
        if home not in pages:
            errors.append(f"Missing homepage {filename}")
            continue
        for app in PUBLIC:
            path = ROOT / app / filename
            if path not in pages:
                errors.append(f"Missing {app}/{filename}")
                continue
            home_links = {f"{app}/{filename}"}
            if filename == "index.html":
                home_links.add(f"{app}/")
            if home_links.isdisjoint(pages[home].links):
                errors.append(f"{filename}: missing link to {app}")
            if pages[path].links.count(f"../{filename}") < 2:
                errors.append(f"{app}/{filename}: expected Linah links in the header and footer")
            expected = [f"../{a}/{filename}" for a in PUBLIC if a != app]
            if pages[path].family != expected:
                errors.append(f"{app}/{filename}: expected footer links {expected}")

    if errors:
        raise SystemExit("\n".join(errors))
    print(f"Checked {len(pages)} pages, local assets and public navigation.")


if __name__ == "__main__":
    main()

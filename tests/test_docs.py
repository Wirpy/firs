"""Offline checks for the generated AXIS manual. Run with make check-docs."""

import re
import unittest
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

from PIL import Image

DOCS = Path("docs").resolve()


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = []
        self.options = []
        self.links = []
        self.entries = []
        self.text = path.read_text(encoding="utf-8")
        self.feed(self.text)
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.append(attrs["id"])
            if "row" in attrs.get("class", "").split():
                self.entries.append(attrs["id"])
        for attr in ("href", "src", "data"):
            if attr in attrs:
                self.links.append(attrs[attr])
        if tag == "option" and attrs["value"] != "#":
            self.options.append(attrs["value"].lstrip("#"))
            self.links.append(attrs["value"])
        if tag == "meta" and attrs.get("http-equiv") == "refresh":
            self.links.append(attrs["content"].split("url=")[1])
        self.links.extend(re.findall(r"""url\(['"]?([^'")]+)""", attrs.get("style", "")))


class ManualTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = {p: Page(p) for p in DOCS.rglob("*.html")}

    def test_local_links(self):
        self.assertIn(DOCS / "index.html", self.pages)
        for path, page in self.pages.items():
            self.assertEqual(len(page.ids), len(set(page.ids)), path)
            for link in page.links:
                url = urlsplit(link)
                if url.scheme or url.netloc:
                    continue
                target = (path.parent / unquote(url.path)).resolve() if url.path else path
                self.assertTrue(target.is_file(), f"{path.name} → {link}")
                if url.fragment:
                    self.assertIn(unquote(url.fragment), self.pages[target].ids, link)

    def test_directory_coverage(self):
        reference = self.pages[DOCS / "html/code_reference.html"]
        for kind in ("cargos", "industries"):
            page = self.pages[DOCS / "html" / (kind + ".html")]
            count = int(re.search(r"<h1>\w+ \((\d+)\)</h1>", page.text)[1])
            self.assertEqual(len(page.entries), count)
            self.assertCountEqual(page.options, page.entries)
            for entry in page.entries:
                self.assertIn(f"{kind}.html#{entry}", reference.links)
        self.assertTrue({"lumber", "timber"} <= set(self.pages[DOCS / "html/cargos.html"].ids))
        self.assertIn("<code>CC_", reference.text)
        self.assertNotRegex(reference.text, r'<td class="text">\s*</td>')

    def test_industry_previews(self):
        directory = DOCS / "html/static/img/industries"
        page = self.pages[DOCS / "html/industries.html"]
        self.assertCountEqual(page.entries, [p.stem for p in directory.glob("*.png")])
        for entry in page.entries:
            with self.subTest(industry=entry):
                path = directory / (entry + ".png")
                version = sha256(path.read_bytes()).hexdigest()[:12]
                self.assertIn(f"static/img/industries/{entry}.png?v={version}", page.links)
                with Image.open(path) as image:
                    alpha = image.convert("RGBA").getchannel("A")
                    self.assertEqual(alpha.getextrema(), (0, 255))
                    self.assertEqual(alpha.getbbox(), (0, 0, image.width, image.height))

    def test_visible_economies(self):
        expected = ["extreme_classic", "steel_city", "tropical_paradise"]
        self.assertEqual(self.pages[DOCS / "html/economies.html"].entries, expected)
        for name in ("get_started", "cargos", "industries"):
            page = self.pages[DOCS / "html" / (name + ".html")]
            targets = {link.partition("#")[2] for link in page.links
                       if link.startswith("economies.html#")}
            self.assertEqual(targets, set(expected), name)
        for name in ("html/get_started.html", "html/economies.html", "readme.txt"):
            self.assertNotIn("incomplete", (DOCS / name).read_text(encoding="utf-8").lower(), name)

    def test_content(self):
        for path in [*self.pages, DOCS / "readme.txt", DOCS / "changelog.txt"]:
            text = path.read_text(encoding="utf-8")
            self.assertIn("AXIS", text, path)
            self.assertNotRegex(text, r"(?i)\bfirs\b|NO[ _]NAME|\$\{|\b(?:TTD_)?STR_\w+", path)


if __name__ == "__main__":
    unittest.main()

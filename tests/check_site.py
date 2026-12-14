"""Audit the local build without requesting external URLs."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit
import json

root = Path("dist").resolve()
pages = sorted(root.rglob("*.html"))
assert pages, "Run python3 build.py first"
catalogue = json.loads(Path("data/products.json").read_text(encoding="utf-8"))
products = sum(len(brand["products"]) for brand in catalogue["brands"])
checked = set()


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.url = "/" + path.relative_to(root).as_posix()
        self.language = None

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == "html":
            self.language = (values["lang"].split("-")[0], values["dir"])
        for attr in ("href", "src"):
            if attr not in values:
                continue
            raw = values[attr]
            assert raw and raw != "None", (self.url, tag, attr)
            url = urlsplit(urljoin(self.url, raw))
            if url.scheme or url.netloc or url.path in checked:
                continue
            target = root / unquote(url.path).lstrip("/")
            if target.is_dir():
                target /= "index.html"
            assert target.resolve().is_relative_to(root) and target.is_file(), (self.url, raw)
            checked.add(url.path)


for page in pages:
    parser = Page(page)
    parser.feed(page.read_text(encoding="utf-8"))
    parser.close()
    expected = ("en", "ltr") if parser.url.startswith("/en/") else ("fa", "rtl")
    assert parser.language == expected, page

for directory in (root, root / "en"):
    assert len(list(directory.glob("product/*/index.html"))) == products
    assert len(list(directory.glob("brand/*/index.html"))) == len(catalogue["brands"])

preview = Path("nova-optic-preview.html").read_bytes()
assert preview == Path("preview.html").read_bytes()
assert b"data:image/svg+xml;base64," in preview and b"SIL OPEN FONT LICENSE" in preview
print(f"{len(pages)} pages, {len(checked)} internal destinations and offline preview checked")

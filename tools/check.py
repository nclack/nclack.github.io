"""Quarto post-render hook. Keep the feed and the HTML archive consistent."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
import xml.etree.ElementTree as ET

ROOT = Path("_site")
BASE = "https://nclack.github.io/"


class Links(HTMLParser):
    def __init__(self, page):
        super().__init__()
        self.page = page
        self.headings = 0
        self.entries = {}
        self.feed_url = None
        self.feed_link = False
        self.feed_entry = False
        self.feed_title_parts = []
        self.feed(page.read_text())
        self.close()
        if self.headings != 1:
            raise ValueError(f"{page} has {self.headings} primary headings")

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "h1":
            self.headings += 1
        if tag == "article" and attrs.get("class") == "entry":
            self.feed_entry = True
        url = attrs.get("href") if tag in ("a", "link") else attrs.get("src")
        if not url:
            return
        if self.feed_entry and tag == "a":
            self.feed_link = True
            self.feed_url = url
            self.feed_title_parts = []
        parts = urlsplit(url)
        if parts.scheme in ("file", "javascript") or url.startswith(("/Users/", "/private/")):
            raise ValueError(f"Unsafe URL in {self.page}: {url}")
        if parts.scheme or parts.netloc or not parts.path:
            return
        path = unquote(parts.path)
        dest = ROOT / path.lstrip("/") if path.startswith("/") else self.page.parent / path
        if dest.is_dir():
            dest = dest / "index.html"
        if not dest.is_file() or ROOT.resolve() not in dest.resolve().parents:
            raise ValueError(f"Missing local target in {self.page}: {url}")

    def handle_data(self, data):
        if self.feed_link:
            self.feed_title_parts.append(data)

    def handle_endtag(self, tag):
        if tag == "a" and self.feed_link:
            self.entries["".join(self.feed_title_parts).strip()] = self.feed_url
            self.feed_link = False
        if tag == "article":
            self.feed_entry = False


def check():
    archive = ROOT / "writing/index.html"
    entries = Links(archive).entries
    for page in ROOT.rglob("*.html"):
        if page != archive and "site_libs" not in page.parts:
            Links(page)
    path = archive.with_suffix(".xml")
    tree = ET.parse(path)
    seen = set()
    for item in tree.findall("channel/item"):
        # Quarto 1.11 emits the site root for external entries in YAML listings.
        if item.findtext("link") == BASE:
            url = entries[item.findtext("title")]
            if urlsplit(url).scheme != "https":
                raise ValueError(f"Expected an external HTTPS article URL, got {url}")
            item.find("link").text = item.find("guid").text = url
        link = item.findtext("link")
        if not link or link in seen or link == BASE:
            raise ValueError(f"Invalid or duplicate feed URL: {link}")
        seen.add(link)
    if not seen:
        raise ValueError("Empty feed")
    ET.register_namespace("atom", "http://www.w3.org/2005/Atom")
    ET.register_namespace("media", "http://search.yahoo.com/mrss/")
    ET.register_namespace("content", "http://purl.org/rss/1.0/modules/content/")
    tree.write(path, encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    check()

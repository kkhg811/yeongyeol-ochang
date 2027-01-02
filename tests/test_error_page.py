"""Run against the generated production files after python build.py."""
import unittest
from urllib.parse import urlsplit
from xml.etree import ElementTree

from tools.notify_indexnow import DOCS, ORIGIN, SITE, PageInfo


class ErrorPage(PageInfo):
    def __init__(self):
        self.routes = []
        self.policies = []
        super().__init__((DOCS / "404.html").read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        super().handle_starttag(tag, attrs)
        attrs = dict(attrs)
        if tag == "meta" and attrs.get("name") == "robots":
            self.policies.append(attrs["content"])
        for key in ("href", "src", "action", "data-index-url"):
            if key in attrs:
                self.routes.append(attrs[key])


class ErrorPageTests(unittest.TestCase):
    def test_indexing(self):
        self.assertEqual(ErrorPage().policies, ["noindex, follow"])
        for name, policy in [("index.html", "index, follow"),
                             ("services/accident.html", "index, follow, max-image-preview:large")]:
            page = PageInfo((DOCS / name).read_text(encoding="utf-8"))
            self.assertEqual(page.robots, policy)
        sitemap = ElementTree.parse(DOCS / "sitemap.xml")
        urls = {loc.text for loc in sitemap.findall("{*}url/{*}loc")}
        self.assertIn(ORIGIN + "/", urls)
        self.assertFalse({ORIGIN + path for path in ("/404", "/404/", "/404.html")} & urls)

    def test_nested_recovery(self):
        page = ErrorPage()
        for url in page.routes:
            if not urlsplit(url).scheme and not url.startswith("#"):
                self.assertTrue(url.startswith("/") and not url.startswith("//"), url)
        for url in ("/", "/services/", "/conditions/", "/column/", "/location",
                    SITE["naver_booking"], "tel:" + SITE["phone_tel"]):
            self.assertIn(url, page.links)
        for url in ("/css/style.css", "/js/main.js", "/search-index.json"):
            self.assertIn(url, page.routes)
        for url in ("/services/accident", "/guide/ochang-other-accident-care/daily",
                    "/guide/ochang-accident-visit"):
            self.assertGreaterEqual(page.routes.count(url), 2)

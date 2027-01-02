"""Check the published HTML after a production build."""
import json
import unittest
from xml.etree import ElementTree

from tools.notify_indexnow import DOCS, ORIGIN, PageInfo


class VisitLinkTests(unittest.TestCase):
    def test_local_search(self):
        index = json.loads((DOCS / "search-index.json").read_text(encoding="utf-8"))
        for query, dest in [("오창 한의원", "/#ochang-guide"),
                            ("오창 추나 한의원", "/services/chuna"),
                            ("추나요법", "/services/chuna"),
                            ("오창 부항 한의원", "/services/cupping"),
                            ("오창 부항요법 한의원", "/services/cupping"),
                            ("부항 자국", "/services/cupping"),
                            ("오창 교통사고 한의원", "/services/accident")]:
            key = query.replace(" ", "")
            hits = [entry["url"] for entry in index
                    if any(key in entry[field].replace(" ", "") for field in ("title", "keywords"))]
            self.assertEqual(hits[:1], [dest], query)

    def test_landing_pages(self):
        urls = [el.text for el in ElementTree.parse(DOCS / "sitemap.xml").findall("{*}url/{*}loc")]
        pages = {
            "index.html": ("/", ["/services/cupping", "/services/chuna", "/services/accident", "/guide/ochang-accident-visit"]),
            "guide/ochang-clinic.html": ("/guide/ochang-clinic", ["/#ochang-guide", "/services/chuna", "/services/accident"]),
            "services/index.html": ("/services/", ["/services/cupping"]),
            "services/chuna.html": ("/services/chuna", ["/conditions/chuna", "#chuna-insurance", "/services/cupping"]),
            "services/cupping.html": ("/services/cupping", ["/services/", "/services/chuna", "/location", "#marks", "#methods"]),
            "services/accident.html": ("/services/accident", ["/guide/ochang-accident-visit", "/guide/ochang-other-accident-care/daily"]),
            "conditions/chuna.html": ("/conditions/chuna", ["/services/chuna"]),
        }
        for file, (path, targets) in pages.items():
            html = (DOCS / file).read_text(encoding="utf-8")
            page = PageInfo(html)
            self.assertEqual(page.canonical, ORIGIN + path)
            self.assertEqual(urls.count(page.canonical), 1)
            self.assertNotIn("noindex", page.robots)
            for target in targets:
                self.assertIn(target, page.links, file)
            if file == "index.html":
                self.assertIn("교통사고 · 추나요법", page.title)
                self.assertIn('id="ochang-guide"', html)
            elif file == "services/chuna.html":
                self.assertIn("오창 추나 한의원", page.title)
                self.assertIn('id="chuna-insurance"', html)

    def test_cupping_metadata(self):
        html = (DOCS / "services/cupping.html").read_text(encoding="utf-8")
        page = PageInfo(html)
        self.assertIn("오창 부항요법 한의원", page.title)
        self.assertIn('<meta name="description" content="오창 부항 한의원', html)
        for anchor in ("marks", "methods"):
            self.assertIn(f'id="{anchor}"', html)
        nodes = json.loads(html.split('<script type="application/ld+json">', 1)[1].split('</script>', 1)[0])
        schemas = {node["@type"]: node for node in nodes}
        self.assertEqual(schemas["WebPage"]["url"], page.canonical)
        self.assertEqual(schemas["WebPage"]["name"], page.title)
        self.assertEqual(len(schemas["FAQPage"]["mainEntity"]), html.count("<details><summary>"))
        for question in schemas["FAQPage"]["mainEntity"]:
            self.assertIn(question["name"], page.parts)
            self.assertIn(question["acceptedAnswer"]["text"], page.parts)

    def test_chuna_topics(self):
        for slug in ("symptoms", "context", "assessment", "care", "daily", "followup"):
            doc = DOCS / "guide" / "ochang-msk-chuna" / (slug + ".html")
            links = PageInfo(doc.read_text(encoding="utf-8")).links
            self.assertIn("/conditions/chuna", links)
            self.assertIn("/services/chuna", links)

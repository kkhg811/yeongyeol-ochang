"""Run after the production build, using only the published HTML and feeds."""
import json
import re
import unittest
from xml.etree import ElementTree

from tools.notify_indexnow import DOCS, ORIGIN, PageInfo


class PhysicalTherapyTests(unittest.TestCase):
    path = "/services/physical-therapy"

    @classmethod
    def setUpClass(cls):
        cls.html = (DOCS / (cls.path[1:] + ".html")).read_text(encoding="utf-8")
        cls.page = PageInfo(cls.html)

    def test_discovery(self):
        for file in ("index.html", "services/index.html", "services/accident.html",
                     "services/chuna.html", "guide/ochang-clinic.html"):
            self.assertIn(self.path, PageInfo((DOCS / file).read_text(encoding="utf-8")).links, file)
        index = json.loads((DOCS / "search-index.json").read_text(encoding="utf-8"))
        for query in ("오창 물리치료 한의원", "오창물리치료한의원", "한방물리치료", "온열 수치료", "물리치료"):
            hits = [row["url"] for row in index if any(query.replace(" ", "") in row[k].replace(" ", "")
                                                        for k in ("title", "keywords"))]
            self.assertEqual(hits[:1], [self.path], query)

    def test_indexing_and_image(self):
        self.assertEqual(self.page.canonical, ORIGIN + self.path)
        self.assertNotIn("noindex", self.page.robots)
        self.assertTrue(self.page.title.startswith("오창 물리치료 한의원"))
        self.assertEqual(self.html.count("<h1>"), 1)
        entries = ElementTree.parse(DOCS / "sitemap.xml").findall("{*}url")
        matches = [e for e in entries if e.findtext("{*}loc") == self.page.canonical]
        self.assertEqual(len(matches), 1)
        photo = matches[0].findtext("{*}image/{*}loc")
        self.assertIn('property="og:image" content="' + photo + '"', self.html)
        self.assertTrue((DOCS / photo.removeprefix(ORIGIN + "/")).is_file())
        self.assertIn('src="' + photo.removeprefix(ORIGIN) + '"', self.html)

    def test_content_and_schema(self):
        graph = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', self.html, re.S)[1])
        nodes = {n["@type"]: n for n in graph}
        self.assertEqual(nodes["WebPage"]["name"], self.page.title)
        self.assertEqual(nodes["WebPage"]["about"]["url"], self.page.canonical)
        self.assertEqual(nodes["WebPage"]["about"]["provider"]["@id"], nodes["MedicalClinic"]["@id"])
        self.assertEqual(len(nodes["FAQPage"]["mainEntity"]), self.html.count("<details><summary>"))
        for question in nodes["FAQPage"]["mainEntity"]:
            self.assertIn(question["name"], self.page.parts)
            self.assertIn(question["acceptedAnswer"]["text"], self.page.parts)
        for href in self.page.links:
            if href.startswith("#"):
                self.assertIn(f'id="{href[1:]}"', self.html)
        self.assertIn("/services/accident", self.page.links)
        self.assertIn("/services/chuna", self.page.links)
        self.assertIn('href="tel:0437153688"', self.html)
        self.assertIn("https://m.booking.naver.com/", self.html)

"""Check the published service page, its inbound links and the local search index."""
import json
import re
import unittest
from xml.etree import ElementTree

from tools.notify_indexnow import DOCS, ORIGIN, PageInfo


URL = "/services/pharmacopuncture"


class PharmacopunctureTests(unittest.TestCase):
    def test_service(self):
        html = (DOCS / "services/pharmacopuncture.html").read_text(encoding="utf-8")
        page = PageInfo(html)
        self.assertIn("오창 약침 한의원", page.title)
        self.assertEqual(page.canonical, ORIGIN + URL)
        self.assertNotIn("noindex", page.robots)
        self.assertEqual(html.count("<h1>"), 1)
        self.assertIn("tel:0437153688", page.links)
        self.assertTrue(any(href.startswith("https://m.booking.naver.com/") for href in page.links))
        urls = ElementTree.parse(DOCS / "sitemap.xml").findall("{*}url/{*}loc")
        self.assertEqual(sum(e.text == page.canonical for e in urls), 1)
        data = json.loads(html.split('<script type="application/ld+json">')[1].split('</script>')[0])
        nodes = {node["@type"]: node for node in data}
        self.assertEqual(nodes["WebPage"]["url"], page.canonical)
        self.assertEqual(nodes["BreadcrumbList"]["itemListElement"][-1]["item"], page.canonical)
        questions = nodes["FAQPage"]["mainEntity"]
        self.assertEqual(len(questions), len(re.findall("<summary>", html)))
        for q in questions:
            self.assertIn(q["name"], page.parts)
            self.assertIn(q["acceptedAnswer"]["text"], page.parts)

    def test_internal_links(self):
        guides = sorted((DOCS / "guide/ochang-msk-pharmacopuncture").glob("*.html"))
        self.assertEqual(len(guides), 6)
        service = PageInfo((DOCS / "services/pharmacopuncture.html").read_text(encoding="utf-8"))
        for path in guides:
            self.assertIn("/" + path.relative_to(DOCS).with_suffix("").as_posix(), service.links)
        for path in guides + [DOCS / name for name in ("index.html", "services/index.html",
                "services/chuna.html", "conditions/약침.html", "guide/ochang-clinic.html")]:
            self.assertIn(URL, PageInfo(path.read_text(encoding="utf-8")).links, path)

    def test_search(self):
        entries = json.loads((DOCS / "search-index.json").read_text(encoding="utf-8"))
        for query in ("약침", "오창약침한의원", "오창 약침 한의원"):
            match = next(item for item in entries if any(query.replace(" ", "") in item[key].replace(" ", "")
                         for key in ("title", "keywords")))
            self.assertEqual(match["url"], URL)

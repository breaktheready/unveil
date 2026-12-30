"""Links and pictures in the pages people read point at something that's there."""
import os
import re
import unittest
from urllib.parse import unquote

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
PAGES = [name + end for name in ("README", "docs/how-it-works", "docs/run-it-yourself", "docs/windows")
         for end in (".md", ".ko.md")] + ["CONTRIBUTING.md", "AGENTS.md", "checks/README.md", "channels/README.md",
                                          "docs/demo/windows/README.ko.md"] + [
    "guides/" + name for name in sorted(os.listdir(os.path.join(ROOT, "guides")))]


def read(path):
    with open(path, encoding="utf-8") as f:
        # Code blocks can hold # comments and brackets that aren't headings or links.
        return re.sub(r"^ *```.*?^ *```", "", f.read(), flags=re.S | re.M)


def anchors(path):
    """The #names GitHub gives a page's headings."""
    return {re.sub(r"[^\w\- ]", "", h.strip().lower()).replace(" ", "-")
            for h in re.findall(r"^#+ (.+)$", read(path), re.M)}


class LinksTest(unittest.TestCase):
    def test_every_relative_link_leads_somewhere(self):
        for page in PAGES:
            path = os.path.join(ROOT, *page.split("/"))
            text = read(path)
            links = re.findall(r"\]\(([^)\s]+)\)", text) + re.findall(r'(?:src|href)="([^"]+)"', text)
            links = [link for link in links if not re.match(r"[a-z]+:", link)]
            self.assertTrue(links, page)
            for link in links:
                with self.subTest(page=page, link=link):
                    rel, _, name = unquote(link).partition("#")
                    target = os.path.normpath(os.path.join(os.path.dirname(path), rel)) if rel else path
                    self.assertTrue(os.path.exists(target))
                    if name:
                        self.assertIn(name, anchors(target))


if __name__ == "__main__":
    unittest.main()

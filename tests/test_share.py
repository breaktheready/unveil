import os
import sys
import unittest
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "checks"))
import share  # noqa: E402

os.environ["UNVEIL_LANG"] = "en"


class ShareLinkTest(unittest.TestCase):
    def q(self, link):
        return {k: v[0] for k, v in parse_qs(urlparse(link).query).items()}

    def test_hn_fills_title_and_link(self):
        link = share.build_link("hn", "Show HN: Receipt Buddy", "https://github.com/a/b")
        self.assertTrue(link.startswith("https://news.ycombinator.com/submitlink?"))
        self.assertEqual(self.q(link), {"u": "https://github.com/a/b", "t": "Show HN: Receipt Buddy"})

    def test_geeknews_fills_title_and_link(self):
        link = share.build_link("geeknews", "Show GN: 영수증 친구", "https://github.com/a/b")
        self.assertTrue(link.startswith("https://news.hada.io/write?"))
        self.assertEqual(self.q(link)["title"], "Show GN: 영수증 친구")

    def test_reddit_text_post_goes_to_the_subreddit(self):
        link = share.build_link("reddit", "I made a thing", "https://github.com/a/b", "Hi all", "r/SideProject")
        self.assertTrue(link.startswith("https://www.reddit.com/r/SideProject/submit?"))
        self.assertEqual(self.q(link)["text"], "Hi all")

    def test_sites_without_prefill_get_their_plain_page(self):
        self.assertEqual(share.build_link("producthunt", "x", "y"), "https://www.producthunt.com/posts/new")
        self.assertEqual(share.build_link("disquiet", "x", "y"), "https://disquiet.io/posts/new")

    def test_message_leaves_the_button_to_the_person(self):
        out = share.render("geeknews", "https://news.hada.io/write", copied=True, has_text=True)
        self.assertIn("That part is yours.", out)
        self.assertIn("on your clipboard", out)
        self.assertTrue(out.rstrip().endswith("Nothing has been posted."))


class KoreanShareTest(unittest.TestCase):
    def test_korean_steps(self):
        out = share.render("geeknews", "https://news.hada.io/write", False, False, "ko")
        self.assertIn("GeekNews에 올릴 글이 준비됐어요.", out)
        self.assertIn("\"등록\" 버튼을 눌러 주세요", out)
        self.assertIn("아직 아무것도 올리지 않았어요.", out)


if __name__ == "__main__":
    unittest.main()

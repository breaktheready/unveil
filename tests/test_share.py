import os
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "checks"))
import share  # noqa: E402

os.environ["UNVEIL_LANG"] = "en"


def run_main(*argv):
    out, err = StringIO(), StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = share.main(list(argv))
    return code, out.getvalue(), err.getvalue()


class ShareInputTest(unittest.TestCase):
    def test_link_that_isnt_a_web_address_is_explained(self):
        code, out, err = run_main("--site", "hn", "--title", "t", "--url", "my project")
        self.assertEqual(code, 2)
        self.assertIn("starting with https://", err)
        self.assertEqual(out, "")

    def test_address_pasted_without_https_or_with_a_space_still_works(self):
        code, out, _ = run_main("--site", "hn", "--title", "t", "--url", " github.com/a/b \n")
        self.assertEqual(code, 0)
        self.assertIn("u=https%3A%2F%2Fgithub.com%2Fa%2Fb&", out)

    def test_missing_draft_file_is_explained_not_a_traceback(self):
        missing = os.path.join(tempfile.mkdtemp(), "nope.txt")
        code, out, err = run_main("--site", "hn", "--title", "t", "--url", "https://github.com/a/b",
                                  "--text-file", missing)
        self.assertEqual(code, 2)
        self.assertIn("couldn't open the draft file", err)
        self.assertIn("Nothing has been posted.", err)

    def test_good_link_still_works(self):
        code, out, _ = run_main("--site", "hn", "--title", "t", "--url", "https://github.com/a/b")
        self.assertEqual(code, 0)
        self.assertIn("news.ycombinator.com/submitlink", out)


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
        # The project's link rides along in the text, so the post still points to it.
        self.assertEqual(self.q(link)["text"], "Hi all\n\nhttps://github.com/a/b")
        link = share.build_link("reddit", "t", "https://github.com/a/b", "See https://github.com/a/b", "SideProject")
        self.assertEqual(self.q(link)["text"], "See https://github.com/a/b")

    def test_long_hn_title_and_unopened_page(self):
        title = "Show HN: " + "x" * 80
        out = share.render("hn", "https://news.ycombinator.com/submitlink", False, False, opened=False, title=title)
        self.assertIn("Open the page below.", out)
        self.assertIn("allows 80", out)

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



class SignInTest(unittest.TestCase):
    def test_prefilled_site_says_to_open_the_link_again_after_sign_in(self):
        out = share.render("geeknews", "https://news.hada.io/write?url=x", False, False, "en")
        self.assertIn("open the same link once more", out)
        out = share.render("producthunt", "https://www.producthunt.com/posts/new", False, False, "en")
        self.assertNotIn("open the same link once more", out)


if __name__ == "__main__":
    unittest.main()

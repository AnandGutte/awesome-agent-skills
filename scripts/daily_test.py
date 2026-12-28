import unittest
import daily as d


class Tests(unittest.TestCase):
    def test_reject_unsafe_metadata(self):
        for text in ["[link](https://example.com)", "@someone", "<tag>", "hello\nworld", "a|b"]:
            self.assertFalse(d.safe_text(text, 50))
        self.assertTrue(d.safe_text("Summarize a book.", 50))

    def test_sources(self):
        link = "https://github.com/sample/public/blob/" + "a"*40 + "/skill/SKILL.md"
        self.assertTrue(d.LINK.fullmatch(link))
        self.assertFalse(d.LINK.fullmatch(link.replace("a"*40, "main")))
        self.assertFalse(d.valid_path("../SKILL.md"))


if __name__ == "__main__":
    unittest.main()

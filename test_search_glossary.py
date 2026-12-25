import unittest

from search_glossary import search


class GlossaryTests(unittest.TestCase):
    def test_english(self):
        self.assertTrue(any(r["english"] == "invoice" for r in search("INVOICE")))

    def test_persian(self):
        self.assertTrue(any(r["english"] == "interpreter" for r in search("مترجم")))

    def test_domain(self):
        self.assertEqual(search("invoice", "legal"), [])

    def test_empty(self):
        self.assertEqual(search(" "), [])


if __name__ == "__main__":
    unittest.main()

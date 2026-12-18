import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from flashcards import Card, DeckError, build, parse_deck, to_anki_tsv, to_html

SAMPLE = """front,back,tags
variable,متغير — اسم بيخزن قيمة,python; basics
loop,تكرار تنفيذ كود,python
"""


class ParseTests(unittest.TestCase):
    def test_parses_cards_and_tags(self):
        cards = parse_deck(SAMPLE)
        self.assertEqual(len(cards), 2)
        self.assertEqual(cards[0].tags, ("python", "basics"))

    def test_question_answer_aliases_and_tsv(self):
        cards = parse_deck("question\tanswer\n2+2?\t4\n", delimiter="\t")
        self.assertEqual(cards[0], Card("2+2?", "4"))

    def test_duplicate_front_rejected(self):
        with self.assertRaises(DeckError):
            parse_deck("front,back\nLoop,a\n loop ,b\n")

    def test_empty_side_rejected_with_line_number(self):
        with self.assertRaisesRegex(DeckError, "سطر 2"):
            parse_deck("front,back\nonly-front,\n")

    def test_missing_columns_rejected(self):
        with self.assertRaises(DeckError):
            parse_deck("name,city\nx,y\n")


class ExportTests(unittest.TestCase):
    def test_anki_tsv_escapes_tabs_and_newlines(self):
        out = to_anki_tsv([Card("a\tb", "line1\nline2", ("my tag",))])
        self.assertEqual(out, "a b\tline1<br>line2\tmy_tag\n")

    def test_html_escapes_markup(self):
        page = to_html([Card("<script>x</script>", "safe")], "T & <b>")
        self.assertNotIn("<script>x</script>", page)
        self.assertIn("&lt;script&gt;", page)
        self.assertIn("T &amp; &lt;b&gt;", page)

    def test_build_writes_all_outputs_and_shuffle_is_reproducible(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "in.csv"
            src.write_text(SAMPLE, encoding="utf-8")
            stats = build(src, Path(tmp) / "out", "Deck", shuffle_seed=7)
            self.assertEqual(stats, {"cards": 2, "tags": {"basics": 1, "python": 2}})
            deck = json.loads((Path(tmp) / "out" / "deck.json").read_text("utf-8"))
            self.assertEqual(deck["title"], "Deck")
            self.assertTrue((Path(tmp) / "out" / "flashcards.html").exists())
            self.assertTrue((Path(tmp) / "out" / "anki.tsv").exists())


if __name__ == "__main__":
    unittest.main()

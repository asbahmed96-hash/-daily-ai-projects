import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import organizer  # noqa: E402


class TestOrganizer(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.folder = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def make(self, name, content="x"):
        path = self.folder / name
        path.write_text(content, encoding="utf-8")
        return path

    def test_category_detection(self):
        self.assertEqual(organizer.category_for(Path("photo.JPG")), "Images")
        self.assertEqual(organizer.category_for(Path("lecture.pdf")), "Documents")
        self.assertEqual(organizer.category_for(Path("song.mp3")), "Audio")
        self.assertEqual(organizer.category_for(Path("mystery.xyz")), "Other")
        self.assertEqual(organizer.category_for(Path("noextension")), "Other")

    def test_plan_does_not_move_anything(self):
        self.make("a.pdf")
        self.make("b.png")
        moves = organizer.plan_moves(self.folder)
        self.assertEqual(len(moves), 2)
        self.assertTrue((self.folder / "a.pdf").exists())
        self.assertFalse((self.folder / "Documents").exists())

    def test_apply_and_undo_roundtrip(self):
        self.make("lecture.pdf")
        self.make("photo.png")
        self.make("notes.txt")
        moves = organizer.plan_moves(self.folder)
        organizer.apply_moves(moves, self.folder)
        self.assertTrue((self.folder / "Documents" / "lecture.pdf").exists())
        self.assertTrue((self.folder / "Images" / "photo.png").exists())
        self.assertFalse((self.folder / "lecture.pdf").exists())

        restored = organizer.undo(self.folder)
        self.assertEqual(restored, 3)
        self.assertTrue((self.folder / "lecture.pdf").exists())
        self.assertTrue((self.folder / "photo.png").exists())
        self.assertFalse((self.folder / organizer.LOG_NAME).exists())

    def test_name_collision_gets_numbered(self):
        docs = self.folder / "Documents"
        docs.mkdir()
        (docs / "report.pdf").write_text("old", encoding="utf-8")
        self.make("report.pdf", "new")
        moves = organizer.plan_moves(self.folder)
        organizer.apply_moves(moves, self.folder)
        self.assertEqual(
            (docs / "report.pdf").read_text(encoding="utf-8"), "old")
        self.assertEqual(
            (docs / "report (1).pdf").read_text(encoding="utf-8"), "new")

    def test_subfolders_and_log_are_ignored(self):
        sub = self.folder / "AlreadySorted"
        sub.mkdir()
        (sub / "inside.pdf").write_text("x", encoding="utf-8")
        self.make(organizer.LOG_NAME, "{}")
        self.assertEqual(organizer.plan_moves(self.folder), [])

    def test_summary_counts_and_sizes(self):
        self.make("a.pdf", "12345")
        self.make("b.pdf", "123")
        self.make("c.mp4", "1")
        summary = organizer.summarize(organizer.plan_moves(self.folder))
        self.assertEqual(summary["Documents"], {"files": 2, "bytes": 8})
        self.assertEqual(summary["Videos"]["files"], 1)

    def test_human_size(self):
        self.assertEqual(organizer.human_size(500), "500.0 B")
        self.assertEqual(organizer.human_size(2048), "2.0 KB")
        self.assertEqual(organizer.human_size(3 * 1024 * 1024), "3.0 MB")


if __name__ == "__main__":
    unittest.main()

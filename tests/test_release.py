import tempfile, unittest, zipfile
from pathlib import Path
from scripts.release import build


class Archive(unittest.TestCase):
    def test_no_examples_in_generation(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td)
            build(out)
            with zipfile.ZipFile(out / "Keyform-RC.zip") as z:
                self.assertIsNone(z.testzip())
                self.assertIn("keyform/production/fonts/Inter.ttf", z.namelist())
                self.assertIn("keyform/SKILL.md", z.namelist())
                for path in z.namelist():
                    self.assertFalse(
                        any(
                            token in path
                            for token in (
                                "/templates/",
                                "/example/",
                                "/studies/",
                                "/evaluation/",
                                "start-motion.py",
                                "start-forma.cjs",
                                "transit.json",
                                "coast.json",
                                ".mp4",
                            )
                        ),
                        path,
                    )
            with zipfile.ZipFile(out / "Keyform-learning.zip") as z:
                self.assertIsNone(z.testzip())
                self.assertIn(
                    "keyform-learning/templates/motion/focus.json", z.namelist()
                )

"""Synthetic scoring fixtures only. No generated movie ratings."""

import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from evaluation.benchmark import plan, blind, score, write, WEIGHTS


class Rubric(unittest.TestCase):
    def test_blind_trials_and_acceptance(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "trial"
            plan(out, ["fixture"], "revision")
            runs = json.loads((out / "private.json").read_text())
            self.assertEqual(len(runs), 180)
            self.assertEqual(
                len({(r["brief"], r["revision"], r["trial"]) for r in runs}), 180
            )
            for i, _ in enumerate(runs):
                (out / f"{i:04}" / "failed.txt").touch()
            blind(out, runs)
            file = out / "blind/scores.json"
            forms = json.loads(file.read_text())
            self.assertTrue(
                all("revision" not in f and "model" not in f for f in forms.values())
            )
            for f in forms.values():
                f.update(
                    valid=True,
                    copied=False,
                    accepted=True,
                    scores={k: 9 if k != "sound" else None for k in WEIGHTS},
                    evidence=["0.2s test"],
                )
            forms["0000"]["copied"] = True
            write(file, forms)
            buf = io.StringIO()
            with redirect_stdout(buf):
                score(out, runs)
            self.assertEqual(buf.getvalue().count("'passed': True"), 1)
            self.assertEqual(buf.getvalue().count("'passed': False"), 1)

"""Run python -m unittest discover -s templates/motion from the skill root."""

import json
from pathlib import Path
import tempfile
import unittest
import subprocess as sp
import sys
import cv2
import numpy as np
from motion import ARCS, CONTACTS, PRESS, ease, flight, focus_state, response, fit
from focus import Focus, progress_meter
from render import validate, verify, shutter

ROOT = Path(__file__).resolve().parent


class Kinetics(unittest.TestCase):
    def test_master_shutter(self):
        for i in range(840):
            dt = shutter(i / 60)
            self.assertTrue(0 <= dt <= 0.004)
        self.assertGreater(shutter(0.26), 0)
        self.assertEqual(shutter(13), 0)

    def test_graph(self):
        for u in np.linspace(0, 1, 80):
            self.assertAlmostEqual(response(u, 0), u)
        self.assertAlmostEqual(response(1, 1), 1)
        self.assertGreater(response(0.6, 1), 1)
        self.assertEqual(ease(-1, 0, 1), 0)
        self.assertEqual(ease(3, 0, 1), 1)

    def test_arcs(self):
        self.assertEqual(len(CONTACTS), 5)
        for i, (a, b, x, y, h) in enumerate(ARCS):
            self.assertEqual(CONTACTS[i : i + 2], [a, b])
            self.assertEqual(flight(0, x, y, 199, h), (x, 199))
            self.assertEqual(flight(1, x, y, 199, h), (y, 199))
            self.assertEqual(flight(0.5, x, y, 199, h)[1], 199 - h)
            if i:
                self.assertEqual(ARCS[i - 1][3], x)
                self.assertLess(h, ARCS[i - 1][4])

    def test_corners_and_pointer(self):
        for target in [[0, 0, 120, 56], [1800, 1024, 120, 56]]:
            for i in range(361):
                view, (x, y), change = focus_state(
                    i / 60, (1920, 1080), target, [300, 200, 960, 640]
                )
                a, b = view.project(0, 0)
                c, d = view.project(1920, 1080)
                self.assertLessEqual(max(a, b, 1920 - c, 1080 - d), 1e-5)
                if i == round(PRESS * 60):
                    self.assertTrue(
                        target[0] < x < target[0] + 120
                        and target[1] < y < target[1] + 56
                    )
                    self.assertEqual(change, 0)
                if i > 180:
                    self.assertEqual(change, 1)
        with self.assertRaises(ValueError):
            fit([-1, 0, 4, 4], (1920, 1080))

    def test_bad_briefs(self):
        for scene, errors in [
            ("bounce", [dict(opening="KEY"), dict(brand=""), dict(accent="aaaaaa")]),
            ("focus", [dict(result=[1, 0]), dict(target=[500, 300, 120, 120])]),
        ]:
            b = json.loads((ROOT / (scene + ".json")).read_text())
            validate(b)
            for err in errors + [dict(sound="false"), dict(extra=True)]:
                with self.assertRaises(ValueError):
                    validate({**b, **err})

    def test_copy_and_board(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "copy with spaces"
            cmd = [
                sys.executable,
                str(ROOT.parents[1] / "scripts/start-motion.py"),
                "bounce",
                str(out),
            ]
            sp.run(cmd, check=True)
            data = json.loads((out / "brief.json").read_text())
            data.update(
                opening="ORBIT", brand="StudioNine", accent="456bff", sound=False
            )
            (out / "brief.json").write_text(json.dumps(data))
            self.assertNotEqual(sp.run(cmd, capture_output=True).returncode, 0)
            self.assertEqual(json.loads((out / "brief.json").read_text()), data)
            sp.run([sys.executable, "render.py", "board"], check=True, cwd=out)
            self.assertEqual(
                cv2.imread(str(out / "out/board.jpg")).shape[:2], (1350, 1440)
            )


class Interaction(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.b = dict(
            before=str(self.root / "a.png"),
            after=str(self.root / "b.png"),
            target=[480, 80, 100, 50],
            result=[40, 50, 320, 240],
        )
        a = np.full((360, 640, 3), 40, np.uint8)
        cv2.imwrite(self.b["before"], a)
        a[50:290, 40:360] = (30, 200, 170)
        cv2.imwrite(self.b["after"], a)

    def test_preflight(self):
        for error in [
            dict(after=self.b["before"]),
            dict(target=[480, 80, 2, 2]),
            dict(result=[-1, 0, 100, 140]),
        ]:
            with self.assertRaises(ValueError):
                Focus({**self.b, **error})

    def test_decode_reset(self):
        shot = Focus(self.b)
        meter = progress_meter(self.b)
        path = self.root / "test.mp4"
        for reset in [False, True]:
            raw = b"".join(
                shot.frame(0 if reset and i >= 55 else i / 10, 320).tobytes()
                for i in range(60)
            )
            sp.run(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-y",
                    "-f",
                    "rawvideo",
                    "-pix_fmt",
                    "bgra",
                    "-s",
                    "320x180",
                    "-r",
                    "10",
                    "-i",
                    "-",
                    "-c:v",
                    "libx264",
                    "-pix_fmt",
                    "yuv420p",
                    str(path),
                ],
                check=True,
                input=raw,
            )
            args = (path, 320, 10, 60, [0, 3, 5], False, meter)
            if reset:
                with self.assertRaisesRegex(ValueError, "reset"):
                    verify(*args)
            else:
                verify(*args)

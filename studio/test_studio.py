import json, tempfile, unittest, wave
from pathlib import Path
import numpy as np
from PIL import Image
from compose import plan, STYLES, RATIOS, MOVES
from motion import Film, transition, camera, spring
from score import synth
from timing import bar_window, text_window

ROOT = Path(__file__).parent


class Studio(unittest.TestCase):
    def setUp(self):
        self.shot = dict(title="Blue sky", art="waves", seconds=3)
        self.doc = dict(style="press", ratio="16:9", sound=True, scenes=[self.shot])

    def test_missing_glyph(self):
        self.shot["title"] = "通勤方式"
        with self.assertRaisesRegex(ValueError, "U[+]901A"):
            plan(self.doc, ROOT)

    def test_quiet_spans(self):
        from inspect_video import find_holds

        samples = [(i / 2, 0.01) for i in range(1, 13)]
        samples[5] = (3, 0.42)
        self.assertEqual(find_holds(samples), [[0, 2.5], [3, 6]])
        self.assertEqual(find_holds(samples[:4]), [])

    def test_player(self):
        from player import playback

        opts = dict(start=8, duration=222, offset=30)
        self.assertEqual(playback(7, **opts)["control"], "play")
        state = playback(12, **opts)
        self.assertEqual(
            state,
            dict(
                control="pause", fraction=34 / 222, elapsed="00:34", remaining="03:08"
            ),
        )
        self.assertEqual(playback(18, stop=12, **opts)["elapsed"], "00:34")
        self.assertEqual(playback(300, **opts)["control"], "play")
        self.assertEqual(playback(300, **opts)["fraction"], 1)

    def test_examples(self):
        for name in ["coast", "transit"]:
            doc = plan(json.loads((ROOT / (name + ".json")).read_text()), ROOT)
            film = Film(doc, ROOT, 0.5)
            for s in doc["scenes"]:
                for moment in (0.01, s["delay"] / 2, 1.3):
                    a = film.at(s["start"] + moment)
                    self.assertEqual(a.shape, (film.h, film.w, 3))
                    self.assertGreater(a.std(), 1)

    def test_repair_and_lock(self):
        self.shot.update(title="The quiet geometry of sound", size=280, seconds=0.2)
        doc = plan(self.doc, ROOT)
        self.assertEqual(len(doc["repairs"]), 2)
        self.assertEqual(self.shot["size"], 280)
        self.doc["locked"] = True
        with self.assertRaisesRegex(ValueError, "Locked"):
            plan(self.doc, ROOT)

    def test_invalid(self):
        for patch in [
            dict(title=""),
            dict(seconds=-1),
            dict(art="other"),
            dict(data={"value": 2}),
            dict(transition="flip"),
            dict(title="M" * 100),
        ]:
            with self.assertRaises(ValueError):
                plan(dict(self.doc, scenes=[dict(self.shot, **patch)]), ROOT)
        with self.assertRaisesRegex(ValueError, "collision"):
            plan(
                dict(
                    self.doc,
                    scenes=[dict(title="Data", seconds=3, data={"Too wide " * 15: 9})],
                ),
                ROOT,
            )

    def test_presets(self):
        for ratio in RATIOS:
            for style in STYLES:
                doc = plan(dict(self.doc, style=style, ratio=ratio), ROOT)
                for k in ("width", "height"):
                    self.assertEqual(doc[k] % 4, 0)
                for line in doc["scenes"][0]["lines"]:
                    x, y, r, b = doc["scenes"][0]["textBox"]
                    l, t, u, v = line["bounds"]
                    self.assertTrue(x <= l < u <= r and y <= t < v <= b)

    def test_endpoints(self):
        a = np.zeros((90, 160, 3), np.uint8)
        b = np.full_like(a, 255)
        for k in MOVES:
            np.testing.assert_array_equal(transition(a, b, 0, k), a)
            np.testing.assert_array_equal(transition(a, b, 1, k), b)
            if k != "cut":
                self.assertTrue(0 < transition(a, b, 0.5, k).mean() < 255)
        np.testing.assert_array_equal(camera(b, 1), b)
        self.assertAlmostEqual(spring(0.65), 0.98, places=2)

    def test_local_image(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            Image.new("RGB", (90, 90), "red").save(p / "sample.png")
            doc = plan(
                dict(
                    self.doc, scenes=[dict(title="Red", seconds=2, image="sample.png")]
                ),
                p,
            )
            self.assertTupleEqual(tuple(Film(doc, p, 0.5).at(1)[270, 720]), (255, 0, 0))

    def test_layouts(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            Image.new("RGB", (90, 90), "red").save(p / "sample.png")
            for layout in ["cover", "stack"]:
                for flip in [False, True]:
                    shot = dict(
                        layout=layout,
                        reverse=flip,
                        title="Red",
                        seconds=3,
                        image="sample.png",
                    )
                    doc = plan(dict(self.doc, scenes=[shot]), p)
                    film = Film(doc, p, 0.5)
                    a = film.at(2)
                    self.assertGreater((a[:, :, 1] == 0).sum(), 5000)
                    x, y, r, b = film.rect(doc["scenes"][0]["textBox"])
                    self.assertTrue(a[y:b, x:r, 1].min() > 0)

    def test_audio(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "a.wav"
            doc = plan(self.doc, ROOT)
            synth(doc, p)
            first = p.read_bytes()
            synth(doc, p)
            self.assertEqual(first, p.read_bytes())
            with wave.open(str(p)) as f:
                self.assertEqual(f.getnframes(), 48000 * doc["seconds"])
                self.assertEqual(f.getnchannels(), 2)

    def test_sound_follows_repairs(self):
        self.shot.update(seconds=0.1, cue="none")
        chart = dict(
            title="Count", data={"Left": 8, "Right": 14}, transition="push",
            seconds=3, effects=[
                dict(effect="whoosh", sync="transition_peak", at=-0.2),
                dict(effect="wood", sync="text_end"),
                dict(effect="select", sync="bar_end", index=1),
            ],
        )
        self.doc["scenes"].append(chart)
        doc = plan(self.doc, ROOT)
        shot = doc["scenes"][1]
        self.assertGreater(shot["start"], 0.1)
        times = {c["effect"]: c["at"] - shot["start"] for c in doc["score"]["cues"]}
        self.assertAlmostEqual(times["whoosh"], shot["delay"]/2 - 0.2)
        self.assertAlmostEqual(times["wood"], sum(text_window(shot, 0)))
        self.assertAlmostEqual(times["select"], sum(bar_window(1)))
        chart["effects"][-1]["index"] = 2
        with self.assertRaisesRegex(ValueError, "bar_end"):
            plan(self.doc, ROOT)

    def test_palette_silence_and_named_cues(self):
        self.doc["scenes"].append(dict(self.shot, transition="sweep", title="Sunset"))
        automatic = plan(dict(self.doc, palette="minimal"), ROOT)["score"]["cues"]
        move = next(c for c in automatic if c["stem"] == "movement")
        self.assertEqual(move["effect"], "whoosh")
        self.assertLess(move["path"][0][1], move["path"][-1][1])
        self.assertNotIn("score", plan(dict(self.doc, sound=False), ROOT))
        for cue in ("none", "tap", "tide", "grain", "resonance"):
            shot = dict(self.shot, cue=cue)
            doc = plan(dict(self.doc, scenes=[shot]), ROOT)
            self.assertEqual([c["effect"] for c in doc["score"]["cues"]], [] if cue == "none" else [cue])

    def test_pan_follows_rendered_boundary(self):
        blank = np.zeros((180, 320, 3), np.uint8)
        for kind in ("sweep", "push"):
            shot = dict(self.shot, transition=kind)
            plan_ = plan(dict(self.doc, scenes=[self.shot, shot], palette="minimal"), ROOT)
            cue = next(c for c in plan_["score"]["cues"] if "path" in c)
            start = plan_["scenes"][1]["start"]
            duration = plan_["scenes"][1]["delay"]
            for t, pan, _, _ in cue["path"]:
                p = (cue["at"] + t - start)/duration
                if 0.3 < p < 0.7:
                    image = transition(blank, 255-blank, p, kind)
                    edge = np.argmax(abs(np.diff(image[90,:,0].astype(float))))/320
                    self.assertAlmostEqual(pan, (edge-.5)*1.44, delta=.015)


if __name__ == "__main__":
    unittest.main()

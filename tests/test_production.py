import json, tempfile, shutil, unittest, zipfile, subprocess, sys
from pathlib import Path
from production.contract import save, read, resolve, ROOT, blank
from production.quality import originality, inspect_layout
from production.cli import run
from production.render import browser, prepare


class Production(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.p = p = Path(tmp.name)
        (p / "assets").mkdir()
        self.b = dict(
            blank["brief"],
            goal="Test registered activity",
            width=480,
            height=270,
            fps=24,
            seconds=1,
        )
        self.dr = dict(
            signature="test",
            concepts=[
                dict(idea=str(i), evidence="test", scores=[4] * 4) for i in range(3)
            ],
            choice=1,
            look="flat",
            motion="step",
            proof="move",
            rationale="test",
        )
        self.s = dict(
            beats=[
                dict(at=0, subject="a", action="test", purpose="proof", handoff="hold")
            ],
            hero=0.5,
        )
        self.l = dict(id="a", kind="text", x=240, y=135, text="test", size=50)
        self.t = dict(background="#252525", layers=[self.l])

    def project(self):
        for k, v in zip(blank, [self.b, self.dr, self.s, self.t]):
            save(self.p / (k + ".json"), v)
        d = read(self.p)
        resolve(self.p, d)
        return d

    def test_empty(self):
        self.assertFalse(blank["timeline"]["layers"])
        self.assertFalse(blank["storyboard"]["beats"])
        self.assertFalse(blank["brief"]["assets"])

    def test_bad_field(self):
        self.l["widht"] = 19
        with self.assertRaisesRegex(ValueError, "widht"):
            self.project()

    def test_bad_goal(self):
        self.dr["concepts"][0]["idea"] = "1"
        with self.assertRaisesRegex(ValueError, "distinct"):
            self.project()

    def test_unknown_glyph(self):
        self.l["text"] = "通勤方式"
        with self.assertRaisesRegex(ValueError, "U[+]901A"):
            self.project()

    def test_missing_event(self):
        self.l["x"] = [["missing", 0]]
        with self.assertRaisesRegex(ValueError, "Define event"):
            self.project()

    def test_morph(self):
        self.l.pop("text")
        self.l.update(
            kind="path", points=[[1, 1], [2, 2]], morph=[[1, 1], [2, 2], [3, 3]]
        )
        with self.assertRaisesRegex(ValueError, "point counts"):
            self.project()

    def test_bad_lock(self):
        self.b.update(locked=True, seconds=1.01)
        with self.assertRaisesRegex(ValueError, "whole number"):
            self.project()

    def test_duplicate(self):
        self.t["layers"].append(self.l)
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            self.project()

    def test_bad_asset(self):
        self.b["assets"] = ["../a"]
        with self.assertRaises(ValueError):
            self.project()

    def test_claim(self):
        self.b["claims"] = ["missing"]
        with self.assertRaisesRegex(ValueError, "Missing exact"):
            self.project()

    def test_demo(self):
        d = self.project()
        refs = json.loads((ROOT / "fingerprints.json").read_text())
        for name, prints in refs.items():
            with self.assertRaisesRegex(ValueError, "matching compositions"):
                originality(d, prints)
        d["storyboard"]["beats"][0]["action"] = "letter ball curve grid counter"
        self.assertTrue(originality(d))
        d["timeline"]["layers"][0]["text"] = "Made in Forma"
        with self.assertRaisesRegex(ValueError, "Sample content"):
            originality(d)

    def test_timing(self):
        self.t.update(events=dict(hit=0.5), signals=dict(level=[[0, 0], ["hit", 100]]))
        self.l.update(
            text="{}",
            bind=dict(
                text=dict(signal="level", suffix="%"), x=dict(signal="level", bias=80)
            ),
        )
        d = self.project()
        fonts, _ = resolve(self.p, d)
        with browser() as page:
            prepare(page, self.p, d, fonts, 1)
            for t in (0.5, 0.25, 0.5):
                box = page.evaluate("a=>frame(a)", [t, 24, True])["boxes"][0]
                self.assertEqual(box["text"], f"{int(t*200)}%")
                x, _, r, _ = box["rect"]
                self.assertAlmostEqual((x + r) / 2, 80 + t * 200, places=2)

    def test_repair(self):
        self.l.update(text="Overflow", size=126)
        self.project()
        run("repair", self.p)
        review = json.loads((self.p / "review.json").read_text())
        self.assertTrue(review["corrections"])
        self.assertEqual(read(self.p)["timeline"]["layers"][0]["size"], 126)
        self.b.update(locked=True)
        self.project()
        with self.assertRaisesRegex(ValueError, "outside frame"):
            run("repair", self.p)

    def test_handoff(self):
        src = ROOT.parent / "sound/library/tap-a.wav"
        shutil.copy(src, self.p / "assets")
        self.b.update(assets=[src.name], sound=True)
        self.t.update(audio=[dict(src=src.name, at=0.25, gain=-12)])
        self.project()
        run("render", self.p)
        run("package", self.p)
        with zipfile.ZipFile(self.p / "delivery.zip") as archive:
            self.assertIsNone(archive.testzip())
            archive.extractall(self.p / "delivery")
        subprocess.run(
            [sys.executable, "keyform", "validate", "project"],
            cwd=self.p / "delivery",
            check=True,
        )
        self.b.update(goal="changed")
        self.project()
        with self.assertRaisesRegex(ValueError, "changed"):
            run("package", self.p)

    def test_reactive_fields(self):
        from production.render import reactive_peaks, still

        src = ROOT.parent / "sound/library/impact-a.wav"
        shutil.copy(src, self.p / "assets")
        self.b.update(assets=[src.name], sound=True)
        self.t.update(
            events={"hit": 0.2}, audio=[dict(src=src.name, at="hit", react="fx")]
        )
        self.t["layers"] = [
            dict(
                id=name,
                kind="field",
                form=form,
                x=240,
                y=135,
                w=380,
                h=242,
                bloom=0.7,
                seed=8,
                count=20,
                fill="#ff593a",
                bind=dict(amount=dict(signal="fx_level")),
            )
            for name, form in zip("abcd", ["threads", "shell", "rings", "dust"])
        ]
        self.project()
        d = read(self.p)
        fonts, _ = resolve(self.p, d)
        for key in ("level", "bass", "body", "air"):
            track = d["timeline"]["signals"]["fx_" + key]
            self.assertEqual(track[0][:2], [0.2, 0])
            self.assertEqual(track[-1][1], 0)
            self.assertTrue(all(0 <= pt[1] <= 1 for pt in track))
        peak = reactive_peaks(d["timeline"])["a.fx_level"]
        self.assertGreater(peak, 0.2)
        with browser() as page:
            prepare(page, self.p, d, fonts, 1)

            def capture(t):
                return page.evaluate("a=>frame(a)", [t, 24, False])["image"]

            first = capture(peak)
            self.assertNotEqual(first, capture(0.12))
            self.assertEqual(first, capture(peak))
            self.assertGreater(still(page, self.p, d, fonts, None).stat().st_size, 1000)
            with self.assertRaisesRegex(ValueError, "inside"):
                still(page, self.p, d, fonts, 1)
        self.t["signals"] = {"fx_level": 0}
        with self.assertRaisesRegex(ValueError, "unique react"):
            self.project()

    def test_field_guards(self):
        self.l.update(form="dust")
        with self.assertRaisesRegex(ValueError, "field controls"):
            self.project()
        self.t["layers"] = [
            dict(id="a", kind="field", form="rings", count=300, w=200, h=200)
        ]
        with self.assertRaisesRegex(ValueError, "240 strands"):
            self.project()

    def test_style_transfer_warning(self):
        d = self.project()
        d["storyboard"]["beats"][0][
            "action"
        ] = "ocean follows music, bass slider to planet"
        self.assertTrue(any("Tide" in w for w in originality(d)))

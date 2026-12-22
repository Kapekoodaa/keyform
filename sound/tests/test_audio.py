"""Exercise real rendered signals and source handling, independent of Studio."""

import io
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
from scipy.io import wavfile

from sound import RECIPES, Score, bank, mixdown, prepare, render
from sound.audition import compare, energy, variants
from sound.dsp import SR, amp, clock, compress, filt, peak, read_wav, tone
from sound.engine import perform
from sound.motion import PALETTES
from sound.review import alignment, analyze, inspect_file, oversampled_peak, rms
from sound.sources import convert, find, generate
from sound.voices import MATERIALS

SOUND = Path(__file__).resolve().parents[1]
FFMPEG = bool(shutil.which("ffmpeg"))


def example(name):
    return json.loads((SOUND / (name + ".json")).read_text(encoding="utf-8"))


def voice(effect, **options):
    plan = prepare({"seconds": 2, "cues": [{"effect": effect, "at": 0, **options}]})
    return perform(plan["cues"][0], SOUND)


class Sound(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.out = Path(folder.name)

    def test_all_library_pairs(self):
        text = (SOUND / "library.js").read_text(encoding="utf-8")
        cards = json.loads(text.split("=", 1)[1].strip().rstrip(";"))["cards"]
        self.assertEqual({c["key"] for c in cards}, set(RECIPES))
        for card in cards:
            with self.subTest(key=card["key"]):
                a, b = card["takes"]
                self.assertNotEqual(a["waveform"], b["waveform"])
                self.assertEqual([a["cue"], b["cue"]], variants(card["key"], 2))
                for take in [a, b]:
                    cue = prepare({"seconds": 10, "cues": [take["cue"]]}, SOUND)["cues"][0]
                    x = perform(cue, SOUND)
                    self.assertTrue(np.isfinite(x).all())
                    self.assertGreater(peak(x), 0.01)
                    self.assertLess(peak(x), 1)
                    self.assertEqual(x.shape[1], 2)
                    sr, pcm = wavfile.read(SOUND / take["file"])
                    self.assertEqual(sr, SR)
                    self.assertTrue(np.allclose(x, pcm / 32767, atol=2 / 32767))
                    self.assertAlmostEqual(len(x) / SR, take["seconds"], delta=0.00051)

    def test_materials_and_tails(self):
        low = voice("wood", weight=0.9)
        high = voice("wood", weight=0.1)

        def centroid(x):
            power = np.abs(np.fft.rfft(x[:, 0])) ** 2
            return np.average(np.fft.rfftfreq(len(x), 1 / SR), weights=power)

        self.assertGreater(centroid(high), centroid(low))
        for material in MATERIALS:
            x = voice("impact", material=material)
            self.assertGreater(peak(x[:300]), 0.02)
        short = voice("glass", resonance=0.1)
        ringing = voice("glass", resonance=0.9)
        self.assertGreater(rms(ringing[SR // 4 :]), 3 * rms(short[SR // 4 :]))
        self.assertGreater(rms(filt(voice("sub"), 95)), 5 * rms(filt(voice("tap"), 95)))

    def test_library_defaults_and_credits(self):
        manifest = bank.manifest()
        names = {f"{effect}-{take}" for effect in RECIPES for take in "ab"}
        self.assertEqual(set(manifest["takes"]), names)
        used = set()
        for effect in RECIPES:
            np.testing.assert_array_equal(voice(effect), voice(effect, take="a"))
            for label in "ab":
                name = f"{effect}-{label}"
                for row in bank.sources(name):
                    self.assertTrue(row["source"].startswith("https://"))
                    self.assertTrue(row["credit"])
                    self.assertEqual(row["license"], "CC0-1.0")
                used.update(layer["source"] for layer in manifest["takes"][name]["layers"])
        self.assertEqual(set(manifest["sources"]), used)
        sheet = example("product")
        report = render(sheet, self.out, meter=False)
        self.assertEqual(
            (self.out / "score.wav").read_bytes(), (SOUND / "product.wav").read_bytes()
        )
        self.assertTrue(all(e["engine"] == "library" for e in report["events"]))
        self.assertIn("dial-b", report["masters"])
        self.assertGreater(len(report["masters"]["dock-a"]["sources"]), 1)

    def test_playback_choices_and_source_integrity(self):
        with patch("sound.bank.LIBRARY", self.out):
            with self.assertRaisesRegex(ValueError, "Missing or modified"):
                voice("tap")
            (self.out / "tap-a.wav").write_bytes(b"edited")
            with self.assertRaisesRegex(ValueError, "Missing or modified"):
                voice("tap")
            self.assertGreater(peak(voice("tap", engine="synth")), 0.01)
        for opts in (dict(take="c"), dict(engine="missing"), dict(engine="synth", take="a")):
            with self.assertRaises(ValueError):
                voice("tap", **opts)
        with self.assertRaises(ValueError):
            voice("dock", engine="synth")

    def test_retimed_gesture_and_extended_bed(self):
        for seconds in (0.18, 0.43, 1.21):
            x = voice("reverse", take="b", duration=seconds)
            self.assertEqual(len(x), round(SR * seconds))
            self.assertGreater(peak(x[len(x) // 2 :]), peak(x[: len(x) // 3]))
        bed = voice("rain", duration=12)
        self.assertEqual(len(bed), SR * 12)
        self.assertTrue(all(rms(part) > 0.0001 for part in np.array_split(bed, 36)))
        self.assertEqual(peak(bed[-1]), 0)

    def test_spatial_processing(self):
        dry = voice("tap")
        room = voice("tap", room=0.42, delay=0.2)
        far = voice("tap", distance=0.84)
        self.assertLess(peak(far), peak(dry) * 0.5)
        self.assertGreater(rms(room[len(dry) :]), 0.0001)
        self.assertGreater(peak(room[:, 0] - room[:, 1]), 0.0001)
        self.assertLess(peak(compress(dry * 6, 0.9)), peak(dry * 6))
        left = voice("tap", pan=-1)
        self.assertEqual(peak(left[:, 1]), 0)

    def test_tracks_and_repeatable_handoff(self):
        sheet = example("track")
        plan = prepare(sheet)
        self.assertEqual(plan, prepare(plan))
        mix, stems, report = mixdown(plan, meter=False)
        self.assertEqual(report["events"][1]["sample"], round(0.9 * SR))
        self.assertEqual(report["events"][1]["frame"], 54)
        path = stems["movement"]
        self.assertLess(peak(path[: round(0.2 * SR)]), 1e-8)
        self.assertGreater(rms(path[: SR // 2, 0]), rms(path[: SR // 2, 1]))
        self.assertGreater(rms(path[round(0.72 * SR) :, 1]), rms(path[round(0.72 * SR) :, 0]))
        self.assertGreater(
            rms(path[round(0.5 * SR) : round(0.7 * SR)]), rms(path[: round(0.4 * SR)]) * 2
        )
        self.assertEqual(mix.shape, (round(sheet["seconds"] * SR), 2))
        np.testing.assert_array_equal(sum(stems.values()), mix)
        np.testing.assert_array_equal(mix, mixdown(prepare(sheet), meter=False)[0])
        for palette in PALETTES:
            cues = prepare(dict(sheet, palette=palette))["cues"]
            self.assertEqual(cues[0]["effect"], PALETTES[palette][0])
        track = sheet["tracks"][0]
        track["points"] = [[0, 0.5, 0.5], [1, 0.501, 0.5], [3, 0.501, 0.5]]
        track["events"] = []
        self.assertEqual(prepare(sheet)["cues"], [])

    def test_api_time_and_seed_isolation(self):
        s = Score(2, fps=30)
        s.whoosh(at=0.4, direction="left_to_right", id="swing")
        s.impact(frame=38, material="soft_glass", id="landing")
        s.render(self.out, meter=False)
        result = json.loads((self.out / "review.json").read_text())
        self.assertEqual(result["events"][1]["sample"], 60800)
        first = read_wav(self.out / "score.wav")
        s.sheet["cues"].insert(0, {"at": 0.1, "effect": "tap"})
        s.render(self.out, meter=False)
        second = read_wav(self.out / "score.wav")
        self.assertGreater(peak(first - second), 0.01)
        np.testing.assert_array_equal(first[SR // 2 :], second[SR // 2 :])

    def test_numpy_trajectory(self):
        sheet = example("track")
        expected = prepare(sheet)
        sheet["tracks"][0]["points"] = np.array(sheet["tracks"][0]["points"])
        sheet["tracks"][0]["size"] = np.float64(0.48)
        sheet["fps"] = np.int64(60)
        self.assertEqual(json.loads(json.dumps(prepare(sheet))), expected)
        cue = expected["cues"][0]
        cue["path"] = [tuple(row) for row in np.asarray(cue["path"])]
        render(expected, self.out, meter=False)
        self.assertTrue((self.out / "cues.json").is_file())

    def test_follow_renderer(self):
        s = Score(2, fps=30)
        s.follow(
            "tile",
            lambda t: (0.5 - 0.33 * np.cos(t * np.pi), 0.3),
            0,
            30,
            events=[dict(kind="collision", at=1)],
            material="metal",
        )
        plan = prepare(s.sheet)
        move, stop = plan["cues"]
        crest = max(move["path"], key=lambda p: p[2])
        self.assertAlmostEqual(move["at"] + crest[0], 0.5, delta=0.04)
        self.assertAlmostEqual(stop["at"], 1)
        self.assertEqual(stop["material"], "metal")
        with self.assertRaises(ValueError):
            s.follow("bad", lambda t: (0, 0), 0, 62)

    def test_depth_only_track(self):
        track = dict(
            id="door",
            points=[[0, 0.5, 0.5, 1], [0.5, 0.5, 0.5, 0.5], [1, 0.5, 0.5, 0]],
            events=[dict(kind="collision", at=0.85)],
        )
        plan = prepare(dict(seconds=1.5, tracks=[track]))
        self.assertAlmostEqual(plan["cues"][-1]["distance"], 0.15)
        mix, stems, _ = mixdown(plan, meter=False)
        self.assertTrue(np.isfinite(mix).all())
        movement = stems["movement"]
        self.assertGreater(rms(movement[round(SR * 0.75) : SR]), 2 * rms(movement[: SR // 4]))
        track["distance"] = 0.2
        with self.assertRaises(ValueError):
            prepare(dict(seconds=1.5, tracks=[track]))

    def test_ceiling_stems_and_wrap(self):
        s = Score(0.4, mix={"ceiling_db": -5})
        for i in range(6):
            s.add("glass", at=0.34, seed=4, gain_db=12, stem="accents" if i % 2 else "foley")
        report = s.render(self.out, meter=False)
        self.assertTrue(any("tail" in w for w in report["warnings"]))
        self.assertTrue(any("repeated" in w for w in report["warnings"]))
        self.assertLess(report["gain_db"], 0)
        audio = read_wav(self.out / "score.wav")
        self.assertLessEqual(oversampled_peak(audio), amp(-5) + 0.0001)
        self.assertEqual(peak(audio[: SR // 5]), 0)
        self.assertEqual(peak(audio[-1]), 0)
        stems = [read_wav(p) for p in (self.out / "stems").glob("*.wav")]
        self.assertEqual(len(stems), 2)
        np.testing.assert_allclose(sum(stems), audio, atol=2 / 32767)
        s.sheet["loop"] = True
        wrapped, _, report = mixdown(prepare(s.sheet), meter=False)
        self.assertGreater(peak(wrapped[: SR // 5]), 0.01)
        self.assertLess(peak(wrapped[0] - wrapped[-1]), peak(np.diff(wrapped, axis=0)))
        self.assertFalse(any("tail" in w for w in report["warnings"]))

    def test_edited_recording_and_provenance(self):
        sheet = example("hybrid")
        report = render(sheet, self.out, SOUND, meter=False)
        self.assertEqual(len(report["sources"]), 2)
        self.assertEqual(report["sources"]["recordings/mouse.wav"]["credit"], "Kragnour")
        path = SOUND / "recordings/mouse.wav"
        dry = read_wav(path, trim=0.077)
        self.assertAlmostEqual(len(dry) / SR, 0.43, delta=0.001)
        self.assertEqual(len(read_wav(path, pitch=12)), round(len(read_wav(path)) / 2))
        rev = read_wav(path, trim=0.077, reverse=True)
        self.assertLess(abs(np.argmax(abs(rev)) + np.argmax(abs(dry)) - len(dry)), 6)
        cue = dict(sheet["cues"][0], granular=True, duration=0.24)
        resolved = prepare({"seconds": 2, "cues": [cue]}, SOUND)
        x = perform(resolved["cues"][0], SOUND)
        self.assertEqual(len(x), round(0.24 * SR))
        self.assertGreater(rms(x), 0.001)
        with self.assertRaises(ValueError):
            read_wav(path, trim=3)

    def test_source_is_not_overwritten(self):
        source = self.out / "score.wav"
        shutil.copyfile(SOUND / "recordings/mouse.wav", source)
        original = source.read_bytes()
        cue = dict(example("hybrid")["cues"][0], sample="score.wav")
        with self.assertRaisesRegex(ValueError, "overwrite"):
            render(dict(seconds=1, cues=[cue]), self.out, self.out)
        self.assertEqual(source.read_bytes(), original)

    def test_audition_levels(self):
        log = compare(variants("impact", 4), SOUND, self.out)
        audio = read_wav(self.out / "audition.wav")
        energies = []
        for take in log:
            x = read_wav(self.out / take["filename"])
            i = round(take["start"] * SR)
            np.testing.assert_array_equal(audio[i : i + len(x)], x)
            energies.append(energy(x))
        self.assertLess(max(energies) / min(energies), 1.005)
        cue = dict(id="switch", at=0, effect="tap")
        pair = compare([cue, dict(cue, lowpass=3500)], SOUND, self.out)
        self.assertEqual(pair[0]["cue"]["seed"], pair[1]["cue"]["seed"])

    def test_dialogue_and_masking(self):
        sheet = {
            "seconds": 1.8,
            "cues": [
                {"effect": "scan", "at": 0.1, "seed": 1, "stem": stem}
                for stem in ["dialogue", "music"]
            ],
        }
        _, dry, stats = mixdown(prepare(sheet), meter=False)
        self.assertTrue(stats["masking_seconds"])
        sheet["mix"] = {"duck_db": 12}
        _, wet, _ = mixdown(prepare(sheet), meter=False)
        np.testing.assert_array_equal(dry["dialogue"], wet["dialogue"])
        self.assertLess(peak(wet["music"]), 0.5 * peak(dry["music"]))

    def test_meter_and_alignment(self):
        x = tone(clock(1), 9000)
        stats = analyze(np.column_stack([x, -x]) * 1.25, meter=False)
        self.assertGreater(stats["full_scale_samples"], 0)
        self.assertLess(stats["mono_change_db"], -10)
        self.assertGreater(stats["high_band_db"], -3)
        tone_pair = voice("whoosh")
        for lag in [-2400, 0, 1800]:
            delayed = np.roll(tone_pair, lag, axis=0)
            self.assertAlmostEqual(alignment(tone_pair, delayed)["delay_ms"], lag / 48)
        self.assertIsNone(alignment(np.zeros((500, 2)), tone_pair))

    def test_invalid_inputs(self):
        for cue in [
            dict(at=1),
            dict(at=-0.1),
            dict(frame=1),
            dict(at=float("nan")),
            dict(at=True),
            dict(pan=2),
            dict(duration=0),
            dict(effect="unknown"),
            dict(seed=-1),
            dict(lowpass=3),
            dict(intensity=2),
            dict(character="deep"),
            dict(stem="../escape"),
            dict(bogus=4),
            dict(direction="left_to_right", pan=0),
            dict(path=[[0, 0.1, 1, 1], [0, 0.1, 1, 1]]),
        ]:
            with self.subTest(cue=cue), self.assertRaises(ValueError):
                prepare(dict(seconds=1, cues=[dict({"effect": "tap", "at": 0}, **cue)]))
        for track in [
            dict(id="x", points=[[0, 1, 1], [0, 2, 2]]),
            dict(id="t", points=[[0, 1, 0]]),
            dict(id="x", points=[[0, 0, 0], [1, 1, 1]], events=[dict(at=0.3, kind="other")]),
        ]:
            with self.assertRaises(ValueError):
                prepare(dict(seconds=1, tracks=[track]))
        for change in [
            dict(license=""),
            dict(sample="../library/cloth-a.wav"),
            dict(sample="missing.wav"),
        ]:
            cue = dict(example("hybrid")["cues"][0], sample="mouse.wav")
            cue.update(change)
            with self.assertRaises(ValueError):
                prepare(dict(seconds=2, cues=[cue]), SOUND / "recordings")

    @unittest.skipUnless(FFMPEG, "Requires FFmpeg")
    def test_delivery(self):
        sheet = example("reveal")
        sheet["mix"]["target_lufs"] = -25
        report = render(sheet, self.out, SOUND)
        self.assertAlmostEqual(report["ebu"]["integrated_lufs"], -25, delta=0.2)
        ref = self.out / "score.wav"
        movie = self.out / "encoded.m4a"
        subprocess.run(
            ["ffmpeg", "-v", "error", "-i", str(ref), "-c:a", "aac", str(movie)], check=True
        )
        delivery = inspect_file(movie, ref)
        self.assertLess(abs(delivery["alignment"]["delay_ms"]), 1)
        self.assertLess(delivery["ebu"]["true_peak_dbtp"], 0)

    @unittest.skipUnless(FFMPEG, "Requires FFmpeg")
    def test_import_and_mock_provider(self):
        src = SOUND / "recordings/cloth.wav"
        self.assertEqual(list(find(src.parent, "cloth")), ["cloth.wav"])
        cue = convert(
            src, self.out / "sleeve.wav", source="local", credit="Joao_Janz", license="CC0"
        )
        plan = prepare(dict(seconds=1, cues=[cue]), self.out)
        self.assertGreater(peak(mixdown(plan, self.out, meter=False)[0]), 0.02)
        sample = subprocess.check_output(
            ["ffmpeg", "-v", "error", "-i", str(src), "-f", "mp3", "-"]
        )
        with (
            patch("sound.sources.build_opener") as opener,
            patch.dict(os.environ, ELEVENLABS_API_KEY="test-value"),
        ):
            out = self.out / "generated.wav"
            with self.assertRaises(ValueError):
                generate("cloth", 1, out)
            opener.assert_not_called()
            opener.return_value.open.return_value = io.BytesIO(sample)
            generate("cloth", 1, out, allow_paid=True)
            self.assertEqual(opener.return_value.open.call_count, 1)
            self.assertEqual(wavfile.read(out)[0], SR)
            text = out.with_suffix(".json").read_text()
            self.assertNotIn("test-value", text)
            self.assertEqual(json.loads(text)["generation"]["text"], "cloth")
            with self.assertRaises(ValueError):
                generate("cloth", 1, out, allow_paid=True)
            self.assertEqual(opener.return_value.open.call_count, 1)


if __name__ == "__main__":
    unittest.main()

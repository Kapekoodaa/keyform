"""Run against the actual local files. Optional dev dependencies in sound/README.md."""

import json
import os
import unittest
from pathlib import Path

from playwright.sync_api import sync_playwright

SOUND = Path(__file__).resolve().parents[1]
AXE = Path(os.getenv("AXE_PATH", SOUND.parent / ".venv/node_modules/axe-core/axe.min.js"))


class Browser(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pw = sync_playwright().start()
        cls.browser = cls.pw.chromium.launch()

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()

    def setUp(self):
        self.errors = []
        self.page = self.browser.new_page()
        self.page.on("pageerror", lambda e: self.errors.append(str(e)))
        self.page.goto((SOUND / "index.html").as_uri())
        self.page.evaluate("document.fonts.ready")
        self.page.add_script_tag(path=str(AXE.resolve()))

    def tearDown(self):
        self.page.close()
        self.assertEqual(self.errors, [])

    def audit(self):
        p = self.page
        self.assertFalse(p.evaluate("document.documentElement.scrollWidth > innerWidth"))
        self.assertFalse(
            p.evaluate(
                "document.querySelector('main').scrollWidth > document.querySelector('main').clientWidth"
            )
        )
        issues = p.evaluate("""async () => (await axe.run()).violations.map(rule=>({
          id:rule.id, impact:rule.impact, targets:rule.nodes.map(n=>n.target), tags:rule.tags
        }))""")
        if issues:
            print(json.dumps(issues))
        self.assertFalse(issues)

    def test_layout_and_accessibility(self):
        p = self.page
        self.audit()
        p.click("#pin")
        p.click("#b")
        p.emulate_media(color_scheme="dark", reduced_motion="reduce")
        p.set_viewport_size(dict(width=390, height=844))
        p.click(".browse")
        p.select_option("#category", "Foley")
        p.click("[data-key=mouse]")
        self.assertTrue(p.locator("#player").evaluate("e => e===document.activeElement"))
        self.assertIn("Kragnour", p.inner_text("#sample"))
        self.audit()
        p.set_viewport_size(dict(width=320, height=680))
        p.fill("#query", "impossible")
        self.assertIn("No matches", p.inner_text("#results"))
        self.audit()
        p.emulate_media(forced_colors="active")
        self.assertTrue(p.locator("#a").is_visible())

    def test_keyboard_and_filters(self):
        p = self.page
        p.keyboard.press("Tab")
        p.keyboard.press("Enter")
        self.assertEqual(p.evaluate("document.activeElement.id"), "player")
        p.fill("#query", "rubber")
        p.locator("[data-key=rubber]").press("Enter")
        self.assertEqual(p.inner_text("h1"), "Rubber stop")
        p.locator("#b").press("Space")
        self.assertEqual(json.loads(p.inner_text("#cue"))["seed"], 42)
        self.assertEqual(json.loads(p.inner_text("#cue"))["take"], "b")
        self.assertTrue(p.get_attribute("#download", "href").endswith("rubber-b.wav"))
        p.locator("#copy").press("Enter")
        p.wait_for_function("/copied|selected/.test(document.querySelector('#status').textContent)")

    def test_audio_and_comparison(self):
        p = self.page
        p.check("#loop")
        p.click("#play")
        p.wait_for_function("!audio.paused && audio.currentTime > .015 && audio.loop")
        p.locator("#volume").press("Home")
        self.assertEqual(p.evaluate("audio.volume"), 0)
        p.keyboard.press("Escape")
        self.assertTrue(p.evaluate("audio.paused"))
        p.uncheck("#loop")
        p.click("#pin")
        p.click("[data-key=tap]")
        self.assertIn("pinned", p.inner_text("#compare"))
        p.click("#compare")
        p.wait_for_function("audio.src.endsWith('dock-a.wav') && !audio.paused")
        p.wait_for_function("audio.src.endsWith('tap-a.wav')")
        p.wait_for_function("document.querySelector('#status').textContent==='Playback complete'")
        p.click("#clear")
        p.click("#compare")
        p.wait_for_function("audio.src.endsWith('tap-b.wav')")
        p.wait_for_function("!playing")
        self.assertTrue(p.evaluate("audio.paused"))

    def test_product_demo_and_credits(self):
        p = self.page
        p.click("#demo")
        p.wait_for_function("audio.currentTime > .25 && audio.src.endsWith('product.wav')")
        self.assertEqual(p.inner_text("h1"), "Product demo")
        self.assertEqual(p.locator("#chapters button").count(), 14)
        self.assertTrue(p.locator("#sides").is_hidden())
        self.assertTrue(p.locator("#compare").is_hidden())
        self.assertEqual(p.get_attribute("#download", "href"), "product.wav")
        self.assertEqual(len(json.loads(p.inner_text("#cue"))["cues"]), 14)
        self.audit()
        p.click("#demo")
        self.assertTrue(p.evaluate("audio.paused"))
        p.get_by_role("button", name="2.93s Dial turn B").click()
        self.assertEqual(p.get_attribute("#b", "aria-pressed"), "true")
        self.assertIn("soundsofscienceupf", p.inner_text("#sample"))
        self.assertIn("CC0", p.inner_text("#sample"))
        self.assertIn("freesound.org", p.locator("#sample a").first.get_attribute("href"))
        self.assertTrue(p.evaluate("audio.paused"))
        p.check("#preview")
        p.fill("#query", "Praktica")
        p.click("[data-key=shutter]")
        p.wait_for_function("audio.src.endsWith('shutter-a.wav') && !audio.paused")
        p.keyboard.press("Escape")
        p.set_viewport_size(dict(width=320, height=680))
        p.click("#demo")
        self.audit()


if __name__ == "__main__":
    unittest.main()

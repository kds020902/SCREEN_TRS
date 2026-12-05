"""Pipeline: a result that finishes after the region changed is dropped; a new region starts fresh."""
import sys, time, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from PIL import Image
from PyQt6.QtCore import QCoreApplication
from st import worker as W
from st.config import Settings


class SlowOCR:
    def __init__(self): self.calls = 0
    def read(self, img, lang):
        self.calls += 1
        time.sleep(0.3)
        return "old line" if img.getpixel((0, 0))[0] == 0 else "new line"


class EchoTr:
    def translate(self, text, src, context=""): return "KO:" + text


class PipelineTest(unittest.TestCase):
    def test_stale_result_is_dropped_and_new_region_is_read(self):
        app = QCoreApplication.instance() or QCoreApplication([])
        s = Settings(); s.interval_ms = 50; s.stable_frames = 1
        p = W.Pipeline(s); p.ocr = SlowOCR(); p.tr = EchoTr(); p._warm_up = lambda: None
        colours = {"A": (0, 0, 0), "B": (255, 255, 255)}
        W.grab = lambda region: Image.new("RGB", (8, 8), colours[region])
        got = []
        p.subtitle.connect(lambda o, t: got.append(t))
        p.start()
        p.watch("A"); time.sleep(0.2)           # region A is being read (0.3 s) ...
        p.watch("B")                            # ... when the user picks region B
        deadline = time.time() + 3
        while time.time() < deadline and "KO:new line" not in got:
            app.processEvents(); time.sleep(0.02)
        p.stop(); p.wait(2000); app.processEvents()
        self.assertIn("KO:new line", got)
        self.assertNotIn("KO:old line", got)


if __name__ == "__main__":
    unittest.main()

"""Render a Japanese (vertical) and an English line, read them back with the app's OCR on the GPU."""
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from st.config import ROOT  # noqa: F401  sets cache dirs on D:
from PIL import Image, ImageDraw, ImageFont
from st.engines import OCR

def vertical(text, font):
    img = Image.new("RGB", (90, 60 * len(text) + 40), "white"); d = ImageDraw.Draw(img)
    for i, ch in enumerate(text): d.text((15, 20 + i * 60), ch, fill="black", font=font)
    return img

ja = vertical("おはようございます", ImageFont.truetype("C:/Windows/Fonts/meiryo.ttc", 52))
en = Image.new("RGB", (900, 90), "white"); ImageDraw.Draw(en).text((20, 15), "Where are you going tonight?", fill="black",
                                                                     font=ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 48))
o = OCR()
for img, lang in ((ja, "ja"), (en, "en")):
    t = time.time(); txt = o.read(img, lang); t1 = time.time() - t
    t = time.time(); o.read(img, lang); t2 = time.time() - t
    print(lang, repr(txt), f"first {t1:.1f}s, again {t2:.2f}s")

ru = Image.new("RGB", (900, 90), "white"); ImageDraw.Draw(ru).text((20, 15), "Куда ты идёшь сегодня?", fill="black",
                                                                     font=ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 48))
t = time.time(); txt = o.read(ru, "ru"); print("ru", repr(txt), f"first {time.time() - t:.1f}s")

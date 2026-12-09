"""Compone la foto di una scatola su carta a fiori L'Erbolario (9:16, senza bordi), più o meno da lontano.
Uso: python3 componi_scatole.py <foto> <uscita> <scala> [cy] [x0,y0,x1,y1]   (scala 0.97 = scatola intera)"""
import os, sys
from PIL import Image, ImageOps, ImageDraw, ImageFilter
W, H = 1512, 2688
BASE = os.path.dirname(os.path.abspath(__file__))
src = ImageOps.exif_transpose(Image.open(os.path.join(BASE, "foto/2026-12-dattero-natale/scatola-chiusa.jpg"))).convert('RGB')
bw, bh = src.size; flor = src.crop((0, int(bh*0.62), int(bw*0.75), bh))   # solo fiori, senza logo
def componi(foto, out, scala, cy=0.57, crop=None):
    bg = Image.new('RGB', (W, H))
    bg.paste(ImageOps.fit(flor, (W, H // 2), Image.LANCZOS), (0, 0))
    bg.paste(ImageOps.fit(flor.transpose(Image.FLIP_LEFT_RIGHT), (W, H - H // 2), Image.LANCZOS), (0, H // 2))
    box = ImageOps.exif_transpose(Image.open(foto)).convert('RGB')
    if crop: box = box.crop(crop)
    nw = int(W * scala); nh = int(box.height * nw / box.width); box = box.resize((nw, nh), Image.LANCZOS)
    x, y = (W - nw) // 2, int(H * cy - nh / 2)
    m = Image.new('L', (nw, nh), 0); ImageDraw.Draw(m).rectangle((50, 50, nw - 50, nh - 50), fill=255)
    bg.paste(box, (x, y), m.filter(ImageFilter.GaussianBlur(28))); bg.save(out, quality=93)
if __name__ == "__main__":
    a = sys.argv[1:]
    componi(a[0], a[1], float(a[2]), float(a[3]) if len(a) > 3 else 0.57,
            tuple(int(v) for v in a[4].split(",")) if len(a) > 4 else None)

"""Compone le foto delle scatole su carta a fiori (9:16, senza bordi), più o meno da lontano."""
from PIL import Image, ImageOps, ImageDraw, ImageFilter
W, H = 1512, 2688
src = ImageOps.exif_transpose(Image.open('scatola-chiusa.jpg')).convert('RGB'); bw, bh = src.size
flor = src.crop((0, int(bh*0.62), int(bw*0.75), bh))
def bgf():
    bg = Image.new('RGB', (W, H))
    bg.paste(ImageOps.fit(flor, (W, H // 2), Image.LANCZOS), (0, 0))
    bg.paste(ImageOps.fit(flor.transpose(Image.FLIP_LEFT_RIGHT), (W, H - H // 2), Image.LANCZOS), (0, H // 2))
    return bg
def componi(foto, out, scala, cy=0.57, crop=None):
    bg = bgf(); box = ImageOps.exif_transpose(Image.open(foto)).convert('RGB')
    if crop: box = box.crop(crop)
    nw = int(W * scala); nh = int(box.height * nw / box.width); box = box.resize((nw, nh), Image.LANCZOS)
    x, y = (W - nw) // 2, int(H * cy - nh / 2)
    m = Image.new('L', (nw, nh), 0); ImageDraw.Draw(m).rectangle((50, 50, nw - 50, nh - 50), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(28))
    bg.paste(box, (x, y), m); bg.save(out, quality=93)
componi('scatola-aperta.jpg', 'apertura.jpg', 0.97)
componi('scatola-aperta.jpg', 'confezione-vicina.jpg', 1.2)
componi('scatola-chiusa.jpg', 'chiusa-lontano.jpg', 0.97, cy=0.55)

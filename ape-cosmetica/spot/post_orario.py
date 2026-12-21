"""Post carosello 4:5: orario continuato Corso Umberto 21–24/12."""
import sys; sys.argv=[sys.argv[0]]
from PIL import Image, ImageOps, ImageDraw, ImageEnhance
from reel_corto import pf, it, ds, GREEN, WHITE, LIGHT
W, H = 1080, 1350
F = "foto/2026-12-corso-umberto/"; O = "../campagne/2026-12-orario-continuato/"
def foto(p):
    im = ImageOps.exif_transpose(Image.open(F + p)).convert("RGB")
    return ImageEnhance.Brightness(im).enhance(1.04)
def pill(d, cx, y, txt, font, pad=34, h=78):
    w = d.textlength(txt, font=font)
    d.rounded_rectangle((cx-w/2-pad, y, cx+w/2+pad, y+h), radius=h//2, fill=GREEN)
    d.text((cx, y+h/2), txt, font=font, fill=WHITE, anchor="mm")
# 1: vetrina intera in alto, testo sotto su bianco
im = foto("vetrina-giorno.jpg"); im = im.resize((W, round(im.height*W/im.width)))
c = Image.new("RGB", (W, H), WHITE); c.paste(im, (0, 0)); d = ImageDraw.Draw(c)
y = im.height
d.rectangle((0, y, W, y+8), fill=GREEN)
d.text((W/2, y+95), "Orario continuato", font=pf(700, 86), fill=GREEN, anchor="mm")
pill(d, W/2, y+160, "dal 21 al 24 dicembre · 9.00–20.00", it(700, 40))
d.text((W/2, y+300), "Corso Umberto 153 · Olbia", font=it(600, 38), fill=GREEN, anchor="mm")
c.save(O + "1_vetrina.jpg", quality=93)
# 2: interno, scheda in alto sul muro dell'arco
im = foto("interno-giorno.jpg"); im = im.resize((W, round(im.height*W/im.width)))
c = im.crop((0, 0, W, H))
d = ImageDraw.Draw(c, "RGBA")
d.rounded_rectangle((150, 40, W-150, 245), radius=34, fill=(255,255,255,240), outline=GREEN, width=5)
d.text((W/2, 105), "Senza pausa pranzo", font=pf(700, 60), fill=GREEN, anchor="mm")
d.text((W/2, 185), "21 · 22 · 23 · 24 dicembre", font=it(600, 38), fill=GREEN, anchor="mm")
c.save(O + "2_interno.jpg", quality=93)

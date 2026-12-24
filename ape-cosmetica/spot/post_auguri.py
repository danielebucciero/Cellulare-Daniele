"""Post 4:5 auguri di Natale (24/12): vetrina di Corso Umberto + scheda chiara."""
import sys; sys.argv=[sys.argv[0]]
from PIL import Image, ImageOps, ImageDraw, ImageEnhance
from reel_corto import pf, it, ds, GREEN, WHITE, _lg, WHITE_BG, GREEN2, MINT
W, H = 1080, 1350
im = ImageOps.exif_transpose(Image.open("foto/2026-12-corso-umberto/vetrina-giorno.jpg")).convert("RGB")
im = ImageEnhance.Color(ImageEnhance.Brightness(im).enhance(1.04)).enhance(1.08)
im = im.resize((W, round(im.height * W / im.width)))          # 1080 x 988
ph = 760; y0 = 30                                               # tiene ghirlanda e vetrina
c = Image.new("RGB", (W, H), WHITE_BG); d = ImageDraw.Draw(c)
for j, y in enumerate(range(ph + 32, H + 64, 64)):
    off = 32 if j % 2 else 0
    for x in range(-64, W + 64, 64): d.ellipse((x + off - 5, y - 5, x + off + 5, y + 5), fill=MINT)
c.paste(im.crop((0, y0, W, y0 + ph)), (0, 0))
d.rectangle((0, ph, W, ph + 8), fill=GREEN2)
d.rounded_rectangle((70, ph - 70, W - 70, H - 40), 50, fill=WHITE, outline=GREEN2, width=6)
lg = _lg.resize((170, 170)); c.paste(lg, ((W - 170) // 2, ph - 50))
d.text((W // 2, ph + 125), "Buon Natale!", font=ds(130), fill=GREEN2, anchor="ma")
d.text((W // 2, ph + 290), "e un sereno anno nuovo", font=pf(700, 52), fill=GREEN, anchor="ma")
d.text((W // 2, ph + 370), "Grazie per averci scelto anche quest'anno", font=it(600, 36), fill=GREEN, anchor="ma")
t = "Erboristeria Ape Cosmetica · Olbia · dal 1980"; f = it(700, 32); w = d.textlength(t, font=f) + 70
d.rounded_rectangle((W / 2 - w / 2, ph + 440, W / 2 + w / 2, ph + 504), 32, fill=GREEN2)
d.text((W // 2, ph + 472), t, font=f, fill=WHITE, anchor="mm")
c.save("../campagne/2026-12-auguri/Auguri_Natale.jpg", quality=93)

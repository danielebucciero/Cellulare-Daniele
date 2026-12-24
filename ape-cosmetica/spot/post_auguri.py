"""Post 4:5 auguri di Natale (24/12): sfondo rosso, senza foto."""
import sys, math, random; sys.argv=[sys.argv[0]]
from PIL import Image, ImageDraw, ImageFilter
from reel_corto import pf, it, ds, _lg
W, H = 1080, 1350
RED, RED2, CREAM, GOLD = (150, 22, 32), (172, 38, 46), (255, 246, 232), (226, 186, 110)
# sfondo rosso con sfumatura radiale
c = Image.new("RGB", (W, H), RED); px = c.load()
for y in range(H):
    for x in range(0, W):
        r = math.hypot(x - W / 2, y - H * 0.42) / 900
        k = max(0, 1 - r)
        px[x, y] = tuple(int(a + (b - a) * k) for a, b in zip((120, 12, 22), RED2))
d = ImageDraw.Draw(c)
# fiocchi/stelline dorate leggere
random.seed(7)
def stella(x, y, s, col):
    d.line((x - s, y, x + s, y), fill=col, width=3); d.line((x, y - s, x, y + s), fill=col, width=3)
    t = s * 0.6; d.line((x - t, y - t, x + t, y + t), fill=col, width=2); d.line((x - t, y + t, x + t, y - t), fill=col, width=2)
for _ in range(38):
    x, y = random.randint(40, W - 40), random.randint(40, H - 40)
    if 120 < x < W - 120 and 90 < y < H - 90: continue
    stella(x, y, random.choice([8, 10, 14]), (200, 120, 110))
# cornice dorata doppia
d.rounded_rectangle((40, 40, W - 40, H - 40), 40, outline=GOLD, width=4)
d.rounded_rectangle((56, 56, W - 56, H - 56), 30, outline=GOLD, width=1)
# logo in cerchio bianco
m = Image.new("L", (350, 350), 0); ImageDraw.Draw(m).ellipse((0, 0, 349, 349), fill=255)
circ = Image.new("RGB", (350, 350), (255, 255, 255)); circ.paste(_lg.resize((316, 316)), (17, 17))
d.ellipse((W / 2 - 184, 101, W / 2 + 184, 469), fill=GOLD)
c.paste(circ, ((W - 350) // 2, 110), m); d = ImageDraw.Draw(c)
d.text((W // 2, 510), "Buon Natale!", font=ds(170), fill=CREAM, anchor="ma")
d.line((W / 2 - 170, 735, W / 2 + 170, 735), fill=GOLD, width=3); stella(W / 2, 735, 16, GOLD)
d.text((W // 2, 790), "Riapriamo lunedì 28 dicembre", font=pf(700, 58), fill=CREAM, anchor="ma")
d.text((W // 2, 905), "Grazie per averci scelto", font=it(600, 40), fill=CREAM, anchor="ma")
d.text((W // 2, 958), "anche quest'anno", font=it(600, 40), fill=CREAM, anchor="ma")
t = "Erboristeria Ape Cosmetica · Olbia · dal 1980"; f = it(700, 34); w = d.textlength(t, font=f) + 80
d.rounded_rectangle((W / 2 - w / 2, 1090, W / 2 + w / 2, 1160), 35, fill=CREAM)
d.text((W // 2, 1125), t, font=f, fill=RED, anchor="mm")
d.text((W // 2, 1205), "Viale Aldo Moro 215  ·  Corso Umberto 153", font=it(600, 32), fill=GOLD, anchor="ma")
c.save("../campagne/2026-12-auguri/Auguri_Natale.jpg", quality=94)

"""Post 4:5 auguri di buon anno (31/12/2026): verde scuro e oro, firma dello staff."""
import sys, math, random; sys.argv=[sys.argv[0]]
from PIL import Image, ImageDraw, ImageFilter
from reel_corto import pf, it, ds, _lg
W, H = 1080, 1350
DARK, MID, CREAM, GOLD, GOLD2 = (14, 52, 38), (34, 88, 62), (255, 246, 232), (226, 186, 110), (246, 214, 150)
c = Image.new("RGB", (W, H)); px = c.load()
for y in range(H):
    for x in range(W):
        k = max(0, 1 - math.hypot(x - W / 2, y - H * 0.4) / 950)
        px[x, y] = tuple(int(a + (b - a) * k) for a, b in zip(DARK, MID))
glow = Image.new("RGB", (W, H)); g = ImageDraw.Draw(glow)
random.seed(5)
def fuoco(cx, cy, r, col, n=22):
    for k in range(n):
        a = 2 * math.pi * k / n
        for t in (0.35, 0.55, 0.75, 0.92):
            x, y = cx + r * t * math.cos(a), cy + r * t * math.sin(a); s = 3 + 3 * t
            g.ellipse((x - s, y - s, x + s, y + s), fill=col)
fuoco(190, 210, 150, GOLD); fuoco(900, 170, 120, GOLD2); fuoco(975, 1250, 58, GOLD, 16); fuoco(105, 1250, 55, GOLD2, 14)
for _ in range(70):
    x, y, r = random.randint(60, W - 60), random.randint(60, H - 60), random.choice([2, 2, 3])
    if 90 < x < W - 90 and 400 < y < H - 90: continue
    g.ellipse((x - r, y - r, x + r, y + r), fill=GOLD2)
c = Image.blend(c, Image.composite(glow, c, glow.convert("L").point(lambda v: 255 if v else 0)), 0.9)
c.paste(Image.blend(c, glow.filter(ImageFilter.GaussianBlur(8)), 0.0), (0, 0))
d = ImageDraw.Draw(c)
d.rounded_rectangle((40, 40, W - 40, H - 40), 40, outline=GOLD, width=4)
d.rounded_rectangle((56, 56, W - 56, H - 56), 30, outline=GOLD, width=1)
m = Image.new("L", (250, 250), 0); ImageDraw.Draw(m).ellipse((0, 0, 249, 249), fill=255)
circ = Image.new("RGB", (250, 250), (255, 255, 255)); circ.paste(_lg.resize((224, 224)), (13, 13))
d.ellipse((W / 2 - 133, 122, W / 2 + 133, 388), fill=GOLD); c.paste(circ, ((W - 250) // 2, 130), m); d = ImageDraw.Draw(c)
d.text((W // 2, 420), "Buon 2027!", font=ds(170), fill=GOLD2, anchor="ma")
d.text((W // 2, 612), "Che sia un anno sereno, in salute", font=pf(700, 50), fill=GOLD2, anchor="ma")
d.text((W // 2, 670), "e pieno di cose belle!", font=pf(700, 50), fill=GOLD2, anchor="ma")
d.line((W / 2 - 170, 912, W / 2 + 170, 912), fill=GOLD, width=3)
d.text((W // 2, 928), "Grazie per averci scelto", font=pf(700, 50), fill=CREAM, anchor="ma")
d.text((W // 2, 985), "in questo 2026", font=pf(700, 50), fill=CREAM, anchor="ma")
d.text((W // 2, 1065), "Vi aspettiamo nel nuovo anno con lo stesso sorriso", font=it(600, 34), fill=CREAM, anchor="ma")
d.text((W // 2, 745), "Rosanna, Milli, Maria Grazia", font=ds(64), fill=GOLD2, anchor="ma")
d.text((W // 2, 815), "e Roberto", font=ds(64), fill=GOLD2, anchor="ma")
t = "Erboristeria Ape Cosmetica · Olbia · dal 1980"; f = it(700, 32); w = d.textlength(t, font=f) + 80
d.rounded_rectangle((W / 2 - w / 2, 1130, W / 2 + w / 2, 1196), 34, fill=CREAM)
d.text((W // 2, 1163), t, font=f, fill=DARK, anchor="mm")
d.text((W // 2, 1222), "Viale Aldo Moro 215  ·  Corso Umberto 153", font=it(600, 30), fill=GOLD, anchor="ma")
c.save("../campagne/2026-12-buon-anno/Buon_Anno_2027.jpg", quality=94)

"""Reel 9:16 auguri di buon anno 2027: fuochi d'artificio dorati e testi che compaiono in sequenza."""
import sys, math, random, subprocess
from PIL import Image, ImageDraw, ImageFilter
sys.argv = sys.argv[:2] if len(sys.argv) > 1 else sys.argv
from reel_corto import pf, it, ds, _lg
OUT = sys.argv[1] if len(sys.argv) > 1 else "buon_anno.mp4"
W, H, FPS, DUR = 1080, 1920, 30, 10.0
DARK, MID, CREAM, GOLD, GOLD2 = (14, 52, 38), (34, 88, 62), (255, 246, 232), (226, 186, 110), (246, 214, 150)
bg = Image.new("RGB", (W, H)); px = bg.load()
for y in range(H):
    for x in range(W):
        k = max(0, 1 - math.hypot(x - W / 2, y - H * 0.42) / 1200)
        px[x, y] = tuple(int(a + (b - a) * k) for a, b in zip(DARK, MID))
d = ImageDraw.Draw(bg)
d.rounded_rectangle((40, 40, W - 40, H - 40), 44, outline=GOLD, width=4)
d.rounded_rectangle((56, 56, W - 56, H - 56), 34, outline=GOLD, width=1)
def layer(fn):
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); fn(ImageDraw.Draw(L), L); return L
def logo(d, L):
    m = Image.new("L", (500, 500), 0); ImageDraw.Draw(m).ellipse((0, 0, 499, 499), fill=255)
    c = Image.new("RGBA", (500, 500), (255, 255, 255, 255)); c.paste(_lg.resize((454, 454)), (23, 23))
    d.ellipse((W / 2 - 262, 228, W / 2 + 262, 752), fill=GOLD); L.paste(c, ((W - 500) // 2, 240), m)
def t_anno(d, L): d.text((W // 2, 790), "Buon 2027!", font=ds(120), fill=GOLD2, anchor="ma")
def t_aug(d, L):
    d.text((W // 2, 965), "Che sia un anno sereno, in salute", font=pf(700, 52), fill=GOLD2, anchor="ma")
    d.text((W // 2, 1027), "e pieno di cose belle!", font=pf(700, 52), fill=GOLD2, anchor="ma")
def t_nomi(d, L):
    d.text((W // 2, 1125), "Rosanna, Milli, Maria Grazia", font=ds(70), fill=CREAM, anchor="ma")
    d.text((W // 2, 1200), "e Roberto", font=ds(70), fill=CREAM, anchor="ma")
def t_grazie(d, L):
    d.line((W / 2 - 180, 1310, W / 2 + 180, 1310), fill=GOLD, width=3)
    d.text((W // 2, 1335), "Grazie per averci scelto", font=pf(700, 50), fill=CREAM, anchor="ma")
    d.text((W // 2, 1395), "in questo 2026", font=pf(700, 50), fill=CREAM, anchor="ma")
def t_fine(d, L):
    t = "Erboristeria Ape Cosmetica · Olbia · dal 1980"; f = it(700, 34); w = d.textlength(t, font=f) + 80
    d.rounded_rectangle((W / 2 - w / 2, 1520, W / 2 + w / 2, 1592), 36, fill=CREAM)
    d.text((W // 2, 1556), t, font=f, fill=DARK, anchor="mm")
    d.text((W // 2, 1630), "Viale Aldo Moro 215  ·  Corso Umberto 153", font=it(600, 34), fill=GOLD, anchor="ma")
ELEM = [(layer(logo), 0.2), (layer(t_anno), 1.0), (layer(t_aug), 2.0), (layer(t_nomi), 3.1), (layer(t_grazie), 4.2), (layer(t_fine), 5.3)]
random.seed(9)
BURST = []   # (t0, cx, cy, raggio, colore, n)
for t0 in [0.0, 0.5, 1.3, 2.1, 2.9, 3.8, 4.6, 5.5, 6.4, 7.2, 8.0, 8.8]:
    side = random.choice([(random.randint(140, 330), random.randint(150, 420)), (random.randint(750, 940), random.randint(150, 420)),
                          (random.randint(120, 260), random.randint(1700, 1800)), (random.randint(820, 960), random.randint(1700, 1800))])
    BURST.append((t0, side[0], side[1], random.randint(110, 170), random.choice([GOLD, GOLD2, (255, 236, 200)]), random.randint(18, 26)))
STARS = [(random.randint(70, W - 70), random.randint(70, H - 70), random.random() * 6.28) for _ in range(60)]
from PIL import ImageOps
INTRO_OFF = True
INTRO = ["2026-12-corso-umberto/vetrina.jpg", "2026-12-corso-umberto/interno-giorno.jpg", "2026-12-confezioni-22/cocco-lontano.jpg",
         "2026-12-corso-umberto/novita-erbolario.jpg", "2026-11-angolo-tisane/angolo-tisane.jpg"]
T_IMG, XF = 1.05, 0.25
def cover(path):
    im = ImageOps.exif_transpose(Image.open("foto/" + path)).convert("RGB")
    sc = max(W / im.width, H / im.height) * 1.08; im = im.resize((round(im.width * sc), round(im.height * sc)), Image.LANCZOS)
    return im
INTRO_IMG = [cover(p) for p in INTRO]
def card():
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((150, 150, W - 150, 330), 36, fill=(255, 255, 255, 240), outline=MID, width=5)
    d.text((W // 2, 205), "Un anno insieme a voi", font=pf(700, 62), fill=DARK, anchor="mm")
    d.text((W // 2, 280), "grazie di cuore!", font=it(700, 40), fill=MID, anchor="mm")
    return L
CARD = card()
def intro_frame(t):
    k = min(len(INTRO_IMG) - 1, int(t / T_IMG)); u = (t - k * T_IMG) / T_IMG
    def view(im, u):
        z = 1 + 0.06 * u; cw, ch = W / z * 1.0, H / z * 1.0
        cx, cy = im.width / 2, im.height / 2
        return im.crop((int(cx - cw / 2), int(cy - ch / 2), int(cx + cw / 2), int(cy + ch / 2))).resize((W, H), Image.BILINEAR)
    fr = view(INTRO_IMG[k], u)
    if k + 1 < len(INTRO_IMG) and u > 1 - XF / T_IMG:
        a = (u - (1 - XF / T_IMG)) / (XF / T_IMG); fr = Image.blend(fr, view(INTRO_IMG[k + 1], 0), a)
    fr = fr.convert("RGBA"); a = min(1, t / 0.4)
    C = CARD.copy(); C.putalpha(CARD.getchannel("A").point(lambda v: int(v * a))); fr.alpha_composite(C)
    return fr.convert("RGB")
T_INTRO = 0 if INTRO_OFF else T_IMG * len(INTRO_IMG)
last_intro = None
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                       "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for i in range(int(T_INTRO * FPS)):
    fr_i = intro_frame(i / FPS)
    if i / FPS > T_INTRO - 0.35: last_intro = fr_i
    ff.stdin.write(fr_i.tobytes())
for i in range(int(DUR * FPS)):
    t = i / FPS
    fx = Image.new("RGB", (W, H)); g = ImageDraw.Draw(fx)
    for (x, y, ph) in STARS:
        if 140 < x < W - 140 and 200 < y < H - 200: continue
        a = 0.5 + 0.5 * math.sin(t * 3 + ph); r = 2 + a * 1.5
        g.ellipse((x - r, y - r, x + r, y + r), fill=tuple(int(c * a) for c in GOLD2))
    for (t0, cx, cy, R, col, n) in BURST:
        u = (t - t0) / 1.6
        if not 0 <= u <= 1: continue
        e = 1 - (1 - u) ** 3; fade = 1 - u ** 2
        for k in range(n):
            ang = 2 * math.pi * k / n
            for q in (0.55, 0.8, 1.0):
                rr = R * e * q; x, y = cx + rr * math.cos(ang), cy + rr * math.sin(ang) + 40 * u * u; s = 2 + 3 * q * fade
                g.ellipse((x - s, y - s, x + s, y + s), fill=tuple(int(c * fade) for c in col))
    fr = ImageChops_add = None
    from PIL import ImageChops
    fr = ImageChops.add(ImageChops.add(bg, fx), fx.filter(ImageFilter.GaussianBlur(10)))
    fr = fr.convert("RGBA")
    for L, t0 in ELEM:
        a = min(1, max(0, (t - t0) / 0.6))
        if a <= 0: continue
        if a < 1:
            La = L.copy(); La.putalpha(L.getchannel("A").point(lambda v, a=a: int(v * a)))
            dy = int(30 * (1 - a) ** 2); fr.alpha_composite(La, (0, dy))
        else: fr.alpha_composite(L)
    out = fr.convert("RGB")
    if last_intro is not None and t < 0.4: out = Image.blend(last_intro, out, t / 0.4)
    ff.stdin.write(out.tobytes())
ff.stdin.close(); ff.wait(); print("ok", OUT)

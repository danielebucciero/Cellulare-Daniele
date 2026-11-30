"""Reel verticale (1080x1920) di chiusura del Black Friday, solo grafica (senza prodotti).

Uso:  python3 reel_ultimo_giorno.py <uscita.mp4> ["testo data"]   (Pillow + ffmpeg). Salva anche <uscita>_copertina.jpg.
Le scritte principali sono visibili dal primo fotogramma (copertina automatica di Instagram).
"""
import math, os, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, DUR = 1080, 1920, 30, 11.0
BASE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(BASE, "font") + os.sep
OUT = sys.argv[1] if len(sys.argv) > 1 else "reel_ultimo_giorno.mp4"
DATA = sys.argv[2] if len(sys.argv) > 2 else "martedì 1 dicembre"

def pf(w, s): return ImageFont.truetype(FONT + "playfair-display-latin-%d-normal.woff" % w, s)
def ds(s): return ImageFont.truetype(FONT + "dancing-script-latin-700-normal.woff", s)
def it(w, s): return ImageFont.truetype(FONT + "inter-latin-%d-normal.woff" % w, s)
GREEN, GDOT, CREAM, LIGHT, YELLOW, RED, WHITE = (38, 70, 52), (52, 88, 64), (247, 241, 230), (214, 236, 196), (255, 210, 120), (196, 38, 38), (255, 255, 255)

def clamp(t): return max(0.0, min(1.0, t))
def ease(t): t = clamp(t); return 1 - (1 - t) ** 3

bg = Image.new("RGB", (W, H), GREEN); d = ImageDraw.Draw(bg)
for j, y in enumerate(range(-64, H + 64, 64)):
    off = 32 if j % 2 else 0
    for x in range(-64, W + 64, 64): d.ellipse((x + off - 6, y - 6, x + off + 6, y + 6), fill=GDOT)
BG = bg.convert("RGBA")
lg = Image.open(os.path.join(BASE, "logo.png")).convert("RGB").resize((240, 240))
LOGO = Image.new("RGBA", (264, 264), (0, 0, 0, 0))
ImageDraw.Draw(LOGO).rounded_rectangle((0, 0, 263, 263), 32, fill=WHITE + (255,)); LOGO.paste(lg, (12, 12))

def ctext(d, y, t, f, fill, anchor="ma"): d.text((W // 2, y), t, font=f, fill=fill, anchor=anchor)

# scritte fisse (presenti già dal primo fotogramma)
FIX = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(FIX)
ctext(d, 360, "Erboristeria Ape Cosmetica", it(700, 38), CREAM + (255,))
ctext(d, 440, "BLACK FRIDAY", pf(900, 120), WHITE + (255,))
ctext(d, 870, DATA, pf(700, 60), YELLOW + (255,))
ctext(d, 1010, "L'Erbolario sconti fino al -50%", pf(800, 58), WHITE + (255,))
ctext(d, 1090, "tanti altri prodotti in sconto", pf(700, 52), LIGHT + (255,))
ctext(d, 1165, "confezioni regalo fino al -30%", pf(800, 58), WHITE + (255,))
ctext(d, 1270, "fino a esaurimento scorte", it(500, 34), LIGHT + (255,))
ctext(d, 1400, "Ti aspettiamo!", ds(96), LIGHT + (255,))
ctext(d, 1530, "Viale Aldo Moro 215", pf(600, 54), WHITE + (255,))
ctext(d, 1602, "Corso Umberto 153", pf(600, 54), WHITE + (255,))
ctext(d, 1680, "Olbia  ·  9.00–13.15  ·  15.30–19.30", it(600, 34), CREAM + (255,))

random.seed(3)
SPARK = [(random.uniform(40, W - 40), random.uniform(-H, 0), random.uniform(2.5, 6), random.uniform(120, 260)) for _ in range(70)]

def pill(t):
    """Bollino rosso "Domani è l'ultimo giorno!" che pulsa."""
    s = 1.0 + 0.045 * math.sin(t * 2 * math.pi * 1.1)
    w, h = int(900 * s), int(150 * s)
    P = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); p = ImageDraw.Draw(P)
    p.rounded_rectangle((20, 20, 20 + w, 20 + h), h // 2, fill=RED + (255,))
    p.text((20 + w // 2, 20 + h // 2), "Domani è l'ultimo giorno!", font=pf(900, int(66 * s)), fill=WHITE + (255,), anchor="mm")
    return P

def frame(t):
    fr = BG.copy()
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for x, y0, r, v in SPARK:   # coriandoli dorati che scendono
        y = (y0 + v * t) % (H + 40) - 20
        a = int(160 + 60 * math.sin(t * 3 + x))
        d.ellipse((x - r, y - r, x + r, y + r), fill=YELLOW + (a,))
    fr.alpha_composite(L)
    fr.alpha_composite(LOGO, ((W - 264) // 2, 70))
    fr.alpha_composite(FIX)
    P = pill(t); fr.alpha_composite(P, ((W - P.size[0]) // 2, 660 - P.size[1] // 2 + 20))
    if t > DUR - 0.6:   # dissolvenza finale
        fr = Image.blend(fr.convert("RGB"), Image.new("RGB", (W, H), GREEN), ease((t - (DUR - 0.6)) / 0.6) * 0.0).convert("RGBA")
    return fr.convert("RGB")

frame(0.0).save(OUT.replace(".mp4", "_copertina.jpg"), quality=92)
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                       "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                       "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for n in range(int(DUR * FPS)): ff.stdin.write(frame(n / FPS).tobytes())
ff.stdin.close(); ff.wait()
print("durata", DUR, "s")

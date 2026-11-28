"""Reel verticale (1080x1920) "La tazza giusta per le tue tisane": tisaniere Neavita Rituali Botanici, prezzo pieno.

Uso:  python3 reel_tazze.py <uscita.mp4>   (Pillow + ffmpeg). Salva anche <uscita>_copertina.jpg.
Musica: MUSICA_STILE=allegro python3 musica_natale.py --monta <video> <video_con_musica>.
Niente sconti (dopo il 28/11): solo il prezzo normale. Chiusura con l'invito in negozio e la confezione su misura.
"""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance

W, H, FPS = 1080, 1920, 30
BASE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(BASE, "font") + os.sep
FD = os.path.join(BASE, "foto", "2026-11-tazze-neavita") + os.sep
OUT = sys.argv[1] if len(sys.argv) > 1 else "reel_tazze.mp4"
PREZZO = "26,00 €"
SCENE = [  # foto, etichetta, titolo, sottotitolo
    ("magenta-fiori.jpg", "RITUALI BOTANICI", "Magenta", "anemone blu, lavanda e fiori di tiglio"),
    ("ottanio-fiori.jpg", "RITUALI BOTANICI", "Ottanio", "orchidee, margherite e tulipano"),
    ("arancione-fiori.jpg", "RITUALI BOTANICI", "Arancione", "cosmea, ibisco e fiori di mimosa"),
    ("ottanio-filtro.jpg", "DENTRO LA TAZZA", "Filtro in acciaio", "e coperchio in ceramica: per tisane sfuse e in foglia"),
]

def pf(w, s): return ImageFont.truetype(FONT + "playfair-display-latin-%d-normal.woff" % w, s)
def ds(s): return ImageFont.truetype(FONT + "dancing-script-latin-700-normal.woff", s)
def it(w, s): return ImageFont.truetype(FONT + "inter-latin-%d-normal.woff" % w, s)
CREAM, DOT = (247, 241, 230), (214, 196, 168)
GREEN, GREEN2, GDOT = (38, 70, 52), (62, 104, 74), (52, 88, 64)
GREY, LIGHT, YELLOW = (120, 112, 100), (214, 236, 196), (255, 210, 120)
WHITE = (255, 255, 255)

def clamp(t): return max(0.0, min(1.0, t))
def ease(t): t = clamp(t); return 1 - (1 - t) ** 3
def dots(color, dot, step=64, r=6):
    im = Image.new("RGB", (W, H), color); d = ImageDraw.Draw(im)
    for j, y in enumerate(range(-step, H + step, step)):
        off = step // 2 if j % 2 else 0
        for x in range(-step, W + step, step):
            d.ellipse((x + off - r, y - r, x + off + r, y + r), fill=dot)
    return im.convert("RGBA")
def ctext(d, y, t, f, fill, anchor="ma"): d.text((W // 2, y), t, font=f, fill=fill, anchor=anchor)
def A(c, a): return c + (int(255 * clamp(a)),)
def fade(l, a):
    if a >= 1: return l
    l = l.copy(); l.putalpha(l.getchannel("A").point(lambda v: int(v * clamp(a)))); return l
def rmask(w, h, r):
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255); return m
def shadow(w, h, r, blur=28):
    p = blur * 3; s = Image.new("RGBA", (w + 2 * p, h + 2 * p), (0, 0, 0, 0))
    ImageDraw.Draw(s).rounded_rectangle((p, p + 14, p + w, p + h + 14), r, fill=(40, 30, 20, 110))
    return s.filter(ImageFilter.GaussianBlur(blur)), p

BG_C, BG_G = dots(CREAM, DOT), dots(GREEN, GDOT)
def header(dark):
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    ctext(d, 98, "Erboristeria", ds(76), LIGHT if dark else GREEN)
    ctext(d, 192, "APE COSMETICA  ·  OLBIA", it(700, 36), CREAM if dark else GREEN2)
    return L
HEAD_C, HEAD_G = header(False), header(True)

CW, CH = 780, 1040; CX, CY = (W - CW) // 2, 280; RAD = 34
SH, SHP = shadow(CW, CH, RAD); MASK = rmask(CW, CH, RAD)
TXT_Y = CY + CH + 40
# inquadratura stretta (x0, y0, x1, y1 in proporzione 3:4): la tazza è più grande e si tagliano via il bordo
# rovinato della mensola e il ripiano sotto; resta solo il piano chiaro su cui è posata.
TAGLI = {"magenta-scaffale.jpg": (160, 287, 1310, 1820), "ottanio-scaffale.jpg": (175, 303, 1275, 1770),
         "arancione-scaffale.jpg": (205, 77, 1385, 1650), "ottanio-filtro.jpg": (150, 0, 1462, 1750),
         "magenta-dall-alto.jpg": (205, 243, 1455, 1910), "ottanio-dall-alto.jpg": (100, 393, 1200, 1860),
         # foto del 28/11 con le tazze posate sul cartoncino a fiori
         "magenta-fiori.jpg": (94, 250, 1418, 2016), "ottanio-fiori.jpg": (94, 250, 1418, 2016),
         "arancione-fiori.jpg": (94, 250, 1418, 2016)}

def foto(n):
    im = ImageEnhance.Brightness(ImageOps.exif_transpose(Image.open(FD + n)).convert("RGB")).enhance(1.05)
    if n in TAGLI: im = ImageEnhance.Color(im.crop(TAGLI[n])).enhance(1.08)
    r = CW / CH; w, h = im.size
    if w / h > r: nw = int(h * r); im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
    else: nh = int(w / r); im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
    return im.resize((int(CW * 1.08), int(CH * 1.08)), Image.LANCZOS)
def zoom(im, k):
    z = 1.08 - 0.08 * k; iw, ih = im.size; cw, ch = CW * 1.08 / z, CH * 1.08 / z
    return im.crop((int((iw - cw) / 2), int((ih - ch) / 2), int((iw + cw) / 2), int((ih + ch) / 2))).resize((CW, CH), Image.BILINEAR)
def card(fr, img, x=CX, y=CY, w=CW, h=CH):
    s, p = shadow(w, h, RAD); fr.alpha_composite(s, (x - p, y - p)); fr.paste(img, (x, y), rmask(w, h, RAD))
    ImageDraw.Draw(fr).rounded_rectangle((x, y, x + w, y + h), RAD, outline=WHITE, width=8)

IMGS = [foto(s[0]) for s in SCENE]
DUO = [foto("magenta-fiori.jpg"), foto("ottanio-fiori.jpg"), foto("arancione-fiori.jpg")]

def testo(lab, tit, sub):
    L = Image.new("RGBA", (W, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    ctext(d, 0, lab, it(700, 30), GREEN2); ctext(d, 46, tit, pf(700, 84), GREEN); ctext(d, 160, sub, it(400, 32), GREY)
    return L
TXT = [testo(*s[1:]) for s in SCENE]

def render_intro(t, dur):   # scritte visibili dal primo fotogramma (copertina automatica)
    fr = BG_G.copy(); fr.alpha_composite(HEAD_G)
    w2, h2 = 300, 400; k = clamp(t / dur)
    for i, im in enumerate(DUO):
        x = 60 + i * 330; y = 330 + (40 if i == 1 else 0)
        card(fr, zoom(im, k).resize((w2, h2), Image.BILINEAR), x, y, w2, h2)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    ctext(d, 900, "Un'idea regalo", ds(110), LIGHT + (255,))
    ctext(d, 1090, "La tazza giusta", pf(900, 100), WHITE + (255,))
    ctext(d, 1210, "per le tue tisane", pf(900, 100), YELLOW + (255,))
    ctext(d, 1380, "tisaniere Neavita con filtro e coperchio", it(500, 40), CREAM + (255,))
    fr.alpha_composite(L); return fr.convert("RGB")

def render_scena(i, t, dur):
    fr = BG_C.copy(); fr.alpha_composite(HEAD_C); card(fr, zoom(IMGS[i], clamp(t / dur)))
    e = ease((t - 0.3) / 0.5) * clamp((dur - XF - t) / 0.25)
    if e > 0: fr.alpha_composite(fade(TXT[i], e), (0, int(TXT_Y + (1 - ease((t - 0.3) / 0.5)) * 40)))
    return fr.convert("RGB")

def render_prezzo(t, dur):
    fr = BG_G.copy(); fr.alpha_composite(HEAD_G); k = clamp(t / dur)
    w2, h2 = 300, 400
    for i, im in enumerate(DUO): card(fr, zoom(im, 1 - k).resize((w2, h2), Image.BILINEAR), 60 + i * 330, 330, w2, h2)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    a = [ease((t - 0.2 - j * 0.3) / 0.5) for j in range(3)]
    ctext(d, 900 + (1 - a[0]) * 30, "Neavita · Rituali Botanici", it(700, 34), A(LIGHT, a[0]))
    ctext(d, 950 + (1 - a[0]) * 30, "Herbal Infuser · 400 ml", pf(700, 64), A(WHITE, a[0]))
    y = 1090 + (1 - a[1]) * 30
    d.rounded_rectangle((300, y, W - 300, y + 140), 70, fill=A(YELLOW, a[1]))
    ctext(d, y + 70, PREZZO, pf(900, 84), A(GREEN, a[1]), anchor="mm")
    ctext(d, 1290 + (1 - a[2]) * 30, "con la sua scatola regalo", it(500, 40), A(CREAM, a[2]))
    fr.alpha_composite(L); return fr.convert("RGB")

_lg = Image.open(os.path.join(BASE, "logo.png")).convert("RGB").resize((380, 380), Image.LANCZOS)
LOGO = Image.new("RGBA", (420, 420), (0, 0, 0, 0))
ImageDraw.Draw(LOGO).rounded_rectangle((0, 0, 419, 419), 48, fill=WHITE + (255,)); LOGO.paste(_lg, (20, 20))
def render_outro(t, dur):
    fr = BG_G.copy(); a = [ease((t - k * 0.22) / 0.5) for k in range(5)]
    if a[0] > 0: fr.alpha_composite(fade(LOGO, a[0]), ((W - 420) // 2, int(150 + (1 - a[0]) * 30)))
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    ctext(d, 600 + (1 - a[1]) * 30, "Vieni a sceglierla!", ds(110), A(LIGHT, a[1]))
    ctext(d, 780 + (1 - a[2]) * 30, "Abbinala alla tua tisana preferita:", it(500, 40), A(CREAM, a[2]))
    ctext(d, 834 + (1 - a[2]) * 30, "la confezione te la prepariamo noi", pf(700, 56), A(WHITE, a[2]))
    ctext(d, 920 + (1 - a[2]) * 30, "in negozio trovi tante altre fantasie", it(600, 36), A(YELLOW, a[2]))
    y = 1060 + (1 - a[3]) * 30
    ctext(d, y, "Viale Aldo Moro 215", pf(600, 56), A(WHITE, a[3]))
    ctext(d, y + 72, "Corso Umberto 153", pf(600, 56), A(WHITE, a[3]))
    ctext(d, y + 152, "Olbia  ·  lun–sab  9.00–13.15  ·  15.30–19.30", it(500, 32), A(CREAM, a[3]))
    ctext(d, 1400 + (1 - a[4]) * 30, "apecosmetica.com", it(600, 38), A(LIGHT, a[4]))
    fr.alpha_composite(L); return fr.convert("RGB")

TIMELINE = [("intro", None, 3.0)] + [("scena", i, 2.6) for i in range(len(SCENE))] + [("prezzo", None, 3.2), ("outro", None, 4.6)]
XF = 0.35
def frame(k, t):
    kind, i, dur = TIMELINE[k]
    if kind == "scena": return render_scena(i, t, dur)
    return {"intro": render_intro, "prezzo": render_prezzo, "outro": render_outro}[kind](t, dur)
starts, t0 = [], 0.0
for s in TIMELINE: starts.append(t0); t0 += s[2] - XF
TOTAL = t0 + XF
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                       "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                       "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
render_intro(0.0, TIMELINE[0][2]).save(OUT.replace(".mp4", "_copertina.jpg"), quality=92)
for n in range(int(TOTAL * FPS)):
    t = n / FPS
    act = [k for k in range(len(TIMELINE)) if starts[k] <= t < starts[k] + TIMELINE[k][2]]
    if len(act) == 1: img = frame(act[0], t - starts[act[0]])
    else:
        a, b = act[0], act[-1]
        img = Image.blend(frame(a, t - starts[a]), frame(b, t - starts[b]), ease((t - starts[b]) / XF))
    ff.stdin.write(img.tobytes())
ff.stdin.close(); ff.wait()
print("durata", round(TOTAL, 2), "s")

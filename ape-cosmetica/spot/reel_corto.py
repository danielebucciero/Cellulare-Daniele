"""Reel CORTO (circa 11 s) a schermo intero, pensato per trattenere nei primi secondi (analisi del 02/12/2026).

Foto a tutto schermo con zoom; nel primo fotogramma si vedono già il prodotto e una frase forte, con tagli rapidi
e un finale breve. Uso:  python3 reel_corto.py <nome> <uscita.mp4>   (Pillow + ffmpeg). Salva anche la copertina.
Musica: MUSICA_STILE=festa python3 musica_natale.py --monta <video> <video_con_musica>.
"""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance

W, H, FPS = 1080, 1920, 30
BASE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(BASE, "font") + os.sep
def F(d, n): return os.path.join(BASE, "foto", d, n)

# scene: (foto, testo grande, testo piccolo, durata, fuoco verticale 0..1 per il ritaglio 9:16)
REEL = {
    "confezione-tisane": [
        (F("2026-11-confezione-tisane", "confezione-finita.jpg"), "Un regalo che scalda", "confezione regalo · 23,50 €", 2.2, 0.55),
        (F("2026-11-confezione-tisane", "tisaniera.jpg"), "Scegli la tazza…", "", 1.3, 0.55),
        (F("2026-11-confezione-tisane", "infuso-fiocchi-di-neve.jpg"), "…la tisana…", "", 1.3, 0.45),
        (F("2026-11-confezione-tisane", "miele-millefiori.jpg"), "…il miele", "", 1.3, 0.45),
        (F("2026-11-confezione-tisane", "confezione-finita.jpg"), "e noi la confezioniamo!", "pronta da regalare", 2.0, 0.55),
    ],
    "dattero": [   # 05/12, prezzo pieno (niente sconti dopo il Black Friday)
        (F("2026-11-confezione-dattero", "confezione-finita.jpg"), "Un regalo profumato", "L'Erbolario · 57,50 €", 2.2, 0.5),
        (F("2026-11-confezione-dattero", "bagnoschiuma.jpg"), "Bagnoschiuma…", "", 1.3, 0.5),
        (F("2026-11-confezione-dattero", "crema-corpo.jpg"), "…crema corpo…", "", 1.3, 0.5),
        (F("2026-11-confezione-dattero", "profumo.jpg"), "…e profumo", "Nettare di Dattero", 1.4, 0.5),
        (F("2026-11-confezione-dattero", "confezione-finita.jpg"), "Pronta da regalare", "la confezioniamo noi", 2.0, 0.5),
    ],
    "regali-tisane": [   # 06/12, prezzo pieno
        (F("2026-11-regali-tisane", "scatola-chiusa.jpg"), "Regali che scaldano", "tazze, tisane e miele", 2.2, (0, 0, 1512, 1850)),
        (F("2026-11-regali-tisane", "scaffale-teiere.jpg"), "Scegli la tazza…", "", 1.3, 0.5),
        (F("2026-11-regali-tisane", "infusi-frutta.jpg"), "…la tisana…", "", 1.3, 0.6),
        (F("2026-11-regali-tisane", "scatola-tazza-tisana.jpg"), "…e la confezioniamo noi", "", 1.5, 0.5),
        (F("2026-11-regali-tisane", "confezione-22.jpg"), "Un'altra idea", "tazza, miele e tè · 23,50 €", 2.0, 0.5),
    ],
}
FINE = 2.2   # finale con indirizzi

def pf(w, s): return ImageFont.truetype(FONT + "playfair-display-latin-%d-normal.woff" % w, s)
def ds(s): return ImageFont.truetype(FONT + "dancing-script-latin-700-normal.woff", s)
def it(w, s): return ImageFont.truetype(FONT + "inter-latin-%d-normal.woff" % w, s)
GREEN, CREAM, LIGHT, YELLOW, WHITE = (38, 70, 52), (247, 241, 230), (214, 236, 196), (255, 210, 120), (255, 255, 255)
def clamp(t): return max(0.0, min(1.0, t))
def ease(t): t = clamp(t); return 1 - (1 - t) ** 3

def full(path, focus):
    im = ImageEnhance.Color(ImageEnhance.Brightness(ImageOps.exif_transpose(Image.open(path)).convert("RGB")).enhance(1.06)).enhance(1.08)
    if isinstance(focus, tuple): im = im.crop(focus); focus = 0.5   # ritaglio esplicito (x0, y0, x1, y1)
    w, h = im.size; r = W / H
    if w / h > r: nw = int(h * r); im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
    else:
        nh = int(w / r); y = int((h - nh) * focus); im = im.crop((0, y, w, y + nh))
    return im.resize((int(W * 1.1), int(H * 1.1)), Image.LANCZOS)

def shade():
    g = Image.new("L", (1, H))
    for y in range(H):
        a = 0
        if y < 520: a = int(170 * (1 - y / 520))
        if y > H - 900: a = max(a, int(210 * (y - (H - 900)) / 900))
        g.putpixel((0, y), a)
    return Image.merge("RGBA", [Image.new("L", (W, H), 0)] * 3 + [g.resize((W, H))])
SHADE = shade()

def header(d):
    d.text((W // 2, 70), "Erboristeria Ape Cosmetica · Olbia", font=it(700, 34), fill=WHITE, anchor="ma")

def scene_frame(img, big, small, t, dur):
    z = 1.1 - 0.1 * clamp(t / dur); iw, ih = img.size; cw, ch = W * 1.1 / z, H * 1.1 / z
    fr = img.crop((int((iw - cw) / 2), int((ih - ch) / 2), int((iw + cw) / 2), int((ih + ch) / 2))).resize((W, H), Image.BILINEAR).convert("RGBA")
    fr.alpha_composite(SHADE)
    d = ImageDraw.Draw(fr); header(d)
    size = 104
    while d.textlength(big, font=pf(900, size)) > 980 and size > 60: size -= 4
    d.text((W // 2 + 3, H - 640 + 3), big, font=pf(900, size), fill=(0, 0, 0, 140), anchor="mm")
    d.text((W // 2, H - 640), big, font=pf(900, size), fill=WHITE, anchor="mm")
    if small:
        f = it(700, 46); w = d.textlength(small, font=f) + 80
        d.rounded_rectangle((W / 2 - w / 2, H - 540, W / 2 + w / 2, H - 450), 45, fill=YELLOW)
        d.text((W // 2, H - 495), small, font=f, fill=GREEN, anchor="mm")
    return fr.convert("RGB")

_lg = Image.open(os.path.join(BASE, "logo.png")).convert("RGB").resize((300, 300), Image.LANCZOS)
def end_frame(t):
    fr = Image.new("RGB", (W, H), GREEN); d = ImageDraw.Draw(fr)
    for j, y in enumerate(range(-64, H + 64, 64)):
        off = 32 if j % 2 else 0
        for x in range(-64, W + 64, 64): d.ellipse((x + off - 6, y - 6, x + off + 6, y + 6), fill=(52, 88, 64))
    box = Image.new("RGB", (330, 330), WHITE); box.paste(_lg, (15, 15))
    m = Image.new("L", (330, 330), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 329, 329), 40, fill=255)
    fr.paste(box, ((W - 330) // 2, 330), m)
    d.text((W // 2, 760), "Ti aspettiamo!", font=ds(120), fill=LIGHT, anchor="ma")
    d.text((W // 2, 960), "Viale Aldo Moro 215", font=pf(700, 66), fill=WHITE, anchor="ma")
    d.text((W // 2, 1045), "Corso Umberto 153", font=pf(700, 66), fill=WHITE, anchor="ma")
    d.text((W // 2, 1145), "Olbia", font=it(700, 44), fill=YELLOW, anchor="ma")
    return fr

# stile CHIARO (bianco e verde), chiesto dal titolare l'08/12/2026
WHITE_BG, GREEN2, MINT = (252, 252, 248), (62, 104, 74), (226, 240, 226)
def shade_chiaro():
    """Velo bianco leggero solo in alto, dietro l'intestazione (in basso niente velo: l'08/12 risultava troppo chiaro)."""
    g = Image.new("L", (1, H))
    for y in range(H):
        a = 0
        # 13/12: tolto anche il velo in alto ("sembra nebbia"); l'intestazione ha ora una sua etichetta bianca
        g.putpixel((0, y), a)
    return Image.merge("RGBA", [Image.new("L", (W, H), 255)] * 3 + [g.resize((W, H))])
SHADE_CHIARO = shade_chiaro()

def end_frame_chiaro(t):
    fr = Image.new("RGB", (W, H), WHITE_BG); d = ImageDraw.Draw(fr)
    for j, y in enumerate(range(-64, H + 64, 64)):
        off = 32 if j % 2 else 0
        for x in range(-64, W + 64, 64): d.ellipse((x + off - 6, y - 6, x + off + 6, y + 6), fill=MINT)
    d.rounded_rectangle((90, 260, W - 90, 1260), 60, fill=WHITE, outline=GREEN2, width=6)
    box = Image.new("RGB", (330, 330), WHITE); box.paste(_lg, (15, 15))
    fr.paste(box, ((W - 330) // 2, 300))
    d.text((W // 2, 680), "Ti aspettiamo!", font=ds(120), fill=GREEN2, anchor="ma")
    d.text((W // 2, 880), "Viale Aldo Moro 215", font=pf(700, 66), fill=GREEN, anchor="ma")
    d.text((W // 2, 965), "Corso Umberto 153", font=pf(700, 66), fill=GREEN, anchor="ma")
    f = it(700, 44); w = d.textlength("Olbia", font=f) + 100
    d.rounded_rectangle((W / 2 - w / 2, 1075, W / 2 + w / 2, 1155), 40, fill=GREEN2)
    d.text((W // 2, 1115), "Olbia", font=f, fill=WHITE, anchor="mm")
    return fr

def main(nome, out):
    scenes = [(full(p, fo), b, s, du) for p, b, s, du, fo in REEL[nome]]
    XF = 0.2
    tl = scenes + [None]; durs = [s[3] for s in scenes] + [FINE]
    starts, t0 = [], 0.0
    for du in durs: starts.append(t0); t0 += du - XF
    total = t0 + XF
    def fr(k, t): return end_frame(t) if tl[k] is None else scene_frame(tl[k][0], tl[k][1], tl[k][2], t, durs[k])
    fr(0, 0.0).save(out.replace(".mp4", "_copertina.jpg"), quality=92)
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out],
                          stdin=subprocess.PIPE)
    for n in range(int(total * FPS)):
        t = n / FPS
        act = [k for k in range(len(tl)) if starts[k] <= t < starts[k] + durs[k]]
        if len(act) == 1: img = fr(act[0], t - starts[act[0]])
        else:
            a, b = act[0], act[-1]
            img = Image.blend(fr(a, t - starts[a]), fr(b, t - starts[b]), ease((t - starts[b]) / XF))
        ff.stdin.write(img.tobytes())
    ff.stdin.close(); ff.wait()
    print("durata", round(total, 2), "s")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

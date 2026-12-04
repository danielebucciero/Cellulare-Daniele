"""Reel da VIDEO veri girati in negozio: spezzoni brevi, testo grande, finale con indirizzi (stile reel_corto.py).

Uso:  python3 reel_video.py <nome> <cartella_video> <uscita.mp4>   (Pillow + ffmpeg). Salva anche la copertina.
Musica: MUSICA_STILE=festa python3 musica_natale.py --monta <video> <video_con_musica>.
"""
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reel_corto import W, H, FPS, SHADE, header, pf, it, end_frame, ease, GREEN, YELLOW, WHITE, FINE

# spezzoni: (file, inizio s, durata s, testo grande, testo piccolo)
REEL = {
    "tazze-video": [   # 04/12: nessuna mano o dito visibile; tolto il cucchiaino dopo il versamento
        ("IMG_7033.mov", 0.0, 2.3, "Il regalo per chi ama le tisane", "tisaniere Neavita · 26,00 €"),
        ("IMG_7033.mov", 6.0, 1.6, "Il regalo per chi ama le tisane", "tisaniere Neavita · 26,00 €"),
        ("IMG_7032.mov", 3.4, 2.0, "Filtro in acciaio…", ""),
        ("IMG_7037.mov", 9.6, 1.6, "…la tua tisana preferita…", ""),
        ("IMG_7038.mov", 3.2, 1.3, "…la tua tisana preferita…", ""),
        ("IMG_7038.mov", 9.0, 1.4, "…e il coperchio!", ""),
        ("IMG_7042.mov", 0.3, 2.0, "Tanti colori e fantasie", ""),
        ("IMG_7041.mov", 1.0, 2.4, "Anche in confezione regalo", "la prepariamo noi"),
    ],
    "confezione-natale": [   # 04/12: video IMG_7080 senza mani + foto; prezzo da confermare
        ("FOTO:2026-12-confezione-natale/scaffale-neavita.jpg", 0, 2.0, "Scegli la tazza…", "tra tante fantasie Neavita"),
        ("FOTO:2026-12-confezione-natale/scaffale-tisane.jpg|0,560,1500,1560", 0, 1.8, "…e l'infuso che preferisci…", "infusi di frutta · 100 g 6,00 €"),
        ("IMG_7080.mov", 2.0, 1.6, "…noi prepariamo la confezione", ""),
        ("IMG_7080.mov", 8.5, 1.0, "…noi prepariamo la confezione", ""),
        ("IMG_7080.mov", 12.0, 0.9, "…noi prepariamo la confezione", ""),
        ("IMG_7080.mov", 13.5, 1.1, "…si chiude…", ""),
        ("IMG_7080.mov", 15.0, 1.6, "It's Christmas Time!", "la confezione la prepariamo noi"),
        ("FOTO:2026-12-confezione-natale/busta-nasoterapia.jpg", 0, 2.0, "Pronta da regalare", "ti aspettiamo in negozio"),
    ],
}

def testo(fr, big, small):
    d = ImageDraw.Draw(fr); header(d)
    size = 100
    while d.textlength(big, font=pf(900, size)) > 980 and size > 56: size -= 4
    d.text((W // 2 + 3, H - 640 + 3), big, font=pf(900, size), fill=(0, 0, 0, 150), anchor="mm")
    d.text((W // 2, H - 640), big, font=pf(900, size), fill=WHITE, anchor="mm")
    if small:
        f = it(700, 46); w = d.textlength(small, font=f) + 80
        d.rounded_rectangle((W / 2 - w / 2, H - 540, W / 2 + w / 2, H - 450), 45, fill=YELLOW)
        d.text((W // 2, H - 495), small, font=f, fill=GREEN, anchor="mm")

def spezzone(path, ss, dur):
    if "FOTO:" in path:   # foto ferma a tutto schermo con zoom lento
        from reel_corto import full
        rel = path.split("FOTO:")[1]; box = 0.5
        if "|" in rel: rel, b = rel.split("|"); box = tuple(int(v) for v in b.split(","))
        img = full(os.path.join(os.path.dirname(os.path.abspath(__file__)), "foto", rel), box)
        iw, ih = img.size; out = []
        for i in range(int(dur * FPS)):
            z = 1.1 - 0.1 * i / (dur * FPS); cw, ch = W * 1.1 / z, H * 1.1 / z
            out.append(img.crop((int((iw - cw) / 2), int((ih - ch) / 2), int((iw + cw) / 2), int((ih + ch) / 2))).resize((W, H), Image.BILINEAR))
        return out
    cmd = ["ffmpeg", "-v", "error", "-ss", str(ss), "-t", str(dur), "-i", path, "-an",
           "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},eq=brightness=0.03:saturation=1.08",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    n = len(raw) // (W * H * 3)
    return [Image.frombuffer("RGB", (W, H), raw[i * W * H * 3:(i + 1) * W * H * 3]) for i in range(n)]

def main(nome, cartella, out):
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out],
                          stdin=subprocess.PIPE)
    prev = None; first = True; XF = 6
    for f, ss, du, big, small in REEL[nome]:
        frames = spezzone(os.path.join(cartella, f), ss, du)
        out_frames = []
        for im in frames:
            fr = im.convert("RGBA"); fr.alpha_composite(SHADE); testo(fr, big, small); out_frames.append(fr.convert("RGB"))
        if first: out_frames[0].save(out.replace(".mp4", "_copertina.jpg"), quality=92); first = False
        if prev is not None:   # breve dissolvenza tra spezzoni
            for k in range(XF):
                out_frames[k] = Image.blend(prev[len(prev) - XF + k], out_frames[k], (k + 1) / (XF + 1))
            for im in prev[:-XF]: ff.stdin.write(im.tobytes())
        prev = out_frames
    endf = [end_frame(i / FPS) for i in range(int(FINE * FPS))]
    for k in range(XF): endf[k] = Image.blend(prev[len(prev) - XF + k], endf[k], (k + 1) / (XF + 1))
    for im in prev[:-XF] + endf: ff.stdin.write(im.tobytes())
    ff.stdin.close(); ff.wait()
    print("ok", out)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])

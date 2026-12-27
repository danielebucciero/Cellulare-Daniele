"""Reel da VIDEO veri girati in negozio: spezzoni brevi, testo grande, finale con indirizzi (stile reel_corto.py).

Uso:  python3 reel_video.py <nome> <cartella_video> <uscita.mp4>   (Pillow + ffmpeg). Salva anche la copertina.
Musica: MUSICA_STILE=festa python3 musica_natale.py --monta <video> <video_con_musica>.
"""
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageOps
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reel_corto import W, H, FPS, SHADE, header, pf, it, end_frame, ease, GREEN, YELLOW, WHITE, FINE
from reel_corto import SHADE_CHIARO, end_frame_chiaro, GREEN2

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
        ("SCELTA", 0, 3.8, "", ""),   # scelta sullo scaffale: si illuminano la tisana e poi la tazza
        ("IMG_7080.mov", 2.0, 1.6, "…noi prepariamo la confezione", ""),
        ("IMG_7080.mov", 8.5, 1.0, "…noi prepariamo la confezione", ""),
        ("IMG_7080.mov", 12.0, 0.9, "…noi prepariamo la confezione", ""),
        ("IMG_7080.mov", 13.5, 1.1, "…si chiude…", ""),
        ("IMG_7080.mov", 15.0, 1.6, "It's Christmas Time!", "la confezione la prepariamo noi"),
        ("FOTO:2026-12-confezione-natale/busta-nasoterapia.jpg", 0, 2.0, "Pronta da regalare", "ti aspettiamo in negozio"),
    ],
    "dattero-natale": [   # 09/12: stile chiaro bianco e verde; video IMG_7119 (scrub) e IMG_7122 (profumo), senza mani
        # 6° campo "alto": scheda in alto, per non coprire le scritte "Dattero" sui prodotti (richiesta dell'08/12)
        # apertura, confezione-vicina, chiusa-lontano: fatte con componi_scatole.py; apertura.jpg = confezione aperta intera (da più lontano) sulla carta a fiori del coperchio, senza bordi
        # idea del titolare: si scelgono i prodotti dallo scaffale e noi prepariamo il regalo
        ("FOTO:2026-12-dattero-natale/apertura.jpg", 0, 2.2, "Il tuo regalo al Dattero", "lo scegli tu, lo confezioniamo noi", "alto"),
        ("SCELTA2:dattero", 0, 3.6, "", "", "alto"),
        ("IMG_7122.mov", 1.6, 1.7, "Nettare di Dattero", "", "alto"),
        ("FOTO:2026-12-dattero-natale/confezione-vicina.jpg", 0, 1.9, "…e noi lo confezioniamo", "", "alto"),
        ("FOTO:2026-12-dattero-natale/chiusa-lontano.jpg", 0, 2.0, "Pronto da regalare!", "ti aspettiamo in negozio", "alto"),
    ],
    "giglio": [   # 10/12: stessa idea del Dattero; nella confezione: crema mani 75 ml + sapone profumato (cartellino G02/26, 23,90 €)
        ("FOTO:2026-12-giglio/apertura.jpg", 0, 2.2, "Il tuo regalo al Giglio", "lo scegli tu, lo confezioniamo noi", "alto"),
        ("SCELTA2:giglio", 0, 4.0, "", "", "alto"),
        ("FOTO:2026-12-giglio/confezione-vicina.jpg", 0, 1.9, "…e noi lo confezioniamo", "", "alto"),
        ("FOTO:2026-12-giglio/chiusa-lontano.jpg", 0, 2.2, "Pronto da regalare!", "confezione Giglio · 23,90 €", "alto"),
    ],
    "nasoterapia": [   # 11/12: diffusore Palo Santo (video IMG_7134, senza mani) + lampade ed essenze Nasoterapia; prezzi non indicati
        ("IMG_7134.mov", 0.0, 2.2, "Un regalo per la casa", "profumi Nasoterapia", "alto"),
        ("IMG_7134.mov", 3.0, 2.1, "Diffusore ed essenza Palo Santo", "nella sua scatola regalo", "alto"),
        ("SCELTA2:nasoterapia", 0, 3.7, "", "", "alto"),
        ("IMG_7134.mov", 1.2, 1.8, "Un regalo che profuma", "ti aspettiamo in negozio", "alto"),
    ],
    "idee-regalo": [   # 12/12: montaggio veloce dei video IMG_7140–7151, solo i tratti senza dita; unico prezzo dal cartellino: 19,80 €
        ("IMG_7151.mov", 1.0, 1.6, "Idee regalo sotto l'albero", "crema mani + stick labbra · 19,80 €", "alto"),
        ("IMG_7149.mov", 0.5, 1.2, "Set di bellezza L'Erbolario", "", "alto"),
        ("IMG_7147.mov", 0.2, 1.2, "Set di bellezza L'Erbolario", "", "alto"),
        ("IMG_7148.mov", 0.8, 1.2, "Set di bellezza L'Erbolario", "", "alto"),
        ("IMG_7140.mov", 3.8, 1.4, "Tè e tisane Neavita", "", "alto"),
        ("IMG_7141.mov", 3.6, 1.3, "Tè e tisane Neavita", "", "alto"),
        ("IMG_7144.mov", 0.3, 1.3, "Tazza e tè da regalare", "", "alto"),
        ("IMG_7142.mov", 4.6, 1.2, "Tazza e tè da regalare", "", "alto"),
        ("IMG_7146.mov", 0.2, 1.3, "Confezioni con miele e tisane", "", "alto"),
        ("IMG_7145.mov", 0.5, 1.4, "…e tante altre in negozio!", "", "alto"),
    ],
    # settimana 13–18/12: un Reel al giorno dai video IMG_7140–7151 (tratti senza dita); prezzi solo se letti sul cartellino
    "wilden-teas": [   # 13/12: latta Wilden Teas (chiusa e poi aperta)
        ("FOTO:2026-12-settimana/wilden-teas-chiusa-scura.png", 0, 2.4, "Wilden Teas Neavita", "infusi e tisane bio nella latta regalo"),
        ("IMG_7140.mov", 3.7, 2.2, "Aprila e scegli…", ""),
    ],
    "confezioni-22": [   # 16/12: confezioni L'Erbolario a 22,90 € (prezzo dal cartellino), scritta in alto per lasciare libero il cartellino
        ("FOTO:2026-12-confezioni-22/cocco-lontano.jpg", 0, 3.2, "Idee regalo a 22,90 €", "Cocco · bagnocrema e crema corpo", "alto!"),
        ("FOTO:2026-12-confezioni-22/pistacchio-lontano.jpg", 0, 3.0, "Pistacchio", "bagnoschiuma e crema corpo", "alto!"),
        ("FOTO:2026-12-confezioni-22/fico-lontano.jpg", 0, 3.0, "Fico", "bagnocrema e crema corpo", "alto!"),
    ],
    "tazze-yogi": [   # tazza + Yogi Tea (prezzi dai cartellini), foto del 16/12; prezzo nel primo secondo
        ("FOTO:2026-12-tazze-yogi/entusiasmo-lontano.jpg", 0, 3.0, "Tazza e tisana a 24,90 €", "Yogi Tea Entusiasmo ed Allegria", "alto!"),
        ("FOTO:2026-12-tazze-yogi/matcha-lontano.jpg", 0, 2.8, "Matcha al Limone", "tazza Erbamea e Yogi Tea · 24,90 €", "alto!"),
        ("FOTO:2026-12-tazze-yogi/felicita-lontano.jpg", 0, 2.8, "Tisaniera, Yogi Tea e gommose", "al miele · 24,00 €", "alto!"),
    ],
    "presentazione-corso-umberto": [   # 17/12: presentazione del negozio del centro, come quella di Viale Aldo Moro (~36 s)
        ("IMG_7209.mov", 0.0, 4.5, "Benvenuti in Corso Umberto", "Erboristeria Ape Cosmetica · dal 1980"),
        ("IMG_7210.mov", 0.2, 5.6, "Entra con noi!", "nel centro di Olbia"),
        ("FOTO:2026-12-corso-umberto/novita-erbolario.jpg", 0, 2.2, "Le novità L'Erbolario", "e le confezioni regalo"),
        ("FOTO:2026-12-corso-umberto/erbolario-giglio-dattero.jpg", 0, 2.2, "I profumi L'Erbolario", "Giglio, Dattero, Frangipani e tanti altri"),
        ("FOTO:2026-12-corso-umberto/erbolario-sinfonia.jpg", 0, 2.2, "Set e cofanetti", "pronti da regalare"),
        ("FOTO:2026-12-corso-umberto/crema-mani-torre.jpg", 0, 2.2, "Crema mani da 12,90 €", "con stick labbra 19,80 €"),
        ("FOTO:2026-12-corso-umberto/nasoterapia-confezioni.jpg", 0, 2.2, "Confezioni già pronte", "o preparate da noi su misura"),
        ("FOTO:2026-12-corso-umberto/yogi-infusi.jpg", 0, 2.2, "Yogi Tea a 5,00 €", "e infusi di frutta a 6,00 €"),
        ("FOTO:2026-12-corso-umberto/cofanetti-tisane.jpg", 0, 2.2, "Cofanetti di tè e tisane", "da regalare"),
        ("FOTO:2026-12-corso-umberto/tisane-tazze-yogi.jpg", 0, 2.0, "Tè, tisane e tazze", ""),
        ("FOTO:2026-12-corso-umberto/neavita-teiere.jpg", 0, 2.0, "Teiere e tisaniere", ""),
        ("FOTO:2026-12-corso-umberto/fragranze-candele.jpg", 0, 2.0, "Profumi per la casa", "fragranze e candele"),
        ("FOTO:2026-12-corso-umberto/diffusori.jpg", 0, 2.0, "Diffusori e Palo Santo", ""),
    ],
    "sinfonia-profumi": [   # 21/12: Sinfonia di Profumi L'Erbolario, edizione limitata, 39,90 € (cartellino)
        ("IMG_7228.mov", 0.0, 2.2, "Ogni giorno un profumo diverso", "Sinfonia di Profumi · 39,90 €", "alto!"),
        ("IMG_7229.mov", 0.2, 1.9, "4 profumi da 10 ml", "nella scatola in latta"),
        ("IMG_7232.mov", 0.0, 2.2, "Note Fruttate", "Pistacchio, Amarena, Cocco e Fico", "alto!"),
        ("IMG_7234.mov", 0.5, 2.0, "Fiorite, Agrumate o Legnose", "edizione limitata L'Erbolario"),
        ("IMG_7231.mov", 0.3, 2.1, "Il regalo per chi", "non sa quale profumo scegliere"),
    ],
    "tisana-collection": [   # 14/12: Tisana Collection Neavita (tratti senza dita)
        ("IMG_7141.mov", 0.0, 0.55, "Tisana Collection Neavita", "20 tisane e infusi bio", "basso", 0.3),   # rallentato (15/12: inizio troppo veloce)
        ("IMG_7141.mov", 3.5, 3.4, "Tisana Collection Neavita", "20 tisane e infusi bio"),
    ],
    "tazza-te": [
        ("IMG_7144.mov", 0.0, 2.7, "Tazza e tè da regalare", "nella scatola Tea & Tales", "alto"),
        ("SCELTA2:tea-tales", 0, 3.8, "", "", "alto"),   # foto nitida del 12/12 al posto del primo piano sfocato
    ],
    "giglio-set": [
        ("IMG_7147.mov", 0.0, 1.8, "Giglio Beauty Set Purezza", "crema corpo, doccia scrub e pochette", "alto"),
        ("IMG_7148.mov", 0.0, 3.1, "Giglio Beauty Set Candore", "L'Erbolario", "alto"),
    ],
    "dattero-box": [
        ("IMG_7149.mov", 0.0, 3.5, "Beauty Box Foglie di Palma", "Nettare di Dattero · L'Erbolario", "alto"),
        ("IMG_7150.mov", 1.5, 2.7, "Beauty Box Oasi nel Deserto", "profumo e crema corpo", "alto"),
    ],
    "crema-mani": [
        ("IMG_7151.mov", 0.0, 3.0, "Crema mani e stick labbra", "L'Erbolario · 19,80 €", "alto"),
        ("IMG_7151.mov", 3.0, 3.3, "Un pensiero che coccola", "la confezione è già pronta", "alto"),
    ],
    "miele-tisane": [
        ("IMG_7145.mov", 0.0, 2.7, "Confezioni golose", "infusi, miele di Sardegna e caramelle", "alto"),
        ("IMG_7146.mov", 0.0, 2.1, "Tisana, miele e caramelle", "preparate da noi in negozio", "alto"),
    ],
}
# correzioni video per singolo Reel (luminosità/nitidezza), aggiunte ai filtri di base
FILTRI = {"presentazione-aldo-moro": "unsharp=5:5:0.7:5:5:0.0", "wilden-teas": "eq=brightness=-0.07:gamma=0.92:contrast=1.05", "tazza-te": "eq=brightness=0.08:contrast=1.12:saturation=1.10:gamma=1.12,unsharp=7:7:1.6:5:5:0.0"}
EXTRA_VF = ""
VELOCITA = {"giro-negozio": 1.6, "presentazione-aldo-moro": 1.5}   # accelera i video (filtro setpts prima del ricampionamento)
PRE_VF = ""
REEL["giro-negozio"] = [   # video del 13/12: giro nel negozio (IMG_7152, nessuna persona) + scaffali; accelerato 1,6x
    ("IMG_7152.mp4", 0.0, 3.4, "Entra con noi!", "il negozio è pieno di idee regalo"),
    ("IMG_7152.mp4", 8.0, 3.2, "Tisane, tè e miele…", ""),
    ("IMG_7153.mov", 0.8, 2.2, "…cosmesi L'Erbolario…", ""),
    ("IMG_7152.mp4", 20.0, 2.6, "…confezioni regalo…", ""),
    ("IMG_7154.mov", 0.3, 1.9, "…confezioni regalo…", ""),
    ("IMG_7155.mov", 0.3, 2.2, "…profumi per la casa…", ""),
    ("IMG_7156.mov", 0.5, 2.2, "…profumi per la casa…", ""),
    ("IMG_7152.mp4", 45.0, 4.0, "…e tazze da regalare", ""),
]
REEL["presentazione-aldo-moro"] = [   # presentazione del negozio di Viale Aldo Moro (IMG_7152 intero + scaffali), accelerato 1,5x
    # ingresso, bancone e interno a velocità normale (richiesta del 13/12), poi gli scaffali accelerati
    ("IMG_7152.mp4", 0.0, 7.5, "Benvenuti in Viale Aldo Moro", "Erboristeria Ape Cosmetica · dal 1980", "basso", 1.0),
    ("IMG_7152.mp4", 7.5, 5.2, "Le novità L'Erbolario", "e le confezioni regalo"),
    ("IMG_7153.mov", 0.3, 2.8, "Le novità L'Erbolario", "e le confezioni regalo"),
    ("IMG_7152.mp4", 18.0, 7.0, "Tè, tisane e tazze", ""),
    ("IMG_7152.mp4", 25.0, 5.0, "Confezioni già pronte", "o preparate da noi su misura"),
    ("IMG_7154.mov", 0.2, 2.0, "Confezioni già pronte", "o preparate da noi su misura"),
    ("IMG_7152.mp4", 32.0, 6.0, "Cosmesi naturale", ""),
    ("IMG_7152.mp4", 38.0, 4.0, "Erbe, infusi e teiere", ""),
    ("IMG_7152.mp4", 45.8, 5.7, "Tazze e profumi per la casa", ""),
    ("IMG_7155.mov", 0.3, 2.6, "Tazze e profumi per la casa", ""),
]
REEL["ritardatari"] = [   # 23/12: per chi non ha ancora fatto i regali (Corso Umberto, nessuna persona)
    ("IMG_7257.mov", 0.0, 3.0, "Ancora senza regali?", "niente panico!", "alto!"),
    ("IMG_7258.mov", 1.5, 3.0, "Domani 24 siamo aperti", "nei nostri due negozi"),
    ("IMG_7259.mov", 0.0, 2.8, "Tè, tisane e tazze", "idee pronte da regalare"),
    ("IMG_7260.mov", 2.0, 3.2, "Profumi per la casa", "e il pacchetto lo facciamo noi"),
]
REEL["depurativo-antartico"] = [   # 27/12: Depurativo Antartico Extraforte nuova formula (con chaga e reishi), Decottopia; diciture dalla confezione
    ("FOTO:2026-12-depurativo-antartico/prodotto.jpg", 0, 2.3, "Dopo le feste?", "Depurativo Antartico · in offerta 22,90 €", "alto!"),
    ("FOTO:2026-12-depurativo-antartico/scatola.jpg", 0, 2.1, "Tarassaco e carciofo", "funzioni depurative ed epatica", "alto!"),
    ("FOTO:2026-12-depurativo-antartico/scatola.jpg", 0, 2.0, "Funzione digestiva", "e difese naturali con il reishi", "alto!"),
    ("FOTO:2026-12-depurativo-antartico/prodotto.jpg", 0, 2.3, "Extraforte, nuova formula", "con chaga e reishi", "alto!"),
]
REEL["diur-mech"] = [   # 27/12: Diur-Mech Extraforte Decottopia (Gianluca Mech), foto ufficiale; indicazioni dalla confezione
    ("FOTO:2026-12-diur-mech/prodotto.jpg", 0, 2.3, "Dopo le feste?", "Diur-Mech Extraforte · Decottopia", "alto!"),
    ("FOTO:2026-12-diur-mech/flacone.jpg", 0, 2.1, "Drenaggio dei liquidi", "con equiseto", "alto!"),
    ("FOTO:2026-12-diur-mech/scatola.jpg", 0, 2.1, "Shiitake e karkadè", "difese naturali e antiossidante", "alto!"),
    ("FOTO:2026-12-diur-mech/prodotto.jpg", 0, 2.3, "Senza alcol e zuccheri", "né conservanti e glutine", "alto!"),
]
FINALI = {"presentazione-aldo-moro": "aldo-moro", "presentazione-corso-umberto": "corso-umberto", "ritardatari": "vigilia"}
NEGOZI = {
    "aldo-moro": ("Viale Aldo Moro 215", "Olbia · tel. 0789 51171", "lunedì–sabato", "9.00–13.15 · 15.30–19.30", "Erboristeria dal 1980"),
    # orario di dicembre letto sul cartello in vetrina (foto del 17/12)
    "corso-umberto": ("Corso Umberto 153", "Olbia · tel. 0789 25121", "a dicembre", "9.00–13.15 · 15.30–20.00", "aperti anche domenica 20"),
}
def end_frame_vigilia(t):
    """Finale della Vigilia: tutti e due i negozi aperti il 24/12."""
    from reel_corto import ds, _lg, WHITE_BG, MINT
    fr = Image.new("RGB", (W, H), WHITE_BG); d = ImageDraw.Draw(fr)
    for j, y in enumerate(range(-64, H + 64, 64)):
        off = 32 if j % 2 else 0
        for x in range(-64, W + 64, 64): d.ellipse((x + off - 6, y - 6, x + off + 6, y + 6), fill=MINT)
    d.rounded_rectangle((80, 240, W - 80, 1420), 60, fill=WHITE, outline=GREEN2, width=6)
    box = Image.new("RGB", (330, 330), WHITE); box.paste(_lg, (15, 15)); fr.paste(box, ((W - 330) // 2, 280))
    d.text((W // 2, 640), "Ti aspettiamo domani!", font=ds(100), fill=GREEN2, anchor="ma")
    d.text((W // 2, 800), "giovedì 24 dicembre", font=it(700, 46), fill=GREEN2, anchor="ma")
    d.text((W // 2, 900), "Viale Aldo Moro 215", font=pf(700, 62), fill=GREEN, anchor="ma")
    d.text((W // 2, 980), "tel. 0789 51171", font=it(600, 40), fill=GREEN, anchor="ma")
    d.text((W // 2, 1080), "Corso Umberto 153", font=pf(700, 62), fill=GREEN, anchor="ma")
    d.text((W // 2, 1160), "tel. 0789 25121", font=it(600, 40), fill=GREEN, anchor="ma")
    txt = "Corso Umberto: orario continuato 9.00–20.00"
    f = it(700, 36); w = d.textlength(txt, font=f) + 80
    d.rounded_rectangle((W / 2 - w / 2, 1260, W / 2 + w / 2, 1334), 37, fill=GREEN2)
    d.text((W // 2, 1297), txt, font=f, fill=WHITE, anchor="mm")
    return fr
def end_frame_negozio(t, negozio="aldo-moro"):
    if negozio == "vigilia": return end_frame_vigilia(t)
    """Finale chiaro con un solo negozio: indirizzo, orari e telefono (Viale Aldo Moro)."""
    from reel_corto import ds, _lg, WHITE_BG, MINT
    fr = Image.new("RGB", (W, H), WHITE_BG); d = ImageDraw.Draw(fr)
    for j, y in enumerate(range(-64, H + 64, 64)):
        off = 32 if j % 2 else 0
        for x in range(-64, W + 64, 64): d.ellipse((x + off - 6, y - 6, x + off + 6, y + 6), fill=MINT)
    d.rounded_rectangle((80, 240, W - 80, 1380), 60, fill=WHITE, outline=GREEN2, width=6)
    box = Image.new("RGB", (330, 330), WHITE); box.paste(_lg, (15, 15)); fr.paste(box, ((W - 330) // 2, 280))
    d.text((W // 2, 650), "Ti aspettiamo!", font=ds(116), fill=GREEN2, anchor="ma")
    ind, tel, giorni, ore, txt = NEGOZI[negozio]
    d.text((W // 2, 840), ind, font=pf(700, 70), fill=GREEN, anchor="ma")
    d.text((W // 2, 935), tel, font=it(600, 44), fill=GREEN, anchor="ma")
    d.text((W // 2, 1050), giorni, font=it(700, 44), fill=GREEN2, anchor="ma")
    d.text((W // 2, 1115), ore, font=pf(700, 60), fill=GREEN, anchor="ma")
    f = it(700, 40); w = d.textlength(txt, font=f) + 90
    d.rounded_rectangle((W / 2 - w / 2, 1230, W / 2 + w / 2, 1306), 38, fill=GREEN2)
    d.text((W // 2, 1268), txt, font=f, fill=WHITE, anchor="mm")
    return fr
CHIARO = {"diur-mech", "depurativo-antartico", "ritardatari", "sinfonia-profumi", "presentazione-corso-umberto", "tazze-yogi", "confezioni-22", "presentazione-aldo-moro", "giro-negozio", "dattero-natale", "giglio", "nasoterapia", "idee-regalo", "wilden-teas", "tisana-collection", "tazza-te", "giglio-set", "dattero-box", "crema-mani", "miele-tisane"}   # Reel in stile chiaro (bianco e verde)

# Regola del 13/12: la scritta non deve coprire il prodotto. Per ogni spezzone si sceglie in automatico la fascia
# (alta o bassa, sempre dentro l'area sicura 150–1600 px) dove l'immagine ha meno dettagli, cioè meno prodotto.
ALTEZZA_SCHEDA = {False: 145, True: 225}
FASCE = (150, 1375)   # in basso la scheda finisce al massimo a 1600 px
CALDO = {"presentazione-corso-umberto": (1.10, 1.03, 0.86), "ritardatari": (1.08, 1.02, 0.90)}   # 17/12: luce più calda (le luci del negozio sono fredde)
def luce_calda(im, k=None):
    """Toni più caldi: più rosso, meno blu."""
    r, g, b = im.convert("RGB").split()
    kr, kg, kb = k or (1.10, 1.03, 0.86)
    return Image.merge("RGB", (r.point(lambda v: min(255, int(v * kr))), g.point(lambda v: min(255, int(v * kg))), b.point(lambda v: int(v * kb))))

def fascia_libera(frames, hh):
    import numpy as np
    best, val = FASCE[0], None
    campioni = frames[::max(1, len(frames) // 8)]
    for y0 in FASCE:
        e = 0.0
        for im in campioni:
            g = np.asarray(im.convert("L").crop((90, y0, W - 90, y0 + hh)).resize((225, max(1, hh // 4))), dtype=float)
            e += np.abs(np.diff(g, axis=0)).mean() + np.abs(np.diff(g, axis=1)).mean()
        if val is None or e < val: best, val = y0, e
    return best

def testo_chiaro(fr, big, small, pos="basso"):
    """Scheda bianca in basso con scritte verdi; intestazione verde in alto."""
    d = ImageDraw.Draw(fr)
    hf = it(700, 32); ht = "Erboristeria Ape Cosmetica · Olbia"; hw = d.textlength(ht, font=hf) + 56
    L0 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(L0).rounded_rectangle((W / 2 - hw / 2, 58, W / 2 + hw / 2, 118), 30, fill=(255, 255, 255, 225))
    fr.alpha_composite(L0); d = ImageDraw.Draw(fr)
    d.text((W // 2, 88), ht, font=hf, fill=GREEN, anchor="mm")
    if not big: return
    # scheda compatta (13/12): ben leggibile ma più bassa, per coprire meno prodotto
    size = 80
    while d.textlength(big, font=pf(900, size)) > 900 and size > 52: size -= 4
    bw = d.textlength(big, font=pf(900, size)) + 100
    if small: bw = max(bw, d.textlength(small, font=it(700, 38)) + 130)
    hh = ALTEZZA_SCHEDA[bool(small)]
    y0 = pos if isinstance(pos, (int, float)) else (150 if pos == "alto" else H - 720)
    y1 = y0 + hh
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(L)
    g.rounded_rectangle((W / 2 - bw / 2, y0, W / 2 + bw / 2, y1), 40, fill=(255, 255, 255, 235), outline=GREEN2 + (255,), width=5)
    fr.alpha_composite(L)
    d.text((W // 2, y0 + 72), big, font=pf(900, size), fill=GREEN, anchor="mm")
    if small:
        f = it(700, 38); w = d.textlength(small, font=f) + 60
        d.rounded_rectangle((W / 2 - w / 2, y0 + 135, W / 2 + w / 2, y0 + 200), 33, fill=GREEN2)
        d.text((W // 2, y0 + 168), small, font=f, fill=WHITE, anchor="mm")

def testo(fr, big, small, yb=None):
    d = ImageDraw.Draw(fr); header(d)
    size = 100
    while d.textlength(big, font=pf(900, size)) > 980 and size > 56: size -= 4
    yb = H - 640 if yb is None else yb
    d.text((W // 2 + 3, yb + 3), big, font=pf(900, size), fill=(0, 0, 0, 150), anchor="mm")
    d.text((W // 2, yb), big, font=pf(900, size), fill=WHITE, anchor="mm")
    if small:
        f = it(700, 46); w = d.textlength(small, font=f) + 80
        d.rounded_rectangle((W / 2 - w / 2, H - 540, W / 2 + w / 2, H - 450), 45, fill=YELLOW)
        d.text((W // 2, H - 495), small, font=f, fill=GREEN, anchor="mm")

SCELTA = dict(foto="2026-12-confezione-natale/scaffale-neavita.jpg", vista=(1180, 0, 760),
              scelte=[((1300, 205, 1545, 495), "Scegli la tisana…", (255, 140, 190)),
                      ((1545, 755, 1775, 985), "…e la tazza", (255, 210, 120))])
def scelta_frames(dur):
    """Zoom sullo scaffale, poi si illuminano (con un "tocco") prima la tisana e poi la tazza."""
    base = os.path.dirname(os.path.abspath(__file__))
    src = ImageOps.exif_transpose(Image.open(os.path.join(base, "foto", SCELTA["foto"]))).convert("RGB")
    from PIL import ImageEnhance
    src = ImageEnhance.Color(ImageEnhance.Brightness(src).enhance(1.35)).enhance(1.1)   # la foto dello scaffale è scura
    sw, sh = src.size; r = H / W
    fw = sh * W / H; full_v = (min(sw - fw, max(0, 1500 - fw / 2)), 0, fw)   # inquadratura iniziale: scaffale intero in verticale
    out = []
    n = int(dur * FPS)
    for k in range(n):
        t = k / FPS
        z = ease(min(1.0, t / 1.0))
        vx, vy, vw = [a + (b - a) * z for a, b in zip(full_v, SCELTA["vista"])]
        vh = vw * r
        if vy + vh > sh: vy = max(0, sh - vh)
        fr = src.crop((int(vx), int(vy), int(vx + vw), int(vy + vh))).resize((W, H), Image.BILINEAR).convert("RGBA")
        sc = W / vw
        idx = 0 if t < 2.3 else 1
        t0 = 1.0 if idx == 0 else 2.3
        (x0, y0, x1, y1), testo_s, col = SCELTA["scelte"][idx]
        g = ease((t - t0) / 0.3)
        if t >= 1.0 and g > 0:
            rx0, ry0, rx1, ry1 = (x0 - vx) * sc, (y0 - vy) * sc, (x1 - vx) * sc, (y1 - vy) * sc
            dim = Image.new("RGBA", (W, H), (15, 15, 15, int(105 * g)))
            hole = Image.new("L", (W, H), 0); ImageDraw.Draw(hole).rounded_rectangle((rx0, ry0, rx1, ry1), 24, fill=255)
            dim.putalpha(Image.composite(Image.new("L", (W, H), 0), dim.getchannel("A"), hole))
            fr.alpha_composite(dim)
            L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
            for wd, al in ((22, 70), (12, 140), (6, 255)):
                d.rounded_rectangle((rx0 - wd, ry0 - wd, rx1 + wd, ry1 + wd), 24 + wd, outline=col + (int(al * g),), width=6)
            p = ease((t - t0 - 0.1) / 0.35); cx, cy = (rx0 + rx1) / 2, (ry0 + ry1) / 2
            fx, fy = W / 2 + (cx - W / 2) * p, H * 0.9 + (cy - H * 0.9) * p; rr = 40
            d.ellipse((fx - rr, fy - rr, fx + rr, fy + rr), fill=(255, 255, 255, 150), outline=(255, 255, 255, 240), width=6)
            w = (t - t0 - 0.45) / 0.5
            if 0 < w < 1:
                R = rr + 130 * w; d.ellipse((fx - R, fy - R, fx + R, fy + R), outline=(255, 255, 255, int(230 * (1 - w))), width=7)
            fr.alpha_composite(L)
        fr.alpha_composite(SHADE)
        # testo in basso, sotto i ripiani, così non copre la tazza
        if t >= 1.0: testo(fr, testo_s, "", yb=H - 330)
        else: testo(fr, "Scegli dal nostro scaffale…", "", yb=H - 330)
        out.append(fr.convert("RGB"))
    return out

def zoom_frames(rel, vista, dur, t_zoom=1.6):
    """Parte dallo scaffale intero e zooma sulla vista (x, y, larghezza) in t_zoom secondi."""
    from PIL import ImageEnhance
    base = os.path.dirname(os.path.abspath(__file__))
    src = ImageOps.exif_transpose(Image.open(os.path.join(base, "foto", rel))).convert("RGB")
    src = ImageEnhance.Color(ImageEnhance.Brightness(src).enhance(1.08)).enhance(1.08)
    sw, sh = src.size; r = H / W
    fw = sh * W / H; v0 = ((sw - fw) / 2, 0, fw)
    out = []
    for k in range(int(dur * FPS)):
        z = ease(min(1.0, (k / FPS) / t_zoom))
        vx, vy, vw = [a + (b - a) * z for a, b in zip(v0, vista)]
        out.append(src.crop((int(vx), int(vy), int(vx + vw), int(vy + vw * r))).resize((W, H), Image.BILINEAR))
    return out

# scelta dallo scaffale con più prodotti che si illuminano uno dopo l'altro (restano accesi)
SCELTE = {
    "dattero": dict(foto="2026-12-dattero-natale/scaffale.jpg", vista=(330, 798, 1000), t_zoom=1.0,
                    intro="Scegli dallo scaffale…",
                    # solo i prodotti che sono davvero nella confezione: bagnoschiuma e profumo
                    scelte=[(1.0, (405, 1630, 500, 1975), "il bagnoschiuma…"),
                            (2.2, (1150, 1810, 1280, 2000), "…e il profumo")]),
    # "viste": la telecamera va dalla scaffalatura intera al sapone (a sinistra) e poi scorre fino alla crema mani (a destra)
    "giglio": dict(foto="2026-12-dattero-natale/scaffale.jpg", vista=(0, 555, 760), t_zoom=1.0,
                   viste=[(1.0, (0, 555, 760)), (2.0, (0, 555, 760)), (2.7, (1352, 555, 760))],
                   intro="Scegli dallo scaffale…",
                   scelte=[(1.0, (175, 1250, 385, 1460), "il sapone…"),
                           (2.75, (1630, 1240, 1765, 1480), "…e la crema mani")]),
    # foto orizzontale: la telecamera scorre da sinistra a destra lungo lo scaffale delle lampade
    "nasoterapia": dict(foto="2026-12-nasoterapia/lampade-essenze.jpg", vista=(0, 0, 860), t_zoom=1.0,
                        viste=[(0.05, (0, 0, 860)), (1.1, (0, 0, 860)), (1.5, (645, 0, 860)), (2.5, (645, 0, 860)), (3.0, (1482, 0, 860))],
                        intro="Scegli lampada ed essenza…",
                        scelte=[(1.5, (969, 921, 1175, 1360), "Iris e bacche di vaniglia…"),
                                (2.0, (1243, 225, 1411, 554), "…Oud e rosa di Damasco…"),
                                (3.0, (1579, 973, 1817, 1430), "…Mirra e caramello salato")]),
}
SCELTE["tea-tales"] = dict(foto="2026-12-settimana/tea-tales.jpg", vista=(380, 685, 950), t_zoom=1.0,
                           viste=[(0.9, (380, 685, 950)), (1.9, (380, 685, 950)), (2.6, (1110, 655, 1000))],
                           intro="Tazza e tè da regalare",
                           scelte=[(0.9, (537, 1363, 1088, 1966), "La latta Bosco Incantato…"),
                                   (2.6, (1180, 1390, 2006, 1980), "…e la tazza illustrata")])
def camera(c, v0, t):
    if "viste" not in c:
        z = ease(min(1.0, t / c["t_zoom"])); return [a + (b - a) * z for a, b in zip(v0, c["vista"])]
    pts = [(0.0, v0)] + c["viste"]
    for (ta, va), (tb, vb) in zip(pts, pts[1:]):
        if t < tb:
            z = ease((t - ta) / (tb - ta)); return [a + (b - a) * z for a, b in zip(va, vb)]
    return list(pts[-1][1])
def scelta2_frames(key, dur):
    from PIL import ImageEnhance
    c = SCELTE[key]; base = os.path.dirname(os.path.abspath(__file__))
    src = ImageOps.exif_transpose(Image.open(os.path.join(base, "foto", c["foto"]))).convert("RGB")
    src = ImageEnhance.Color(ImageEnhance.Brightness(src).enhance(1.08)).enhance(1.08)
    sw, sh = src.size; r = H / W
    fw = sh * W / H; v0 = ((sw - fw) / 2, 0, fw)
    out = []
    for k in range(int(dur * FPS)):
        t = k / FPS
        vx, vy, vw = camera(c, v0, t)
        fr = src.crop((int(vx), int(vy), int(vx + vw), int(vy + vw * r))).resize((W, H), Image.BILINEAR).convert("RGBA")
        sc = W / vw
        attive = [(t0, b, tx) for t0, b, tx in c["scelte"] if t >= t0]
        if attive:
            g0 = ease((t - attive[0][0]) / 0.3)
            dim = Image.new("RGBA", (W, H), (15, 15, 15, int(95 * g0)))
            hole = Image.new("L", (W, H), 0); hd = ImageDraw.Draw(hole)
            L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
            for i, (t0, (x0, y0, x1, y1), _) in enumerate(attive):
                g = ease((t - t0) / 0.3)
                rx0, ry0, rx1, ry1 = (x0 - vx) * sc - 10, (y0 - vy) * sc - 10, (x1 - vx) * sc + 10, (y1 - vy) * sc + 10
                hd.rounded_rectangle((rx0, ry0, rx1, ry1), 22, fill=int(255 * g))
                for wd, al in ((20, 70), (11, 140), (5, 255)):
                    d.rounded_rectangle((rx0 - wd, ry0 - wd, rx1 + wd, ry1 + wd), 22 + wd, outline=(255, 255, 255, int(al * g)), width=6)
                if i == len(attive) - 1:   # "tocco" sull'ultimo prodotto scelto
                    p = ease((t - t0 - 0.05) / 0.3); cx, cy = (rx0 + rx1) / 2, (ry0 + ry1) / 2
                    fx, fy = W / 2 + (cx - W / 2) * p, H * 0.92 + (cy - H * 0.92) * p; rr = 38
                    if t - t0 < 0.8:
                        d.ellipse((fx - rr, fy - rr, fx + rr, fy + rr), fill=(255, 255, 255, 150), outline=(255, 255, 255, 240), width=6)
                    w = (t - t0 - 0.35) / 0.5
                    if 0 < w < 1:
                        R = rr + 120 * w; d.ellipse((fx - R, fy - R, fx + R, fy + R), outline=(255, 255, 255, int(230 * (1 - w))), width=7)
            dim.putalpha(Image.composite(Image.new("L", (W, H), 0), dim.getchannel("A"), hole))
            fr.alpha_composite(dim); fr.alpha_composite(L)
        fr.alpha_composite(SHADE_CHIARO)
        testo_chiaro(fr, attive[-1][2] if attive else c["intro"], "", "alto")
        out.append(fr.convert("RGB"))
    return out

def spezzone(path, ss, dur):
    if "SCELTA2:" in path: return scelta2_frames(path.split("SCELTA2:")[1], dur)
    if "ZOOM:" in path:
        rel, v = path.split("ZOOM:")[1].split("|")
        return zoom_frames(rel, tuple(int(a) for a in v.split(",")), dur)
    if os.path.basename(path) == "SCELTA": return scelta_frames(dur)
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
           "-vf", PRE_VF + f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},eq=brightness=0.03:saturation=1.08" + ("," + EXTRA_VF if EXTRA_VF else ""),
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    n = len(raw) // (W * H * 3)
    return [Image.frombuffer("RGB", (W, H), raw[i * W * H * 3:(i + 1) * W * H * 3]) for i in range(n)]

def main(nome, cartella, out):
    global EXTRA_VF, PRE_VF; EXTRA_VF = FILTRI.get(nome, "")
    PRE_VF = f"setpts=PTS/{VELOCITA[nome]}," if nome in VELOCITA else ""
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out],
                          stdin=subprocess.PIPE)
    prev = None; first = True; XF = 6; chiaro = nome in CHIARO
    for f, ss, du, big, small, *opz in REEL[nome]:
        pos = opz[0] if opz else "basso"
        vel = opz[1] if len(opz) > 1 else VELOCITA.get(nome)
        PRE_VF = f"setpts=PTS/{vel}," if vel and vel != 1.0 else ""
        frames = spezzone(os.path.join(cartella, f), ss, du)
        if nome in CALDO: frames = [luce_calda(im) for im in frames]
        if isinstance(pos, str) and pos.endswith("!"):
            pos = pos[:-1]   # posizione fissa scelta a mano (es. per lasciare libero il cartellino del prezzo)
        elif chiaro and "SCELTA2:" not in f:
            pos = fascia_libera(frames, ALTEZZA_SCHEDA[bool(small)])
        out_frames = []
        for im in frames:
            fr = im.convert("RGBA")
            if chiaro:
                if "SCELTA2:" not in f: fr.alpha_composite(SHADE_CHIARO); testo_chiaro(fr, big, small, pos)
            else: fr.alpha_composite(SHADE); testo(fr, big, small)
            out_frames.append(fr.convert("RGB"))
        if first: out_frames[0].save(out.replace(".mp4", "_copertina.jpg"), quality=92); first = False
        if prev is not None:   # breve dissolvenza tra spezzoni
            for k in range(XF):
                out_frames[k] = Image.blend(prev[len(prev) - XF + k], out_frames[k], (k + 1) / (XF + 1))
            for im in prev[:-XF]: ff.stdin.write(im.tobytes())
        prev = out_frames
    if nome in FINALI: endf = [end_frame_negozio(i / FPS, FINALI[nome]) for i in range(int(3.2 * FPS))]
    else: endf = [(end_frame_chiaro if chiaro else end_frame)(i / FPS) for i in range(int(FINE * FPS))]
    for k in range(XF): endf[k] = Image.blend(prev[len(prev) - XF + k], endf[k], (k + 1) / (XF + 1))
    for im in prev[:-XF] + endf: ff.stdin.write(im.tobytes())
    ff.stdin.close(); ff.wait()
    print("ok", out)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])

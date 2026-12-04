#!/usr/bin/env python3
"""Genera los materiales de venta de Always Up (PDF con marca).

Uso:
    python3 preparar_imagenes.py        # una vez (o cuando cambien los PDFs fuente)
    python3 materiales.py fichas        # Team y Coach Experience
    python3 materiales.py deck          # deck de empresa: versión completa (envío 1 a 1) y pública (LinkedIn)
    python3 materiales.py todo

Salida: 02-sales/assets/. La versión pública del deck no lleva fotos de equipos con menores identificables.
Dependencias: pip install reportlab pillow numpy
"""
import io, os, sys
import numpy as np
from PIL import Image, ImageOps
from reportlab import rl_config
rl_config.useA85 = 0  # PDF binario: con ASCII85 Apple Mail los manda como texto y Gmail los enseña en blanco (17/11/2026)
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, ".cache"); IM = os.path.join(CACHE, "imgs"); NW = os.path.join(CACHE, "new")
OUTDIR = os.path.abspath(os.path.join(HERE, "..", "..", "02-sales", "assets"))
LOGO_PATH = os.path.abspath(os.path.join(OUTDIR, "brand", "always-up-logo-fondo-blanco.jpg"))
CAL = "calendly.com/joel-martinez-alwaysup/always-up-assessment-call"

NAVY = colors.HexColor("#003399"); RED = colors.HexColor("#C6272F"); CREAM = colors.HexColor("#F6E9C7")
INK = colors.HexColor("#1F2430"); GREY = colors.HexColor("#5B6270"); LIGHT = colors.HexColor("#EEF2FA")
T_TRAIN = colors.HexColor("#DCE6F8"); T_MATCH = colors.HexColor("#FADCDD"); T_CLUB = colors.HexColor("#F6E9C7")
T_MEAL = colors.HexColor("#EFEFEF"); T_TRAVEL = colors.HexColor("#E6E6E6")
TCOL = {"train": T_TRAIN, "match": T_MATCH, "club": T_CLUB, "meal": T_MEAL, "travel": T_TRAVEL}

# ------------------------------------------------------------------ utilidades comunes
def fit(path, w, h, focus=(0.5, 0.5), scale=3):
    im = Image.open(path).convert("RGB"); im = ImageOps.exif_transpose(im)
    im = ImageOps.fit(im, (int(w*scale), int(h*scale)), Image.LANCZOS, centering=focus)
    b = io.BytesIO(); im.save(b, "JPEG", quality=88); b.seek(0); return ImageReader(b)

def _logo():
    im = Image.open(LOGO_PATH).convert("RGB"); a = np.array(im); mk = a.sum(axis=2) < 255*3-15; ys, xs = np.where(mk)
    im = im.crop((max(xs.min()-15, 0), max(ys.min()-15, 0), min(xs.max()+15, im.width), min(ys.max()+15, im.height)))
    b = io.BytesIO(); im.save(b, "PNG"); b.seek(0); return ImageReader(b), im.height/im.width
LOGO, LOGO_R = _logo()
CREST_FILES = [f"{CACHE}/crest_atm_t.png", f"{CACHE}/crest_rs_t.png", f"{CACHE}/crest_sporting.png"]
CRESTS = [ImageReader(p) for p in CREST_FILES]; CREST_SZ = [Image.open(p).size for p in CREST_FILES]

def sty(name, **kw):
    d = dict(fontName="Helvetica", fontSize=10, leading=14, textColor=INK, alignment=TA_LEFT); d.update(kw); return ParagraphStyle(name, **d)

def para(c, text, style, x, y_top, w):
    p = Paragraph(text, style); _, h = p.wrap(w, 3000); p.drawOn(c, x, y_top-h); return h

def gradient_photo(path, w, h, focus, g0, g1, scale=3, strength=0.95):
    base = Image.open(path).convert("RGB"); base = ImageOps.exif_transpose(base)
    base = ImageOps.fit(base, (int(w*scale), int(h*scale)), Image.LANCZOS, centering=focus)
    arr = np.array(base).astype(float); t = np.linspace(0, 1, arr.shape[0])[:, None]
    al = (np.clip((t-g0)/(g1-g0), 0, 1)**1.15)*strength; navy = np.array([0, 20, 78.])
    arr = arr*(1-al[..., None]) + navy*al[..., None]
    o = Image.fromarray(arr.astype("uint8")); bb = io.BytesIO(); o.save(bb, "JPEG", quality=90); bb.seek(0); return ImageReader(bb)


# ------------------------------------------------------------------ programa real de 5 días (Atlético de Madrid)
WEEK_DAYS = ["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY"]
WEEK_BANDS = ["BREAKFAST", "MORNING", "LUNCH", "AFTERNOON", "DINNER"]
M_ = lambda t: (t, "meal")
WEEK = [  # banda -> día -> lista de (hora, texto, tipo)  |  texto de comida
    [None, "Breakfast at the residence", "Breakfast at the residence", "Breakfast at the residence", "Breakfast at the residence"],
    [[("09:55", "Arrival in Madrid, airport transfer", "travel"), ("11:30", "Club values talk, residence", "club")],
     [("10:00–11:30", "Collective training session, CD Alcalá", "train")], [("11:00", "Training viewing, CD Majadahonda", "club")],
     [("10:00–11:30", "Collective training session, CD Alcalá", "train")], [("10:00–11:30", "Collective training session, CD Alcalá", "train")]],
    ["Lunch at the residence"]*5,
    [[("16:00–17:00", "Collective training session, CD Alcalá", "train")], [("17:30–21:00", "Match vs Academy team, CD Alcalá", "match")],
     [("16:30–18:00", "Stadium and museum tour, Riyadh Air Metropolitano", "club"), ("18:30–21:00", "Match vs Academy team, CD Alcalá", "match")],
     [("17:30–19:15", "Match vs Academy team, CD Alcalá", "match"), ("Evening", "First-team match viewing, Metropolitano (calendar permitting)", "club")],
     [("16:25", "Departure from Madrid", "travel")]],
    ["Dinner at the residence"]*4 + [None],
]
MEAL_COL = {"BREAKFAST": colors.HexColor("#3A7D5A"), "LUNCH": colors.HexColor("#B0402F"), "DINNER": NAVY}

SHORT = {"Breakfast at the residence": "Breakfast", "Lunch at the residence": "Lunch", "Dinner at the residence": "Dinner",
         "Stadium and museum tour, Riyadh Air Metropolitano": "Stadium & museum tour, Metropolitano",
         "First-team match viewing, Metropolitano (calendar permitting)": "First-team match viewing (calendar permitting)",
         "Arrival in Madrid, airport transfer": "Arrival, airport transfer", "Club values talk, residence": "Club values talk", "Collective training session, CD Alcalá": "Collective training, CD Alcalá",
         "Match vs Academy team, CD Alcalá": "Match vs Academy team, CD Alcalá"}

def schedule_grid(c, x, y_top, total_w, label_w, band_h, font, lead, time_font, short=False):
    gap = 3; cw = (total_w-label_w-gap*5)/5; x0 = x+label_w+gap
    for i, d in enumerate(WEEK_DAYS):
        xx = x0+i*(cw+gap); c.setFillColor(NAVY); c.rect(xx, y_top-20, cw, 20, stroke=0, fill=1)
        c.setFillColor(colors.white); c.setFont("Helvetica-Bold", 9); c.drawCentredString(xx+cw/2, y_top-13.5, d)
    y = y_top-23
    for b, bname in enumerate(WEEK_BANDS):
        bh = band_h[b]
        c.setFillColor(MEAL_COL.get(bname, NAVY)); c.setFont("Helvetica-Bold", 7.2); c.drawString(x, y-bh/2-2.5, bname)
        for i in range(5):
            xx = x0+i*(cw+gap); cell = WEEK[b][i]
            if short and isinstance(cell, str): cell = SHORT.get(cell, cell)
            if cell is None:
                c.setFillColor(colors.HexColor("#F6F6F6")); c.roundRect(xx, y-bh, cw, bh, 3, stroke=0, fill=1); continue
            if isinstance(cell, str):
                c.setFillColor(T_MEAL); c.roundRect(xx, y-bh, cw, bh, 3, stroke=0, fill=1)
                c.setFillColor(MEAL_COL[bname]); c.setFont("Helvetica-Bold", font); c.drawString(xx+6, y-bh/2-font*0.35, cell); continue
            n = len(cell); ih = (bh-gap*(n-1))/n; yy = y
            for tm, tx, typ in cell:
                if short: tx = SHORT.get(tx, tx)
                c.setFillColor(TCOL[typ]); c.roundRect(xx, yy-ih, cw, ih, 3, stroke=0, fill=1)
                c.setFillColor(NAVY); c.setFont("Helvetica-Bold", time_font); c.drawString(xx+5, yy-time_font-3, tm)
                para(c, tx, sty("sg", fontSize=font, leading=lead), xx+5, yy-time_font-6, cw-10); yy -= ih+gap
        y -= bh+gap
    return y

# ================================================================== FICHAS (A4 vertical)
W, H = A4; M = 36
BODY = sty("b", fontSize=9.9, leading=14.2); SMALL = sty("s", fontSize=8.3, leading=11.4, textColor=GREY)
CARD_T = sty("ct", fontName="Helvetica-Bold", fontSize=10.3, leading=13, textColor=NAVY); CARD_B = sty("cb", fontSize=8.9, leading=12.3)

def f_h2(c, text, y_top):
    c.setFillColor(NAVY); c.setFont("Helvetica-Bold", 13.5); c.drawString(M, y_top-14, text); return y_top-26

def f_logo(c, x, y_top, w):
    h = w*LOGO_R; c.drawImage(LOGO, x, y_top-h, w, h, mask="auto")

def f_crest_row(c, y_top, label):
    c.setFont("Helvetica-Bold", 7.8); c.setFillColor(GREY); c.drawString(M, y_top-8, label)
    x = M; hh = 34
    for img, (iw, ih) in zip(CRESTS, CREST_SZ):
        w = hh*iw/ih; c.drawImage(img, x, y_top-14-hh, w, hh, mask="auto"); x += w+16
    return y_top-14-hh

def f_chips(c, y_top, labels):
    x = M; y = y_top-18; c.setFont("Helvetica-Bold", 8.2)
    for lb in labels:
        w = c.stringWidth(lb, "Helvetica-Bold", 8.2)+18
        c.setFillColor(LIGHT); c.setStrokeColor(NAVY); c.setLineWidth(0.7); c.roundRect(x, y, w, 18, 9, stroke=1, fill=1)
        c.setFillColor(NAVY); c.drawString(x+9, y+5.6, lb); x += w+7
    return y-6

def f_footer(c):
    c.setFillColor(NAVY); c.rect(0, 0, W, 32, stroke=0, fill=1); c.setFillColor(RED); c.rect(0, 32, W, 2.4, stroke=0, fill=1)
    c.setFillColor(colors.white); c.setFont("Helvetica", 8.3)
    c.drawString(M, 12, "Always Up  |  joel.martinez@alwaysup.es  |  +1 (814) 329 1929  |  alwaysup.es")

def f_hero(c, img, title, tagline, focus, hh=300, g0=0.30, g1=1.0, tb=84):
    c.drawImage(gradient_photo(img, W, hh, focus, g0, g1), 0, H-hh, W, hh)
    c.setFillColor(colors.white); c.roundRect(M-8, H-90, 116, 72, 6, stroke=0, fill=1); f_logo(c, M-2, H-23, 104)
    c.setFillColor(colors.white); c.setFont("Helvetica-Bold", 31); c.drawString(M, H-hh+tb, title)
    p = Paragraph(tagline, sty("tg", fontSize=11.8, leading=16, textColor=CREAM)); _, ph = p.wrap(W-2*M-30, 100); p.drawOn(c, M, H-hh+tb-12-ph)
    return H-hh

def f_bullets(c, items, y_top, gap=5):
    y = y_top
    for head, body in items:
        c.setFillColor(RED); c.rect(M, y-10, 5.5, 5.5, stroke=0, fill=1)
        h = para(c, f"<b>{head}</b> {body}" if head else body, BODY, M+15, y, W-2*M-15); y -= h+gap
    return y

def f_card(c, x, y_top, w, h, title, body):
    c.setFillColor(LIGHT); c.roundRect(x, y_top-h, w, h, 5, stroke=0, fill=1); c.setFillColor(RED); c.rect(x, y_top-h, 3.5, h, stroke=0, fill=1)
    ht = para(c, title, CARD_T, x+13, y_top-10, w-22); para(c, body, CARD_B, x+13, y_top-13-ht, w-22)

def f_photo_row(c, items, y_top, h, label=None, gap=6):
    n = len(items); w = (W-2*M-gap*(n-1))/n
    if label:
        c.setFont("Helvetica-Bold", 7.8); c.setFillColor(GREY); c.drawString(M, y_top-8, label); y_top -= 12
    for i, (path, cap, focus) in enumerate(items):
        x = M+i*(w+gap); c.drawImage(fit(path, w, h, focus), x, y_top-h, w, h)
        if cap:
            c.setFillColor(colors.Color(0, 0.08, 0.3, alpha=0.78)); c.rect(x, y_top-h, w, 15, stroke=0, fill=1)
            c.setFillColor(colors.white); c.setFont("Helvetica-Bold", 7); c.drawString(x+5, y_top-h+4.6, cap)
    return y_top-h

def f_quote(c, y_top, h, q, src):
    c.setFillColor(NAVY); c.roundRect(M, y_top-h, W-2*M, h, 6, stroke=0, fill=1)
    c.setFillColor(RED); c.setFont("Times-Bold", 46); c.drawString(M+12, y_top-38, "“")
    para(c, q, sty("q", fontName="Helvetica-Oblique", fontSize=11.2, leading=15.5, textColor=colors.white), M+50, y_top-12, W-2*M-66)
    para(c, src, sty("qs", fontSize=8.2, textColor=CREAM), M+50, y_top-h+19, W-2*M-66)

def f_steps(c, y_top, items):
    n = len(items); gap = 8; w = (W-2*M-gap*(n-1))/n
    for i, (t, bd) in enumerate(items):
        x = M+i*(w+gap); c.setFillColor(RED); c.circle(x+10, y_top-10, 10, stroke=0, fill=1)
        c.setFillColor(colors.white); c.setFont("Helvetica-Bold", 10.5); c.drawCentredString(x+10, y_top-13.6, str(i+1))
        h = para(c, f"<b>{t}</b>", sty("st", fontName="Helvetica-Bold", fontSize=9.2, leading=11.6, textColor=NAVY), x+25, y_top-1, w-27)
        para(c, bd, sty("sb", fontSize=8.3, leading=11), x+25, y_top-3-h, w-27)

def f_cta(c, y_top, h, l1, l2):
    c.setFillColor(RED); c.roundRect(M, y_top-h, W-2*M, h, 6, stroke=0, fill=1)
    para(c, l1, sty("c1", fontName="Helvetica-Bold", fontSize=13, leading=16, textColor=colors.white), M+16, y_top-11, W-2*M-32)
    para(c, l2, sty("c2", fontSize=9.2, leading=12.6, textColor=colors.white), M+16, y_top-33, W-2*M-32)

def f_mini_header(c, title):
    f_logo(c, M, H-16, 64); c.setFillColor(NAVY); c.setFont("Helvetica-Bold", 10.5); c.drawRightString(W-M, H-32, title)
    c.setStrokeColor(NAVY); c.setLineWidth(1); c.line(M, H-56, W-M, H-56); return H-68

def f_legend(c, y_top, items):
    x = M
    for col, lb in items:
        c.setFillColor(col); c.roundRect(x, y_top-9, 12, 9, 2, stroke=0, fill=1)
        c.setFillColor(GREY); c.setFont("Helvetica", 7.6); c.drawString(x+16, y_top-7.4, lb); x += 16+c.stringWidth(lb, "Helvetica", 7.6)+14

def f_timetable(c, y_top, days, rows, grid, row_h, font=7.6, lead=9.6):
    lw = 52; gap = 3; cw = (W-2*M-lw-gap*len(days))/len(days); x0 = M+lw+gap
    for i, d in enumerate(days):
        x = x0+i*(cw+gap); c.setFillColor(NAVY); c.rect(x, y_top-20, cw, 20, stroke=0, fill=1)
        c.setFillColor(colors.white); c.setFont("Helvetica-Bold", 9); c.drawCentredString(x+cw/2, y_top-13.5, d)
    y = y_top-23
    for r, rn in enumerate(rows):
        c.setFillColor(NAVY); c.setFont("Helvetica-Bold", 7.8); c.drawString(M, y-row_h/2-2.5, rn)
        for i in range(len(days)):
            txt, typ = grid[r][i]; x = x0+i*(cw+gap)
            c.setFillColor(TCOL[typ]); c.roundRect(x, y-row_h, cw, row_h, 3, stroke=0, fill=1)
            para(c, txt, sty("tt", fontSize=font, leading=lead), x+5, y-5, cw-10)
        y -= row_h+gap
    return y

def f_timeline_cols(c, y_top, cols, row_h):
    n = len(cols); gap = 8; cw = (W-2*M-gap*(n-1))/n
    for i, (d, items) in enumerate(cols):
        x = M+i*(cw+gap); c.setFillColor(NAVY); c.roundRect(x, y_top-20, cw, 20, 4, stroke=0, fill=1); c.rect(x, y_top-20, cw, 8, stroke=0, fill=1)
        c.setFillColor(colors.white); c.setFont("Helvetica-Bold", 9.5); c.drawCentredString(x+cw/2, y_top-14, d)
        y = y_top-24
        for tm, tx, typ in items:
            c.setFillColor(TCOL[typ]); c.roundRect(x, y-row_h, cw, row_h, 3, stroke=0, fill=1)
            c.setFillColor(NAVY); c.setFont("Helvetica-Bold", 8.4); c.drawString(x+7, y-12, tm)
            para(c, tx, sty("tl", fontSize=8, leading=10.2), x+7, y-17, cw-14); y -= row_h+3
    return y_top-24-(row_h+3)*max(len(i[1]) for i in cols)

STEPS = [("Planning call", "20 minutes to understand your group, dates and goals."), ("Tailored proposal", "A written programme and proposal built for you."),
         ("We handle everything", "Club agenda, accommodation, transfers and logistics."), ("Experience + follow-up", "We are on site, and review the trip with your staff after.")]

# ------------------------------------------------------------------ opciones por club (Team Experience, 04/12/2026)
# Precios de venta "desde" por jugador, sin vuelos. Se rellenan tras la sesión con Enrique del 09/12
# (02-sales/opciones-precios-2027.md). None = pendiente: sale en rojo como "[por confirmar]" para que nadie mande un borrador.
PRECIO_TEAM = {"atm": (None, None), "rs": (None, None), "spg": (None, None), "dep": (None, None)}
CLUBS_TEAM = [
    ("atm", "Atlético de Madrid", "Madrid · Sports City, Majadahonda and Alcalá", f"{IM}/tebro_p12_2.png", (0.5, 0.5),
     ["Stay in the club’s official residence, full board", "4 sessions with academy coaches, 1 or 2 matches vs the academy", "Riyadh Air Metropolitano stadium and museum tour"],
     "PREMIUM"),
    ("rs", "Real Sociedad", "San Sebastián · Zubieta", f"{IM}/qs_p05_0.png", (0.5, 0.5),
     ["Train at Zubieta, one of Europe’s top academies", "Accommodation option and Real Sociedad training kit", "Easy to add to the Donosti Cup"],
     "BEST VALUE"),
    ("spg", "Real Sporting de Gijón", "Gijón · Mareo", f"{NW}/au_p03_7.png", (0.5, 0.5),
     ["Mareo, the academy behind generations of Spanish internationals", "Stay at the club residence in Mareo", "Matches against academy sides"],
     None),
    ("dep", "RC Deportivo", "A Coruña · Dépor Training Center, Abegondo", None, None,
     ["All inclusive: full board, kit, friendlies and transfers", "ABANCA-RIAZOR stadium tour", "Tickets to a LaLiga first-team match (season dates)"],
     "INCLUDES A LALIGA MATCH"),
]

def _precio(v):
    return f"€{v:,}".replace(",", ".") if v else '<font color="#C6272F">[price TBC]</font>'

def f_club_options(c):
    y = f_mini_header(c, "TEAM EXPERIENCE")
    y = f_h2(c, "Choose your club", y)
    h = para(c, "Four LaLiga clubs, one way of working. Same organisation, same support from Always Up: you pick the club that fits your budget, "
                "your dates and your players. Prices per player, flights not included.", BODY, M, y, W-2*M); y -= h+10
    gap = 10; cw = (W-2*M-gap)/2; ch = 300; ph = 118
    for i, (key, name, place, img, focus, pts, tag) in enumerate(CLUBS_TEAM):
        x = M+(i % 2)*(cw+gap); yt = y-(i//2)*(ch+gap)
        c.setFillColor(LIGHT); c.roundRect(x, yt-ch, cw, ch, 6, stroke=0, fill=1)
        if img: c.drawImage(fit(img, cw, ph, focus), x, yt-ph, cw, ph)
        else:
            c.setFillColor(colors.HexColor("#1B3FB5")); c.rect(x, yt-ph, cw, ph, stroke=0, fill=1)
            c.setFillColor(colors.white); c.setFont("Helvetica-Bold", 16); c.drawCentredString(x+cw/2, yt-ph/2, "RC DEPORTIVO")
        if tag:
            tw = c.stringWidth(tag, "Helvetica-Bold", 7.4)+14
            c.setFillColor(RED); c.roundRect(x+8, yt-22, tw, 15, 3, stroke=0, fill=1)
            c.setFillColor(colors.white); c.setFont("Helvetica-Bold", 7.4); c.drawString(x+15, yt-17.5, tag)
        yy = yt-ph-10
        c.setFillColor(NAVY); c.setFont("Helvetica-Bold", 12.5); c.drawString(x+12, yy-12, name)
        c.setFillColor(GREY); c.setFont("Helvetica", 8.2); c.drawString(x+12, yy-25, place); yy -= 34
        for p in pts:
            c.setFillColor(RED); c.rect(x+12, yy-9, 4.5, 4.5, stroke=0, fill=1)
            hh = para(c, p, sty("op", fontSize=8.6, leading=11.4), x+22, yy, cw-34); yy -= hh+4
        p5, p7 = PRECIO_TEAM[key]
        c.setStrokeColor(colors.HexColor("#C9D3EA")); c.setLineWidth(0.8); c.line(x+12, yt-ch+52, x+cw-12, yt-ch+52)
        para(c, f"<b>5 days</b> from {_precio(p5)}", sty("p5", fontSize=10.5, leading=13, textColor=NAVY), x+12, yt-ch+44, cw-24)
        para(c, f"<b>7 days</b> from {_precio(p7)}", sty("p7", fontSize=10.5, leading=13, textColor=NAVY), x+12, yt-ch+26, cw-24)
    y -= 2*ch+gap+12
    para(c, "Prices per player for groups of 15 or more. They include the club programme, accommodation, full board and transfers in Spain; flights are not included. "
            "Coaches and staff travelling with the team: ask us. Final price in your written proposal after a short call.", SMALL, M, y, W-2*M)
    f_footer(c); c.showPage()


def build_team(borrador=False):
    # La página de opciones solo entra en la ficha en uso cuando todos los precios están cerrados; si no, va a un borrador aparte.
    completo = all(v for par in PRECIO_TEAM.values() for v in par)
    opciones = borrador or completo
    if borrador: os.makedirs(f"{OUTDIR}/borradores", exist_ok=True)
    out = f"{OUTDIR}/borradores/Always-Up-Team-Experience-BORRADOR.pdf" if borrador else f"{OUTDIR}/Always-Up-Team-Experience.pdf"
    c = canvas.Canvas(out, pagesize=A4)
    c.setTitle("Always Up - Team Experience"); c.setAuthor("Always Up")
    y = f_hero(c, f"{NW}/au_p02_0.png", "TEAM EXPERIENCE",
               "A professional football experience inside Atlético de Madrid, Real Sociedad, Real Sporting de Gijón and RC Deportivo, for team trips and pre-seasons.",
               (0.5, 0.85), hh=318, g0=0.55, g1=0.92, tb=74)
    y -= 10; y = f_crest_row(c, y, "TRAINING INSIDE THE FACILITIES OF"); y -= 10
    h = para(c, "Not a camp or a tour. Your team trains where professional LaLiga academies train: official club coaches, "
                "their methodology, their pitches and residences, and matches against academy sides: a programme built "
                "around your level, your dates and your objectives.", BODY, M, y, W-2*M); y -= h+6
    y = f_chips(c, y, ["Team trips", "Pre-seasons", "Tournament preparation", "Boys’ and girls’ teams", "U7 to amateur"]); y -= 8
    y = f_h2(c, "Why teams choose Always Up", y); cw = (W-2*M-16)/3
    f_card(c, M, y, cw, 76, "Real professional access", "Your players train in the same facilities and with the same methodology as the clubs’ own academy teams.")
    f_card(c, M+cw+8, y, cw, 76, "Official club coaches", "Sessions led by Academy coaches who work with your group by age stage, in your language.")
    f_card(c, M+2*(cw+8), y, cw, 76, "Everything handled", "One point of contact for residence, meals, transfers, matches and schedule.")
    y -= 76+10; y = f_h2(c, "What your team lives", y)
    items = [("Professional training", "with official academy coaches, adapted to your age stage (U7 to U19 and amateur)."),
             ("Official and friendly matches", "against academy teams and local sides with official referees, matched to your level (minimum 2 in a 5-day stay)."),
             ("Tactical and video analysis,", "plus formative sessions on methodology, nutrition and player psychology."),
             ("Professional high-performance facilities:", "your team trains and plays in the clubs’ own facilities, with stadium and museum visits and first-team or academy match viewing when the calendar allows."),
             ("Full accommodation and logistics:", "full board in the club residence (or a hotel next to the facilities), all transfers in authorised buses, assistance in your language."),
             ("Cultural experience", "of professional football and life in Spain. Optional DonostiCup and MadCup tournaments (30+ countries).")]
    f_bullets(c, items, y, gap=4); f_footer(c); c.showPage()
    if opciones: f_club_options(c)

    y = f_mini_header(c, "TEAM EXPERIENCE")
    y = f_h2(c, "Example of a Team Experience hired for five days", y)
    y = schedule_grid(c, M, y, W-2*M, 52, [16, 58, 16, 90, 16], 7.2, 8.8, 7.4, short=True)
    f_legend(c, y-4, [(T_TRAIN, "Training"), (T_MATCH, "Matches"), (T_CLUB, "Club experience"), (T_MEAL, "Meals"), (T_TRAVEL, "Travel")]); y -= 18
    para(c, "Real example from a 5-day programme: full board in the club residence, all transfers in authorised buses, 1.5-hour training sessions every day, stadium and museum visit. "
            "<b>Every programme is built to measure for each club.</b>", SMALL, M, y, W-2*M); y -= 34
    y = f_photo_row(c, [(f"{NW}/au_p01_0.png", "REAL TEAMS WITH ALWAYS UP", (0.5, 0.6)), (f"{NW}/au_p05_0.png", "ZUBIETA · REAL SOCIEDAD", (0.5, 0.55)),
                        (f"{NW}/au_p13_4.png", "PRESS ROOM · ATLÉTICO", (0.5, 0.55)), (f"{NW}/au_p13_0.png", "WOMEN’S TEAM · ZUBIETA", (0.5, 0.55))], y, 74, "REAL EXPERIENCES"); y -= 8
    y = f_photo_row(c, [(f"{IM}/tebro_p12_2.png", "SPORTS CITY · ATLÉTICO", (0.5, 0.5)), (f"{IM}/qs_p05_0.png", "ZUBIETA · REAL SOCIEDAD", (0.5, 0.5)),
                        (f"{NW}/au_p03_7.png", "MAREO · REAL SPORTING", (0.5, 0.5)), (f"{NW}/spor__DSC4194.png", "CLUB RESIDENCE · MAREO", (0.5, 0.5))], y, 70, "WHERE YOU TRAIN AND STAY"); y -= 10
    f_quote(c, y, 66, "In 2026 we gained promotion to the Major division for the first time ever, and there's no doubt the Atlético experience played its part.",
            "Sporting Greystones FC, Ireland, after three years training with Always Up"); y -= 76
    f_steps(c, y, STEPS); y -= 66
    f_cta(c, y, 50, "Ready to plan your trip?", f"Book a 20-minute planning call: {CAL}  ·  or reply to this email.")
    f_footer(c); c.showPage(); c.save(); return out

def build_coach():
    out = f"{OUTDIR}/Always-Up-Coach-Experience.pdf"; c = canvas.Canvas(out, pagesize=A4)
    c.setTitle("Always Up - Coach Experience"); c.setAuthor("Always Up")
    y = f_hero(c, f"{NW}/au_p13_3.png", "COACH EXPERIENCE",
               "See how professional LaLiga academies build players, from the inside. Observe, learn and take it back to your club.",
               (0.5, 0.27), hh=316, g0=0.40, g1=0.68, tb=72)
    y -= 12; y = f_crest_row(c, y, "OBSERVING INSIDE THE ACADEMIES OF"); y -= 12
    h = para(c, "A professional programme for coaches and technical staff: watch official academy sessions, attend masterclasses with the clubs’ own departments and "
                "understand the methodology behind Atlético de Madrid, Real Sociedad and Real Sporting. Duration and content are tailored to your staff.", BODY, M, y, W-2*M); y -= h+6
    y = f_chips(c, y, ["Technical staff", "Academy directors", "Pre-season planning", "Coach education"]); y -= 10
    y = f_h2(c, "What your staff gets", y)
    items = [("Observation of professional training sessions", "of the academies across age groups, always accompanied by a club representative who speaks your language."),
             ("Masterclasses with the club’s departments:", "methodology, physical preparation, individual development, game analysis, club values, scouting, goalkeeping, psychology and nutrition."),
             ("High-performance exposure:", "sessions of the academy’s top age groups and, depending on the calendar, first-team or second-team sessions."),
             ("Match viewing:", "an academy match and, when dates coincide, a LaLiga or European first-team match."),
             ("Stadium and museum tour", "to see how the club works beyond the pitch."),
             ("Full logistics:", "accommodation, meals, private transport and assistance in your language throughout."),
             ("Network and certificate:", "direct contact with academy staff and coaches from other countries; certificate of participation.")]
    y = f_bullets(c, items, y, gap=5); y -= 6
    c.setFillColor(LIGHT); c.roundRect(M, y-52, W-2*M, 52, 6, stroke=0, fill=1); c.setFillColor(RED); c.rect(M, y-52, 3.5, 52, stroke=0, fill=1)
    para(c, "<b>Two clubs, one trip.</b> Combine San Sebastián (Real Sociedad) and Madrid (Atlético de Madrid) in a single week: masterclasses and training observation at Zubieta, "
            "followed by a Madrid extension with academy and first-team matches.", sty("two", fontSize=9.2, leading=12.6), M+14, y-10, W-2*M-28)
    f_footer(c); c.showPage()

    y = f_mini_header(c, "COACH EXPERIENCE"); y = f_h2(c, "A real 3-day programme at Atlético de Madrid", y)
    cols = [("DAY 1", [("11:15", "Arrival in Madrid", "travel"), ("13:00", "Formative session: Methodology (1.5 h)", "club"), ("17:00", "Observe Academy training U15–U17", "train"), ("19:00", "Observe Academy training U12–U14", "train")]),
            ("DAY 2", [("09:30", "Observe Academy training U19", "train"), ("11:30", "Observe Academy training U18", "train"), ("16:00", "Formative session: Methodology 2", "club"), ("17:00", "Academy match at Alcalá", "match")]),
            ("DAY 3", [("10:00", "Formative session: Physical preparation (2 h)", "club"), ("12:30", "Observe Academy training U18", "train"), ("Optional", "Stadium & museum tour · first-team match when dates coincide", "match"), ("16:40", "Departure", "travel")])]
    y = f_timeline_cols(c, y, cols, 46); y -= 4
    f_legend(c, y, [(T_TRAIN, "Observed training"), (T_CLUB, "Masterclasses"), (T_MATCH, "Matches"), (T_TRAVEL, "Travel")]); y -= 16
    para(c, "Sample from a real 3-day programme. Programmes run from 3 days to a full week, built around your staff’s interests.", SMALL, M, y, W-2*M); y -= 24
    y = f_photo_row(c, [(f"{NW}/au_p13_3.png", "CLUB PRESS ROOM", (0.5, 0.62)), (f"{IM}/tebro_p15_2.png", "ACADEMY GYM", (0.5, 0.5)),
                        (f"{NW}/au_p05_0.png", "ZUBIETA · REAL SOCIEDAD", (0.5, 0.5)), (f"{NW}/spor__DSC4176.png", "MEETING ROOMS · MAREO", (0.5, 0.5))], y, 84, "INSIDE THE CLUBS"); y -= 8
    y = f_photo_row(c, [(f"{IM}/tebro_p12_2.png", "SPORTS CITY · ATLÉTICO", (0.5, 0.5)), (f"{IM}/tebro_p10_3.png", "CENTRO DEPORTIVO ALCALÁ", (0.5, 0.5)),
                        (f"{NW}/au_p03_7.png", "MAREO · REAL SPORTING", (0.5, 0.5))], y, 76, "FACILITIES"); y -= 12
    f_quote(c, y, 56, "Watching these teams train was a dream for our coaches.", "International club coach, Coach Experience in Madrid"); y -= 66
    f_steps(c, y, STEPS); y -= 66
    f_cta(c, y, 54, "Want to bring your staff to Spain?", f"Book a 20-minute planning call: {CAL}  ·  or reply to this email.")
    f_footer(c); c.showPage(); c.save(); return out


# ================================================================== FICHA BECAS (familias y jugadores, en español)
def build_becas():
    out = f"{OUTDIR}/Always-Up-Becas-EEUU.pdf"; c = canvas.Canvas(out, pagesize=A4)
    c.setTitle("Always Up - Becas deportivas en EE. UU."); c.setAuthor("Always Up")
    # ---------------- página 1: qué es y lo que casi nadie sabe
    y = f_hero(c, f"{NW}/au_p09_1.png", "ESTUDIA Y COMPITE EN EE. UU.",
               "Becas y oportunidades deportivas en high schools y universidades americanas, en fútbol y en otros deportes. Te acompañamos desde la evaluación hasta tu llegada.",
               (0.5, 0.0), hh=290, g0=0.50, g1=0.92, tb=84)
    y -= 14
    bw = (W-2*M-16)/3
    stats = [("+1.146", "universidades y colegios de nuestra red de colaboración en EE. UU."), ("+705", "atletas gestionados en EE. UU. por nuestra red"),
             ("100%", "personalizado: evaluamos tu perfil antes de nada")]
    for i_, (n, d) in enumerate(stats):
        x = M+i_*(bw+8); c.setFillColor(LIGHT); c.roundRect(x, y-70, bw, 70, 6, stroke=0, fill=1); c.setFillColor(RED); c.rect(x, y-70, 3.5, 70, stroke=0, fill=1)
        c.setFillColor(NAVY); c.setFont("Helvetica-Bold", 22); c.drawString(x+14, y-30, n); para(c, d, sty("sd", fontSize=8.8, leading=11.5, textColor=GREY), x+14, y-38, bw-24)
    y -= 70+12; y = f_h2(c, "Lo que mucha gente no sabe antes de empezar", y)
    know = [("No todas las becas son completas.", "La mayoría son parciales, y es lo normal. El objetivo no es el 100 %, sino encontrar el mejor equilibrio entre nivel deportivo, universidad y coste real para tu familia."),
            ("El momento importa.", "Los entrenadores suelen decidir a quién quieren 12 a 18 meses antes de que el jugador empiece. Empezar tarde no lo cierra todo, pero limita las opciones."),
            ("El deporte no es lo único que se evalúa.", "Pesan también las notas (hay mínimos académicos para competir en la NCAA), el nivel de inglés y tener vídeo reciente de partidos."),
            ("No hace falta ser de élite.", "Hay cientos de universidades de niveles muy distintos (NCAA I, II y III, NAIA y junior colleges), así que hay sitio para jugadores de niveles muy distintos. El reto es encontrar el tuyo.")]
    y = f_bullets(c, know, y, gap=7)
    y -= 4; ytop = y
    phw = 188; colw = W-2*M-phw-18; ph_ = min(max(ytop-48, 150), 250)
    c.drawImage(fit(f"{NW}/au_p09_0.png", phw, ph_, (0.5, 0.50)), W-M-phw, ytop-ph_, phw, ph_)
    c.setFillColor(colors.Color(0, 0.08, 0.3, alpha=0.78)); c.rect(W-M-phw, ytop-ph_, phw, 15, stroke=0, fill=1)
    c.setFillColor(colors.white); c.setFont("Helvetica-Bold", 7); c.drawString(W-M-phw+5, ytop-ph_+4.6, "COMPITIENDO EN EE. UU.")
    y = f_h2(c, "Un sistema con muchas puertas", y)
    lw_ = min(colw, 250); lh_ = lw_*341/1024
    c.drawImage(ImageReader(f"{NW}/au_p11_2.png"), M, y-lh_, lw_, lh_)
    y -= lh_+10
    para(c, "Casi 2.000 universidades y colleges de la NCAA (divisiones I, II y III), la NAIA y los junior colleges (NJCAA), con más de 2.900 equipos de fútbol entre masculinos y femeninos. Niveles, presupuestos y reglas muy distintos, para jugadores muy distintos. Parte de nuestro trabajo es encontrar la puerta que encaja contigo.",
         sty("sy", fontSize=9.6, leading=13), M, y, colw)
    c.setFillColor(GREY); c.setFont("Helvetica-Oblique", 6.8); c.drawString(M, 40, "Cifras de la NCAA, la NAIA y la NJCAA aproximadas; pueden variar por temporada.")
    f_footer(c); c.showPage()

    # ---------------- página 2: cómo funciona, preguntas y siguiente paso
    y = f_mini_header(c, "BECAS DEPORTIVAS EN EE. UU.")
    y = f_h2(c, "Para quién es", y)
    y = f_chips(c, y, ["Deportistas de 15 a 23 años", "High school, universidad y másters", "Fútbol y otros deportes"]); y -= 2
    y = f_chips(c, y, ["Con vídeo reciente", "Con expediente académico"]); y -= 8
    y = f_h2(c, "Cómo funciona y qué incluye", y)
    steps_ = [("Evaluación", "Revisamos tu vídeo, tu nivel y tus notas, y te decimos con honestidad qué es realista."),
              ("Perfil deportivo", "Creamos tu currículum deportivo y académico personalizado."),
              ("Contacto con entrenadores", "Hablamos directamente con entrenadores de universidades y high schools que encajan contigo."),
              ("Oportunidades y admisión", "Buscamos oportunidades de beca según tu nivel, tus notas y tus objetivos, y te ayudamos con los requisitos, la admisión y el visado."),
              ("Llegada y seguimiento", "Te acompañamos para que empieces bien tu etapa en EE. UU.")]
    for i_, (t_, b_) in enumerate(steps_):
        yy = y
        c.setFillColor(RED); c.circle(M+11, yy-13, 11, stroke=0, fill=1); c.setFillColor(colors.white); c.setFont("Helvetica-Bold", 11.5); c.drawCentredString(M+11, yy-17, str(i_+1))
        c.setFillColor(NAVY); c.setFont("Helvetica-Bold", 11); c.drawString(M+32, yy-10, t_); hb = para(c, b_, sty("ss", fontSize=9.3, leading=12), M+32, yy-14, W-2*M-36)
        y = yy - max(34, 14 + hb + 9)
    y -= 4; y = f_h2(c, "Preguntas frecuentes", y)
    faqs = [("¿Aseguráis la beca?", "No. Nadie puede garantizarla: depende de tu nivel, tus notas y del interés de los entrenadores. Te decimos con honestidad qué es realista en tu caso."),
            ("¿Cuánto cuesta el año en EE. UU.?", "Hay muchas opciones. El coste va desde 0 (beca completa) hasta más de 40.000 $ al año, según el programa, y nos adaptamos a tus objetivos."),
            ("¿Cuánto cuesta el proceso con Always Up?", "Lo vemos en la llamada, una vez evaluado tu caso, para darte algo concreto y no un número genérico."),
            ("¿Cuándo conviene empezar?", "Cuanto antes: lo ideal es 12 meses o más antes de la fecha de entrada."),
            ("¿Y si practico otro deporte?", "Nuestro foco es el fútbol, pero también podemos orientarte si practicas baloncesto, béisbol u otro deporte. Cuéntanos el tuyo y te decimos qué es realista.")]
    for q, a_ in faqs:
        h1 = para(c, f"<b>{q}</b>", sty("fq", fontSize=9.6, leading=12), M, y, W-2*M); y -= h1+1
        h2_ = para(c, a_, sty("fa", fontSize=9, leading=11.8), M, y, W-2*M); y -= h2_+6
    y -= 4; y = f_h2(c, "Para dar el primer paso, necesitamos", y)
    need = [("Edad y curso", "para saber qué plazos hay."), ("Deporte, equipo y categoría", "y si eres titular."), ("Vídeo reciente", "jugando (últimos 6 meses)."), ("Notas", "o expediente académico.")]
    nw = (W-2*M-24)/4
    for i_, (a_, b_) in enumerate(need):
        x = M+i_*(nw+8); c.setFillColor(LIGHT); c.roundRect(x, y-62, nw, 62, 6, stroke=0, fill=1); c.setFillColor(NAVY); c.setFont("Helvetica-Bold", 15); c.drawString(x+10, y-21, str(i_+1))
        para(c, f"<b>{a_}</b> {b_}", sty("nd", fontSize=8.4, leading=10.6), x+30, y-9, nw-38)
    y -= 62+10
    f_cta(c, y, 62, "Agenda tu llamada de evaluación", f"{CAL}  ·  o responde con tu vídeo.")
    y -= 62+8
    f_footer(c)
    c.showPage(); c.save(); return out

# ================================================================== DECK (16:9 horizontal)
DW, DH = 960, 540; DM = 54

def d_fit(path, w, h, focus=(0.5, 0.5)): return fit(path, w, h, focus, scale=2.5)

def d_logo(c, x, y_top, w):
    h = w*LOGO_R; c.drawImage(LOGO, x, y_top-h, w, h, mask="auto")

def d_crests(c, x, y, hh, gap=18, white_card=False):
    for img, (iw, ih) in zip(CRESTS, CREST_SZ):
        w = hh*iw/ih
        if white_card: c.setFillColor(colors.white); c.roundRect(x-8, y-6, w+16, hh+12, 6, stroke=0, fill=1)
        c.drawImage(img, x, y, w, hh, mask="auto"); x += w+gap+(16 if white_card else 0)

def build_deck(public):
    out = f"{OUTDIR}/Always-Up-Company-Deck-Public.pdf" if public else f"{OUTDIR}/Always-Up-Company-Deck.pdf"
    c = canvas.Canvas(out, pagesize=(DW, DH)); c.setTitle("Always Up - Company presentation"); c.setAuthor("Always Up")
    page = [0]

    def chrome(section):
        page[0] += 1; d_logo(c, DM, DH-24, 58)
        c.setFillColor(GREY); c.setFont("Helvetica-Bold", 8.5); c.drawRightString(DW-DM, DH-38, section.upper())
        c.setStrokeColor(colors.HexColor("#D5DAE5")); c.setLineWidth(0.8); c.line(DM, 36, DW-DM, 36)
        c.setFillColor(GREY); c.setFont("Helvetica", 8.5); c.drawString(DM, 20, "Always Up  ·  alwaysup.es  ·  joel.martinez@alwaysup.es"); c.drawRightString(DW-DM, 20, str(page[0]))

    def title(text, y=None, sub=None, sub_w=None):
        y = y or DH-92
        c.setFillColor(NAVY); c.setFont("Helvetica-Bold", 28 if len(text) > 38 else 30); c.drawString(DM, y, text)
        c.setFillColor(RED); c.rect(DM, y-12, 46, 3.5, stroke=0, fill=1)
        if sub: para(c, sub, sty("sub", fontSize=12.5, leading=17, textColor=GREY), DM, y-24, sub_w or (DW-2*DM-30))

    def bullets(items, x, y_top, w, gap=8, size=12.0):
        y = y_top
        for head, body in items:
            c.setFillColor(RED); c.rect(x, y-10, 6, 6, stroke=0, fill=1)
            h = para(c, f"<b>{head}</b> {body}" if head else body, sty("bl", fontSize=size, leading=size+4.6), x+16, y, w-16); y -= h+gap
        return y

    def panel(path, x, y, w, h, focus=(0.5, 0.5), cap=None):
        c.drawImage(d_fit(path, w, h, focus), x, y, w, h)
        if cap:
            c.setFillColor(colors.Color(0, 0.08, 0.3, alpha=0.8)); c.rect(x, y, w, 20, stroke=0, fill=1)
            c.setFillColor(colors.white); c.setFont("Helvetica-Bold", 8); c.drawString(x+8, y+6.5, cap)

    def card(x, y_top, w, h, head, body, tag):
        c.setFillColor(LIGHT); c.roundRect(x, y_top-h, w, h, 6, stroke=0, fill=1); c.setFillColor(RED); c.rect(x, y_top-h, 4, h, stroke=0, fill=1)
        c.setFillColor(GREY); c.setFont("Helvetica-Bold", 7.6); c.drawString(x+16, y_top-17, tag.upper())
        c.setFillColor(NAVY); c.setFont("Helvetica-Bold", 14); c.drawString(x+16, y_top-36, head)
        para(c, body, sty("cb", fontSize=10.2, leading=14), x+16, y_top-46, w-28)

    def service(section, ttl, sub, items, imgs):
        chrome(section); title(ttl, sub=sub, sub_w=450); bullets(items, DM, DH-176 if len(sub) > 70 else DH-168, 440, gap=8, size=11.8)
        c.setFillColor(LIGHT); c.roundRect(DM, 62, 440, 44, 6, stroke=0, fill=1); c.setFillColor(RED); c.rect(DM, 62, 4, 44, stroke=0, fill=1)
        para(c, f"<b>Want the full details?</b> Ask us for the detailed {ttl} overview.", sty("cta", fontSize=11, leading=15), DM+16, 98, 410)
        panel(imgs[0][0], 530, 232, 376, 210, imgs[0][2], imgs[0][1]); panel(imgs[1][0], 530, 62, 376, 160, imgs[1][2], imgs[1][1]); c.showPage()

    # 1 portada (panel navy + foto)
    page[0] += 1
    cover = f"{IM}/qs_p04_0.png" if public else f"{NW}/au_p01_0.png"
    c.drawImage(d_fit(cover, DW-430, DH, (0.5, 0.5)), 430, 0, DW-430, DH)
    c.setFillColor(NAVY); c.rect(0, 0, 430, DH, stroke=0, fill=1); c.setFillColor(RED); c.rect(430, 0, 5, DH, stroke=0, fill=1)
    c.setFillColor(colors.white); c.roundRect(DM-10, DH-124, 150, 96, 8, stroke=0, fill=1); d_logo(c, DM-2, DH-34, 134)
    c.setFillColor(colors.white); c.setFont("Helvetica-Bold", 36); c.drawString(DM, 300, "Elite football"); c.drawString(DM, 258, "experiences in Spain")
    c.setFillColor(CREAM); c.setFont("Helvetica-Oblique", 15); c.drawString(DM, 222, "“Train like the greats, live like a pro.”")
    c.setFillColor(colors.white); c.setFont("Helvetica", 11.5); c.drawString(DM, 192, "For international teams, players and coaches")
    d_crests(c, DM, 86, 44, 18, white_card=True)
    c.setFillColor(colors.white); c.setFont("Helvetica", 8.8); c.drawString(DM, 56, "Atlético de Madrid  ·  Real Sociedad  ·  Real Sporting de Gijón"); c.showPage()

    # 2 problema
    chrome("Why Always Up"); title("Most teams never experience"); c.setFillColor(NAVY); c.setFont("Helvetica-Bold", 30); c.drawString(DM, DH-128, "real European football")
    c.setFillColor(RED); c.rect(DM, DH-141, 46, 3.5, stroke=0, fill=1); y = DH-176
    para(c, "Many teams travel abroad. But very few experience real professional football environments.", sty("p", fontSize=16, leading=23), DM, y, 400)
    para(c, "<b>They train… They play…</b><br/><font color='#C6272F'><b>But they don’t live the game.</b></font>", sty("p2", fontSize=19, leading=28), DM, y-84, 400)
    para(c, "At Always Up we create professional football experiences in Spain that go beyond training: inside the facilities of professional clubs, with their coaches and their methodology.", sty("p3", fontSize=12.5, leading=18, textColor=GREY), DM, y-170, 400)
    if public: panel(f"{IM}/qs_p05_0.png", 500, 62, 406, 372, (0.5, 0.5), "ZUBIETA · REAL SOCIEDAD")
    else: panel(f"{NW}/au_p02_0.png", 500, 62, 406, 372, (0.5, 0.6), "FRIENDLY MATCH VS ATLÉTICO DE MADRID ACADEMY")
    c.showPage()

    # 3 quiénes somos (3 instalaciones)
    chrome("Who we are"); title("We bring you inside Spanish football")
    para(c, "Always Up connects international clubs, coaches and players with real professional environments in Spain and the USA, through direct partnerships with professional clubs.", sty("x", fontSize=13.5, leading=19, textColor=GREY), DM, DH-128, 800)
    cw = (DW-2*DM-40)/3
    for i, (img, n, d) in enumerate([(f"{IM}/tebro_p12_2.png", "Atlético de Madrid", "Sports City Alcalá · Academy methodology"), (f"{NW}/au_p03_0.png", "Real Sociedad", "Zubieta · One of Europe’s top academies"), (f"{NW}/au_p03_7.png", "Real Sporting de Gijón", "Mareo · Academy and residence")]):
        xx = DM+i*(cw+20); c.drawImage(d_fit(img, cw, 128), xx, 236, cw, 128)
        iw, ih = CREST_SZ[i]; chh = 38; cww = chh*iw/ih; c.drawImage(CRESTS[i], xx, 190, cww, chh, mask="auto")
        c.setFillColor(NAVY); c.setFont("Helvetica-Bold", 13); c.drawString(xx+cww+12, 212, n); para(c, d, sty("d", fontSize=10, leading=13, textColor=GREY), xx+cww+12, 204, cw-cww-14)
    for i, (h_, b_) in enumerate([("Direct access", "Training inside the facilities of professional LaLiga clubs."), ("Official coaches", "Sessions led by the clubs’ own academy coaches and methodology."), ("Spain + USA", "We understand both worlds: European football culture and the American athletic system.")]):
        card(DM+i*(cw+20), 150, cw, 96, h_, b_, "")
    c.showPage()

    # 4 qué hacemos
    chrome("What we do"); title("Five ways to experience it", sub="Each programme is tailored to your group: accommodation, meals, transport and personalised attention included.")
    cw = (DW-2*DM-32)/3; ch = 150
    for i, (h_, b_, t_) in enumerate([("Team Experience", "Your team trains and plays inside professional academies in Spain: sessions, matches, tactical analysis, stadium visits.", "Clubs & academies"),
                                      ("Coach Experience", "Observe professional sessions, attend masterclasses and learn the methodology of professional clubs.", "Coaches & staff"),
                                      ("International Camps", "Official academy coaches travel to your facilities and run a certified training camp in your country.", "Academies"),
                                      ("International Programme", "Months of full immersion training and living at Real Sociedad’s academy: 1, 5 or 10 months.", "Players"),
                                      ("Study & Play USA", "Athletic evaluation, resume and direct communication with US college coaches, with admission support.", "Players & families")]):
        card(DM+(i % 3)*(cw+16), DH-190-(i//3)*(ch+14), cw, ch, h_, b_, t_)
    c.setFillColor(NAVY); c.roundRect(DM+2*(cw+16), DH-190-(ch+14)-ch, cw, ch, 6, stroke=0, fill=1)
    para(c, "<b>Not sure which fits?</b><br/><br/>Book a short call and we will point you to the right programme.", sty("q", fontSize=12.5, leading=18, textColor=colors.white), DM+2*(cw+16)+18, DH-190-(ch+14)-18, cw-36); c.showPage()

    # 5 team + ejemplo 5 días
    service("Team Experience", "Team Experience", "Bring your team to train where professionals train.",
            [("Professional training", "with official academy coaches, adapted to your age stage and level."), ("Official / friendly matches", "against academy teams with official referees."),
             ("Tactical & video analysis", "to understand and improve your team’s game."), ("Professional high-performance facilities:", "your team trains and plays in the clubs’ own facilities, plus stadium and museum visits."),
             ("Full accommodation & logistics:", "residence or hotel, meals, transfers, one point of contact."), ("Cultural experience:", "professional football and life in Spain."),
             ("Built for", "team trips and pre-seasons, one to two weeks. Optional DonostiCup / MadCup.")],
            [(f"{IM}/tebro_p12_2.png", "SPORTS CITY · ATLÉTICO DE MADRID", (0.5, 0.5)), (f"{NW}/au_p05_0.png", "TRAINING AT ZUBIETA · REAL SOCIEDAD", (0.5, 0.5))])
    chrome("Team Experience"); title("Example of a Team Experience hired for five days", sub="Every programme is built to measure for each club: dates, level, age group and objectives.")
    y = schedule_grid(c, DM, DH-150, DW-2*DM, 70, [20, 52, 20, 74, 20], 8.6, 11, 8.6); y -= 6
    bullets([("Full board", "in the club residence · <b>all transfers</b> in authorised buses · <b>1.5-hour</b> training sessions every day · stadium and museum visit · free time for any activity of the team.")], DM, y-6, DW-2*DM, gap=4, size=10.5); c.showPage()

    # 6 coach
    service("Coach Experience", "Coach Experience", "Learn the methodology from inside the clubs.",
            [("Observe professional", "training sessions of the academies, across age groups."), ("Masterclasses", "with the clubs’ departments: methodology, physical preparation, analysis, scouting, goalkeeping."),
             ("Match viewing", "and stadium tour; first-team sessions when the calendar allows."), ("Tailored duration,", "from 3 days to a full week, with one or two clubs."),
             ("Network", "with academy staff and coaches from other countries."), ("Certificate", "of participation.")],
            [(f"{NW}/au_p13_3.png", "CLUB PRESS ROOM · ATLÉTICO DE MADRID", (0.5, 0.35)), (f"{IM}/tebro_p15_2.png", "ACADEMY HIGH-PERFORMANCE GYM", (0.5, 0.5))])
    # 7 camps
    service("International Camps", "International Camps", "The clubs’ coaches, in your facilities.",
            [("Official academy coaches", "from Atlético de Madrid and Real Sociedad travel to your country."), ("5–6 day camps", "following the club’s methodology, with up to 8 hours of activity per day."),
             ("Your academy promotes", "and registers players; we manage the relationship and the programme with the club."), ("Official club material:", "participation diploma for every player and official kit."),
             ("A professional programme", "for your players without travelling to Spain.")],
            [(f"{IM}/tebro_p13_2.png", "ACADEMY STADIUM · ATLÉTICO DE MADRID", (0.5, 0.5)), (f"{IM}/tebro_p10_3.png", "CENTRO DEPORTIVO ALCALÁ", (0.5, 0.5))])
    # 8 international programme
    chrome("International Programme"); title("Become part of Real Sociedad International Club", sub="A full immersion football programme in San Sebastián: from a short-term experience to full season development. Train daily, compete weekly, live the experience.")
    pw = (DW-2*DM-28)/3
    for i, (t_, h_, b_) in enumerate([("1 MONTH", "Discovery", "Available all year · 24+ training sessions · matches vs local teams · individual progress report"),
                                      ("5 MONTHS", "Development", "Jan–May or Feb–Jun · integration with RS youth teams · 60+ sessions · Spanish classes · academic support"),
                                      ("10 MONTHS", "Full Immersion", "September–June · full season with the Academy · 120+ sessions · bilingual education · end-of-year report")]):
        x = DM+i*(pw+14); y = DH-196; c.setFillColor(NAVY if i == 1 else LIGHT); c.roundRect(x, y-158, pw, 158, 6, stroke=0, fill=1); tc = colors.white if i == 1 else NAVY
        c.setFillColor(CREAM if i == 1 else RED); c.setFont("Helvetica-Bold", 9.5); c.drawString(x+16, y-24, t_+("  ·  MOST POPULAR" if i == 1 else ""))
        c.setFillColor(tc); c.setFont("Helvetica-Bold", 20); c.drawString(x+16, y-52, h_); para(c, b_, sty("pb", fontSize=10.8, leading=15, textColor=(colors.white if i == 1 else INK)), x+16, y-66, pw-32)
    panel(f"{NW}/au_p08_2.png", DM, 62, 400, 96, (0.5, 0.55), "REAL SOCIEDAD TRAINING SESSION · ZUBIETA"); panel(f"{IM}/rsstage_p07_0.png", DM+410, 62, 240, 96, (0.5, 0.5), "REALE ARENA")
    panel(f"{IM}/rsstage_p04_1.png", DM+660, 62, DW-2*DM-660, 96, (0.5, 0.5), "SAN SEBASTIÁN"); c.showPage()
    # 9 usa
    service("Study & Play USA", "Study & Play USA", "We connect international talent with academic and athletic opportunities in the USA. Turn your talent into an opportunity.",
            [("Athletic evaluation", "and a personalised athletic resume."), ("Direct communication", "with US college and high school coaches."), ("Academic and administrative", "requirements managed with you."),
             ("Visa and admission", "support."), ("Scholarship opportunities", "matched to your profile and goals."), ("We understand both worlds:", "European football culture and the American athletic system.")],
            [(f"{NW}/au_p09_1.png", "SPANISH PLAYERS IN US COLLEGE SOCCER", (0.5, 0.45)), (f"{NW}/au_p09_0.png", "COMPETING IN THE USA", (0.5, 0.5))])
    # 10 por qué
    chrome("Why Always Up"); title("Why clubs and families choose us"); pw = (DW-2*DM-32)/3
    for i, (a_, b_) in enumerate([("Exclusive access", "to professional clubs"), ("Experience in Spain", "and the USA"), ("Direct connection", "with Spanish football"), ("100% personalised", "programmes"), ("Real professional", "environment"), ("International", "network")]):
        x = DM+(i % 3)*(pw+16); y = DH-130-(i//3)*108; c.setFillColor(LIGHT); c.roundRect(x, y-92, pw, 92, 6, stroke=0, fill=1); c.setFillColor(RED); c.rect(x, y-92, 4, 92, stroke=0, fill=1)
        c.setFillColor(NAVY); c.setFont("Helvetica-Bold", 15); c.drawString(x+18, y-38, a_); c.setFillColor(GREY); c.setFont("Helvetica", 12.5); c.drawString(x+18, y-58, b_)
    c.setFillColor(NAVY); c.roundRect(DM, 62, DW-2*DM, 66, 8, stroke=0, fill=1); c.setFillColor(colors.white); c.setFont("Helvetica-Bold", 17); c.drawString(DM+24, 102, "We don’t organise trips.")
    c.setFillColor(CREAM); c.drawString(DM+24, 78, "We create real football experiences."); c.showPage()
    # 11 resultados
    chrome("Results"); title("International teams and players have already trusted us")
    para(c, "Experiences in elite environments  ·  Players from multiple countries  ·  Ongoing collaborations with clubs and coaches", sty("cl", fontSize=11.5, leading=16, textColor=GREY), DM, DH-128, DW-2*DM)
    qw = (DW-2*DM-32)/3
    for i, (q, s_) in enumerate([("In 2026 we gained promotion to the Major division for the first time ever, and there's no doubt the Atlético experience played its part.", "Sporting Greystones FC, Ireland, after three years with Always Up"),
                                 ("Watching these teams train was a dream for our coaches.", "International club coach"), ("Everything perfectly organised, we will definitely come back.", "International club")]):
        x = DM+i*(qw+16); c.setFillColor(NAVY if i == 0 else LIGHT); c.roundRect(x, 190, qw, 200, 8, stroke=0, fill=1); c.setFillColor(RED); c.setFont("Times-Bold", 60); c.drawString(x+16, 354, "“")
        para(c, q, sty("qq", fontName="Helvetica-Oblique", fontSize=13, leading=18.5, textColor=(colors.white if i == 0 else INK)), x+20, 342, qw-40)
        para(c, s_, sty("qs", fontSize=9.5, leading=13, textColor=(CREAM if i == 0 else GREY)), x+20, 232, qw-40)
    sw = (DW-2*DM-42)/4
    for i, (t_, b_) in enumerate([("Planning call", "20 minutes: your group, dates, goals."), ("Tailored proposal", "A written programme built for you."), ("We handle everything", "Club agenda and logistics."), ("Follow-up", "We review the experience with you.")]):
        x = DM+i*(sw+14); c.setFillColor(RED); c.circle(x+11, 160, 11, stroke=0, fill=1); c.setFillColor(colors.white); c.setFont("Helvetica-Bold", 12); c.drawCentredString(x+11, 155.5, str(i+1))
        c.setFillColor(NAVY); c.setFont("Helvetica-Bold", 11.5); c.drawString(x+30, 156, t_); para(c, b_, sty("sb", fontSize=10, leading=13.5, textColor=GREY), x+30, 148, sw-32)
    c.showPage()
    # 11b galería real (solo versión completa)
    if not public:
        chrome("Real experiences"); title("Real experiences with Always Up", sub="International teams and players on the pitch with professional clubs.")
        gl = [(f"{NW}/au_p01_0.png", "WITH ATLÉTICO DE MADRID FIRST-TEAM PLAYERS", (0.5, 0.55)), (f"{NW}/au_p13_4.png", "PRESS ROOM · ATLÉTICO DE MADRID", (0.5, 0.55)), (f"{NW}/au_p13_5.png", "MATCH DAY · METROPOLITANO", (0.5, 0.5)),
              (f"{NW}/au_p05_0.png", "ZUBIETA · REAL SOCIEDAD", (0.5, 0.5)), (f"{NW}/au_p13_0.png", "WOMEN’S TEAM · ZUBIETA", (0.5, 0.5)), (f"{NW}/au_p02_0.png", "FRIENDLY VS ATLÉTICO DE MADRID ACADEMY", (0.5, 0.6))]
        gw = (DW-2*DM-24)/3; gh = 150
        for i, (pth, cap, fc) in enumerate(gl): panel(pth, DM+(i % 3)*(gw+12), 242-(i//3)*(gh+12), gw, gh, fc, cap)
        c.showPage()
    # 12 cta
    page[0] += 1
    c.drawImage(gradient_photo(f"{IM}/qs_p16_0.png", DW, DH, (0.5, 0.45), 0.0, 1.0, scale=2.5), 0, 0, DW, DH)  # gradiente vertical suave
    c.setFillColor(colors.Color(0, 0.08, 0.3, alpha=0.55)); c.rect(0, 0, DW, DH, stroke=0, fill=1)
    c.setFillColor(colors.white); c.roundRect(DM-10, DH-124, 150, 96, 8, stroke=0, fill=1); d_logo(c, DM-2, DH-34, 134)
    c.setFillColor(colors.white); c.setFont("Helvetica-Bold", 38); c.drawString(DM, 300, "Let’s plan your"); c.drawString(DM, 252, "experience in Spain")
    c.setFillColor(CREAM); c.setFont("Helvetica", 15); c.drawString(DM, 214, "Book a 20-minute call and tell us about your group.")
    y = 170
    for k, v in [("Book a call", CAL), ("Email", "joel.martinez@alwaysup.es"), ("Phone", "+1 (814) 329 1929"), ("Web", "alwaysup.es")]:
        c.setFillColor(CREAM); c.setFont("Helvetica-Bold", 10); c.drawString(DM, y, k.upper()); c.setFillColor(colors.white); c.setFont("Helvetica", 13); c.drawString(DM+90, y, v); y -= 26
    c.showPage(); c.save(); return out


# ================================================================== PROPUESTA PARA UN SOCIO / DISTRIBUIDOR (16:9, español)
def build_partner(nombre="Gonzalo", anio="2028", slug="Gonzalo-Argentina"):
    outdir = os.path.abspath(os.path.join(HERE, "..", "..", "01-clients", "propuestas")); os.makedirs(outdir, exist_ok=True)
    out = f"{outdir}/Always-Up-Propuesta-{slug}.pdf"
    c = canvas.Canvas(out, pagesize=(DW, DH)); c.setTitle(f"Always Up - Propuesta de colaboración para {nombre}"); c.setAuthor("Always Up")
    page = [0]

    def chrome(section):
        page[0] += 1; d_logo(c, DM, DH-24, 58)
        c.setFillColor(GREY); c.setFont("Helvetica-Bold", 8.5); c.drawRightString(DW-DM, DH-38, section.upper())
        c.setStrokeColor(colors.HexColor("#D5DAE5")); c.setLineWidth(0.8); c.line(DM, 36, DW-DM, 36)
        c.setFillColor(GREY); c.setFont("Helvetica", 8.5); c.drawString(DM, 20, "Always Up  ·  alwaysup.es  ·  joel.martinez@alwaysup.es"); c.drawRightString(DW-DM, 20, str(page[0]))

    def title(text, sub=None, sub_w=None):
        y = DH-92; c.setFillColor(NAVY); c.setFont("Helvetica-Bold", 27 if len(text) > 40 else 30); c.drawString(DM, y, text)
        c.setFillColor(RED); c.rect(DM, y-12, 46, 3.5, stroke=0, fill=1)
        if sub: para(c, sub, sty("sub", fontSize=12.5, leading=17, textColor=GREY), DM, y-24, sub_w or (DW-2*DM-30))

    def panel(path, x, y, w, h, focus=(0.5, 0.5), cap=None):
        c.drawImage(d_fit(path, w, h, focus), x, y, w, h)
        if cap:
            c.setFillColor(colors.Color(0, 0.08, 0.3, alpha=0.8)); c.rect(x, y, w, 20, stroke=0, fill=1)
            c.setFillColor(colors.white); c.setFont("Helvetica-Bold", 8); c.drawString(x+8, y+6.5, cap)

    def card(x, y_top, w, h, head, body, tag=""):
        c.setFillColor(LIGHT); c.roundRect(x, y_top-h, w, h, 6, stroke=0, fill=1); c.setFillColor(RED); c.rect(x, y_top-h, 4, h, stroke=0, fill=1)
        yy = y_top-17
        if tag:
            c.setFillColor(GREY); c.setFont("Helvetica-Bold", 7.6); c.drawString(x+16, yy, tag.upper()); yy -= 19
        c.setFillColor(NAVY); c.setFont("Helvetica-Bold", 14); c.drawString(x+16, yy, head)
        para(c, body, sty("cb", fontSize=10.2, leading=14), x+16, yy-10, w-28)

    # 1 portada
    page[0] += 1
    c.drawImage(d_fit(f"{IM}/qs_p04_0.png", DW-430, DH, (0.5, 0.5)), 430, 0, DW-430, DH)
    c.setFillColor(NAVY); c.rect(0, 0, 430, DH, stroke=0, fill=1); c.setFillColor(RED); c.rect(430, 0, 5, DH, stroke=0, fill=1)
    c.setFillColor(colors.white); c.roundRect(DM-10, DH-124, 150, 96, 8, stroke=0, fill=1); d_logo(c, DM-2, DH-34, 134)
    c.setFillColor(colors.white); c.setFont("Helvetica-Bold", 31); c.drawString(DM, 328, "Experiencias de fútbol"); c.drawString(DM, 290, "en España"); c.drawString(DM, 252, "para tu comunidad")
    c.setFillColor(CREAM); c.setFont("Helvetica-Oblique", 14); c.drawString(DM, 218, f"Propuesta de colaboración {anio}")
    c.setFillColor(colors.white); c.setFont("Helvetica", 11.5); c.drawString(DM, 192, f"Preparada para {nombre}  ·  Octubre 2026")
    d_crests(c, DM, 100, 44, 18, white_card=True)
    c.setFillColor(colors.white); c.setFont("Helvetica", 8.8); c.drawString(DM, 70, "Atlético de Madrid  ·  Real Sociedad  ·  Real Sporting de Gijón"); c.showPage()

    # 2 punto de partida
    chrome("Punto de partida"); title("Sumar, no sustituir", sub="Lo que hablamos en nuestra reunión, y lo que queremos construir juntos.", sub_w=520)
    for i, (h_, b_) in enumerate([("Tu red", "Familias, niños y clubes en Argentina, con grupos que ya viajan a España."), ("Tu objetivo", "Ver qué más podemos ofrecer a tu comunidad y cómo trabajar juntos a partir de %s." % anio),
                                  ("Nuestro punto de partida", "Tu 2027 ya está organizado. No venimos a cambiar nada de lo que funciona: venimos a sumar opciones.")]):
        card(DM, DH-150-i*118, 470, 104, h_, b_)
    panel(f"{IM}/tebro_p12_2.png", 548, 62, 358, 372, (0.5, 0.5), "CIUDAD DEPORTIVA · ATLÉTICO DE MADRID"); c.showPage()

    # 3 quiénes somos
    chrome("Quiénes somos"); title("Acceso real al fútbol profesional español")
    para(c, "Always Up conecta a equipos, entrenadores y jugadores de todo el mundo con entornos profesionales reales en España, a través de acuerdos directos con clubes de LaLiga.", sty("x", fontSize=13, leading=19, textColor=GREY), DM, DH-126, 800)
    cw = (DW-2*DM-40)/3
    for i, (img, n, d) in enumerate([(f"{IM}/tebro_p12_2.png", "Atlético de Madrid", "Ciudad Deportiva de Alcalá y residencia del club"), (f"{NW}/au_p03_0.png", "Real Sociedad", "Zubieta: una de las mejores canteras de Europa"), (f"{NW}/au_p03_7.png", "Real Sporting de Gijón", "Mareo: cantera y residencia")]):
        xx = DM+i*(cw+20); c.drawImage(d_fit(img, cw, 128), xx, 236, cw, 128)
        iw, ih = CREST_SZ[i]; chh = 38; cww = chh*iw/ih; c.drawImage(CRESTS[i], xx, 190, cww, chh, mask="auto")
        c.setFillColor(NAVY); c.setFont("Helvetica-Bold", 13); c.drawString(xx+cww+12, 212, n); para(c, d, sty("d", fontSize=10, leading=13, textColor=GREY), xx+cww+12, 204, cw-cww-14)
    for i, (h_, b_) in enumerate([("Instalaciones del club", "Entrenamientos y partidos en las instalaciones de los propios clubes."), ("Residencia incluida", "Alojamiento y comidas en la residencia del club, con supervisión."), ("Un solo interlocutor", "Nosotros coordinamos agenda, clubes y logística de principio a fin.")]):
        card(DM+i*(cw+20), 150, cw, 96, h_, b_)
    c.showPage()

    # 4 a medida
    chrome("Un programa a tu medida"); title("Tu comunidad, tu programa")
    para(c, "Gracias a nuestros acuerdos con el Atlético de Madrid, la Real Sociedad y el Real Sporting, y al uso de sus instalaciones y residencias, diseñamos el programa que tu comunidad necesite.", sty("m", fontSize=15, leading=22), DM, DH-130, 560)
    for i, (h_, b_) in enumerate([("Fechas y duración", "De unos días a una temporada completa."), ("Edades y nivel", "Desde categorías de base hasta juveniles y cuerpos técnicos."), ("Tamaño del grupo", "Equipos, selecciones, grupos mixtos con acompañantes."), ("Objetivos", "Competir, formarse, vivir la experiencia o abrir una vía profesional.")]):
        x = DM+(i % 2)*288; y = DH-232-(i//2)*92; c.setFillColor(LIGHT); c.roundRect(x, y-80, 276, 80, 6, stroke=0, fill=1); c.setFillColor(RED); c.rect(x, y-80, 4, 80, stroke=0, fill=1)
        c.setFillColor(NAVY); c.setFont("Helvetica-Bold", 13.5); c.drawString(x+16, y-26, h_); para(c, b_, sty("q", fontSize=10.2, leading=13.5, textColor=GREY), x+16, y-34, 246)
    panel(f"{NW}/au_p13_4.png", 640, 150, 266, 284, (0.5, 0.5), "SALA DE PRENSA · ATLÉTICO DE MADRID")
    c.setFillColor(NAVY); c.roundRect(DM, 62, 566, 56, 8, stroke=0, fill=1); c.setFillColor(colors.white); c.setFont("Helvetica-Bold", 13)
    c.drawString(DM+20, 95, "Si lo que imaginas no está en esta propuesta,"); c.setFillColor(CREAM); c.drawString(DM+20, 76, "lo estudiamos con los clubes.")
    c.showPage()

    # 5 formatos
    chrome("Formatos"); title("Lo que podemos montar contigo", sub="Cada formato se adapta a tu grupo. Fechas, duración y condiciones se definen contigo.", sub_w=620)
    cw = (DW-2*DM-32)/3; ch = 128
    fm = [("Team Experience", "Equipos que entrenan y compiten en las instalaciones de los clubes: sesiones, partidos, análisis y visitas al estadio.", "Equipos y clubes"),
          ("Giras y pretemporadas", "De 5 días a dos semanas, con partidos contra equipos de cantera y torneos opcionales como Donosti Cup o MadCup.", "Grupos con calendario propio"),
          ("Coach Experience", "Cuerpos técnicos que observan sesiones profesionales, asisten a masterclasses y conocen la metodología del club.", "Entrenadores y staff"),
          ("Programa Internacional Real Sociedad", "Inmersión en Zubieta: 1, 5 o 10 meses entrenando y viviendo en la cantera, con apoyo académico y clases de español.", "Jugadores"),
          ("Study & Play USA", "Evaluación deportiva, currículum y contacto con entrenadores universitarios y de high school, con apoyo en admisión.", "Jugadores y familias"),
          ("Campus en Argentina", "Entrenadores de los clubes viajan a vuestras instalaciones para dar un campus oficial. A estudiar según el número de participantes.", "Academias")]
    for i, (h_, b_, t_) in enumerate(fm):
        card(DM+(i % 3)*(cw+16), DH-168-(i//3)*(ch+14), cw, ch, h_, b_, t_)
    c.showPage()

    # 6 semana tipo
    chrome("Un ejemplo"); title("Una semana tipo en la residencia del Atlético", sub="Ejemplo real de cinco días. Cada programa se construye a medida de cada grupo.", sub_w=560)
    days = [("LUNES", "Llegada a Madrid, traslado a la residencia y charla de valores del club."), ("MARTES", "Entrenamiento colectivo por la mañana y partido contra un equipo de cantera por la tarde."),
            ("MIÉRCOLES", "Visionado de un entrenamiento, visita al estadio y museo del Metropolitano y partido."), ("JUEVES", "Entrenamiento por la mañana y partido; visionado del primer equipo si el calendario lo permite."),
            ("VIERNES", "Última sesión y salida.")]
    yy = DH-168
    for d_, t_ in days:
        c.setFillColor(RED); c.roundRect(DM, yy-14, 82, 20, 4, stroke=0, fill=1); c.setFillColor(colors.white); c.setFont("Helvetica-Bold", 8.8); c.drawCentredString(DM+41, yy-8, d_)
        para(c, t_, sty("dy", fontSize=11, leading=14.5), DM+96, yy+6, 440); yy -= 52
    c.setFillColor(LIGHT); c.roundRect(DM, 62, 536, 36, 6, stroke=0, fill=1); para(c, "<b>Incluido:</b> pensión completa en la residencia, todos los traslados y sesiones de hora y media cada día.", sty("inc", fontSize=10.5, leading=14), DM+14, 92, 510)
    panel(f"{IM}/tebro_p13_2.png", 620, 232, 286, 200, (0.5, 0.5), "ESTADIO · ATLÉTICO DE MADRID"); panel(f"{NW}/au_p05_0.png", 620, 62, 286, 160, (0.5, 0.5), "ZUBIETA · REAL SOCIEDAD"); c.showPage()

    # 7 formas de trabajar
    chrome("Colaboración"); title("Tres formas de trabajar juntos", sub="No hay un solo modelo. Elegimos contigo el que mejor encaje con tu comunidad.", sub_w=620)
    cw = (DW-2*DM-32)/3
    for i, (l_, h_, b_) in enumerate([("A", "Tú traes, nosotros operamos", "Presentas grupos, familias o clubes de tu red y nosotros nos encargamos de todo: programa, clubes, alojamiento, traslados y seguimiento."),
                                      ("B", "Programas con tu marca", "Programas diseñados para tu comunidad, con fechas y plazas por temporada, que presentas como propios con el respaldo de los clubes."),
                                      ("C", "Alianza anual", "Un calendario compartido para %s con varios servicios: equipos, entrenadores, jugadores y becas, planificado con tiempo." % anio)]):
        x = DM+i*(cw+16); y = DH-176; c.setFillColor(NAVY if i == 1 else LIGHT); c.roundRect(x, y-170, cw, 170, 6, stroke=0, fill=1); tc = colors.white if i == 1 else NAVY
        c.setFillColor(CREAM if i == 1 else RED); c.circle(x+26, y-30, 14, stroke=0, fill=1); c.setFillColor(NAVY if i == 1 else colors.white); c.setFont("Helvetica-Bold", 14); c.drawCentredString(x+26, y-35, l_)
        c.setFillColor(tc); c.setFont("Helvetica-Bold", 14); c.drawString(x+50, y-35, h_ if len(h_) < 26 else h_[:26]); 
        para(c, b_, sty("wb", fontSize=11.2, leading=16, textColor=(colors.white if i == 1 else INK)), x+18, y-62, cw-36)
    c.setFillColor(LIGHT); c.roundRect(DM, 120, DW-2*DM, 44, 6, stroke=0, fill=1); c.setFillColor(RED); c.rect(DM, 120, 4, 44, stroke=0, fill=1)
    para(c, "<b>Las condiciones se definen juntos</b> según el volumen, los servicios y las fechas. Primero entendemos tu comunidad, después ponemos números.", sty("cn", fontSize=11, leading=15), DM+18, 156, DW-2*DM-40); c.showPage()

    # 8 preguntas
    chrome("Para preparar la propuesta"); title("Lo que nos ayudaría saber", sub="Con tus respuestas preparamos una propuesta concreta, no genérica.", sub_w=620)
    qs = [("Tus grupos", "¿Qué edades, niveles y tipos de grupo mueves (equipos, familias, escuelas)?"), ("Volumen para %s" % anio, "¿Cuántas personas te gustaría mover y en qué ventanas del año?"),
          ("Lo que valoran", "¿Qué buscan hoy tus familias y clubes: competir, formarse, vivir la experiencia?"), ("Cómo viajan hoy", "¿Cómo organizas los viajes actuales y qué te gustaría mejorar?"),
          ("Presupuesto", "¿Qué rango por persona maneja tu comunidad?"), ("Otros servicios", "¿Te interesan también entrenadores, jugadores en residencia o becas en EEUU?")]
    for i, (h_, b_) in enumerate(qs):
        card(DM+(i % 2)*(DW-2*DM)//2+(8 if i % 2 else 0)-(0), DH-168-(i//2)*104, (DW-2*DM)//2-10, 92, h_, b_)
    c.showPage()

    # 9 pasos
    chrome("Siguientes pasos"); title("Cómo lo haríamos")
    sw = (DW-2*DM-42)/4
    for i, (t_, b_) in enumerate([("Llamada", "30 minutos para conocer tu comunidad, tus objetivos y tus fechas."), ("Propuesta", "Un programa escrito a tu medida, con opciones y condiciones."), ("Plan %s" % anio, "Calendario, reserva de fechas y primer grupo."), ("Seguimiento", "Revisamos cada experiencia contigo y mejoramos la siguiente.")]):
        x = DM+i*(sw+14); c.setFillColor(RED); c.circle(x+13, DH-190, 13, stroke=0, fill=1); c.setFillColor(colors.white); c.setFont("Helvetica-Bold", 13); c.drawCentredString(x+13, DH-195, str(i+1))
        c.setFillColor(NAVY); c.setFont("Helvetica-Bold", 14); c.drawString(x+34, DH-195, t_); para(c, b_, sty("pb", fontSize=10.8, leading=15, textColor=GREY), x+34, DH-208, sw-40)
    c.setFillColor(NAVY); c.roundRect(DM, 100, DW-2*DM, 150, 8, stroke=0, fill=1); c.setFillColor(colors.white); c.setFont("Helvetica-Bold", 20); c.drawString(DM+26, 214, "Proponemos una llamada esta semana o la próxima")
    para(c, "Dime qué día y a qué hora te viene bien en Argentina y nos adaptamos. Mi idea es salir de la llamada con un plan claro para %s." % anio, sty("ll", fontSize=13, leading=19, textColor=CREAM), DM+26, 192, DW-2*DM-52); c.showPage()

    # 10 cierre
    page[0] += 1
    c.drawImage(gradient_photo(f"{IM}/qs_p16_0.png", DW, DH, (0.5, 0.45), 0.0, 1.0, scale=2.5), 0, 0, DW, DH)
    c.setFillColor(colors.Color(0, 0.08, 0.3, alpha=0.55)); c.rect(0, 0, DW, DH, stroke=0, fill=1)
    c.setFillColor(colors.white); c.roundRect(DM-10, DH-124, 150, 96, 8, stroke=0, fill=1); d_logo(c, DM-2, DH-34, 134)
    c.setFillColor(colors.white); c.setFont("Helvetica-Bold", 36); c.drawString(DM, 300, "Construyamos juntos"); c.drawString(DM, 254, "tu plan para %s" % anio)
    c.setFillColor(CREAM); c.setFont("Helvetica", 15); c.drawString(DM, 214, "Cuéntanos tu comunidad y diseñamos el programa.")
    y = 168
    for k, v in [("Email", "joel.martinez@alwaysup.es"), ("Teléfono", "+1 (814) 329 1929"), ("Web", "alwaysup.es")]:
        c.setFillColor(CREAM); c.setFont("Helvetica-Bold", 10); c.drawString(DM, y, k.upper()); c.setFillColor(colors.white); c.setFont("Helvetica", 13); c.drawString(DM+90, y, v); y -= 26
    c.showPage(); c.save(); return out

# ================================================================== PROGRAMA DE 12 DÍAS (jugadores de 18 o más)
# Precio y condiciones: 00-company/catalogo-productos-2027.md (producto 4) y 02-sales/ficha-prueba-real-union.md.
# Se vende como programa de entrenamiento, nunca como prueba de pago (reglamento FIFA, art. 19ter.6).
PROG_PRECIO = "2.300 €"
PROG_TXT = {
    "es": dict(
        file="Always-Up-Programa-12-dias-Real-Union.pdf", title="ENTRENA EN ESPAÑA", mini="PROGRAMA DE 12 DÍAS",
        tag="Muestra tu nivel en España. Por ejemplo: 12 días entrenando en el Real Unión de Irún, club fundador de LaLiga en 1929.",
        intro="Para jugadores que terminan la universidad o quieren dar el salto al fútbol europeo. Vives 12 días como un jugador más: entrenas con el club, "
              "conoces cómo se trabaja en España y vuelves con vídeo e informe de tu nivel. Nosotros nos ocupamos de todo lo demás.",
        chips=["Varios clubes", "Los días que quieras", "Salto a Europa", "Desde enero de 2027"],
        h_inc="Qué incluye",
        inc=[("12 días entrenando con el club,", "con su cuerpo técnico y en el grupo que encaje con tu nivel."),
             ("Alojamiento y pensión completa", "en el piso del club, compartido con otros jugadores."),
             ("Recogida y despedida en el aeropuerto", "y acompañamiento de Always Up en español e inglés."),
             ("Vídeo de tus entrenamientos", "para tu perfil y para enseñar a otros clubes."),
             ("Informe final del cuerpo técnico:", "tu nivel y en qué tienes que mejorar."),
             ("Kit de entrenamiento del club:", "camiseta, pantalón y sudadera.")],
        price_t="Precio", price_b="por jugador, 12 días. Vuelos aparte.",
        h_steps="Cómo funciona",
        steps=[("Nos mandas tu vídeo", "Partidos recientes y tu currículum deportivo."), ("El club valida tu nivel", "Te decimos en unos días si encajas y en qué grupo."),
               ("Reservas tu plaza", "Eliges las fechas y reservas con una señal."), ("Vienes a entrenar", "Te recogemos en el aeropuerto y te acompañamos.")],
        h_know="Lo que tienes que saber",
        know=[("El club te ve entrenar cada día.", "Es una oportunidad real de enseñar lo que vales delante de un club español. No hay contratos prometidos: lo que pase después lo decide el club."),
              ("Otros clubes y otras duraciones.", "El Real Unión es un ejemplo: buscamos clubes según tu nivel, y puedes entrenar en varios, por ejemplo 20 días en distintos equipos. Para menores de 18, estancias de formación."),
              ("Plazas limitadas cada mes.", "Pocos jugadores a la vez, para que entrenes de verdad con el grupo."),
              ("Seguro:", "el del club cubre el campo y sus instalaciones; tú traes un seguro médico internacional."),
              ("Visado:", "EEUU y casi toda América Latina no lo necesitan para estancias cortas.")],
        trust="Always Up lleva equipos y entrenadores de todo el mundo al Atlético de Madrid, la Real Sociedad y el Sporting.",
        cta1="¿Te interesa? Escríbeme y lo vemos.", cta2="WhatsApp +1 (814) 329 1929  ·  joel.martinez@alwaysup.es  ·  Joel Martinez, Always Up"),
    "en": dict(
        file="Always-Up-12-Day-Program-Real-Union.pdf", title="TRAIN IN SPAIN", mini="12-DAY PROGRAM",
        tag="Show your level in Spain. For example: 12 days training at Real Unión de Irún, a founding club of LaLiga in 1929.",
        intro="For players finishing college or looking to take the step into European football. For 12 days you live like one of the squad: you train with the club, "
              "see how football is coached in Spain and leave with video and a report on your level. We take care of everything else.",
        chips=["Several clubs", "As many days as you want", "Next step in Europe", "From January 2027"],
        h_inc="What's included",
        inc=[("12 days training with the club,", "with their coaching staff, in the group that fits your level."),
             ("Accommodation and full board", "in the club's shared flat with other players."),
             ("Airport pick-up and drop-off,", "and support from Always Up in English and Spanish."),
             ("Video of your training sessions", "for your profile and to show other clubs."),
             ("Final report from the coaching staff:", "your level and what to work on."),
             ("Club training kit:", "shirt, shorts and sweatshirt.")],
        price_t="Price", price_b="per player, 12 days. Flights not included.",
        h_steps="How it works",
        steps=[("Send us your video", "Recent games and your playing CV."), ("The club checks your level", "Within a few days we tell you if you fit and in which group."),
               ("Book your place", "Pick your dates and book with a deposit."), ("Come and train", "We pick you up at the airport and look after you.")],
        h_know="Good to know",
        know=[("The club sees you train every day.", "It's a real chance to show what you can do in front of a Spanish club. No contract is promised: what happens next is the club's decision."),
              ("Other clubs and lengths.", "Real Unión is one example: we find clubs that fit your level, and you can train with several, for example 20 days with different teams. Development stays for under 18s."),
              ("Limited places each month.", "The club takes few players at a time, so you really train with the group."),
              ("Insurance:", "the club's policy covers anything on the pitch and at its facilities. You bring international medical insurance for common illness."),
              ("Visa:", "for short stays, many passports (US and most of Latin America) don't need one. We'll confirm it for yours.")],
        trust="Always Up takes teams and coaches from around the world to train with Atlético de Madrid, Real Sociedad and Sporting de Gijón.",
        cta1="Interested? Message me and let's talk.", cta2="WhatsApp +1 (814) 329 1929  ·  joel.martinez@alwaysup.es  ·  Joel Martinez, Always Up"),
}


def build_programa(lang="es"):
    t = PROG_TXT[lang]; out = f"{OUTDIR}/{t['file']}"; c = canvas.Canvas(out, pagesize=A4)
    c.setTitle("Always Up - " + t["mini"].title()); c.setAuthor("Always Up")
    y = f_hero(c, f"{NW}/au_p09_1.png", t["title"], t["tag"], (0.5, 0.0), hh=240, g0=0.50, g1=0.95, tb=70)
    y -= 12; h = para(c, t["intro"], BODY, M, y, W-2*M); y -= h+4
    y = f_chips(c, y, t["chips"]); y -= 8
    y = f_h2(c, t["h_inc"], y)
    pw = 150; colw = W-2*M-pw-14
    ytop = y
    yy = ytop
    for head, body in t["inc"]:
        c.setFillColor(RED); c.rect(M, yy-10, 5.5, 5.5, stroke=0, fill=1)
        hh_ = para(c, f"<b>{head}</b> {body}", BODY, M+15, yy, colw-15); yy -= hh_+4
    bx = W-M-pw; bh = 112
    c.setFillColor(NAVY); c.roundRect(bx, ytop-bh, pw, bh, 6, stroke=0, fill=1)
    c.setFillColor(CREAM); c.setFont("Helvetica-Bold", 9); c.drawString(bx+14, ytop-22, t["price_t"].upper())
    c.setFillColor(colors.white); c.setFont("Helvetica-Bold", 28)
    c.drawString(bx+14, ytop-56, PROG_PRECIO if lang == "es" else "€" + PROG_PRECIO.replace(" €", "").replace(".", ","))
    para(c, t["price_b"], sty("pb", fontSize=8.8, leading=11.5, textColor=colors.white), bx+14, ytop-66, pw-26)
    y = min(yy, ytop-bh) - 8
    y = f_h2(c, t["h_steps"], y); f_steps(c, y, t["steps"]); y -= 62
    y = f_h2(c, t["h_know"], y); y = f_bullets(c, t["know"], y, gap=4); y -= 4
    h = para(c, t["trust"], sty("tr", fontName="Helvetica-Oblique", fontSize=9, leading=12, textColor=GREY), M, y, W-2*M); y -= h+10
    f_cta(c, y, 50, t["cta1"], t["cta2"])
    f_footer(c); c.showPage(); c.save(); return out


# ================================================================== PROPUESTA GREYSTONES 2027 (cliente recurrente, en inglés)
# Precios del catálogo 2027 (anexo A1, A6 y A7). Antes de mandarla, Enrique confirma el precio de 5 días con el Atlético
# y si se mantiene el precio "desde" para un cliente de tres años.
GREY_P5 = "€1,950"; GREY_P7 = "€2,600"; GREY_STAFF = "€450"; GREY_MW = "€3,600"; GREY_SW = "€2,400"


# ================================================================== PROPUESTA TEAM EXPERIENCE (plantilla para cualquier club, en inglés)
# Uso: python3 materiales.py propuesta <ficha.json>   (ejemplo y campos en 01-clients/propuestas/fichas/)
# Precios por defecto: catálogo 2027 (anexo A1, A6 y A7). Hasta que Enrique confirme el precio de 5 días del Atlético,
# todo va como "from" y con la nota de precio final.
TEAM_DEFAULT = {
    "lang": "en",
    "hero_img": "au_p13_4.png", "hero_focus": [0.5, 0.5],
    "intro_h2": "Why Spain, and why with us",
    "intro": [
        ["Professional clubs:", "your players train with coaches from Atlético de Madrid, at the club's own facilities, and play against Spanish academy teams."],
        ["Everything sorted:", "residence, meals, transfers, insurance and a coordinator 24 hours a day. You only book flights."],
        ["Built for youth teams:", "we have been running these weeks since 2024, with a group programme and daily updates for families."],
    ],
    "quote": ["In 2026 we gained promotion to the Major division for the first time ever, and there's no doubt the Atlético experience played its part.",
              "Coach at Greystones (Ireland), after three years training with Always Up"],
    "proposal_h2": "Our proposal for 2027",
    "cards": [
        ["Madrid Week, 5 days<br/>from {P5} per player",
         "Our usual format. Atlético de Madrid: 3 training sessions with club coaches, a match against their academy, history and values talk, stadium and museum, club residence with full board."],
        ["Madrid Week, 7 days<br/>from {P7} per player",
         "The full Atlético week: 4 training sessions, 1 or 2 matches against their academy, a city afternoon and, if the calendar allows, a first-team match."],
        ["Staff Program<br/>from {STAFF} per coach per day",
         "While the team trains, your coaches spend 2 or 3 days with Atlético's coaching departments: methodology, planning and a corrected practical session."],
    ],
    "note": "<b>Coaches on their own:</b> Spanish Methodology Week (5 days at Atlético, from {MW} per coach) or a 3-day Short Week (from {SW}). "
            "One free staff place for every 15 paying players. Prices per person, flights not included. Final price confirmed once we have your dates and numbers.",
    "prices": {"P5": "€1,950", "P7": "€2,600", "STAFF": "€450", "MW": "€3,600", "SW": "€2,400"},
    "dates": [
        ["Easter 2027", "(Easter Sunday is 28 March): please confirm by 15 January 2027 so we can secure the residence."],
        ["Summer 2027:", "please confirm by 31 March 2027."],
        ["Payments:", "30% to book, 40% 90 days before arrival and 30% 30 days before."],
    ],
    "cta": ["Shall we hold your 2027 dates?", "Reply to this email or WhatsApp Joel: +1 (814) 329 1929"],
}


def build_propuesta_team(spec):
    s = {**TEAM_DEFAULT, **spec}
    s["prices"] = {**TEAM_DEFAULT["prices"], **spec.get("prices", {})}
    P = s["prices"]
    titulo = s["title"]
    out = s.get("out") or os.path.join("01-clients", "propuestas", "Always-Up-%s-Proposal.pdf" % s["slug"])
    out = out if os.path.isabs(out) else os.path.abspath(os.path.join(HERE, "..", "..", out))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    c = canvas.Canvas(out, pagesize=A4); c.setTitle("Always Up - %s proposal" % titulo.title()); c.setAuthor("Always Up")
    y = f_hero(c, f"{NW}/{s['hero_img']}", titulo, s["tagline"], tuple(s["hero_focus"]), hh=262, g0=0.30, g1=0.95, tb=70)
    y -= 14; y = f_h2(c, s["intro_h2"], y)
    y = f_bullets(c, [tuple(b) for b in s["intro"]], y, gap=3); y -= 4
    if s.get("quote"):
        f_quote(c, y, 70, s["quote"][0], s["quote"][1]); y -= 82
    y = f_h2(c, s["proposal_h2"], y)
    cards = s["cards"]; n = len(cards); cw = (W-2*M-8*(n-1))/n; ch = 118
    for i, (t, b) in enumerate(cards):
        f_card(c, M+i*(cw+8), y, cw, ch, t.format(**P), b.format(**P))
    y -= ch+8
    if s.get("note"):
        h = para(c, s["note"].format(**P), sty("gn", fontSize=8.8, leading=12, textColor=GREY), M, y, W-2*M); y -= h+14
    f_photo_row(c, [(f"{NW}/au_p01_0.png", "TRAINING IN MADRID", (0.5, 0.6)), (f"{NW}/au_p13_3.png", "PRESS ROOM · ATLÉTICO", (0.5, 0.6)),
                    (f"{IM}/tebro_p12_2.png", "SPORTS CITY · ATLÉTICO", (0.5, 0.5)), (f"{IM}/tebro_p07_2.png", "CLUB RESIDENCE", (0.5, 0.5))],
                y, min(110, y-56), "WHERE YOUR TEAMS TRAIN AND STAY")
    f_footer(c); c.showPage()

    y = f_mini_header(c, titulo)
    y = f_h2(c, "A real 5-day programme at Atlético de Madrid", y)
    y = schedule_grid(c, M, y, W-2*M, 52, [16, 58, 16, 90, 16], 7.2, 8.8, 7.4, short=True)
    f_legend(c, y-4, [(T_TRAIN, "Training"), (T_MATCH, "Matches"), (T_CLUB, "Club experience"), (T_MEAL, "Meals"), (T_TRAVEL, "Travel")]); y -= 22
    y = f_h2(c, "What's included", y)
    y = f_bullets(c, [("Atlético de Madrid:", "training with club coaches, matches against their academy (if the club accepts the level), history and values talk, stadium and museum, club certificate."),
                      ("Stay:", "official club residence with full board and laundry, all transfers in Madrid."),
                      ("Peace of mind:", "sports accident insurance (club) and travel medical insurance (ours), an Always Up coordinator 24 hours a day, daily photos for families and a video summary."),
                      ("Not included:", "flights, the official club kit (€49, optional), first-team tickets (at cost) and personal expenses.")], y, gap=3); y -= 4
    y = f_h2(c, "Dates and booking", y)
    y = f_bullets(c, [tuple(b) for b in s["dates"]], y, gap=3); y -= 8
    f_steps(c, y, [("Tell us", "Teams, age groups, rough numbers and preferred dates."), ("We check", "Availability with Atlético within a week."),
                   ("You book", "A 30% deposit holds your dates."), ("We handle it", "Programme, residence, transfers and families' info.")]); y -= 66
    f_cta(c, y, 50, s["cta"][0], s["cta"][1])
    f_footer(c); c.showPage(); c.save(); return out


def build_greystones():
    return build_propuesta_team({
        "title": "GREYSTONES 2027", "slug": "Greystones-2027",
        "tagline": "Your fourth year with Atlético de Madrid: a proposal for your teams and your coaching staff.",
        "intro_h2": "Three years together",
        "intro": [["2024:", "your coaches' Coach Experience and the club's first Team Experience at Atlético de Madrid."],
                  ["2025:", "four teams, two at Easter and two in June."],
                  ["2026:", "first promotion to the Major division, and a coach who said the trip played its part."]],
        "quote": ["In 2026 we gained promotion to the Major division for the first time ever, and there's no doubt the Atlético experience played its part.",
                  "Greystones coach, after three years training with Always Up"],
        "prices": {"P5": GREY_P5, "P7": GREY_P7, "STAFF": GREY_STAFF, "MW": GREY_MW, "SW": GREY_SW},
        "dates": [["Easter 2027", "(Easter Sunday is 28 March): please confirm by 15 January 2027 so we can secure the residence."],
                  ["June 2027:", "please confirm by 31 March 2027."],
                  ["Payments:", "30% to book, 40% 90 days before arrival and 30% 30 days before."]],
    })


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "todo"
    if what == "programa": print(build_programa("es")); print(build_programa("en"))
    if what == "greystones": print(build_greystones())
    if what == "propuesta":
        import json
        print(build_propuesta_team(json.load(open(sys.argv[2], encoding="utf-8"))))
    if what in ("fichas", "todo"): print(build_team()); print(build_team(borrador=True)); print(build_coach()); print(build_becas())
    if what in ("deck", "todo"): print(build_deck(False)); print(build_deck(True))
    if what == "partner": print(build_partner())

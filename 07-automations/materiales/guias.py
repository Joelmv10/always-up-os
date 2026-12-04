#!/usr/bin/env python3
"""Guías gratuitas de Always Up en PDF (regalo para la comunidad y la marca personal).

Uso:  python3 guias.py            # genera las 3 guías en 02-sales/assets/guias/
Reutiliza la marca y las utilidades de materiales.py. Contenido aquí mismo (una lista de bloques por guía).
Reglas (04/12/2026): sin "prueba", "trial" ni "fichar"; sin promesas; sin nombrar socios ni decir "agencia"; sin guiones largos.
Fotos: de momento las de la biblioteca de materiales; v2 con las fotos nuevas del Drive.
"""
import os
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from materiales import (A4, W, H, M, NAVY, RED, CREAM, INK, GREY, LIGHT, IM, NW, OUTDIR,
                        sty, para, fit, gradient_photo, f_logo, f_footer, f_mini_header)

OUT = os.path.join(OUTDIR, "guias")
BODY = sty("gb", fontSize=10.2, leading=14.8)
H2 = sty("gh2", fontName="Helvetica-Bold", fontSize=15.5, leading=19, textColor=NAVY)
TIP_T = sty("gtt", fontName="Helvetica-Bold", fontSize=9.6, leading=12.5, textColor=RED)
TIP_B = sty("gtb", fontSize=9.6, leading=13.4)
BOTTOM = 52


class Flow:
    def __init__(self, c, header):
        self.c = c; self.header = header; self.n = 0; self.new_page(first=True)

    def new_page(self, first=False):
        if not first:
            f_footer(self.c); self.c.showPage()
        self.y = f_mini_header(self.c, self.header) - 6

    def need(self, h):
        if self.y - h < BOTTOM: self.new_page()

    def h(self, text, style, w):  # alto que ocupará un párrafo
        from reportlab.platypus import Paragraph
        return Paragraph(text, style).wrap(w, 5000)[1]

    def h2(self, text):
        self.n += 1; t = f'<font color="#C6272F">{self.n:02d}</font>&nbsp;&nbsp;{text}'
        hh = self.h(t, H2, W-2*M); self.need(hh+60); self.y -= 8
        para(self.c, t, H2, M, self.y, W-2*M); self.y -= hh+8

    def p(self, text):
        hh = self.h(text, BODY, W-2*M); self.need(hh)
        para(self.c, text, BODY, M, self.y, W-2*M); self.y -= hh+7

    def ul(self, items, num=False):
        for i, it in enumerate(items):
            hh = self.h(it, BODY, W-2*M-20); self.need(hh)
            if num:
                self.c.setFillColor(NAVY); self.c.circle(M+7, self.y-6, 7, stroke=0, fill=1)
                self.c.setFillColor(colors.white); self.c.setFont("Helvetica-Bold", 8); self.c.drawCentredString(M+7, self.y-8.8, str(i+1))
            else:
                self.c.setFillColor(RED); self.c.rect(M+2, self.y-9, 5, 5, stroke=0, fill=1)
            para(self.c, it, BODY, M+20, self.y, W-2*M-20); self.y -= hh+5
        self.y -= 3

    def tip(self, title, text, label="CONSEJO"):
        w = W-2*M-30; hb = self.h(text, TIP_B, w); ht = self.h(f"{label} · {title}", TIP_T, w); hh = ht+hb+22
        self.need(hh+6); self.y -= 4
        self.c.setFillColor(CREAM); self.c.roundRect(M, self.y-hh, W-2*M, hh, 6, stroke=0, fill=1)
        self.c.setFillColor(RED); self.c.rect(M, self.y-hh, 4, hh, stroke=0, fill=1)
        para(self.c, f"{label} · {title}", TIP_T, M+16, self.y-10, w)
        para(self.c, text, TIP_B, M+16, self.y-12-ht, w); self.y -= hh+12

    def check(self, title, items):
        cw = (W-2*M-12)/2; rows = (len(items)+1)//2
        hs = [self.h(t, sty("ck", fontSize=9.2, leading=12.4), cw-34) for t in items]
        rh = [max(hs[2*r:2*r+2])+12 for r in range(rows)]; hh = sum(rh)+34
        self.need(hh+6)
        self.c.setFillColor(LIGHT); self.c.roundRect(M, self.y-hh, W-2*M, hh, 6, stroke=0, fill=1)
        self.c.setFillColor(NAVY); self.c.setFont("Helvetica-Bold", 10.5); self.c.drawString(M+14, self.y-20, title)
        yy = self.y-32
        for r in range(rows):
            for k in range(2):
                i = 2*r+k
                if i >= len(items): continue
                x = M+14+k*(cw+6)
                self.c.setStrokeColor(NAVY); self.c.setLineWidth(1); self.c.rect(x, yy-11, 10, 10, stroke=1, fill=0)
                para(self.c, items[i], sty("ck", fontSize=9.2, leading=12.4), x+18, yy, cw-34)
            yy -= rh[r]
        self.y -= hh+12

    def photos(self, items, h=120):
        self.need(h+10); n = len(items); gap = 6; w = (W-2*M-gap*(n-1))/n
        for i, (path, cap) in enumerate(items):
            x = M+i*(w+gap); self.c.drawImage(fit(path, w, h), x, self.y-h, w, h)
            if cap:
                self.c.setFillColor(colors.Color(0, 0.08, 0.3, alpha=0.78)); self.c.rect(x, self.y-h, w, 15, stroke=0, fill=1)
                self.c.setFillColor(colors.white); self.c.setFont("Helvetica-Bold", 7); self.c.drawString(x+5, self.y-h+4.6, cap)
        self.y -= h+14

    def quote(self, text, src):
        w = W-2*M-66; hq = self.h(text, sty("gq", fontName="Helvetica-Oblique", fontSize=11, leading=15.5), w); hh = hq+38
        self.need(hh+6)
        self.c.setFillColor(NAVY); self.c.roundRect(M, self.y-hh, W-2*M, hh, 6, stroke=0, fill=1)
        self.c.setFillColor(RED); self.c.setFont("Times-Bold", 44); self.c.drawString(M+12, self.y-36, "“")
        para(self.c, text, sty("gq", fontName="Helvetica-Oblique", fontSize=11, leading=15.5, textColor=colors.white), M+50, self.y-12, w)
        para(self.c, src, sty("gqs", fontSize=8.2, textColor=CREAM), M+50, self.y-hh+18, w); self.y -= hh+12


def cover(c, img, focus, kicker, title, sub):
    c.drawImage(gradient_photo(img, W, H, focus, 0.25, 0.95, scale=2), 0, 0, W, H)
    c.setFillColor(colors.white); c.roundRect(M-8, H-104, 132, 82, 7, stroke=0, fill=1); f_logo(c, M, H-28, 116)
    c.setFillColor(RED); c.roundRect(M, 318, c.stringWidth(kicker, "Helvetica-Bold", 9)+20, 20, 4, stroke=0, fill=1)
    c.setFillColor(colors.white); c.setFont("Helvetica-Bold", 9); c.drawString(M+10, 324.5, kicker)
    para(c, title, sty("ct", fontName="Helvetica-Bold", fontSize=34, leading=38, textColor=colors.white), M, 300, W-2*M-20)
    para(c, sub, sty("cs", fontSize=13, leading=18, textColor=CREAM), M, 160, W-2*M-60)
    c.setFillColor(colors.white); c.setFont("Helvetica", 9); c.drawString(M, 50, "Joel Martinez · Always Up · alwaysup.es")
    c.showPage()


def closing(c, title, text, cta):
    c.drawImage(gradient_photo(f"{IM}/qs_p16_0.png", W, H, (0.5, 0.45), 0.0, 1.0, scale=2), 0, 0, W, H)
    c.setFillColor(colors.Color(0, 0.08, 0.3, alpha=0.55)); c.rect(0, 0, W, H, stroke=0, fill=1)
    c.setFillColor(colors.white); c.roundRect(M-8, H-104, 132, 82, 7, stroke=0, fill=1); f_logo(c, M, H-28, 116)
    para(c, title, sty("clt", fontName="Helvetica-Bold", fontSize=28, leading=33, textColor=colors.white), M, 470, W-2*M-40)
    para(c, text, sty("clx", fontSize=12, leading=17.5, textColor=colors.white), M, 360, W-2*M-60)
    c.setFillColor(RED); c.roundRect(M, 196, W-2*M, 64, 8, stroke=0, fill=1)
    para(c, cta, sty("clc", fontName="Helvetica-Bold", fontSize=13, leading=17, textColor=colors.white), M+18, 248, W-2*M-36)
    y = 160
    for k, v in [("Instagram", "@Joel_alwaysup"), ("WhatsApp", "+1 (814) 329 1929"), ("Email", "joel.martinez@alwaysup.es"), ("Web", "alwaysup.es")]:
        c.setFillColor(CREAM); c.setFont("Helvetica-Bold", 9.5); c.drawString(M, y, k.upper())
        c.setFillColor(colors.white); c.setFont("Helvetica", 12.5); c.drawString(M+100, y, v); y -= 24
    c.showPage()


def build(fname, header, cov, blocks, close):
    os.makedirs(OUT, exist_ok=True); out = f"{OUT}/{fname}"
    c = canvas.Canvas(out, pagesize=A4); c.setTitle(f"Always Up · {header.title()}"); c.setAuthor("Always Up")
    cover(c, *cov); fl = Flow(c, header)
    for b in blocks: getattr(fl, b[0])(*b[1:])
    f_footer(c); c.showPage(); closing(c, *close); c.save(); return out


# ================================================================== GUÍA 1: mostrar tu nivel en España (jugadores)
G_NIVEL = [
    ("p", "Cada año miles de jugadores sueñan con entrenar en España. Muy pocos llegan a hacerlo, y muchos de los que vienen no aprovechan la oportunidad porque nadie les explicó cómo funciona. "
          "Esta guía es lo que me habría gustado leer a mí. Soy Joel, jugador y cofundador de Always Up: llevamos jugadores, equipos y entrenadores de todo el mundo a clubes como el Atlético de Madrid, "
          "la Real Sociedad, el Sporting de Gijón o el Real Unión de Irún."),
    ("tip", "Sin humo", "Nadie puede prometerte un contrato, y quien te lo prometa a cambio de dinero te está engañando. Lo que sí puedes hacer es prepararte para que, cuando estés delante de un cuerpo técnico español, vean lo mejor de ti.", "ANTES DE EMPEZAR"),
    ("h2", "Qué mira un club español en un jugador de fuera"),
    ("p", "Los entrenadores españoles no se fijan solo en lo rápido que corres o en lo bien que golpeas. Se fijan en esto:"),
    ("ul", ["<b>Cómo entiendes el juego.</b> Dónde te colocas sin balón, si miras antes de recibir, si eliges bien cuándo pasar y cuándo conducir. En España se entrena mucho la toma de decisiones.",
            "<b>La intensidad desde el primer minuto.</b> El rondo del calentamiento ya cuenta. Quien entra frío al entrenamiento pierde la primera impresión.",
            "<b>Cómo te comunicas.</b> Hablar, pedir el balón, orientar a un compañero. El fútbol tiene su propio vocabulario y se nota quién lo usa.",
            "<b>La actitud.</b> Puntualidad, escuchar, repetir lo que te piden aunque no te guste y no buscar el lucimiento individual.",
            "<b>El físico, adaptado.</b> Más que la fuerza, la capacidad de repetir esfuerzos y recuperar rápido."]),
    ("photos", [(f"{IM}/tebro_p12_2.png", "CIUDAD DEPORTIVA · ATLÉTICO DE MADRID"), (f"{NW}/au_p05_0.png", "ZUBIETA · REAL SOCIEDAD")], 128),
    ("h2", "Tu vídeo: la carta de presentación"),
    ("p", "Muchos jugadores pierden su oportunidad antes de subir al avión por un mal vídeo. Un buen vídeo cumple estas reglas:"),
    ("ul", ["<b>De 3 a 5 minutos.</b> Nadie ve un vídeo de 15.",
            "<b>Lo mejor, en los primeros 30 segundos.</b> Si no engancha, no ven el resto.",
            "<b>Que se te vea:</b> marca con un círculo o una flecha quién eres al principio de cada jugada.",
            "<b>Lo que pide tu posición.</b> Un central: duelos, anticipación y salida de balón. Un mediocentro: recibir de espaldas, girarse y dar el pase. Un extremo: el uno contra uno y lo que hace al llegar al área.",
            "<b>Partidos recientes y de verdad.</b> Un golazo de hace tres años no dice cómo juegas hoy. Ten un partido entero a mano por si te lo piden."]),
    ("tip", "Graba en horizontal y desde arriba", "Pide a alguien que grabe desde la grada, en horizontal y sin zoom exagerado. El entrenador necesita ver lo que haces sin balón, no solo el momento en que la tocas."),
    ("check", "Tu currículum deportivo, en una página", ["Nombre, fecha de nacimiento y nacionalidad", "Pasaportes que tienes", "Posición y pierna buena", "Altura y peso", "Clubes y categorías de las últimas temporadas",
                                                     "Partidos, minutos, goles o asistencias", "Estudios", "Enlace a tu vídeo y tu contacto"]),
    ("h2", "Prepárate de 4 a 6 semanas antes"),
    ("p", "Llegar fuera de forma es el error más caro: vas a entrenar cada día a un ritmo que quizá no conoces."),
    ("ul", ["Sube el volumen poco a poco: 4 o 5 sesiones por semana.", "Mete cambios de ritmo y sprints repetidos, no solo carrera continua.",
            "Fuerza de piernas y de core para prevenir lesiones.", "Duerme y come bien: aquí no hay atajos.",
            "Aprende el vocabulario básico de campo en español: «sube», «tiempo», «hombre», «cambia», «vuelve»."]),
    ("h2", "Los papeles"),
    ("ul", ["<b>Pasaporte</b> en vigor durante toda la estancia.",
            "<b>Visado:</b> para estancias cortas, muchos pasaportes (EE. UU. y gran parte de América Latina) no lo necesitan. Compruébalo para el tuyo y mira si te piden una autorización de viaje electrónica antes de salir.",
            "<b>Seguro médico internacional</b> para todos los días que estés. Es obligatorio y puede ahorrarte mucho dinero.",
            "<b>Si tienes menos de 18 años,</b> viajas con la autorización de tus padres. Las normas de la FIFA protegen a los menores y, en general, no permiten que un club fiche a un menor de otro país salvo casos concretos. Para ti, venir a España es una etapa de formación: aprender, medirte y llevarte un informe de tu nivel para tu futuro (por ejemplo, una beca en EE. UU. o volver con 18 años)."]),
    ("h2", "Tus días en el club: cómo aprovecharlos"),
    ("ul", ["<b>Llega antes que nadie</b> y saluda a todo el mundo, utillero incluido.", "<b>Los dos primeros días, escucha más de lo que hablas.</b> Entiende qué pide el entrenador y hazlo.",
            "<b>Juega donde te pongan.</b> Si te piden otra posición, hazla con la mejor cara. Se nota quién se adapta.", "<b>Pide feedback:</b> «¿Qué puedo mejorar?» al final de la sesión dice mucho de ti.",
            "<b>Fuera del campo también cuenta:</b> descanso, comida, puntualidad y nada de móvil en el vestuario.", "<b>Graba lo que puedas</b> (con permiso). El vídeo entrenando en un club español vale mucho para tu perfil."], True),
    ("tip", "El primer rondo", "El cuerpo técnico se forma una opinión en los primeros diez minutos del primer día. Entra al calentamiento como si fuera el minuto 90 de una final."),
    ("h2", "Lo que te llevas"),
    ("ul", ["<b>Tu nivel real,</b> medido contra jugadores españoles.", "<b>Un informe del cuerpo técnico:</b> qué haces bien y qué tienes que mejorar.",
            "<b>Vídeo</b> de tus entrenamientos.", "<b>Contactos y experiencia</b> para tus próximos pasos."]),
    ("p", "Lo que pase después lo decide el club. Hay jugadores que despiertan interés y otros que vuelven sabiendo exactamente qué les falta. Las dos cosas valen mucho."),
    ("h2", "Los 5 errores más comunes"),
    ("ul", ["Venir sin estar en forma y lesionarse el tercer día.", "Mandar un vídeo malo o de hace años.", "Fiarse de quien promete contratos a cambio de dinero.",
            "No adaptarse: querer jugar como en casa en vez de como pide el club.", "No preguntar nada y volver sin saber qué mejorar."], True),
]
CLOSE_NIVEL = ("¿Quieres mostrar tu nivel en España?",
               "En Always Up organizamos periodos de entrenamiento en clubes españoles según tu nivel, los días que quieras: por ejemplo 12 días en el Real Unión de Irún, o varios clubes en una misma estancia. "
               "El cuerpo técnico te ve entrenar cada día, tienes alojamiento y comidas, y te llevas vídeo e informe. Para los más jóvenes, estancias de formación en clubes españoles.",
               "Mándame tu vídeo y te digo con sinceridad qué opciones tienes.")

# ================================================================== GUÍA 2: el viaje de tu equipo a España (clubes)
G_EQUIPO = [
    ("p", "Un viaje a España puede ser el recuerdo de toda una generación de jugadores… o una semana cara de autobús y hotel. La diferencia está en cómo se prepara. "
          "Esta guía resume lo que hemos aprendido llevando equipos al Atlético de Madrid, la Real Sociedad y el Sporting de Gijón, para que tu club acierte a la primera."),
    ("quote", "In 2026 we gained promotion to the Major division for the first time ever, and there's no doubt the Atlético experience played its part.",
              "Sporting Greystones FC (Irlanda), tras tres años viajando con Always Up"),
    ("h2", "Decide para qué viajáis"),
    ("p", "Antes de mirar fechas o precios, el club tiene que tener claro el objetivo. De eso depende todo lo demás:"),
    ("ul", ["<b>Formación:</b> entrenar con técnicos de un club profesional y aprender su metodología.", "<b>Competición:</b> partidos contra academias o un torneo (MadCup, Donosti Cup).",
            "<b>Cohesión y experiencia:</b> que el grupo viva algo juntos que no olvidará.", "<b>Pretemporada:</b> preparar la temporada con carga de trabajo real."]),
    ("tip", "Una sola prioridad", "Un viaje que quiere hacerlo todo acaba sin hacer nada bien. Elegid una prioridad y construid la semana alrededor de ella."),
    ("h2", "Cuándo viajar"),
    ("ul", ["<b>Semana Santa:</b> la ventana más pedida por clubes de Irlanda y Reino Unido. Se reserva antes de mediados de enero.",
            "<b>Verano (junio y julio):</b> ideal para clubes de EE. UU. y para torneos. Ojo: en julio las canteras paran y no hay partidos de Liga.",
            "<b>Temporada (septiembre a mayo):</b> la mejor época para ver las academias en plena actividad y partidos del primer equipo.",
            "<b>Antelación:</b> de 3 a 6 meses para grupos. Con menos de 2 meses, muchas instalaciones ya no tienen hueco."]),
    ("photos", [(f"{IM}/qs_p05_0.png", "ZUBIETA · REAL SOCIEDAD"), (f"{NW}/au_p03_7.png", "MAREO · REAL SPORTING"), (f"{IM}/tebro_p13_2.png", "ESTADIO DE LA ACADEMIA · ATLÉTICO")], 112),
    ("h2", "Elige club y ciudad"),
    ("p", "No todos los viajes tienen que ser a Madrid. Cada club ofrece algo distinto:"),
    ("ul", ["<b>Atlético de Madrid:</b> la marca más reconocida, residencia oficial del club y la ciudad con más fútbol de Europa.",
            "<b>Real Sociedad (San Sebastián):</b> Zubieta, una de las mejores canteras de Europa, y la opción natural si vais a la Donosti Cup.",
            "<b>Sporting de Gijón:</b> Mareo, una escuela histórica, con residencia en las propias instalaciones.",
            "<b>RC Deportivo (A Coruña):</b> paquete con todo incluido y, en temporada, entrada a un partido de LaLiga."]),
    ("h2", "Qué tiene que incluir un buen programa"),
    ("check", "La lista que debes pedir por escrito", ["Entrenamientos con técnicos del club (no solo alquiler de campo)", "Partidos contra academias de nivel parecido",
                                                    "Alojamiento y pensión completa", "Traslados en autobús autorizado", "Seguro de accidentes deportivos", "Visita al estadio y al museo",
                                                    "Una persona de contacto las 24 horas", "Programa hora a hora antes de viajar"]),
    ("tip", "Pregunta quién entrena a tus jugadores", "Hay viajes que venden «entrenar en el Atlético» y luego son monitores en un campo alquilado. Pide que el programa diga quién dirige las sesiones y dónde.", "CUIDADO"),
    ("h2", "El presupuesto, sin sorpresas"),
    ("ul", ["<b>Separa lo que incluye el programa</b> (club, alojamiento, comidas, traslados en España) de los vuelos, que casi siempre van aparte.",
            "<b>Entrenadores y delegados:</b> pregunta si viajan gratis o a precio reducido por cada grupo de jugadores.",
            "<b>Reserva y pagos:</b> lo normal es una señal al reservar y el resto unas semanas antes del viaje.",
            "<b>Busca financiación:</b> rifas, patrocinadores locales y aportaciones de las familias por plazos. Empezad con tiempo."]),
    ("h2", "Las familias: seguridad y comunicación"),
    ("p", "Si viajan menores, los padres necesitan confianza antes que nada. Un club que comunica bien llena el viaje:"),
    ("ul", ["Una reunión con las familias con el programa, el alojamiento y quién acompaña al grupo.", "Autorizaciones de viaje, fichas médicas y seguro de cada jugador.",
            "Normas claras de convivencia y horarios.", "Un canal de mensajes con fotos cada día durante el viaje.",
            "Pregunta al organizador por su protocolo de protección del menor y por los certificados de su personal."], True),
    ("h2", "Saca partido a la vuelta"),
    ("ul", ["Una charla de los entrenadores con lo que aprendieron de la metodología.", "Un vídeo resumen para las familias y para las redes del club.",
            "Aplicad una idea concreta del club español en vuestros entrenamientos.", "Empezad a preparar el viaje del año siguiente: los clubes que repiten consiguen mejores fechas."]),
]
CLOSE_EQUIPO = ("¿Preparamos el viaje de tu equipo?",
                "En Always Up organizamos semanas de entrenamiento para equipos en el Atlético de Madrid, la Real Sociedad, el Sporting de Gijón y el RC Deportivo, con técnicos del club, partidos contra sus academias, "
                "alojamiento, comidas y traslados. Una sola persona de contacto de principio a fin.",
                "Cuéntanos vuestro grupo y fechas, y te preparamos un plan a medida.")

# ================================================================== GUÍA 3: becas en EE. UU. (familias)
G_BECAS = [
    ("p", "Estudiar en una universidad de EE. UU. y seguir compitiendo es una de las mejores oportunidades que tiene hoy un deportista. Pero el proceso está lleno de mitos, prisas y promesas. "
          "Esta guía explica cómo funciona de verdad, para que tu familia decida con información."),
    ("tip", "Nadie puede garantizarte una beca", "Depende de tu nivel, tus notas y el interés de los entrenadores. Desconfía de quien te asegure una beca completa antes de haberte evaluado.", "ANTES DE EMPEZAR"),
    ("h2", "Cómo es el sistema"),
    ("p", "Hay casi 2.000 universidades y colleges con equipo de fútbol, repartidos en varias ligas con niveles, reglas y presupuestos muy distintos:"),
    ("ul", ["<b>NCAA División I:</b> el nivel más alto y el más exigente, deportiva y académicamente.", "<b>NCAA División II:</b> muy buen nivel, con becas deportivas y mucha presencia internacional.",
            "<b>NCAA División III:</b> sin becas deportivas, pero con ayudas académicas que pueden ser muy altas.", "<b>NAIA:</b> universidades más pequeñas, con becas y procesos más flexibles.",
            "<b>NJCAA (junior colleges):</b> dos años, más asequibles, y un trampolín muy usado hacia universidades de cuatro años."]),
    ("photos", [(f"{NW}/au_p09_1.png", "JUGADORES ESPAÑOLES EN LA UNIVERSIDAD"), (f"{NW}/au_p09_0.png", "COMPITIENDO EN EE. UU.")], 132),
    ("h2", "Lo que mucha gente no sabe"),
    ("ul", ["<b>La mayoría de becas son parciales.</b> Es lo normal. El objetivo no es el 100 %, es el mejor equilibrio entre nivel deportivo, universidad y coste para tu familia.",
            "<b>Las ayudas se suman:</b> beca deportiva, ayuda académica por notas y otras ayudas de la universidad.",
            "<b>El momento importa.</b> Los entrenadores suelen decidir de 12 a 18 meses antes de que el jugador empiece. Empezar tarde no lo cierra todo, pero limita opciones.",
            "<b>El deporte no es lo único que se evalúa.</b> Pesan las notas, el nivel de inglés y tener vídeo reciente de partidos."]),
    ("h2", "El calendario ideal"),
    ("ul", ["<b>De 18 a 24 meses antes:</b> evaluación honesta de nivel y notas, y primer vídeo.", "<b>De 12 a 18 meses antes:</b> perfil deportivo, contacto con entrenadores y examen de inglés.",
            "<b>De 6 a 12 meses antes:</b> ofertas, comparación de costes reales y elección.", "<b>De 3 a 6 meses antes:</b> admisión, documentación y visado de estudiante."], True),
    ("tip", "Empieza por el expediente", "Un jugador muy bueno con malas notas tiene menos puertas que uno bueno con buen expediente. Las notas de los últimos cursos cuentan desde ya."),
    ("h2", "Qué necesita un entrenador para fijarse en ti"),
    ("check", "Tu kit de reclutamiento", ["Vídeo de 3 a 5 minutos, reciente", "Un partido completo disponible", "Expediente académico traducido", "Resultado de inglés (o fecha del examen)",
                                         "Currículum deportivo de una página", "Datos físicos y posición", "Calendario de tus próximos partidos", "Un correo y teléfono que contesten rápido"]),
    ("h2", "Cómo comparar ofertas"),
    ("ul", ["Fíjate en el <b>coste real por año</b> (matrícula, alojamiento, comida, seguro y viajes menos todas las ayudas), no en el porcentaje de beca.",
            "Pregunta cuántos minutos juegan los de tu posición y cuántos internacionales hay en la plantilla.", "Mira la carrera que vas a estudiar: el fútbol dura cuatro años; el título, toda la vida.",
            "Habla con jugadores que estén allí ahora."]),
    ("h2", "Los errores más comunes"),
    ("ul", ["Empezar en el último año de instituto.", "Mandar el mismo correo a 300 entrenadores.", "Un vídeo largo y sin identificar al jugador.",
            "Elegir solo por el nombre de la universidad o por el porcentaje de beca.", "Dejar el inglés para el final."], True),
    ("p", "<font size=8 color='#5B6270'>Cifras aproximadas de la NCAA, la NAIA y la NJCAA; pueden variar cada temporada.</font>"),
]
CLOSE_BECAS = ("¿Quieres saber qué opciones reales tienes?",
               "En Always Up evaluamos tu vídeo, tu nivel y tus notas, y te decimos con honestidad qué es realista. Te acompañamos en el perfil, el contacto con entrenadores, la admisión y la llegada a EE. UU.",
               "Mándame tu vídeo y tu curso, y te digo por dónde empezar.")


if __name__ == "__main__":
    print(build("Guia-Always-Up-Mostrar-tu-nivel-en-Espana.pdf", "GUÍA · MOSTRAR TU NIVEL EN ESPAÑA",
                (f"{NW}/au_p13_5.png", (0.5, 0.5), "GUÍA GRATUITA PARA JUGADORES", "Cómo mostrar tu nivel en España",
                 "Lo que mira un club español, cómo preparar tu vídeo y cómo aprovechar cada entrenamiento."), G_NIVEL, CLOSE_NIVEL))
    print(build("Guia-Always-Up-Viaje-de-equipo-a-Espana.pdf", "GUÍA · EL VIAJE DE TU EQUIPO A ESPAÑA",
                (f"{NW}/au_p05_0.png", (0.5, 0.5), "GUÍA GRATUITA PARA CLUBES", "Cómo organizar el viaje de tu equipo a España",
                 "Objetivo, fechas, club, presupuesto y familias: todo lo que hay que decidir para que la semana valga la pena."), G_EQUIPO, CLOSE_EQUIPO))
    print(build("Guia-Always-Up-Becas-en-EEUU.pdf", "GUÍA · BECAS EN EE. UU.",
                (f"{NW}/au_p09_1.png", (0.5, 0.3), "GUÍA GRATUITA PARA FAMILIAS", "Becas deportivas en EE. UU.: cómo funciona de verdad",
                 "El sistema, el calendario, lo que pide un entrenador y cómo comparar ofertas."), G_BECAS, CLOSE_BECAS))

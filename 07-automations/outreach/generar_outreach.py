#!/usr/bin/env python3
"""Construye las pestañas de trabajo del CRM (01-clients/crm-ventas.xlsx) a partir de datos versionados en este archivo.

Uso:  python3 generar_outreach.py        (cerrar el Excel antes)
Genera / reescribe (idempotente):
  LEEME, Calendario diario, Textos para copiar, Plan por servicio, Verificación
  + actualiza 'Segmento A - Clubes' (contactos, emails, estados) y las metas de 'Hoy'.
Validaciones automáticas: sin placeholders, sin guiones largos ni palabras de "tono IA", longitud, saludo de una sola persona.
Para añadir un club: añadir una entrada a PROSPECTS y ejecutar de nuevo.
"""
import datetime as dt
from copy import copy as copy_style
import math
import os
import re
import subprocess
from zoneinfo import ZoneInfo

import openpyxl
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

HERE = os.path.dirname(os.path.abspath(__file__))
CRM = os.path.join(HERE, "..", "..", "01-clients", "crm-ventas.xlsx")
D = dt.date
NY = ZoneInfo("America/New_York")
TODAY_BUILD = D(2026, 10, 13)

NAVY = "0B1F3A"; RED = "C8102E"; GREY = "F2F2F2"; LBLUE = "E8F1FB"; LYEL = "FFF6DD"; LORG = "FDE9D9"; LGRN = "E7F4EA"
thin = Side(style="thin", color="D0D0D0")
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)

SIG = ("Joel Martinez\nFounder, Always Up\n"
       "joel.martinez@alwaysup.es | +1 (814) 329 1929 | alwaysup.es")
SIG_FR = SIG

# ------------------------------------------------------------------ prospectos
PROSPECTS = [
    dict(key="homefarm", club="Home Farm FC (chicas U13-U15)", short="Home Farm FC", tz="Europe/Dublin", lang="en", sent=True,
         e1=D(2026, 10, 13), to="homefarmfc@gmail.com", greet="Hi all,", person=None,
         subj="Bringing Home Farm FC to train with Atlético de Madrid & Real Sociedad in Spain", linkedin=None,
         dm="Facebook o Instagram de Home Farm FC"),
    dict(key="hastings", club="Hastings United (Girls Academy)", short="Hastings United", tz="Europe/London", lang="en", sent=True,
         e1=D(2026, 10, 13), to="georgia.townsend@hastingsunited.com", greet="Hi Georgia,", person="Georgia Townsend (Head of Girls Academy)",
         subj="Bringing Hastings United's Girls Academy to train with LaLiga clubs in Spain",
         linkedin=(D(2026, 10, 20), "Georgia Townsend", "https://www.linkedin.com/in/georgia-townsend-5b17321a4/", "Media: figura en East Sussex College Group, que patrocina la academia. Antes de conectar, comprueba que su perfil habla de fútbol, Hastings o la academia; si no, no conectes."), dm="Instagram de Hastings United"),
    dict(key="soreide", club="Søreide IL", short="Søreide IL", tz="Europe/Oslo", lang="en", sent=False,
         e1=D(2026, 10, 14), to="fotball@soreideil.no", greet="Hi Marius and Gunn,", person="Marius Engen (sportslig leder) / Gunn Eklund Breisnes (leder)",
         subj="A week in Spain for Søreide's youth teams", linkedin=None, dm="Facebook o Instagram de Søreide IL",
         e1_body="""{greet}

I'm Joel, I run Always Up. My first email bounced from your youth committee address, so I'm writing to you directly.

We take youth teams to Spain for a week of training at Atlético de Madrid and Real Sociedad facilities, with matches against local academy sides and accommodation and meals all sorted.

I saw Søreide was down for the Costa Daurada Cup this summer, so Spain may already be on your radar. Sporting Greystones in Ireland won promotion to the Major division for the first time after a few years with us.

Would you be up for a quick call next week? Or I can send a short overview first if that's easier.

Best,
{sig}"""),
    dict(key="holbeach", club="Holbeach United", short="Holbeach United", tz="Europe/London", lang="en", sent=False,
         e1=D(2026, 10, 14), to="callum@holbeachunitedacademy.com", greet="Hi Callum,", person="Callum Lawe (Vice Chairman, Football & Education Academy)",
         subj="A week in Spain for Holbeach's academy squads", linkedin=None, dm="Instagram @holbeachunitedcsa", stop_after_e1=True,
         e1_body="""{greet}

I'm Joel, I run Always Up. We take youth teams to Spain for a week of training at Atlético de Madrid and Real Sociedad facilities, with matches against local academy sides, a stadium tour, and accommodation and meals all sorted.

I saw Holbeach was down for the Costa Daurada Cup this year, and your Football & Education Academy made me think a week like this could suit your older squads.

Sporting Greystones in Ireland have travelled with us since 2024, and their coaches say the week at Atlético played a part in their first ever promotion to the Major division.

Would you be up for a quick call next week? If you'd rather see the details first, I'm happy to send a short overview.

Best,
{sig}"""),
    dict(key="holbeach_dan", club="Holbeach United (Dan Lester)", short="Holbeach United", tz="Europe/London", lang="en", sent=False,
         e1=D(2026, 10, 21), to="dan@holbeachunitedacademy.com", greet="Hi Dan,", person="Dan Lester (director y responsable de educación de la Football & Education Academy)",
         subj="A week in Spain for Holbeach's academy squads",
         linkedin=[(D(2026, 10, 22), "Dan Lester", "Pega en el buscador de LinkedIn: Dan Lester Holbeach United", "Sin enlace directo (no sale en buscadores). Comprueba que el perfil dice Holbeach United."),
                   (D(2026, 10, 22), "Callum Lawe", "Pega en el buscador de LinkedIn: Callum Lawe Masar Athletic", "Sin enlace directo. Se ha ido a Abu Dhabi a montar Masar Athletic (fútbol y educación). Comprueba que menciona Holbeach o Masar.",
                    "Hi Callum, I'm Joel from Always Up. I emailed you at Holbeach before seeing you'd moved to Masar Athletic, congratulations. If your players ever want to train in Spain, I'd be glad to help. Joel")],
         dm="Instagram @holbeachunitedcsa",
         e1_body="""{greet}

I'm Joel, I run Always Up. I wrote last week to Callum Lawe, but I understand he has moved to Abu Dhabi, so I'm writing to you as the person leading the Football & Education Academy.

We take youth teams to Spain for a week of training at Atlético de Madrid and Real Sociedad facilities, with matches against local academy sides, a stadium tour, and accommodation and meals all sorted.

I saw Holbeach was down for the Costa Daurada Cup this year, and a week like this could suit your older squads. Sporting Greystones in Ireland have travelled with us since 2024, and their coaches say the week at Atlético played a part in their first ever promotion to the Major division.

Would you be up for a quick call? If you'd rather see the details first, I'm happy to send a short overview.

Best,
{sig}"""),
    dict(key="whitehaven", club="Whitehaven AFC (Juniors Girls U13-U15)", short="Whitehaven", tz="Europe/London", lang="en", sent=False,
         e1=D(2026, 10, 15), to="Luke.johnston@whitehavenafc.com", greet="Hi Luke,", person="Luke Johnston (Chairman)",
         subj="A week in Spain for Whitehaven's girls teams", linkedin=(D(2026, 10, 20), "Luke Johnston", "https://www.linkedin.com/in/lukerobertjohnston/", "Media baja: perfil de Luke Johnston en Whitehaven. Comprueba que menciona Whitehaven AFC (presidente) antes de conectar."), dm="Facebook de Whitehaven AFC (plan B si el email rebota)",
         e1_body="""{greet}

I'm Joel, I run Always Up. We take youth teams to Spain for a week of training at Atlético de Madrid and Real Sociedad facilities, with matches against local academy sides, a stadium tour, and accommodation and meals all sorted.

I saw Whitehaven was down for the Costa Daurada Cup this summer, and that the club has girls teams from under 9 up to under 16, so I thought this could be a good fit.

Would you be up for a quick call next week, or would you like a short overview first? And if you're not the right person, could you point me to whoever organises trips for the girls section?

Best,
{sig}"""),
    dict(key="maidstone", club="Maidstone United (Girls Development Centre)", short="Maidstone United", tz="Europe/London", lang="en", sent=False,
         e1=D(2026, 10, 15), to="info@maidstoneunited.co.uk", greet="Hi team,", person=None,
         subj="A question about the Girls Development Centre", linkedin=None, dm="Facebook o Instagram de Maidstone United", right=True,
         e1_body="""{greet}

I'm Joel, I run Always Up. We take youth teams to Spain for a week of training at Atlético de Madrid and Real Sociedad facilities, with matches against local academy sides, a stadium tour, and accommodation and meals all sorted.

I saw Maidstone United was down for the Costa Daurada Cup this summer and thought your Girls Development Centre could be a great fit. Could you point me to the right person to talk to about trips for the girls teams?

Sporting Greystones in Ireland have travelled with us since 2024 and won promotion to the Major division for the first time, so I'd be glad to share how it went for them.

Thanks a lot,
{sig}"""),
    dict(key="akranes", club="IA Akranes", short="ÍA Akranes", tz="Atlantic/Reykjavik", lang="en", sent=False,
         e1=D(2026, 10, 15), to="kfia@ia.is", greet="Hi ÍA team,", person=None,
         subj="A question about youth trips to Spain", linkedin=None, dm="Facebook o Instagram de ÍA Akranes", right=True,
         e1_body="""{greet}

I'm Joel, I run Always Up. We take youth teams to Spain for a week of training at Atlético de Madrid and Real Sociedad facilities, with matches against local academy sides, a stadium tour, and accommodation and meals all sorted.

I saw ÍA Akranes was down for the Costa Daurada Cup this year. Could you point me to the person who looks after trips abroad for your youth teams?

Sporting Greystones in Ireland have travelled with us since 2024 and won promotion to the Major division for the first time, so I'd be glad to share how it went for them.

Thanks a lot,
{sig}"""),
    dict(key="virtu", club="Virtu Academy", short="Virtu Academy", tz="Europe/London", lang="en", sent=False,
         e1=D(2026, 10, 20), to="info@virtuacademy.co.uk", greet="Hi team,", person="Mohammed Ayoub (director, según directorio; sin confirmar)",
         subj="A question about trips to Spain for Virtu", linkedin=None, dm="Instagram de Virtu Academy", right=True,
         pais="Reino Unido (Reading)", cat="Academia 5 a 16 años", motivo="En la lista de la Costa Daurada Cup (edición de Semana Santa 2026)", fuente="costadauradacup.com / virtuacademy.co.uk",
         e1_body="""{greet}

I'm Joel, I run Always Up. We take youth teams to Spain for a week of training at Atlético de Madrid and Real Sociedad facilities, with matches against local academy sides, a stadium tour, and accommodation and meals all sorted.

I saw Virtu Academy was down for the Costa Daurada Cup this year. Could you point me to the person who organises trips abroad for your teams?

Sporting Greystones in Ireland have travelled with us since 2024 and won promotion to the Major division for the first time, so I'd be glad to share how it went for them.

Thanks a lot,
{sig}"""),
    dict(key="porte", club="FC Porte d'Aquitaine", short="le FC Porte d'Aquitaine", tz="Europe/Paris", lang="fr", sent=False,
         e1=D(2026, 10, 20), to="math.bachowski.mb@gmail.com", greet="Bonjour Mathieu,", person="Mathieu Bachowski (responsable technique jeunes)",
         subj="Une semaine en Espagne pour les jeunes du FC Porte d'Aquitaine", linkedin=None, dm="Facebook du FC Porte d'Aquitaine", right=False,
         pais="Francia", cat="U15 y U17", motivo="En la lista de la Costa Daurada Cup (edición de verano 2026)", fuente="costadauradacup.com / fff.fr",
         e1_body="""{greet}

Je m'appelle Joel et je dirige Always Up. Nous emmenons des équipes de jeunes en Espagne pour une semaine d'entraînement dans les installations de l'Atlético de Madrid et de la Real Sociedad, avec des matchs contre des équipes de centres de formation locaux, la visite d'un stade, l'hébergement et les repas.

J'ai vu que le FC Porte d'Aquitaine était inscrit à la Costa Daurada Cup cet été, et je me suis dit que cela pourrait intéresser vos U15 ou U17. Un de nos clubs partenaires en Irlande a remporté son premier titre de champion après quelques années avec nous.

Auriez-vous quelques minutes pour un appel la semaine prochaine ? Sinon, je peux d'abord vous envoyer une courte présentation.

Cordialement,
{sig}"""),
]

# ----------------------------------------------------------- prospectos de EEUU
# Los emails a EEUU exigen (CAN-SPAM) dirección postal del remitente y forma de darse de baja.
# Mientras ADDRESS esté vacío, estos envíos NO se generan. Dirección fiscal de Quality Servix Premium SL (Joel, 4/11/2026).
ADDRESS = "Calle Colquide 6, 3, Esc 2, 28231 Las Rozas (Madrid), Spain"
SIG_US = SIG + "\nQuality Servix Premium SL | %s\nIf you'd rather not hear from me, just reply and I won't email you again." % ADDRESS

US_E1 = """{greet}

I'm Joel, I run Always Up. We take youth teams to Spain for a week of training at Atlético de Madrid and Real Sociedad facilities, with matches against local academy sides, a stadium tour, and accommodation and meals all sorted.

I saw {short} {hook}, and thought a week in Spain could be a great fit for your older age groups. Sporting Greystones in Ireland have travelled with us since 2024, and their coaches say the week at Atlético played a part in their first ever promotion to the Major division.

Would you be up for a quick call? If you'd rather see the details first, I'm happy to send a short overview.

Best,
{sig}"""

US_E1_RIGHT = """{greet}

I'm Joel, I run Always Up. We take youth teams to Spain for a week of training at Atlético de Madrid and Real Sociedad facilities, with matches against local academy sides, a stadium tour, and accommodation and meals all sorted.

I saw {short} {hook}, and understand {who} leads the program. Could you point me to them, or to whoever organises trips abroad for your older teams?

Sporting Greystones in Ireland have travelled with us since 2024 and won promotion to the Major division for the first time, so I'd be glad to share how it went for them.

Thanks a lot,
{sig}"""


def _us(key, club, short, tz, to, greet, person, estado, e1, right=None, hook="is part of MLS NEXT", li=None):
    d = dict(key=key, club=club, short=short, tz=tz, lang="en", sent=False, e1=e1, to=to, greet=greet, person=person,
             subj=("A week in Spain for %s's academy teams" % short) if not right else "A question about trips abroad for %s" % short,
             linkedin=None, dm="Instagram de %s" % short, us=True, estado=estado, pais="EEUU (%s)" % estado, cat="Club MLS NEXT",
             motivo="Miembro del directorio oficial de MLS NEXT; club independiente (no academia de franquicia MLS)", fuente="mlssoccer.com/mlsnext (lista de Joel) + web del club")
    if right:
        d["right"] = True
        d["e1_body"] = US_E1_RIGHT.replace("{who}", right).replace("{hook}", hook)
    else:
        d["e1_body"] = US_E1.replace("{hook}", hook)
    if li:
        d["linkedin"] = (e1 + dt.timedelta(days=2), li[0], li[1], li[2])
    return d


PROSPECTS_US = [
    _us("seacoast", "Seacoast United", "Seacoast United", "America/New_York", "iscott@seacoastunited.com", "Hi Iain,", "Iain Scott (Director of Coaching)", "New Hampshire", D(2026, 11, 3), hook="was down for the Donosti Cup in San Sebastián this summer", li=("Iain Scott", "Pega en el buscador de LinkedIn: Iain Scott Seacoast United", "Sin enlace directo. Comprueba que el perfil dice Seacoast United.")),
    _us("cedar", "Cedar Stars Academy", "Cedar Stars Academy", "America/New_York", "phil.swenda@cedarstars.com", "Hi Phil,", "Phil Swenda (Academy Director, Monmouth)", "Nueva Jersey", D(2026, 11, 3), li=("Phil Swenda", "Pega en el buscador de LinkedIn: Phil Swenda Cedar Stars Academy", "Sin enlace directo. Comprueba que dice Cedar Stars.")),
    _us("ifa", "Intercontinental Football Academy of New England", "IFA New England", "America/New_York", "mhardiman@ifanewengland.com", "Hi Matt,", "Matt Hardiman (consultas de chicos)", "Massachusetts", D(2026, 11, 3), li=("Matt Hardiman", "https://www.linkedin.com/in/matt-hardiman-3639a459/", "Alta: aparece como IFA New England (Boston).")),
    _us("ballistic", "Ballistic United", "Ballistic United", "America/Los_Angeles", "jerrylosson@busc.org", "Hi Jerry,", "Jerry Losson (MLS NEXT Director of Coaching)", "California", D(2026, 11, 4), li=("Jerry Losson", "Pega en el buscador de LinkedIn: Jerry Losson Ballistic United", "Sin enlace directo. Comprueba que dice Ballistic United.")),
    # 22/11: OK de Joel. Sustituye a Jerry Losson (rebotó el 20/11). Comprobado en busc.org/about/directory el 21/11. Mismo primer correo, solo cambia el saludo.
    _us("ballisticbrady", "Ballistic United (Brady Taylor)", "Ballistic United", "America/Los_Angeles", "bradytaylor@busc.org", "Hi Brady,", "Brady Taylor (Director of Player Development & Coaching Education)", "California", D(2026, 11, 24), li=("Brady Taylor", "Pega en el buscador de LinkedIn: Brady Taylor Ballistic United", "Comprueba que dice Ballistic United.")),
    # 23/11: OK de Joel ("OK Downtown"). La respuesta automática de info@dusc.net remite a Werner Dasbach (zona 3, U15 a U19 chicos). Texto del borrador 03-operations/borradores/2026-11-23-downtown-united.txt.
    _us("duscwerner", "Downtown United Soccer Club (Werner Dasbach)", "Downtown United", "America/New_York", "werner.dasbach@dusc.net", "Hi Werner,", "Werner Dasbach (director de la zona 3, U15 a U19 chicos)", "Nueva York", D(2026, 11, 24)),
    _us("delco", "FC Delco", "FC Delco", "America/New_York", "info@fcdelco.org", "Hi team,", "Jeff Zaun (Director de MLS NEXT; email personal sin confirmar)", "Pensilvania", D(2026, 11, 4), right="Jeff Zaun", li=("Jeff Zaun", "Pega en el buscador de LinkedIn: Jeff Zaun FC Delco", "Sin enlace directo. Comprueba que dice FC Delco.")),
    _us("jaguars", "Michigan Jaguars FC", "Michigan Jaguars", "America/New_York", "mo.hijazi@michiganjaguarsfc.com", "Hi Mo,", "Mo Hijazi (Director of Coaching, Dearborn; hay varias sedes)", "Míchigan", D(2026, 11, 4), li=("Mo Hijazi", "https://www.linkedin.com/in/mo-hijazi-757b3829/", "Media-alta: Dearborn, Míchigan; entrenador y director de coaching. Comprueba que menciona Michigan Jaguars.")),
    _us("loufusz", "Lou Fusz Athletic", "Lou Fusz Athletic", "America/Chicago", "matt.mueller@loufuszathletic.com", "Hi Matt,", "Matt Mueller (Director of Coaching and Competition)", "Misuri", D(2026, 11, 10), li=("Matt Mueller", "Pega en el buscador de LinkedIn: Matt Mueller Lou Fusz Athletic", "Nombre muy común: el perfil que sale en buscadores es de otra empresa. Comprueba que dice Lou Fusz Athletic.")),
    _us("slsg", "St. Louis Scott Gallagher", "St. Louis Scott Gallagher", "America/Chicago", "strittschuh@slsgsoccer.com", "Hi Steve,", "Steve Trittschuh (MLS NEXT Director)", "Misuri", D(2026, 11, 10), li=("Steve Trittschuh", "Pega en el buscador de LinkedIn: Steve Trittschuh St. Louis Scott Gallagher", "Sin enlace directo. Comprueba que dice Scott Gallagher.")),
    _us("cincyunited", "Cincinnati United Premier", "Cincinnati United", "America/New_York", "rhands@cincinnatiunitedsc.com", "Hi Reece,", "Reece Hands (Technical Director y MLS NEXT Director)", "Ohio", D(2026, 11, 10), li=("Reece Hands", "https://www.linkedin.com/in/reece-hands-39547419b/", "Alta: Boys Technical Director, Cincinnati United.")),
    _us("tbu", "Tampa Bay United", "Tampa Bay United", "America/New_York", "fgonzalez@tbusc.com", "Hi Fernando,", "Fernando Gonzalez (MLS NEXT Director)", "Florida", D(2026, 11, 11), li=("Fernando Gonzalez", "Pega en el buscador de LinkedIn: Fernando Gonzalez Tampa Bay United", "Nombre muy común: comprueba que dice Tampa Bay United.")),
    _us("bethesda", "Bethesda Soccer Club", "Bethesda SC", "America/New_York", "dbiss@bethesdasoccer.org", "Hi Derek,", "Derek Biss (Academy Director, MLS NEXT)", "Maryland", D(2026, 11, 11), li=("Derek Biss", "https://www.linkedin.com/in/derek-biss-8b518b11/", "Alta: MLSNext Academy Director, Bethesda Soccer Club.")),
    _us("walnut", "Walnut Creek Surf", "Walnut Creek Surf", "America/Los_Angeles", "mani@wcsc.org", "Hi Mani,", "Mani Salimpour (Director of Coaching)", "California", D(2026, 11, 17), hook="was down for the Donosti Cup in San Sebastián this summer", li=("Mani Salimpour", "Pega en el buscador de LinkedIn: Mani Salimpour Walnut Creek Surf", "Sin enlace directo. Comprueba que dice Walnut Creek Surf.")),
    _us("chicagofcu", "Chicago FC United", "Chicago FC United", "America/Chicago", "info@chicagofcunited.com", "Hi team,", "Jeff DeGroot (MLS NEXT Academy Director; email personal sin confirmar)", "Illinois", D(2026, 11, 17), right="Jeff DeGroot"),
    _us("sockers", "Sockers FC Chicago", "Sockers FC Chicago", "America/Chicago", "admin@sockersfcchicago.com", "Hi team,", "Oleg Vatchev (Director de Metodología MLS NEXT; email personal sin confirmar)", "Illinois", D(2026, 11, 11), right="Oleg Vatchev"),
]


# ------------------------------------------------- replanificación del 2/11/2026
# Joel se atrasó desde el 20/10: nada de lo previsto para esas fechas consta como enviado. Se reagenda desde el 3/11.
# Regla de volumen: hasta el 18/11, martes a jueves; desde el 19/11, lunes a viernes. Máximo 6 al día (dominio nuevo).
REBASE = D(2026, 11, 4)  # lo anterior que no se hizo queda como Saltado
HOY_A_MANO = None  # sin envíos a mano: los del 4/11 no salieron y se programan para el viernes 6/11
VIERNES_PUENTE = D(2026, 11, 6)  # St Kevin's, que no salió el 5/11
DIA_PROGRAMADO = D(2026, 11, 5)  # Joel programó todo lo atrasado para este jueves: no se reparte
VERSION = "22/11/2026"

ROSS = """{greet}

I'm Joel, I run Always Up. I read about your under 14s winning the Spirit of Football trophy on the Costa Brava this summer, so congratulations, that's a lovely one to win.

We take youth teams to Spain for a week of training at Atlético de Madrid and Real Sociedad facilities, with matches against local academy sides, a stadium tour, and accommodation and meals all sorted. If the club is thinking about another trip, it could be a different kind of week for the players.

Sporting Greystones in Ireland have travelled with us since 2024, and their coaches say the week at Atlético played a part in their first ever promotion to the Major division.

Would you be up for a quick call? Or I can send a short overview if that's easier.

Best,
{sig}"""

STKEVINS = """{greet}

I'm Joel, I run Always Up. I saw St Kevin's on the list for the Halloween Cup in Salou last week, so I thought I'd get in touch. Could you pass this on to Ken Donohoe, or let me know who looks after trips abroad?

We take youth teams to Spain for a week of training at Atlético de Madrid and Real Sociedad facilities, with matches against local academy sides, a stadium tour, and accommodation and meals all sorted.

Sporting Greystones in Ireland have travelled with us since 2024, and their coaches say the week at Atlético played a part in their first ever promotion to the Major division.

Thanks a lot,
{sig}"""

BALLYMUN = """{greet}

I'm Joel, I run Always Up. I saw Ballymun United on the list for the Halloween Cup in Salou last week, I hope it went well.

We take youth teams to Spain for a week of training at Atlético de Madrid and Real Sociedad facilities, with matches against local academy sides, a stadium tour, and accommodation and meals all sorted.

Sporting Greystones in Ireland have travelled with us since 2024, and their coaches say the week at Atlético played a part in their first ever promotion to the Major division.

Are you the right person to talk to about trips abroad, or is there someone else at the club I should speak to?

Thanks a lot,
{sig}"""

BOLLINGTON = """{greet}

I'm Joel, I run Always Up. I saw Bollington United on the list for the Halloween Cup in Salou recently, so Spain is clearly on the club's radar.

We take youth teams to Spain for a week of training at Atlético de Madrid and Real Sociedad facilities, with matches against local academy sides, a stadium tour, and accommodation and meals all sorted.

Sporting Greystones in Ireland have travelled with us since 2024, and their coaches say the week at Atlético played a part in their first ever promotion to the Major division.

Would you be up for a quick call? If you'd rather see the details first, I'm happy to send a short overview.

Best,
{sig}"""

CRAMOND = """{greet}

I'm Joel, I run Always Up. I saw Cramond Girls are down for the Costa Daurada Cup in Salou at Easter, which sounds like a great trip for the players.

We take youth teams to Spain for a week of training at Atlético de Madrid and Real Sociedad facilities, with matches against local academy sides, a stadium tour, and accommodation and meals all sorted. It could be an idea for your next trip.

Could you point me to the person who looks after trips for the girls teams? My email is joel.martinez@alwaysup.es.

Thanks a lot,
{sig}"""

NJ14 = """{greet}

I'm Joel, I run Always Up, and I'm based here in New York. I saw NJ14 is taking girls teams to the Donosti Cup in San Sebastián next July.

We work with Real Sociedad, whose academy is in San Sebastián, as well as Atlético de Madrid. So I wondered whether a few days of training at their facilities around the tournament could be interesting for your players, with accommodation and meals all sorted.

We're close enough for a coffee or a quick call if you're open to it, or I can send a short overview first.

Best,
{sig}"""

NYEMPIRE = """{greet}

I'm Joel, I run Always Up, and I'm based here in New York. I saw NY Empire was building teams for the Donosti Cup in San Sebastián, so Spain is clearly on the club's radar.

We take youth teams to Spain for a week of training at Atlético de Madrid and Real Sociedad facilities, with matches against local academy sides, a stadium tour, and accommodation and meals all sorted.

As we're both here, I'd be happy to meet for a coffee or jump on a quick call. My email is joel.martinez@alwaysup.es.

Best,
{sig}"""

PROSPECTS += [
    dict(key="ross", club="Ross Juniors FC", short="Ross Juniors", tz="Europe/London", lang="en", sent=False, e1=D(2026, 11, 4),
         to="info@rossjuniorsfc.com", greet="Hi Jim,", person="Jim Loftus (Chairman 2026/27)", subj="Ross Juniors and a week in Spain", linkedin=None, dm="Redes de Ross Juniors",
         pais="Reino Unido (Ross-on-Wye)", cat="Sub 14 de gira por la Costa Brava", motivo="Sus sub 14 ganaron el Spirit of Football en la Costa Brava (Ross Gazette, 14/08/2026). Ya viajan a España.", fuente="rossgazette.com / rossjuniorsfc.com/committee", e1_body=ROSS),
    dict(key="stkevins", club="St Kevin's FC (Dublín)", short="St Kevin's", tz="Europe/Dublin", lang="en", sent=False, e1=D(2026, 11, 5),
         to="admin@skbfc.com", greet="Hi Sharon,", person="Sharon Mitchell (administradora); Ken Donohoe (Football & Facilities Director)", subj="A week in Spain for St Kevin's", right=True,
         linkedin=(D(2026, 11, 7), "Ken Donohoe", "Pega en el buscador de LinkedIn: Ken Donohoe St Kevin's", "Sin enlace directo. Comprueba que el perfil dice St Kevin's."), dm="Redes de St Kevin's",
         pais="Irlanda (Dublín)", cat="Fútbol base, cantera de referencia", motivo="En la lista de la Halloween Cup de Salou (octubre de 2026). Mercado irlandés, el mejor probado.", fuente="youngtalentsgroup.com / stkfc.ie/club-contacts", e1_body=STKEVINS),
    dict(key="ballymun", club="Ballymun United FC", short="Ballymun United", tz="Europe/Dublin", lang="en", sent=False, e1=D(2026, 11, 5),
         to="boconnor@ballymununitedfc.com", greet="Hi there,", person="Contacto del club (B. O'Connor, cargo sin confirmar)", subj="A week in Spain for Ballymun United", right=True, linkedin=None, dm="Facebook de Ballymun United",
         pais="Irlanda (Dublín)", cat="Fútbol base", motivo="En la lista de la Halloween Cup de Salou (octubre de 2026).", fuente="youngtalentsgroup.com / ddsl.ie", e1_body=BALLYMUN),
    dict(key="bollington", club="Bollington United FC", short="Bollington United", tz="Europe/London", lang="en", sent=False, e1=D(2026, 11, 10),
         to="chair@bollingtonunited.co.uk", greet="Hi David,", person="David Spruce (Chairperson)", subj="A week in Spain for Bollington United",
         linkedin=(D(2026, 11, 12), "David Spruce", "Pega en el buscador de LinkedIn: David Spruce Bollington United", "Sin enlace directo. Comprueba que el perfil dice Bollington."), dm="Redes de Bollington United",
         pais="Reino Unido (Cheshire)", cat="Fútbol base U7 a U18", motivo="En la lista de la Halloween Cup de Salou (octubre de 2026).", fuente="youngtalentsgroup.com / bollingtonunited.co.uk", e1_body=BOLLINGTON),
    dict(key="cramond", club="Cramond FC (Girls)", short="Cramond", tz="Europe/London", lang="en", sent=False, e1=D(2026, 11, 10), form=True, stop_after_e1=True,
         to="Formulario: cramondfootballclub.com/contact", greet="Hi team,", person="Sin nombre publicado: solo formulario", subj="A question about trips for the girls teams", linkedin=None, dm="Facebook de Cramond FC",
         pais="Reino Unido (Edimburgo)", cat="Equipos de chicas", motivo="Cramond Girls confirmadas en la Costa Daurada Cup de Semana Santa 2027 (noticia del 6/10/2026).", fuente="costadauradacup.com / cramondfootballclub.com", e1_body=CRAMOND),
]

PROSPECTS_US += [
    _us("nj14", "NJ14 International", "NJ14", "America/New_York", "international@nj14soccerclub.com", "Hi team,", "Programa internacional del club (sin nombre publicado)", "Nueva Jersey", D(2026, 11, 11)),
    _us("nyempire", "NY Empire FC", "NY Empire", "America/New_York", "Formulario: nyempirefc.com/about", "Hi Rob,", "Rob Mannino (Club President); Max Ferro (Head Coach y GM)", "Nueva York", D(2026, 11, 12),
        li=("Rob Mannino", "Pega en el buscador de LinkedIn: Rob Mannino NY Empire", "Sin enlace directo. Comprueba que dice NY Empire.")),
    _us("albion", "ALBION SC Santa Monica", "ALBION Santa Monica", "America/Los_Angeles", "info@albionscsantamonica.org", "Hi Federico,", "Federico Bianchi (Executive Director)", "California", D(2026, 12, 2), hook="was down for the Donosti Cup in San Sebastián this summer",
        li=("Federico Bianchi", "Pega en el buscador de LinkedIn: Federico Bianchi ALBION Santa Monica", "Sin enlace directo. Comprueba que dice ALBION.")),
    _us("capvalley", "Capital Valley FC", "Capital Valley", "America/Los_Angeles", "info@capvalleyfc.com", "Hi Dan,", "Dan Cox (Director of Coaching)", "California", D(2026, 12, 9), hook="was down for the Donosti Cup in San Sebastián this summer"),
    _us("ftl", "Fort Lauderdale United FC", "Fort Lauderdale United", "America/New_York", "thiago@ftlutd.com", "Hi Thiago,", "Thiago Oliveira (Academy Director)", "Florida", D(2026, 12, 8), hook="was down for the Donosti Cup in San Sebastián this summer",
        li=("Thiago Oliveira", "Pega en el buscador de LinkedIn: Thiago Oliveira Fort Lauderdale United", "Sin enlace directo. Comprueba que dice Fort Lauderdale.")),
]
for _p in PROSPECTS_US:
    if _p["key"] == "nj14":
        _p["e1_body"] = NJ14; _p["subj"] = "An idea around your Donosti Cup trip"; _p["motivo"] = "Lleva equipos de chicas a la Donosti Cup 2027 (y Gothia Cup). Club en Nueva Jersey, cerca de Joel. La Real Sociedad confirmó el 9/11 que puede recibirles alrededor del torneo."
    if _p["key"] == "nyempire":
        _p["e1_body"] = NYEMPIRE; _p["subj"] = "A week in Spain for NY Empire"; _p["form"] = True; _p["stop_after_e1"] = True; _p["motivo"] = "Preparó equipos para la Donosti Cup 2026. Club de Long Island, se puede quedar en persona."

# ------------------------------------------------- 10 clubes investigados el 4/11/2026
_TRIP = "We take youth teams to Spain for a week of training at Atlético de Madrid and Real Sociedad facilities, with matches against local academy sides, a stadium tour, and accommodation and meals all sorted."
_PROOF = "Sporting Greystones in Ireland have travelled with us since 2024, and their coaches say the week at Atlético played a part in their first ever promotion to the Major division."
_ASK = "Are you the right person to talk to about trips abroad, or is there someone else at the club I should speak to?"
_END = "Thanks a lot,\n{sig}"
# 20/11/2026: ángulo de Semana Santa para clubes irlandeses y británicos (texto C1 aprobado por Joel). Plazo real del Atlético: mediados de enero. Sustituye a _PROOF en el primer correo para no pasar de 160 palabras; la prueba de Greystones va en los follow-ups.
_EASTER = "Atlético ask us to confirm Easter groups by mid January, so if the club is thinking about a trip next Easter, now is a good moment to look at it."

KEADUE = "{greet}\n\nI'm Joel, I run Always Up. I read about your under 14 girls going to the Barcelona Cup, and the table quiz to help get them there. Well done to everyone involved.\n\n" + _TRIP + "\n\n" + _PROOF + "\n\n" + _ASK + "\n\n" + _END
CARRIGALINE = "{greet}\n\nI'm Joel, I run Always Up. I read in the Echo about your under 11 girls at the Barcelona Girls Cup in Salou, so congratulations, that's a lovely one to bring home. Could you pass this on to Alan Hennessy, or let me know who looks after trips abroad at the club?\n\n" + _TRIP + "\n\n" + _EASTER + "\n\n" + _END
LETTERKENNY = "{greet}\n\nI'm Joel, I run Always Up. I read about Letterkenny Rovers going out to the Barcelona Cup, so Spain isn't new for the club.\n\n" + _TRIP + "\n\n" + _EASTER + "\n\n" + _ASK + "\n\n" + _END
DALKEY = "{greet}\n\nI'm Joel, I run Always Up. I saw on your site that your under 14 girls played at the Barcelona Girls Cup in Salou a few years ago.\n\n" + _TRIP + "\n\n" + _EASTER + "\n\n" + _ASK + "\n\n" + _END
PANNAL = "{greet}\n\nI'm Joel, I run Always Up. I read about your under 11 girls raising almost £15,000 for their tournament in Barcelona, which is brilliant. Could you pass this on to Chris McVey, or to whoever looks after trips abroad?\n\n" + _TRIP + "\n\n" + _PROOF + "\n\nMy email is joel.martinez@alwaysup.es.\n\n" + _END
NYSC = "{greet}\n\nI'm Joel, I run Always Up, and I'm based here in New York. I saw NYSC's trip to the Donosti Cup, with stops in Barcelona and Madrid, so Spain is clearly on the club's radar.\n\n" + _TRIP + "\n\n" + _PROOF + "\n\nWe're close enough for a coffee or a quick call if you're open to it, or I can send a short overview first.\n\nBest,\n{sig}"
DUSC = "{greet}\n\nI'm Joel, I run Always Up, and I'm based here in New York too. I saw Downtown United had a team heading to the Donosti Cup this summer. Could you pass this on to Alex Keaney or Jose Luis Rebay, or to whoever looks after trips abroad?\n\n" + _TRIP + "\n\n" + _PROOF + "\n\n" + _END
WISCONSIN = "{greet}\n\nI'm Joel, I run Always Up. I saw that Wisconsin International takes a team of players overseas every year for the Donosti Cup in San Sebastián, which is a great thing to offer them.\n\nWe work with Real Sociedad, whose academy is in San Sebastián, as well as Atlético de Madrid. So I wondered whether a few days of training at their facilities around the tournament could add something to your trip, with accommodation and meals all sorted.\n\nWould you be up for a quick call? Or I can send a short overview first.\n\nBest,\n{sig}"
COLORADO = "{greet}\n\nI'm Joel, I run Always Up. I saw your CRYSC International tours to Spain, and how many players and families have joined them.\n\n" + _TRIP + " If you're planning your next tours, I'd be glad to show you what we could add, whether a full week or a few days inside a trip.\n\n" + _PROOF + "\n\nWould you be up for a quick call?\n\nBest,\n{sig}"

PROSPECTS += [
    dict(key="keadue", club="Keadue Rovers FC (Girls)", short="Keadue Rovers", tz="Europe/Dublin", lang="en", sent=False, e1=D(2026, 11, 11), right=True,
         to="keadueroversfc@gmail.com", greet="Hi there,", person="Sin nombre publicado para las chicas: correo oficial del club", subj="A week in Spain for Keadue Rovers", linkedin=None, dm="Facebook de Keadue Rovers",
         pais="Irlanda (Donegal)", cat="Chicas sub 14", motivo="Sub 14 chicas al Barcelona Cup de Cambrils, con recaudación de fondos (Donegal Live, 2026). Web activa el 30/10/2026. Club modesto: el precio puede ser un freno.", fuente="donegallive.ie / keadueroversfc.com", e1_body=KEADUE),
    dict(key="carrigaline", club="Carrigaline United AFC", short="Carrigaline United", tz="Europe/Dublin", lang="en", sent=False, e1=D(2026, 11, 11), right=True,
         to="cuafc.sec@gmail.com", greet="Hi there,", person="Secretaría del club; Alan Hennessy (entrenador de las sub 11)", subj="A week in Spain for Carrigaline United", linkedin=None, dm="Redes de Carrigaline United",
         pais="Irlanda (Cork)", cat="Chicas sub 11 y sub 13; el mayor club amateur de Irlanda (1.700 jugadores)", motivo="Sub 11 chicas en el Barcelona Girls Cup de Salou (The Echo, 1/7/2026); también viajó un sub 13. Mercado irlandés y muchos equipos.", fuente="echolive.ie / carrigaline.clubzap.com/about", e1_body=CARRIGALINE),
    # 17/11: la respuesta automática de la secretaría remite a Joe Giltinan. Texto aprobado por Joel el 17/11 ("OK Carrigaline").
    dict(key="carrigalinejoe", club="Carrigaline United AFC (Joe Giltinan)", short="Carrigaline United", tz="Europe/Dublin", lang="en", sent=False, e1=D(2026, 11, 18), right=False,
         to="joe.giltinan@marinochem.ie", greet="Hi Joe,", person="Joe Giltinan (Honorary Chairman); plan B: Mark Manning (Head of Male Football)", subj="Carrigaline girls in Spain", linkedin=None, dm="Redes de Carrigaline United",
         pais="Irlanda (Cork)", cat="Chicas sub 11 y sub 13; el mayor club amateur de Irlanda (1.700 jugadores)", motivo="El correo del club no se lee; la respuesta automática remite a Joe Giltinan.", fuente="carrigaline.clubzap.com/pages/management-committee-members-24-25",
         e1_body="{greet}\n\nI'm Joel, I run Always Up. I wrote to the club address earlier this month and the auto reply pointed me to you, so I hope you don't mind me getting in touch directly. I read in the Echo about your under 11 girls at the Barcelona Girls Cup in Salou, congratulations.\n\n" + _TRIP + "\n\n" + _PROOF + "\n\n" + _ASK + "\n\n" + _END),
    dict(key="letterkenny", club="Letterkenny Rovers FC", short="Letterkenny Rovers", tz="Europe/Dublin", lang="en", sent=False, e1=D(2026, 11, 12), right=True,
         to="info@letterkennyroversfc.ie", greet="Hi there,", person="Correo oficial del club (sin responsable de viajes publicado)", subj="A week in Spain for Letterkenny Rovers", linkedin=None, dm="Redes de Letterkenny Rovers",
         pais="Irlanda (Donegal)", cat="Cantera, juega la liga nacional FAI", motivo="Viajaron al Barcelona Cup (Donegal Live, 2024).", fuente="donegallive.ie / letterkennyroversfc.ie", e1_body=LETTERKENNY),
    dict(key="dalkey", club="Dalkey United FC", short="Dalkey United", tz="Europe/Dublin", lang="en", sent=False, e1=D(2026, 11, 12), right=True,
         to="chairman@dalkeyunited.ie", greet="Hi there,", person="Presidencia del club (Dion, según el boletín de 2024; sin confirmar que siga)", subj="A week in Spain for Dalkey United", linkedin=None, dm="Redes de Dalkey United",
         pais="Irlanda (Dublín)", cat="Chicas y chicos; cantera en Dublín", motivo="Sub 14 chicas en el Barcelona Girls Cup de Salou (web del club, hace más de 3 años). Gancho más antiguo que los demás.", fuente="dalkeyunited.clubzap.com / dalkeyunited.beehiiv.com", e1_body=DALKEY),
    dict(key="pannal", club="Pannal Ash JFC", short="Pannal Ash", tz="Europe/London", lang="en", sent=False, e1=D(2026, 11, 12), form=True, stop_after_e1=True,
         to="Formulario: pannal-ash.co.uk/contact", greet="Hi there,", person="Chris McVey (Chair); Mike Orton (Secretary). Sin email publicado: solo formulario", subj="A week in Spain for Pannal Ash", linkedin=None, dm="Redes de Pannal Ash",
         pais="Reino Unido (Harrogate)", cat="Chicas sub 11; club de 5 a 18 años", motivo="Sub 11 chicas recaudaron casi 15.000 £ para un torneo en Barcelona (Stray Ferret). Club acreditado por la FA. El precio puede ser un freno.", fuente="thestrayferret.co.uk / pannal-ash.co.uk/about-us/club-contacts", e1_body=PANNAL),
]

PROSPECTS_US += [
    _us("nysc", "New York Soccer Club", "NYSC", "America/New_York", "christian.gonzalez@newyorksoccerclub.org", "Hi Christian,", "Christian Gonzalez (President y Academy Director)", "Nueva York", D(2026, 11, 12),
        li=("Christian Gonzalez", "Pega en el buscador de LinkedIn: Christian Gonzalez New York Soccer Club", "Nombre muy común: comprueba que dice New York Soccer Club.")),
    _us("dusc", "Downtown United Soccer Club", "Downtown United", "America/New_York", "info@dusc.net", "Hi team,", "Alex Keaney (Technical Director chicas); Jose Luis Rebay (Technical Director chicos U11 a U15)", "Nueva York", D(2026, 11, 17), right="Alex Keaney",
        li=("Jose Luis Rebay", "Pega en el buscador de LinkedIn: Jose Luis Rebay Downtown United", "Sin enlace directo. Comprueba que dice Downtown United.")),
    _us("wisconsin", "Wisconsin International Soccer", "Wisconsin International", "America/Chicago", "wisinternationalsoccer@gmail.com", "Hi team,", "Correo oficial (organización sin ánimo de lucro; sin director publicado)", "Wisconsin", D(2026, 11, 18)),
    _us("unitedpdx", "United PDX", "United PDX", "America/Los_Angeles", "info.unitedpdx@gmail.com", "Hi team,", "Ryan Youngblood (CEO); Brandon McNeil (COO)", "Oregón", D(2026, 11, 18), right="Ryan Youngblood", hook="was down for the Donosti Cup in San Sebastián this summer",
        li=("Ryan Youngblood", "Pega en el buscador de LinkedIn: Ryan Youngblood United PDX", "Sin enlace directo. Comprueba que dice United PDX.")),
    _us("colorado", "Colorado Rapids Youth Soccer (CRYSC International)", "CRYSC International", "America/Denver", "jeff.oleck@rapidsyouthsoccer.org", "Hi Jeff,", "Jeff Oleck (Director of International Travel; confirmado en rapidsyouthsoccer.org/resources/international-soccer-tours)", "Colorado", D(2026, 11, 11),
        li=("Jeff Oleck", "Pega en el buscador de LinkedIn: Jeff Oleck Colorado Rapids Youth Soccer", "Sin enlace directo. Comprueba que sigue en el club.")),
]
_US_NEW = {
    "nysc": (NYSC, "New York Soccer Club and a week in Spain", "Viaje a la Donosti Cup 2024 con Barcelona y Madrid, abierto a jugadores externos (web del club). Club de Nueva York, se puede quedar en persona.", "newyorksoccerclub.org/staff"),
    "dusc": (DUSC, "A question about trips abroad for Downtown United", "Equipo en la Donosti Cup 2026 (itinerario de Premier International Tours). 5.000 participantes en Manhattan, se puede quedar en persona. Ya usa una agencia de viajes.", "dusc.net/about-us/staff/directors"),
    "wisconsin": (WISCONSIN, "An idea around your Donosti Cup trip", "Su razón de ser es llevar un equipo al extranjero cada año; la web ya tiene sección Donosti Cup 2027. La Real Sociedad confirmó el 9/11 que puede recibir equipos alrededor de la Donosti Cup.", "wisconsininternationalsoccer.com"),
    "unitedpdx": (None, None, "En la lista oficial de la Donosti Cup 2026. Unos 2.700 jugadores.", "donosticup.cupmanager.net / unitedpdx.com/directors"),
    "colorado": (COLORADO, "Your next tours to Spain", "Tiene un director de viajes internacionales y más de 700 participantes en sus giras en 3 años, con viajes U14 a España en marzo de 2026. Es el mayor potencial de esta tanda. Ya organiza sus giras: se le ofrece añadir valor, no sustituirlas.", "coloradostorm.com/news/destination-spotlight-a-spanish-futbol-adventure"),
}
for _p in PROSPECTS_US:
    if _p["key"] in _US_NEW:
        _b, _s, _m, _f = _US_NEW[_p["key"]]
        if _b:
            _p["e1_body"] = _b
        if _s:
            _p["subj"] = _s
        _p["motivo"] = _m; _p["fuente"] = _f; _p["cat"] = "Club que ya viaja a España"

# ------------------------------------------- tanda de clubes del 23/11/2026 (turno diario; 01-clients/leads-nuevos-2026-11-23.md)
MMYFC = "{greet}\n\nI'm Joel, I run Always Up. I read that Mount Merrion won the Barcelona Cup final in 2024, congratulations. Could you pass this on to Willie Boland, or to whoever looks after trips abroad?\n\n" + _TRIP + "\n\n" + _EASTER + "\n\n" + _END
CATTERICK = "{greet}\n\nI'm Joel, I run Always Up. I saw in the club newsletter that your under 15s and under 16s played the Costa Daurada Cup in Salou.\n\n" + _TRIP + "\n\n" + _EASTER + "\n\n" + _ASK + "\n\n" + _END
FCCOPA = "{greet}\n\nI'm Joel, I run Always Up, and I'm based here in New York. I saw FC Copa took its boys to the Donosti Cup in 2024, with stops in Madrid and Biarritz, so Spain is clearly on the club's radar. Could you pass this on to Roberto Aguas, or to whoever looks after trips abroad?\n\n" + _TRIP + "\n\n" + _PROOF + "\n\nWe're close enough for a coffee or a quick call if you're open to it, or I can send a short overview first.\n\nBest,\n{sig}"
PROSPECTS += [
    dict(key="mmyfc", club="Mount Merrion Youths FC", short="Mount Merrion", tz="Europe/Dublin", lang="en", sent=False, e1=D(2026, 12, 8), right=True,
         to="info@mmyfc.ie", greet="Hi there,", person="Willie Boland (Director of Coaching); Paul McDonnell (Chairperson). Correo general del club", subj="A week in Spain for Mount Merrion", linkedin=None, dm="Redes de Mount Merrion",
         pais="Irlanda (Dublín)", cat="Cantera (DDSL)", motivo="Ganó la final del Barcelona Cup 2024 en Salou y Cambrils, 4-0 a Letterkenny Rovers (Donegal Live). Sus equipos recaudan fondos para torneos fuera con permiso del club.", fuente="mmyfc.ie/faq / donegallive.ie", e1_body=MMYFC),
    dict(key="catterick", club="Catterick Village JFC", short="Catterick Village", tz="Europe/London", lang="en", sent=False, e1=D(2026, 12, 8), right=True,
         to="info@catterickvillagejfc.net", greet="Hi all,", person="Sin nombre actual publicado: correo del club (boletín de abril de 2023)", subj="A week in Spain for Catterick Village", linkedin=None, dm="Redes de Catterick Village",
         pais="Reino Unido (North Yorkshire)", cat="Cantera, sub 15 y sub 16", motivo="Sub 15 y sub 16 en la Costa Daurada Cup de Salou en Semana Santa de 2023 (boletín del club).", fuente="issuu.com/cvjfcnewsletter/docs/april_2023_newsletter", e1_body=CATTERICK),
]
PROSPECTS_US += [
    _us("fccopa", "FC Copa Academy", "FC Copa", "America/New_York", "info@fccopa.com", "Hi team,", "Roberto Aguas (President, Founder y Executive Director of Coaching)", "Nueva Jersey", D(2026, 12, 8)),
]
for _p in PROSPECTS_US:
    if _p["key"] == "fccopa":
        _p["e1_body"] = FCCOPA; _p["subj"] = "FC Copa and a week in Spain"; _p["cat"] = "Club que ya viaja a España"
        _p["motivo"] = "Llevó a sus chicos a la Donosti Cup del 28/6 al 8/7/2024 con paradas en Madrid y Biarritz (fccopa.com, 20/6/2024). ECNL RL, en Nueva Jersey: se puede ir en persona."
        _p["fuente"] = "fccopa.com / fccopa.com/post/off-to-donosti-cup"

# Tanda 7 (01/12/2026, turno diario): clubes de la Donosti Cup (01-clients/leads-donosti-cup.md). Correos leídos en la web de cada club; los tres dominios tienen MX (dig, 01/12).
# Se les ofrecen días con la Real Sociedad antes o después del torneo, sin tocar su viaje (Belmont viaja con Premier International Tours).
_DONOSTI_ADD = ("We work with Real Sociedad, whose academy is in San Sebastián, as well as Atlético de Madrid. So I wondered whether a few days of training at Real Sociedad's facilities "
                "before or after the tournament could add something to your 2027 trip, with accommodation and meals all sorted. Your travel plans stay as they are; we just add the football days.")
BELMONT = "{greet}\n\nI'm Joel, I run Always Up. I saw Belmont United has taken teams to the Donosti Cup four times, most recently in 2025.\n\n" + _DONOSTI_ADD + "\n\n" + _PROOF + "\n\nWould you be up for a quick call? Or I can send a short overview first.\n\nBest,\n{sig}"
BOCAOC = "{greet}\n\nI'm Joel, I run Always Up. I saw your B2010 boys won their group at the Donosti Cup in 2024 without conceding a goal, congratulations. Could you pass this on to Jimmy Obleda or Christy Medlin, or to whoever looks after trips abroad?\n\n" + _DONOSTI_ADD + "\n\n" + _PROOF + "\n\n" + _END
LMFC = "{greet}\n\nI'm Joel, I run Always Up, and I'm based here in New York too. I saw LMFC had teams at the Donosti Cup in 2025. Could you pass this on to Ben Foster, or to whoever looks after trips abroad?\n\n" + _DONOSTI_ADD + "\n\n" + _PROOF + "\n\nWe're close enough for a coffee or a quick call if you're open to it, or I can send a short overview first.\n\nBest,\n{sig}"
PROSPECTS_US += [
    _us("belmont", "Belmont United Soccer Club", "Belmont United", "America/Los_Angeles", "rich.williams@belmontunited.org", "Hi Rich,", "Rich Williams (Director of Coaching). Presidente: Eric Chen", "California", D(2026, 12, 9)),
    _us("bocaoc", "Boca OC (Canyon Hills Soccer Association)", "Boca OC", "America/Los_Angeles", "info@canyonhillssoccer.com", "Hi team,", "Jimmy Obleda (Boys Elite Academy Director); Christy Medlin (Girls Academy Director). Correo general del club", "California", D(2026, 12, 9)),
    _us("lmfc", "Larchmont Mamaroneck FC", "LMFC", "America/New_York", "info@lmfcny.com", "Hi there,", "Ben Foster (fundador y Director of Coaching en la web); en LinkedIn, Simon Mc Carthy (Director of Coaching). Correo general del club", "Nueva York", D(2026, 12, 10)),
]
_T7 = {
    "belmont": (BELMONT, "An idea around your Donosti Cup trip", "Cuarta Donosti Cup en 2025 (donosticup.com); en 2024 llevó a los 2009B y 2011B del 30/6 al 8/7. Viaja con Premier International Tours: se ofrece añadir días, no cambiar de agencia.", "belmontunited.net/contacts / donosticup.com/en/over-100-us-teams-registered-donosti-cup-2025"),
    "bocaoc": (BOCAOC, "An idea around your Donosti Cup trip", "Su B2010 ganó el grupo de la Donosti Cup el 4/7/2024 sin encajar (3 victorias, 8 goles). Cuarta participación en 2025.", "bocaocsoccer.com/coaches / bocaocsoccer.com/news/boca-oc-b10-achieves-milestone-win-at-global-donosti-cup-tournament"),
    "lmfc": (LMFC, "An idea around your Donosti Cup trip", "4 equipos en la Donosti Cup 2025 (lista oficial de cupmanager, 10/11); la web enlaza a la Donosti Cup en sus afiliaciones. Westchester: Joel puede ir en persona. Simon Mc Carthy invitado en LinkedIn el 01/12.", "lmfcny.com/contact / donosticup.cupmanager.net/2025"),
}
for _p in PROSPECTS_US:
    if _p["key"] in _T7:
        _p["e1_body"], _p["subj"], _p["motivo"], _p["fuente"] = _T7[_p["key"]]
        _p["cat"] = "Club que ya viaja a España"

_E1 = {"holbeach_dan": D(2026, 11, 5), "virtu": D(2026, 11, 5), "porte": D(2026, 11, 5), "ross": D(2026, 11, 5), "stkevins": D(2026, 11, 6), "ballymun": D(2026, 11, 5),
       "bollington": D(2026, 11, 10), "cramond": D(2026, 11, 10),
       "cedar": D(2026, 11, 10), "nyempire": D(2026, 11, 10), "seacoast": D(2026, 11, 11), "nj14": D(2026, 11, 11), "ifa": D(2026, 11, 17), "ballistic": D(2026, 11, 17), "ballisticbrady": D(2026, 11, 24), "delco": D(2026, 12, 1), "walnut": D(2026, 12, 1),
       "loufusz": D(2026, 12, 2), "slsg": D(2026, 12, 2), "cincyunited": D(2026, 12, 3), "tbu": D(2026, 12, 3), "bethesda": D(2026, 12, 8),
       "sockers": D(2026, 12, 8), "jaguars": D(2026, 12, 9), "chicagofcu": D(2026, 12, 9)}
_FU1 = {"stkevins": D(2026, 11, 25), "homefarm": D(2026, 11, 5), "hastings": D(2026, 11, 5), "soreide": D(2026, 11, 5), "whitehaven": D(2026, 11, 5), "maidstone": D(2026, 11, 10), "akranes": D(2026, 11, 10)}
# 22/11: con el tope a 12, los primeros correos de clubes de EEUU que esperaban a diciembre se adelantan a esta semana,
# antes de Acción de Gracias (del 25 al 27/11 no se envía a EEUU). Las universidades se quedan en su fecha (1 al 4/12).
for _p in PROSPECTS_US:
    if _p["key"] == "duscwerner":
        _p["subj"] = "A question about trips abroad for Downtown United"
        _p["e1_body"] = ("{greet}\n\nI'm Joel, I run Always Up, and I'm based here in New York too. I wrote to the club's info address recently and the auto reply listed you for the U15 to U19 boys. I saw Downtown United had a team at the Donosti Cup this summer.\n\n"
                         "We take youth teams to Spain for a week of training at Atlético de Madrid and Real Sociedad facilities, with matches against local academy sides, a stadium tour, and accommodation and meals all sorted.\n\n"
                         "Sporting Greystones in Ireland have travelled with us since 2024, and their coaches say the week at Atlético played a part in their first ever promotion to the Major division.\n\n"
                         "Are you the right person to talk to about trips abroad, or is there someone else at the club I should speak to?\n\n" + _END)
_E1["duscwerner"] = D(2026, 11, 24)
_E1.update({k: D(2026, 11, 23) for k in ("delco", "loufusz", "slsg", "cincyunited", "tbu", "bethesda")})
_E1.update({k: D(2026, 11, 24) for k in ("ballisticbrady", "sockers", "jaguars", "chicagofcu", "albion", "ftl", "capvalley", "walnut")})
for _p in PROSPECTS + PROSPECTS_US:
    if _p["key"] in _E1:
        _p["e1"] = _E1[_p["key"]]
    if _p["key"] in _FU1:
        _p["fu1_date"] = _FU1[_p["key"]]
    _li = _p.get("linkedin")
    if _p.get("us") and _li:
        _p["linkedin"] = (_p["e1"] + dt.timedelta(days=2),) + tuple(_li[1:])
    if _p["key"] == "hastings":  # conexión retirada sin querer el 4/11: LinkedIn obliga a esperar 3 semanas
        _p["linkedin"] = (D(2026, 11, 26),) + tuple(_li[1:])
    if _p["key"] == "whitehaven":
        _p["linkedin"] = (D(2026, 11, 4), _li[1], _li[2], "Confirmado el 4/11 en su propio perfil: Chairman and Director del club, además de su empresa LRJ Contracting. También Companies House (director activo).")
    if _p["key"] == "holbeach_dan":
        _p["linkedin"] = [(D(2026, 11, 4),) + tuple(x[1:]) for x in _li]
        _p["e1_body"] = _p["e1_body"].replace("I wrote last week to Callum Lawe", "I wrote recently to Callum Lawe")

# Decisión de Joel (4/11/2026): solo escribimos en idiomas en los que podemos seguir la conversación (inglés y español).
_TORNEO = " We can also add a tournament, like MadCup in Madrid or the Donosti Cup."  # Joel, 4/11
_MAS = "We also run coach trips, and I can send our presentation or jump on a quick video call, no commitment.\n\n"
_FRASE = "a stadium tour, and accommodation and meals all sorted."
for _p in PROSPECTS + PROSPECTS_US:
    if _p["key"] == "porte":  # el email 1 ya está programado en francés y no se puede editar; lo demás, en inglés
        _p["lang"] = "en"; _p["e1_body"] = _p["e1_body"].replace("{greet}", "Bonjour Mathieu,"); _p["greet"] = "Hi Mathieu,"
    if _p["key"] == "ross":  # programado con el párrafo de Joel
        _p["e1_body"] = _p["e1_body"].replace(_FRASE, "a stadium tour, and accommodation and meals all sorted and inscription to tournaments.")
    if _p["key"] == "soreide":
        _p["greet"] = "Hi Marius,"  # regla de un solo nombre; el email 1 y el follow-up 1 ya salieron con dos
    if _p["key"] == "virtu":  # programado con esta versión
        _p["e1_body"] = _p["e1_body"].replace(_FRASE, _FRASE + " We can also add a tournament, like MadCup in Madrid.")
    if _p.get("sent") or _p["key"] in ("ballymun", "ross", "porte", "virtu", "carrigalinejoe"):  # ya programados o aprobados palabra por palabra: se quedan como están
        continue
    _b = _p["e1_body"]
    if re.search(r"Cup|tournament|trophy", _b) and _FRASE in _b:
        _b = _b.replace(_FRASE, _FRASE + _TORNEO)
    if _p.get("right") and _b.rstrip().endswith("Thanks a lot,\n{sig}"):
        _b = _b.replace("Thanks a lot,\n{sig}", _MAS + "Thanks a lot,\n{sig}")
    _p["e1_body"] = _b

# ------------------------------------------- universidades de EEUU, tanda 1 (18/11/2026)
# Plantilla aprobada por Joel el 17/11 (02-sales/plantilla-universidades.md). Solo el primer correo: los follow-ups del
# generador hablan de equipos de cantera y Semana Santa, así que para universidades quedan parados (stop_after_e1) hasta
# que Joel apruebe un follow-up propio. Correos comprobados el 18/11 en el directorio de atletismo de cada universidad.
_UNI_P1 = ("I'm Joel, a college player here in New York, and with my family I run Always Up. We take teams to Spain to train at professional clubs: "
           "Atlético de Madrid, Real Sociedad and Sporting de Gijón, with their coaches and at their facilities, plus friendlies against top Spanish "
           "academies and clubs. We handle the whole trip, from hotels to transport.")
_UNI_STAFF = ("We can also add sessions for your staff with the clubs' coaches, so they bring Spanish methodology back into the season.")
_UNI_END = "Would a quick call be useful? I'm happy to send a sample itinerary first.\n\nBest,\n{sig}"


FU1_UNI = ("{greet}\n\nJust following up on my email from last week in case it got buried.\n\n"
           "To give you an idea, a typical trip is a week in Spain: sessions with Atlético de Madrid and Real Sociedad coaches at their facilities, "
           "friendlies against Spanish academy and club sides, a stadium tour, and hotels, meals and transport all handled. "
           "Sessions for your staff can run alongside.\n\n"
           "If a preseason or spring trip in 2027 or 2028 is on your radar, I'm happy to send a sample itinerary or jump on a quick call.\n\n"
           "Best,\n{sig}")


def _uni(key, club, short, to, coach, person, estado, division, p2, motivo, fuente, e1):
    return dict(key=key, club=club, short=short, tz="America/New_York", lang="en", sent=False, e1=e1, to=to, greet="Hi Coach %s," % coach,
                person=person, subj="Training at Atlético de Madrid and Real Sociedad for %s?" % short, linkedin=None,
                dm="Redes del equipo de %s" % short, us=True, estado=estado, pais="EEUU (%s)" % estado, cat="Universidad %s" % division,
                motivo=motivo, fuente=fuente, right=False, stop_after_e1=True, uni=True,
                e1_body="{greet}\n\n" + _UNI_P1 + "\n\n" + p2 + " " + _UNI_STAFF + "\n\n" + _UNI_END)


UNIVERSIDADES = [
    _uni("ubwsoc", "University at Buffalo (Women's Soccer)", "Buffalo", "shawnbur@buffalo.edu", "Burke", "Shawn Burke (Head Coach, Women's Soccer)", "Nueva York", "NCAA D1",
         "I saw you took the team to Barcelona, Valencia and Madrid in 2016. With the NCAA now allowing Division I programs a foreign tour every year, a trip back to Spain could fit your 2027 or 2028 plans, as a preseason or a spring trip.",
         "Gira de 7 días por Barcelona, Valencia y Madrid en primavera de 2016 con Shawn Burke, que sigue de entrenador (The Spectrum, 28/2/2016).",
         "ubbulls.com/staff-directory / ubspectrum.com/article/2016/02/womens-soccer-to-take-trip", D(2026, 11, 23)),
    _uni("neuwsoc", "Northeastern University (Women's Soccer)", "Northeastern", "a.phillips@northeastern.edu", "Phillips", "Ashley Phillips (Head Coach, Women's Soccer, desde 2016)", "Massachusetts", "NCAA D1",
         "I saw the team went to Montpellier and Barcelona in 2018. With the NCAA now allowing Division I programs a foreign tour every year, a trip to Spain could fit your 2027 or 2028 plans, as a preseason or a spring trip.",
         "Primer viaje al extranjero del programa: Montpellier y Barcelona, 2 al 11/3/2018, con Ashley Phillips (TopDrawerSoccer).",
         "nuhuskies.com/staff-directory / topdrawersoccer.com/college-soccer-articles/northeastern-womens-soccer-heads-to-europe_aid43862", D(2026, 11, 23)),
    _uni("scsuwsoc", "Southern Connecticut State University (Women's Soccer)", "Southern Connecticut", "cohena3@southernct.edu", "Cohen", "Adam Cohen (Head Women's Soccer Coach)", "Connecticut", "NCAA D2",
         "I saw the team toured Costa Rica in 2023, so a trip to Spain could fit your 2027 or 2028 plans, as a preseason or a spring trip.",
         "Gira por Costa Rica del 1 al 9/8/2023 con Adam Cohen (news.southernct.edu). División II: sin la frase de la regla de la NCAA para D1.",
         "scsuowls.com/staff-directory / news.southernct.edu/?p=16074", D(2026, 11, 23)),
    # Tanda 2 (19/11/2026): correos comprobados en la página de entrenadores de cada universidad. D2 y D3: sin la frase de la regla de D1.
    _uni("smcwsoc", "Saint Michael's College (Women's Soccer)", "Saint Michael's", "welles@smcvt.edu", "Elles", "Wendy Elles (Head Coach, Women's Soccer, desde 2013)", "Vermont", "NCAA D2",
         "I saw the team had its preseason in Madrid and Barcelona in August 2024. A trip back to Spain could fit your 2027 or 2028 plans, this time training at the clubs themselves, as a preseason or a spring trip.",
         "Pretemporada en Madrid y Barcelona del 9 al 18/8/2024 (The Defender). Wendy Elles sigue de entrenadora (14.ª temporada en 2026).",
         "smcathletics.com/sports/womens-soccer/coaches / defender.smcvt.edu/?p=5233", D(2026, 11, 30)),
    _uni("ycpwsoc", "York College of Pennsylvania (Women's Soccer)", "York", "kwakeman@ycp.edu", "Wakeman", "Kelly Wakeman (Head Coach, Women's Soccer)", "Pensilvania", "NCAA D3",
         "I saw the team went to Spain in 2024, and the men's team went earlier this year. A trip in 2027 or 2028 could fit your plans too, as a preseason or a spring trip.",
         "El equipo femenino viajó a España en 2024 y el masculino en marzo de 2026 (ycp.edu, 4/3/2026). D3: una gira cada 3 años, podría tocar en 2027.",
         "ycpspartans.com/sports/womens-soccer/coaches / giving.ycp.edu/news/york-college-mens-soccer-heads-spain-once-lifetime-experience", D(2026, 11, 30)),
    _uni("lvcmsoc", "Lebanon Valley College (Men's Soccer)", "Lebanon Valley", "grimes@lvc.edu", "Grimes", "Charlie Grimes (Head Coach, Men's Soccer, desde 2005)", "Pensilvania", "NCAA D3",
         "I saw the team spent a week in southern Spain in 2024, based in Algeciras. A trip in 2027 or 2028 could show the players another side of Spanish football, in Madrid and San Sebastián, as a preseason or a spring trip.",
         "Una semana en el sur de España en 2024 con base en Algeciras: 4-2 a la Algeciras Academy, 1-1 con el San Roque y un Málaga-Ibiza (La Vie, 8/4/2024).",
         "godutchmen.com/sports/mens-soccer/coaches / wordpress.lvc.edu/lavie/2024/04/08/lvc-mens-soccer-team-travels-to-spain/", D(2026, 11, 30)),
    # Tanda 3 (20/11/2026, turno diario): correos comprobados en la página de entrenadores o el directorio de atletismo de cada universidad.
    _uni("icwsoc", "Ithaca College (Women's Soccer)", "Ithaca", "mquigg@ithaca.edu", "Quigg", "Mindy Quigg (Head Women's Soccer Coach)", "Nueva York", "NCAA D3",
         "I saw the team spent spring break in Portugal in 2024. A trip in 2027 or 2028 could take the players to Spain, training at the clubs themselves, as a preseason or a spring trip.",
         "Semana de primavera en Portugal del 10 al 17/3/2024 (athletics.ithaca.edu, 1/4/2024). D3: una gira cada 3 años, podría tocar en 2027.",
         "athletics.ithaca.edu/sports/womens-soccer/coaches / athletics.ithaca.edu/news/2024/4/1/womens-soccer-a-spring-break-to-remember-ithaca-college-womens-soccer-and-their-journey-to-portugal.aspx", D(2026, 12, 4)),
    _uni("clemwsoc", "Clemson University (Women's Soccer)", "Clemson", "eradwan@clemson.edu", "Radwanski", "Eddie Radwanski (Head Coach, Women's Soccer)", "Carolina del Sur", "NCAA D1",
         "I saw the team made its first foreign tour to Spain in May 2024, starting in Barcelona. With the NCAA now allowing Division I programs a foreign tour every year, a trip back could fit your 2027 or 2028 plans, this time training in Madrid and San Sebastián.",
         "Primera gira al extranjero del programa: España desde Barcelona, salida el 11/5/2024 (clemsontigers.com, foreign tour scrapbook).",
         "clemsontigers.com/staff-directory / clemsontigers.com/foreign-tour-scrapbook-womens-soccer/", D(2026, 12, 4)),
    _uni("trinewsoc", "Trine University (Women's Soccer)", "Trine", "krausea@trine.edu", "Krause", "Alyssa Krause (Head Coach, Women's Soccer)", "Indiana", "NCAA D3",
         "I saw the program went to Portugal over spring break in 2024. A trip in 2027 or 2028 could take the players to Spain, training at the clubs themselves, as a preseason or a spring trip.",
         "Portugal en la semana de primavera de 2024 (trine.edu, 2/4/2024), con el entrenador anterior, Gary Boughton. Alyssa Krause es la entrenadora actual. D3: podría tocar en 2027.",
         "trinethunder.com/sports/womens-soccer/coaches / trine.edu/news/2024/soccer-portugal.aspx", D(2026, 12, 4)),
    # Tanda 4 (23/11/2026, turno diario): correos comprobados en la página de entrenadores de cada universidad (01-clients/leads-nuevos-2026-11-23.md).
    _uni("pctmsoc", "Penn College (Men's Soccer)", "Penn College", "tsm6@pct.edu", "Mensch", "Tyler Mensch (Head Men's Soccer Coach)", "Pensilvania", "NCAA D3",
         "I saw the team toured Scotland and England in the summer of 2023. A trip in 2027 or 2028 could take the players to Spain, training at the clubs themselves, as a preseason or a spring trip.",
         "Gira por Escocia e Inglaterra del 28/7 al 6/8/2023 con Tyler Mensch, 61 personas entre jugadores, antiguos alumnos y familias (pct.edu, 11/8/2023). D3: le toca en 2026-2027.",
         "pctwildcats.com/sports/mens-soccer/coaches / pct.edu/news/article/2023/08/11/mens-soccer-team-travels-to-europe", D(2026, 12, 7)),
    _uni("hartwsoc", "Hartwick College (Women's Soccer)", "Hartwick", "knappb@hartwick.edu", "Knapp", "Brian Knapp (Head Women's Soccer Coach, desde 2017)", "Nueva York", "NCAA D3",
         "I saw the team spent spring break in Portugal in 2024. A trip in 2027 or 2028 could take the players to Spain, training at the clubs themselves, as a preseason or a spring trip.",
         "Lisboa y Oporto en la semana de primavera de 2024 (hartwick.edu, 29/3/2024). D3: podría tocar en 2027.",
         "hartwickhawks.com/sports/womens-soccer/coaches / hartwick.edu/about-us/stories/womens-soccer-in-portugal", D(2026, 12, 7)),
    _uni("cortmsoc", "SUNY Cortland (Men's Soccer)", "Cortland", "steven.axtell@cortland.edu", "Axtell", "Steve Axtell (Head Coach, Men's Soccer)", "Nueva York", "NCAA D3",
         "I saw the men's and women's teams went to Italy over spring break in 2023. A trip in 2027 or 2028 could take the players to Spain, training at the clubs themselves, as a preseason or a spring trip.",
         "Los dos equipos fueron a Italia en la semana de primavera de 2023 con Bravo Sports Tours (Dragon Chronicle, 29/3/2023). El artículo no nombra al entrenador: el texto habla del programa, no de él. D3: 2026-2027.",
         "cortlandreddragons.com/sports/mens-soccer/coaches / sites.cortland.edu/dragon-chronicle/2023/03/29/cortland-womens-and-mens-soccer-travel-to-italy/", D(2026, 12, 7)),
    _uni("hoodwsoc", "Hood College (Women's Soccer)", "Hood", "kovarik@hood.edu", "Kovarik", "Molly Kovarik (Head Coach, Women's Soccer, desde 2020)", "Maryland", "NCAA D3",
         "I saw the team made its first trip abroad, to Croatia and Italy, in March 2024. A trip in 2027 or 2028 could take the players to Spain, training at the clubs themselves, as a preseason or a spring trip.",
         "Primer viaje al extranjero del programa: Croacia e Italia del 9 al 18/3/2024, con recaudación de fondos (hood.edu). D3: 2027.",
         "hoodathletics.com/sports/womens-soccer/coaches / hood.edu/discover/stories/womens-soccer-travel-abroad", D(2026, 12, 7)),
    _uni("harvmsoc", "Harvard University (Men's Soccer)", "Harvard", "msoccer@fas.harvard.edu", "Shapiro", "Josh Shapiro (Head Coach desde 2020); buzón del programa", "Massachusetts", "NCAA D1",
         "I saw the team's tour of Italy and Germany last March, with games against Como and Dortmund academy sides. With the NCAA now allowing Division I programs a foreign tour every year, a trip to Spain could fit your 2027 or 2028 plans, as a preseason or a spring trip.",
         "Gira de 10 días por Italia y Alemania del 14 al 23/3/2025: Como sub 19, Vismara (AC Milan) y cantera del Dortmund (gocrimson.com, 24/3/2025). Correo: buzón del programa, publicado en su página de entrenadores.",
         "gocrimson.com/sports/mens-soccer/coaches / gocrimson.com/news/2025/3/24/mens-soccer-mens-soccer-completes-comprehensive-foreign-tour-of-italy-germany.aspx", D(2026, 12, 7)),
    # Tanda 5 (28/11/2026, turno automático): correos comprobados en la página de entrenadores de 2026 de cada universidad. Email 1 desde el 11/12.
    _uni("msuwsoc", "Montclair State University (Women's Soccer)", "Montclair State", "naughterp@montclair.edu", "Naughter", "Patrick Naughter (Head Coach, Women's Soccer)", "Nueva Jersey", "NCAA D3",
         "I saw the team won the NJAC title in 2025, on penalties against Rowan, unbeaten through 19 games, and went on to the NCAA tournament. A trip in 2027 or 2028 could take the players to Spain, training at the clubs themselves, as a preseason or a spring trip.",
         "Campeonas de la NJAC el 7/11/2025 (1-1 y penaltis contra Rowan), 13-0-6 y 19 partidos sin perder; cayeron 2-0 con Colby en la primera ronda de la NCAA (montclairathletics.com). Sin gira al extranjero localizada. D3.",
         "montclairathletics.com/sports/womens-soccer/coaches / montclairathletics.com/news/2025/11/8/womens-soccer-wins-njac-championship-defeats-rowan-in-penalty-shootout.aspx", D(2026, 12, 11)),
    _uni("tcnjwsoc", "The College of New Jersey (Women's Soccer)", "TCNJ", "blankd@tcnj.edu", "Blank", "Danny Blank (Head Coach, Women's Soccer)", "Nueva Jersey", "NCAA D3",
         "Congratulations on the NJAC title in November, the third in four seasons, against top-seeded Rowan on penalties. A trip in 2027 or 2028 could take the players to Spain, training at the clubs themselves, as a preseason or a spring trip.",
         "Campeonas de la NJAC el 7/11/2026: 0-0 y penaltis contra Rowan, primera del torneo e invicta en liga; tercer título en cuatro temporadas, 14-1-3 y plaza en la NCAA (tcnjathletics.com). El artículo no nombra al entrenador. D3.",
         "tcnjathletics.com/sports/womens-soccer/coaches / tcnjathletics.com/news/2026/11/7/champs-again-womens-soccer-tops-rowan-in-penalties-for-third-njac-championship-in-four-years.aspx", D(2026, 12, 11)),
    _uni("stetwsoc", "Stetson University (Women's Soccer)", "Stetson", "jsouza1@stetson.edu", "Souza", "Jamie Souza (Head Coach, Women's Soccer)", "Florida", "NCAA D1",
         "I saw the program went to France and Spain to train and compete in May 2017. With the NCAA now allowing Division I programs a foreign tour every year, a trip back to Spain could fit your 2027 or 2028 plans, as a preseason or a spring trip.",
         "Gira por Francia y España del 16 al 25/5/2017 para entrenar y competir (stetson.edu/today, mayo de 2017; la página bloquea la lectura automática, dato tomado del buscador). Fue con otro entrenador: el texto habla del programa.",
         "gohatters.com/sports/womens-soccer/coaches / stetson.edu/today/2017/05/hatters-to-visit-france-spain-during-overseas-trip/", D(2026, 12, 14)),
    _uni("husmsoc", "Husson University (Men's Soccer)", "Husson", "bermudezcar@husson.edu", "Bermudez", "Carlos Bermudez (Head Coach, Men's Soccer, desde 2024)", "Maine", "NCAA D3",
         "I saw the team had its 2018 preseason camp in Spain, on the Costa Brava, with games against Spanish clubs and a La Liga match in Barcelona. A trip in 2027 or 2028 could take the players back to Spain, this time training at the clubs themselves in Madrid and San Sebastián, as a preseason or a spring trip.",
         "Pretemporada de una semana en la Costa Brava en agosto de 2018 con Gavin Penny: dos partidos contra clubes españoles, Camp Nou y un Espanyol-Valencia (Bangor Daily News, 22/8/2018). Bermudez es el entrenador desde agosto de 2024: el texto habla del programa. D3.",
         "hussoneagles.com/sports/mens-soccer/coaches / bangordailynews.com/2018/08/22/sports/husson-university/for-husson-mens-soccer-team-its-preseason-spanish-style/", D(2026, 12, 14)),
    _uni("swatmsoc", "Swarthmore College (Men's Soccer)", "Swarthmore", "ewagner1@swarthmore.edu", "Wagner", "Eric Wagner (Head Men's Soccer Coach)", "Pensilvania", "NCAA D3",
         "I saw the team went to Barcelona with you in 2017, and to Peru in 2025 to play Sporting Cristal. A trip in 2028 could take the players back to Spain, this time training at the clubs themselves in Madrid and San Sebastián, as a preseason.",
         "Barcelona del 2 al 14/8/2017 con Eric Wagner, que sigue de entrenador: amistosos con clubes catalanes y un Barça-Madrid (swarthmore.edu, 28/8/2017). Perú en agosto de 2025, amistoso con el Sporting Cristal (swarthmoreathletics.com, 7/8/2025). D3: próxima ventana, 2028.",
         "swarthmoreathletics.com/sports/mens-soccer/coaches / swarthmore.edu/news-events/garnet-athletic-teams-combine-competition-and-cultural-experience", D(2026, 12, 15)),
    # Tanda 6 (30/11/2026, turno diario): correos leídos en la página de entrenadores de 2026 de cada universidad; los cinco dominios tienen MX. Email 1 el 17 y 18/12.
    # Rutgers, Creighton y Colorado (D1, España en 2024) quedan fuera: sus webs no publican el correo del entrenador o no se dejan leer (ver 01-clients/leads-universidades.md).
    _uni("rowwsoc", "Rowan University (Women's Soccer)", "Rowan", "leacott@rowan.edu", "Leacott", "Scott Leacott (Head Coach, Women's Soccer)", "Nueva Jersey", "NCAA D3",
         "Congratulations on the season: unbeaten until the second round of the NCAA tournament, at 16-1-1, with the NJAC final decided on penalties. A trip in 2027 or 2028 could take the players to Spain, training at the clubs themselves, as a preseason or a spring trip.",
         "Temporada 2026: invictas hasta la segunda ronda de la NCAA (16-1-1); final de la NJAC 0-0 perdida en penaltis con TCNJ el 7/11, 5-1 a Worcester State el 14/11 y 2-1 en Dickinson el 15/11 (rowanathletics.com). Sin gira al extranjero localizada. D3.",
         "rowanathletics.com/sports/womens-soccer/coaches / rowanathletics.com/news/2026/11/15/-1-womens-soccer-falls-2-0-at-dickinson-in-ncaa-tournament-second-round-game.aspx", D(2026, 12, 17)),
    _uni("dickwsoc", "Dickinson College (Women's Soccer)", "Dickinson", "zingmant@dickinson.edu", "Zingman", "Ted Zingman (Head Women's Soccer Coach)", "Pensilvania", "NCAA D3",
         "Congratulations on the NCAA run this year, beating top-ranked Rowan to reach the Sweet 16 for the first time since 2019. A trip in 2027 or 2028 could take the players to Spain, training at the clubs themselves, as a preseason or a spring trip.",
         "2-1 a Rowan, primera del ranking, el 15/11/2026 en la segunda ronda de la NCAA: primer Sweet 16 desde 2019; cayeron 5-0 con Messiah el 21/11 (dickinsonathletics.com). Sin gira al extranjero localizada. D3.",
         "dickinsonathletics.com/sports/womens-soccer/coaches / dickinsonathletics.com/news/2026/11/15/womens-soccer-wsoc-how-sweet-it-is-devils-knock-off-no-1-rowan-to-reach-sweet-16.aspx", D(2026, 12, 17)),
    _uni("stevwsoc", "Stevenson University (Women's Soccer)", "Stevenson", "tkorba@stevenson.edu", "Korba", "Tati Korba (Head Coach, Women's Soccer)", "Maryland", "NCAA D3",
         "I saw the team went to Costa Rica in May 2023 and trained with Liga Deportiva Alajuelense. A trip in 2027 or 2028 could take the players to Spain, training at the clubs themselves, as a preseason or a spring trip.",
         "Nueve días en Costa Rica en mayo de 2023 con Costa Rica Soccer Tours: entrenamiento con la Liga Deportiva Alajuelense y dos amistosos (gomustangsports.com, 5/6/2023). El artículo no nombra a la entrenadora: el texto habla del equipo. D3: 2026-2027.",
         "gomustangsports.com/sports/womens-soccer/coaches / gomustangsports.com/news/2023/6/5/general-womens-soccer-takes-on-costa-rica.aspx", D(2026, 12, 17)),
    _uni("fiumsoc", "Florida International University (Men's Soccer)", "FIU", "krussell@fiu.edu", "Russell", "Kyle Russell (Head Coach, Men's Soccer, desde 2020)", "Florida", "NCAA D1",
         "I saw the team beat top-ranked Charlotte on penalties in the 2025 semifinal, on the way to a second straight American championship final. With the NCAA now allowing Division I programs a foreign tour every year, a trip to Spain could fit your 2027 or 2028 plans, as a preseason or a spring trip.",
         "2025: semifinal ganada en penaltis a Charlotte, número 1, y segunda final seguida del campeonato de la American (ficha de Kyle Russell en fiusports.com). Sin gira al extranjero localizada.",
         "fiusports.com/sports/mens-soccer/coaches / fiusports.com/sports/mens-soccer/roster/coaches/kyle-russell/2849", D(2026, 12, 18)),
    _uni("oswwsoc", "SUNY Oswego (Women's Soccer)", "Oswego", "brian.mcgrane@oswego.edu", "McGrane", "Brian McGrane (Women's Soccer Head Coach)", "Nueva York", "NCAA D3",
         "I saw the team traveled to Iceland, Belgium and France in 2025, with games in Iceland and Belgium. A trip in 2028 could take the players to Spain, training at the clubs themselves in Madrid and San Sebastián, as a preseason.",
         "Viaje de una semana al final del curso 2024-25: Islandia, Bélgica y París, con partidos en Islandia y Bélgica (ganaron en Bélgica), con Brian McGrane (oswego.edu, 27/8/2025). D3: próxima ventana, 2028.",
         "oswegolakers.com/sports/womens-soccer/coaches / acquia-prod.oswego.edu/news/node/25471", D(2026, 12, 18)),
    # Tanda 8 (02/12/2026, turno diario): correos leídos en la página de entrenadores de 2026 (o el directorio de atletismo) de cada universidad;
    # los cinco dominios tienen MX (dns.google, 02/12). Email 1 el 11 y 12/01/2027: el 7 y el 8/01 ya llevan 12 correos cada uno (follow-ups movidos por Navidad).
    _uni("tuftwsoc", "Tufts University (Women's Soccer)", "Tufts", "martha.whiting@tufts.edu", "Whiting", "Martha Whiting (Head Coach, Women's Soccer)", "Massachusetts", "NCAA D3",
         "Congratulations on the season: unbeaten in the NESCAC regular season, a 5-1 win over Messiah, and back in the NCAA tournament after last year's Final Four. A trip in 2027 or 2028 could take the players to Spain, training at the clubs themselves, as a preseason or a spring trip.",
         "2026: 14-2-3, 7-0-3 en la liga regular de la NESCAC, 5-1 al Messiah (n.º 5) el 5/9, final de la NESCAC perdida 1-2 en Williams y segunda ronda de la NCAA (gotuftsjumbos.com, calendario 2026). 2025: Final Four de la NCAA, la cuarta del programa, con Martha Whiting (gotuftsjumbos.com, 23/11/2025). Sin gira al extranjero localizada. D3.",
         "gotuftsjumbos.com/sports/womens-soccer/coaches / gotuftsjumbos.com/sports/womens-soccer/schedule/2026 / gotuftsjumbos.com/news/2025/11/23/womens-soccer-sumners-overtime-tally-punches-ticket-to-ncaa-final-four-with-1-0-win-over-umw.aspx", D(2027, 1, 11)),
    _uni("fairmsoc", "Fairfield University (Men's Soccer)", "Fairfield", "kwitkowski@fairfield.edu", "Witkowski", "Krystian Witkowski (Head Men's Soccer Coach, desde 2024)", "Connecticut", "NCAA D1",
         "I saw the team won 1-0 at UConn in August and went 8-2 in Metro Conference play this season. With the NCAA now allowing Division I programs a foreign tour every year, a trip to Spain could fit your 2027 or 2028 plans, as a preseason or a spring trip.",
         "2026: 1-0 en UConn el 27/8 (gol de Cristiano Carlos), 10-4-3 y 8-2 en la Metro Conference; cayó 0-1 en Merrimack el 11/11 en el torneo de la conferencia (fairfieldstags.com). Witkowski, 3.ª temporada. El baloncesto femenino de Fairfield hizo gira por Portugal y España en 2026: la universidad ya organiza giras. Sin gira de fútbol localizada.",
         "fairfieldstags.com/sports/mens-soccer/coaches / fairfieldstags.com/news/2026/8/27/mens-soccer-picks-up-win-at-uconn.aspx / fairfieldstags.com/sports/mens-soccer/schedule/2026", D(2027, 1, 11)),
    _uni("ucfwsoc", "University of Central Florida (Women's Soccer)", "UCF", "trsahaydak@athletics.ucf.edu", "Sahaydak", "Tiffany Roberts Sahaydak (Head Coach, Women's Soccer, 7.ª temporada)", "Florida", "NCAA D1",
         "Congratulations on a second straight NCAA tournament, after regular season wins over LSU, Colorado and West Virginia. With the NCAA now allowing Division I programs a foreign tour every year, a trip to Spain could fit your 2027 or 2028 plans, as a preseason or a spring trip.",
         "2026: segunda NCAA seguida (24.ª de su historia), con victorias sobre LSU (n.º 21), Colorado (n.º 17) y West Virginia (n.º 12); primera ronda en Florida State el 20/11 (ucf.edu). Ojo: el asociado es Tim Sahaydak; el saludo va a ella porque el correo es el suyo. Sin gira al extranjero localizada.",
         "ucfknights.com/staff-directory / ucf.edu/news/ucf-womens-soccer-bound-for-2026-ncaa-tournament/", D(2027, 1, 11)),
    _uni("drewwsoc", "Drew University (Women's Soccer)", "Drew", "rgoon@drew.edu", "Goon", "Ray Goon (Head Women's Soccer Coach)", "Nueva Jersey", "NCAA D3",
         "I saw the program has made several international tours, including Switzerland, Germany, Austria, Italy and France in 2019, with two Women's World Cup games in Nice. A trip in 2027 or 2028 could take the players to Spain, training at the clubs themselves, as a preseason or a spring trip.",
         "Gira de 13 días del 11 al 23/6/2019 por Suiza, Alemania, Austria, Italia y Francia, con tres amistosos y dos partidos del Mundial femenino en Niza; sexta gira internacional con Christa Racine (drewrangers.com, 7/6/2019). El entrenador actual es Ray Goon: el texto habla del programa. D3.",
         "drewrangers.com/sports/womens-soccer/coaches / drewrangers.com/news/2019/6/7/womens-soccer-to-make-european-tour.aspx", D(2027, 1, 12)),
    _uni("muhlmsoc", "Muhlenberg College (Men's Soccer)", "Muhlenberg", "seantopping@muhlenberg.edu", "Topping", "Sean Topping (Head Men's Soccer Coach)", "Pensilvania", "NCAA D3",
         "I saw the team's preseason tour of Portugal in August 2025, from Coimbra and Porto to Lisbon, with a 3-0 win over CD Sobrado. A trip in 2028 could take the players to Spain, training at the clubs themselves in Madrid and San Sebastián, as a preseason.",
         "Pretemporada en Portugal en agosto de 2025: Coimbra, Oporto, Nazaré y Lisboa, 3-0 al Clube Desportivo Sobrado en el segundo partido (muhlenbergsports.com, 12/8/2025). D3: próxima ventana, 2028, y el texto solo habla de 2028.",
         "muhlenbergsports.com/sports/mens-soccer/coaches / muhlenbergsports.com/news/2025/8/12/mule-mens-soccer-in-portugal-part-2.aspx", D(2027, 1, 12)),
    # Tanda 9 (03/12/2026): correos leídos (enlace mailto) en la página de entrenadores de 2026 de cada universidad; los siete dominios tienen MX
    # (dns.google, 03/12). Email 1 el 13/01/2027 (6 huecos libres) y el 14/01. Ninguno tiene gira al extranjero localizada: el dato es de la temporada 2026.
    # Amherst y Flagler juegan la Final Four esta semana (4/12 y 3-5/12): antes del 13/01, revisar si ganaron el título y ajustar el primer párrafo.
    _uni("willwsoc", "Williams College (Women's Soccer)", "Williams", "ser3@williams.edu", "Raymond", "Sarah Raymond (Head Coach, Women's Soccer, 7.ª temporada)", "Massachusetts", "NCAA D3",
         "Congratulations on the NESCAC title in November, 2-1 over Tufts in the final, and the NCAA first round win over Penn State Harrisburg. A trip in 2027 or 2028 could take the players to Spain, training at the clubs themselves, as a preseason or a spring trip.",
         "2026: 15-3-1, campeonas de la NESCAC el 8/11 (2-1 a Tufts, n.º 3), 4-0 a Penn State Harrisburg en la primera ronda de la NCAA y 1-3 en William Smith en la segunda (ephsports.williams.edu, calendario 2026). Sin gira al extranjero localizada. D3.",
         "ephsports.williams.edu/sports/womens-soccer/coaches / ephsports.williams.edu/sports/womens-soccer/schedule/2026", D(2027, 1, 13)),
    _uni("amhmsoc", "Amherst College (Men's Soccer)", "Amherst", "jserpone@amherst.edu", "Serpone", "Justin Serpone (Head Coach, Men's Soccer)", "Massachusetts", "NCAA D3",
         "Congratulations on reaching the NCAA Final Four this season, after a 5-4 overtime win over Messiah and a 1-0 win at Williams in the quarterfinal. A trip in 2027 or 2028 could take the players to Spain, training at the clubs themselves, as a preseason or a spring trip.",
         "2026: final de la NESCAC perdida 0-1 con Tufts; en la NCAA, 5-1 a Stevens, 5-4 en la prórroga a Messiah, Case Western por penaltis y 1-0 en Williams en cuartos. Semifinal con St. Olaf el 4/12 en Columbus (athletics.amherst.edu, calendario 2026). Revisar el resultado antes del 13/01. Sin gira al extranjero localizada. D3.",
         "athletics.amherst.edu/sports/mens-soccer/coaches / athletics.amherst.edu/sports/mens-soccer/schedule/2026", D(2027, 1, 13)),
    _uni("hofmsoc", "Hofstra University (Men's Soccer)", "Hofstra", "stephen.roche@hofstra.edu", "Roche", "Stephen Roche (Head Coach, Men's Soccer)", "Nueva York", "NCAA D1",
         "I saw the team reached the CAA final in November, after a 1-0 win at Stony Brook in the semifinal. With the NCAA now allowing Division I programs a foreign tour every year, a trip to Spain could fit your 2027 or 2028 plans, as a preseason or a spring trip.",
         "2026: 11-5-4; en el torneo de la CAA, 3-2 a Drexel, 1-0 en Stony Brook en semifinales y 0-4 con Charleston (n.º 3) en la final del 14/11 (gohofstra.com, calendario 2026). Sin gira al extranjero localizada.",
         "gohofstra.com/sports/mens-soccer/coaches / gohofstra.com/sports/mens-soccer/schedule/2026", D(2027, 1, 13)),
    _uni("fordmsoc", "Fordham University (Men's Soccer)", "Fordham", "cacquista@fordham.edu", "Acquista", "Carlo Acquista (Head Coach, Men's Soccer)", "Nueva York", "NCAA D1",
         "I saw the team reached the Atlantic 10 final in November, winning at George Mason and then 5-2 at Duquesne in the semifinal. With the NCAA now allowing Division I programs a foreign tour every year, a trip to Spain could fit your 2027 or 2028 plans, as a preseason or a spring trip.",
         "2026: 8-8-2; en el torneo de la Atlantic 10, 1-0 en George Mason (n.º 3), 5-2 en Duquesne (n.º 1) y 1-2 en Saint Louis en la final del 14/11 (fordhamsports.com, calendario 2026). Sin gira al extranjero localizada.",
         "fordhamsports.com/sports/mens-soccer/coaches / fordhamsports.com/sports/mens-soccer/schedule/2026", D(2027, 1, 13)),
    _uni("lynnmsoc", "Lynn University (Men's Soccer)", "Lynn", "jrootes@lynn.edu", "Rootes", "John Rootes (Head Coach, Men's Soccer)", "Florida", "NCAA D2",
         "Congratulations on the Sunshine State Conference title, 3-2 at Florida Southern in the final, and the NCAA first round win over Auburn Montgomery. A trip in 2027 or 2028 could take the players to Spain, training at the clubs themselves, as a preseason or a spring trip.",
         "2026: 9-4-6; campeón del torneo de la SSC (2-0 en Barry, 4-3 a Rollins y 3-2 en Florida Southern el 8/11), 3-1 a Auburn Montgomery en la primera ronda de la NCAA y 0-4 en Flagler (lynnfightingknights.com, calendario 2026). Sin gira al extranjero localizada. D2: sin la frase de la regla de D1.",
         "lynnfightingknights.com/sports/mens-soccer/coaches / lynnfightingknights.com/sports/mens-soccer/schedule/2026", D(2027, 1, 13)),
    _uni("flagmsoc", "Flagler College (Men's Soccer)", "Flagler", "tcoombes@flagler.edu", "Coombes", "Thomas Coombes (Head Men's Soccer Coach)", "Florida", "NCAA D2",
         "Congratulations on the Peach Belt title and on reaching the Division II Final Four in Kansas City. A trip in 2027 or 2028 could take the players to Spain, training at the clubs themselves, as a preseason or a spring trip.",
         "2026: 16-1-5; campeón del torneo de la Peach Belt (1-0 a North Georgia el 7/11); en la NCAA, 4-0 a Lynn, Francis Marion por penaltis y 3-2 a Emory & Henry en cuartos. Semifinal con Fort Hays State el 3/12 en Kansas City (flaglerathletics.com, calendario 2026). Revisar el resultado antes del 13/01. Sin gira al extranjero localizada. D2.",
         "flaglerathletics.com/sports/mens-soccer/coaches / flaglerathletics.com/sports/mens-soccer/schedule/2026", D(2027, 1, 13)),
    _uni("willmsoc", "Williams College (Men's Soccer)", "Williams", "ss40@williams.edu", "Siebert", "Steffen Siebert (Head Coach, Men's Soccer)", "Massachusetts", "NCAA D3",
         "Congratulations on the run to the NCAA quarterfinals this season, with the overtime win over Johns Hopkins and a 3-2 win over Trinity in the Sweet 16. A trip in 2027 or 2028 could take the players to Spain, training at the clubs themselves, as a preseason or a spring trip.",
         "2026: 14-3-3; en la NCAA, 6-0 a John Jay, 2-1 en la prórroga a Johns Hopkins, 3-2 a Trinity (Texas) en octavos y 0-1 con Amherst en cuartos el 22/11 (ephsports.williams.edu, calendario 2026). Sin gira al extranjero localizada. D3. Va el 14/01 para no coincidir con el correo al femenino.",
         "ephsports.williams.edu/sports/mens-soccer/coaches/2026 / ephsports.williams.edu/sports/mens-soccer/schedule/2026", D(2027, 1, 14)),
    _uni("sbumsoc", "Stony Brook University (Men's Soccer)", "Stony Brook", "ryan.anatol@stonybrook.edu", "Anatol", "Ryan Anatol (Men's Soccer Head Coach)", "Nueva York", "NCAA D1",
         "I saw the team lost only twice this season, including a 6-0 win over Northeastern in October. With the NCAA now allowing Division I programs a foreign tour every year, a trip to Spain could fit your 2027 or 2028 plans, as a preseason or a spring trip.",
         "2026: 9-2-6 (derrotas solo en Drexel y con Hofstra en la semifinal de la CAA), 3-0 en Hofstra el 3/10 y 6-0 a Northeastern el 30/10 (stonybrookathletics.com, calendario 2026). Sin gira al extranjero localizada. Va el 14/01, separado del correo a Hofstra.",
         "stonybrookathletics.com/sports/mens-soccer/coaches / stonybrookathletics.com/sports/mens-soccer/schedule/2026", D(2027, 1, 14)),
    # Tanda 10 (07/12/2026, turno diario, agente de prospección): correo leído en la página oficial de entrenadores de 2026 de cada universidad.
    # Rochester (Ben Cross) queda fuera: correo en subdominio sin MX comprobado y sin gira reciente. Reservas sin correo comprobado: Moravian, Lehigh, Syracuse, Goucher.
    _uni("havmsoc", "Haverford College (Men's Soccer)", "Haverford", "kbrenner@haverford.edu", "Brenner", "Kevin Brenner (Head Coach, Men's Soccer, desde 2023)", "Pensilvania", "NCAA D3",
         "I saw the team went to Barcelona in August 2022, including a day in Mataró playing with local kids. A trip in 2027 or 2028 could take the players back to Spain, training at the clubs themselves, as a preseason or a spring trip.",
         "Gira por Barcelona en agosto de 2022 con un día en Mataró jugando con niños de allí (blog del equipo, haverfordathletics). Brenner llegó en 2023: el texto habla del equipo. D3: puede viajar en 2026-27.",
         "haverfordathletics.com/sports/mens-soccer/coaches / haverford.prestosports.com/sports/msoc/2022-23/releases/20220815q19u40", D(2026, 12, 11)),
    _uni("ritwsoc", "Rochester Institute of Technology (Women's Soccer)", "RIT", "eematl@rit.edu", "Masterson", "Liz Masterson (Head Coach, Women's Soccer)", "Nueva York", "NCAA D3",
         "I saw the team toured England in May 2023, after Barcelona in 2013 and Costa Rica in 2017. A trip in 2027 or 2028 could take the players back to Spain, training at the clubs themselves, as a preseason or a spring trip.",
         "Inglaterra en mayo de 2023 (2-1 al sub 23 del Brighton), Barcelona en 2013 y Costa Rica en 2017: viajan cada 3 o 4 años. Crónica de la propia Masterson (rit.edu, septiembre de 2023). D3: 2026-27.",
         "ritathletics.com/sports/womens-soccer/coaches / rit.edu/emailcommunications/tiger-athletics-report-september-2023", D(2026, 12, 11)),
    _uni("stockwsoc", "Stockton University (Women's Soccer)", "Stockton", "dougherc@stockton.edu", "Dougherty", "Courtney Dougherty (Head Coach, Women's Soccer, fija desde enero de 2026)", "Nueva Jersey", "NCAA D3",
         "I saw the team traveled to Costa Rica in August 2024, with matches against local sides and community work at a school. A trip in 2027 or 2028 could take the players to Spain, training at the clubs themselves, as a preseason or a spring trip.",
         "Costa Rica del 5 al 14/8/2024, partidos y voluntariado, pagado con recaudación del equipo (stockton.edu). Dougherty era la asociada entonces; entrenadora fija desde el 22/1/2026. D3: 2027.",
         "stocktonathletics.com/sports/womens-soccer/coaches / stockton.edu/news/2024/athletics-costa-rica-trip.html", D(2026, 12, 16)),
    _uni("conncmsoc", "Connecticut College (Men's Soccer)", "Conn College", "rburk@conncoll.edu", "Burk", "Reuben Burk (Head Coach, Men's Soccer, 8.ª temporada)", "Connecticut", "NCAA D3",
         "Congratulations on another NCAA tournament run this fall, after the NESCAC title and the Final Four in 2024. A trip in 2027 or 2028 could take the players to Spain, training at the clubs themselves, as a preseason or a spring trip.",
         "2026: 10-3-4 y segunda ronda de la NCAA en casa el 14/11 (0-2 con UMass Boston). 2024: campeones de la NESCAC y Final Four; 2021: campeones nacionales D3 (camelathletics.com). Sin gira al extranjero localizada.",
         "camelathletics.com/sports/mens-soccer/coaches / camelathletics.com/sports/mens-soccer/schedule/2026 / conncoll.edu/news/news-archive/2024/soccer-to-final-four/", D(2026, 12, 16)),
    _uni("nazmsoc", "Nazareth University (Men's Soccer)", "Nazareth", "mtantal1@naz.edu", "Tantalo", "Matt Tantalo (Head Coach, Men's Soccer, desde 2016)", "Nueva York", "NCAA D3",
         "Congratulations on the season, 10-5-1 and a place in the Empire 8 semifinals. A trip in 2027 or 2028 could take the players to Spain, training at the clubs themselves, as a preseason or a spring trip.",
         "2026: 10-5-1, semifinal de la Empire 8 (nazathletics.com). La web de la universidad decía que el femenino fue a Madrid y Barcelona en 2022 y el masculino tenía el mismo viaje en 2023, pero la página ya no lo muestra: por eso el gancho es el resultado, no la gira.",
         "nazathletics.com/sports/mens-soccer/coaches / naz.edu/international-education/study-abroad/past-international-programs/spain-womens-soccer", D(2026, 12, 18)),
    # Tanda 11 (08/12/2026, turno diario, agente de prospección): correo leído en la página oficial de entrenadores de 2026; MX comprobado en dns.google el 08/12.
    # Hopkins masculino y femenino, y Penn y Cornell, en días distintos. Cornell juega la semifinal de la NCAA el 11/12 (final el 14/12): revisar el primer párrafo antes del 11/01.
    # Reserva: Virginia Tech femenino (Inglaterra 2023, gira cada 4 años), solo con correo del segundo entrenador (Drew Kopp, drewk@vt.edu); falta MX y decidir si se escribe al segundo.
    _uni("jhuwsoc", "Johns Hopkins University (Women's Soccer)", "Johns Hopkins", "hopkinssoccer@jhu.edu", "Weiler", "Dan Weiler (Head Women's Soccer Coach); buzón del programa", "Maryland", "NCAA D3",
         "Congratulations on the Centennial title, 1-0 over Dickinson in the final, and a 17-2-2 season that reached the NCAA Sweet 16. A trip in 2027 or 2028 could take the players to Spain, training at the clubs themselves, as a preseason or a spring trip.",
         "2026: 17-2-2 (9-1 en la Centennial); campeonas del torneo (1-0 a Franklin & Marshall y 1-0 a Dickinson el 8/11). En la NCAA, 4-0 a Rivier, 1-0 a Hamilton y 0-2 con Swarthmore en octavos el 21/11 (hopkinssports.com, calendario 2026). Sin gira al extranjero localizada. Correo: buzón del programa.",
         "hopkinssports.com/sports/womens-soccer/coaches / hopkinssports.com/sports/womens-soccer/schedule/2026", D(2026, 12, 11)),
    _uni("fitwsoc", "Florida Institute of Technology (Women's Soccer)", "Florida Tech", "kfreels@fit.edu", "Freels", "Katy Freels (Head Coach, Women's Soccer)", "Florida", "NCAA D2",
         "Congratulations on another strong season a year after the national title, with the 4-3 NCAA win over Florida Southern this fall. A trip in 2027 or 2028 could take the players to Spain, training at the clubs themselves, as a preseason or a spring trip.",
         "Campeonas nacionales de D2 el 13/12/2025 (3-0 a Franklin Pierce), primer título del programa, con Freels de entrenadora (news.fit.edu). 2026: 14-2-6; semifinal de la SSC; en la NCAA, 4-3 a Florida Southern y eliminadas en penaltis en Montevallo el 15/11 (floridatechsports.com, calendario 2026). Sin gira al extranjero localizada. D2.",
         "floridatechsports.com/sports/womens-soccer/coaches / floridatechsports.com/sports/womens-soccer/schedule/2026 / news.fit.edu/?p=83405", D(2026, 12, 11)),
    _uni("jhumsoc", "Johns Hopkins University (Men's Soccer)", "Johns Hopkins", "hopkinsmenssoccer@jhu.edu", "Appleby", "Craig Appleby (Men's Soccer Head Coach); buzón del programa", "Maryland", "NCAA D3",
         "Congratulations on the Centennial title, 1-0 over Haverford in the final, and the NCAA win over Roger Williams. A trip in 2027 or 2028 could take the players to Spain, training at the clubs themselves, as a preseason or a spring trip.",
         "2026: 14-5-2; campeón del torneo de la Centennial (2-1 a Muhlenberg y 1-0 a Haverford el 8/11). En la NCAA, 2-1 a Roger Williams y 1-2 en la prórroga en Williams el 15/11 (hopkinssports.com, calendario 2026). Sin gira al extranjero localizada. Correo: buzón del programa. Haverford (tanda 10) perdió esa final: no mencionar a Hopkins en ese hilo.",
         "hopkinssports.com/sports/mens-soccer/coaches / hopkinssports.com/sports/mens-soccer/schedule/2026", D(2026, 12, 17)),
    _uni("pennmsoc", "University of Pennsylvania (Men's Soccer)", "Penn", "brgill@upenn.edu", "Gill", "Brian Gill (James C. Gentle Head Coach, desde 2018)", "Pensilvania", "NCAA D1",
         "I saw the team beat Yale 3-1 in the Ivy League semifinal in November to reach the final. With the NCAA now allowing Division I programs a foreign tour every year, a trip to Spain could fit your 2027 or 2028 plans, as a preseason or a spring trip.",
         "2026: 8-4-5; 3-1 a Yale en la semifinal de la Ivy el 12/11 y 0-2 con Cornell en la final el 15/11 (pennathletics.com, calendario 2026). Sin gira al extranjero localizada.",
         "pennathletics.com/sports/mens-soccer/coaches / pennathletics.com/sports/mens-soccer/schedule/2026", D(2026, 12, 17)),
    _uni("cornmsoc", "Cornell University (Men's Soccer)", "Cornell", "msoccer@cornell.edu", "Smith", "John Smith (Head Coach desde 2016); buzón del programa", "Nueva York", "NCAA D1",
         "Congratulations on the Ivy League title and the run to the NCAA semifinals, with the 1-0 win at UCLA. With the NCAA now allowing Division I programs a foreign tour every year, a trip to Spain could fit your 2027 or 2028 plans, as a preseason or a spring trip.",
         "2026: 17-3-1, campeón de la Ivy y del torneo (2-0 a Penn el 15/11). En la NCAA, 6-0 a FDU, 2-1 en la prórroga en Rutgers, 5-0 a Grand Canyon y 1-0 en UCLA el 5/12. Semifinal con Marshall el 11/12 y final el 14/12: REVISAR el primer párrafo antes de enviar. Gira por Mánchester en la primavera de 2023 (cornellbrsn.com, crónica de estudiantes; no va en el texto). Correo: buzón del programa.",
         "cornellbigred.com/sports/mens-soccer/coaches / cornellbigred.com/sports/mens-soccer/schedule/2026 / cornellbrsn.com/post/going-global-with-men-s-soccer", D(2027, 1, 11)),
    # Tanda 12 (09/12/2026, turno diario, agente de prospección): correo leído en la página oficial de entrenadores de 2026; MX comprobado en dns.google el 09/12.
    # Email 1 el 15, 19 y 20/01/2027 (el 18/01 es festivo en EEUU, Martin Luther King Day). Ninguno tiene gira al extranjero localizada: el dato es de la temporada 2026.
    _uni("novawsoc", "Villanova University (Women's Soccer)", "Villanova", "samar.azem@villanova.edu", "Azem", "Samar Azem (Head Coach, Women's Soccer, desde 2021)", "Pensilvania", "NCAA D1",
         "Congratulations on the Big East title, the program's first since 2003, and the 1-0 overtime win at Penn State in the NCAA first round. With the NCAA now allowing Division I programs a foreign tour every year, a trip to Spain could fit your 2027 or 2028 plans, as a preseason or a spring trip.",
         "2026: 15-2-5; campeonas del torneo del Big East (3-0 a Seton Hall el 11/11 y 2-1 a Xavier en la final del 14/11), segundo título de su historia y primero desde 2003. En la NCAA, 1-0 en la prórroga en Penn State el 20/11 y 1-2 con Texas Tech el 27/11 (villanova.com, calendario 2026; inquirer.com, 19/11/2026). Sin gira al extranjero localizada.",
         "villanova.com/sports/womens-soccer/coaches / villanova.com/sports/womens-soccer/schedule/2026 / inquirer.com/college-sports/villanova/womens-soccer-ncaa-tournament-big-east-samar-azem-20261119.html", D(2027, 1, 15)),
    _uni("babmsoc", "Babson College (Men's Soccer)", "Babson", "andersonj@babson.edu", "Anderson", "Jon Anderson (Head Coach, Men's Soccer)", "Massachusetts", "NCAA D3",
         "Congratulations on an unbeaten NEWMAC regular season and the 3-2 win over Oneonta in the NCAA first round. A trip in 2027 or 2028 could take the players to Spain, training at the clubs themselves, as a preseason or a spring trip.",
         "2026: 11-3-6, 5-0-3 en la NEWMAC; semifinal de la NEWMAC perdida en penaltis con Coast Guard el 6/11; en la NCAA, 3-2 a Oneonta el 14/11 y 0-1 en Tufts el 15/11 (babsonathletics.com, calendario 2026). Según el buscador, el equipo recaudaba fondos para un viaje internacional en la campaña de donaciones de 2026 (give.babson.edu, página que da 403, no leída: no va en el texto, pero es una pregunta para la llamada). D3.",
         "babsonathletics.com/sports/mens-soccer/coaches / babsonathletics.com/sports/mens-soccer/schedule/2026", D(2027, 1, 15)),
    _uni("swatwsoc", "Swarthmore College (Women's Soccer)", "Swarthmore", "womens_soccer@swarthmore.edu", "Anckaitis", "Todd Anckaitis (Head Women's Soccer Coach, desde 2005); buzón del programa", "Pensilvania", "NCAA D3",
         "Congratulations on the season: unbeaten in Centennial regular season play and a run to the NCAA quarterfinals. A trip in 2027 or 2028 could take the players to Spain, training at the clubs themselves, as a preseason or a spring trip.",
         "2026: 15-3-3, 8-0-2 en la liga regular de la Centennial; semifinal del torneo perdida 0-1 con Dickinson el 6/11. En la NCAA, 3-0 a Brevard, 2-1 al n.º 13, 2-0 a Johns Hopkins el 21/11 y 1-2 en la prórroga con Middlebury en cuartos el 22/11 (swarthmoreathletics.com, calendario 2026). El texto no nombra a Hopkins (tanda 11). Correo: buzón del programa, en la fila de Anckaitis. Sin gira al extranjero localizada. El masculino (swatmsoc) sale el 16/12: otro entrenador, mismo departamento.",
         "swarthmoreathletics.com/sports/womens-soccer/coaches / swarthmoreathletics.com/sports/womens-soccer/schedule/2026", D(2027, 1, 19)),
    _uni("umbmsoc", "University of Massachusetts Boston (Men's Soccer)", "UMass Boston", "Jake.Beverlin@umb.edu", "Beverlin", "Jake Beverlin (Head Men's Soccer Coach)", "Massachusetts", "NCAA D3",
         "Congratulations on back to back Little East titles, the second with a double overtime golden goal at Western Connecticut, and the NCAA first round win. A trip in 2027 or 2028 could take the players to Spain, training at the clubs themselves, as a preseason or a spring trip.",
         "2026: 11-6-1; campeón de la Little East por segundo año seguido (3-1 a Rhode Island College el 4/11 y 2-1 en la segunda prórroga en Western Connecticut, n.º 1, el 7/11). En la NCAA, 2-0 en Connecticut College el 14/11 y 1-4 con Carnegie Mellon el 15/11 (beaconsathletics.com, calendario 2026). El texto no nombra a Conn College (tanda 10). Sin gira al extranjero localizada. D3.",
         "beaconsathletics.com/sports/mens-soccer/coaches / beaconsathletics.com/sports/mens-soccer/schedule/2026", D(2027, 1, 19)),
    _uni("eraumsoc", "Embry-Riddle Aeronautical University (Men's Soccer)", "Embry-Riddle", "gregsond@erau.edu", "Gregson", "David Gregson (Head Coach, Men's Soccer, desde 1994)", "Florida", "NCAA D2",
         "I saw the team's 2-1 win at top-ranked Rollins in September, on the way to a place in the Sunshine State Conference tournament. A trip in 2027 or 2028 could take the players to Spain, training at the clubs themselves, as a preseason or a spring trip.",
         "2026: 9-3-5, 5-1-4 en la SSC; 2-1 en Rollins (n.º 1) el 9/9, crónica titulada como victoria histórica, y 1-0 a Florida Tech (n.º 22) el 30/9; cuartos del torneo de la SSC, 1-2 con Tampa el 2/11 (erauathletics.com, calendario 2026). Gregson, inglés, entrenador desde 1994 (erauathletics.com, 3/7/2023, 30.ª temporada en 2023). Sin gira al extranjero localizada. D2.",
         "erauathletics.com/sports/mens-soccer/coaches / erauathletics.com/sports/mens-soccer/schedule/2026", D(2027, 1, 20)),
    # Tanda 13 (10/12/2026, turno del jueves: giras universitarias). Correo leído en la página oficial de entrenadores (o la ficha del entrenador) de 2026.
    # Tres son de la costa oeste y Hawái: salen a las 9:30 de Nueva York como el resto (6:30 en el Pacífico), se leen al empezar su día.
    _uni("spumsoc", "Seattle Pacific University (Men's Soccer)", "Seattle Pacific", "sakudak1@spu.edu", "Sakuda", "Kevin Sakuda (Men's Soccer Head Coach)", "Washington", "NCAA D2",
         "Congratulations on the GNAC title, the program's seventh, and the run to the NCAA second round. I saw the team toured Spain in August 2023, with games in Girona, San Sebastián, Vitoria and Bilbao. A trip back in 2027 or 2028 could take the players inside the clubs themselves, as a preseason or a spring trip.",
         "Gira por España en agosto de 2023: Girona, San Sebastián, Vitoria y Bilbao, con parada en Biarritz (spufalcons.com, 4/8/2023; The Falcon, 13/9/2023). 2026: 17-4-1, campeón de la GNAC (3-1 a Western Oregon el 7/11, séptimo título) y 1-2 con Regis en la segunda ronda de la NCAA D2 el 14/11 (spufalcons.com, calendario 2026). D2: la gira de 2023 hace que 2027 encaje.",
         "spufalcons.com/sports/mens-soccer/roster/coaches/kevin-sakuda/992 / spufalcons.com/sports/mens-soccer/schedule/2026 / spufalcons.com/news/2023/8/4/23_gen_msoc_Aug4.aspx", D(2027, 1, 21)),
    _uni("woowsoc", "The College of Wooster (Women's Soccer)", "Wooster", "dvbrown@wooster.edu", "Brown", "David \"Geordie\" Brown (Head Coach, Women's Soccer)", "Ohio", "NCAA D3",
         "Congratulations on the NCAC title, the program's first since 2010, unbeaten in conference play. A trip in 2027 or 2028 could take the players to Spain, training at the clubs themselves, as a preseason or a spring trip.",
         "2026: 11-4-3, 6-0-1 en la NCAC; 1-0 a John Carroll el 24/10 (primer título de la NCAC desde 2010) y 2-3 con John Carroll en la semifinal del torneo el 4/11 (woosterathletics.com, calendario 2026). Según el buscador, viaje de una semana a España en mayo de 2023 (wooster.prestosports.com, página que da 403, no leída: no va en el texto, pregunta para la llamada). D3.",
         "woosterathletics.com/sports/womens-soccer/roster/coaches/david-geordie-brown/504 / woosterathletics.com/sports/womens-soccer/schedule/2026", D(2027, 1, 21)),
    _uni("hawwsoc", "University of Hawai'i (Women's Soccer)", "Hawai'i", "mnaga@hawaii.edu", "Nagamine", "Michele Nagamine (Head Coach, Women's Soccer)", "Hawái", "NCAA D1",
         "Congratulations on the season and the run to the Mountain West semifinal, only lost in double overtime. With the NCAA now allowing Division I programs a foreign tour every year, a trip to Spain could fit your 2027 or 2028 plans, as a preseason or a spring trip.",
         "2026: 9-7-2, 6-3-1 en la Mountain West; semifinal del torneo perdida 1-2 en la doble prórroga con Wyoming el 11/11 (hawaiiathletics.com, calendario 2026). Según el Star-Advertiser (23/5/2023, página que da 403), el equipo viajó al extranjero en mayo de 2023 y ya estuvo en España en 2017: no va en el texto, pregunta para la llamada.",
         "hawaiiathletics.com/sports/womens-soccer/coaches / hawaiiathletics.com/sports/womens-soccer/schedule/2026", D(2027, 1, 22)),
    _uni("chicomsoc", "California State University, Chico (Men's Soccer)", "Chico State", "lrestrepo@csuchico.edu", "Restrepo", "Felipe Restrepo (Head Men's Soccer Coach)", "California", "NCAA D2",
         "I saw the program's 11 day trip to Spain in 2017, from Sevilla to Madrid and a visit to the Bernabéu. A trip back in 2027 or 2028 could take the players inside the clubs themselves, training with their coaches, as a preseason or a spring trip.",
         "Viaje de 11 días por España del 31/7/2017, de Sevilla a Madrid, con visita al Bernabéu, con equipo, entrenadores, antiguos alumnos y padres (today.csuchico.edu, 8/8/2017). 2026 flojo (4-10-4, 1-7-4 en la CCAA): el dato es el viaje, no la temporada. D2.",
         "chicowildcats.com/sports/mens-soccer/coaches / today.csuchico.edu/?p=6951 / chicowildcats.com/sports/mens-soccer/schedule/2026", D(2027, 1, 22)),
    # Tanda 14 (14/12/2026, turno diario, agente de prospección): correo leído en la página oficial de entrenadores de 2026; MX comprobado en dns.google el 14/12.
    # Ninguno con gira al extranjero localizada: el dato es de la temporada 2026. Middlebury y Tufts: buzón del programa, como Hopkins y Cornell.
    # Los textos no nombran a Babson, Tufts femenino, Swarthmore, Amherst, Conn College ni Florida Southern (otras tandas o la red de Joel).
    _uni("njitmsoc", "New Jersey Institute of Technology (Men's Soccer)", "NJIT", "barboto@njit.edu", "Barboto", "Fernando Barboto (Head Coach, Men's Soccer)", "Nueva Jersey", "NCAA D1",
         "I saw the team won 1-0 at top seed UAlbany in the America East semifinal in November to reach the final. With the NCAA now allowing Division I programs a foreign tour every year, a trip to Spain could fit your 2027 or 2028 plans, as a preseason or a spring trip.",
         "2026: 10-6-4, 4-1-2 en la America East; en el torneo, 2-1 a New Hampshire el 7/11, 1-0 en UAlbany (n.º 1) en semifinales el 11/11 y 0-1 en Bryant en la final del 15/11 (njithighlanders.com, calendario 2026). Sin gira al extranjero localizada.",
         "njithighlanders.com/sports/mens-soccer/coaches / njithighlanders.com/sports/mens-soccer/schedule/2026", D(2027, 1, 25)),
    _uni("vaswsoc", "Vassar College (Women's Soccer)", "Vassar", "mbuckley@vassar.edu", "Buckley", "Madeline Buckley (Head Coach, Women's Soccer, primera temporada en 2026)", "Nueva York", "NCAA D3",
         "Congratulations on a first season at Vassar that ended with the Liberty League title, won at William Smith, and a run to the NCAA quarterfinals. A trip in 2027 or 2028 could take the players to Spain, training at the clubs themselves, as a preseason or a spring trip.",
         "2026: 14-2-5; campeonas de la Liberty League (Union por penaltis el 6/11 y 2-1 en William Smith, n.º 11, en la final del 8/11), segundo título seguido tras el primero de su historia en 2025. En la NCAA, 1-0 a Hartford en la doble prórroga, 1-0 a Tufts (n.º 7), 2-1 a Colby y 0-2 con Messiah en cuartos el 22/11 (vassarathletics.com, calendario 2026). Buckley llegó en 2026 desde Macalester; jugó en William Smith y fue campeona nacional en 2013 (vassarathletics.com, 27/8/2026). El texto no nombra a Tufts (tanda 8). Sin gira al extranjero localizada. D3.",
         "vassarathletics.com/sports/womens-soccer/coaches / vassarathletics.com/sports/womens-soccer/schedule/2026 / vassarathletics.com/news/2026/8/27/womens-soccer-buckley-era-begins-tuesday-at-mount-saint-mary.aspx", D(2027, 1, 25)),
    _uni("tuftmsoc", "Tufts University (Men's Soccer)", "Tufts", "menssoccer@tufts.edu", "Dezotell", "Kyle Dezotell (Head Coach, Men's Soccer); buzón del programa", "Massachusetts", "NCAA D3",
         "Congratulations on the NESCAC title and the run to the NCAA quarterfinals, a year after winning the national championship. A trip in 2027 or 2028 could take the players to Spain, training at the clubs themselves, as a preseason or a spring trip.",
         "2026: 13-4-5; campeón del torneo de la NESCAC (Conn College y Hamilton por penaltis, 1-0 a Amherst en la final del 8/11). En la NCAA, 1-0 a Penn State Abington, 1-0 a Babson, 1-0 a North Park y 1-2 con St. Olaf (n.º 2) en cuartos el 21/11 (gotuftsjumbos.com, calendario 2026). Campeón nacional en 2025, el quinto título del programa, 20-1-3 (gotuftsjumbos.com, presentación de la temporada, 1/9/2026). El texto no nombra a Babson, Conn College ni Amherst. Correo: buzón del programa, el mismo para todo el cuerpo técnico. El femenino (tuftwsoc, Martha Whiting) es otra entrenadora. Sin gira al extranjero localizada. D3.",
         "gotuftsjumbos.com/sports/mens-soccer/coaches / gotuftsjumbos.com/sports/mens-soccer/schedule/2026 / gotuftsjumbos.com/news/2026/9/1/2026-tufts-university-mens-soccer-preview.aspx", D(2027, 1, 26)),
    _uni("fitmsoc", "Florida Institute of Technology (Men's Soccer)", "Florida Tech", "nrobinson@fit.edu", "Robinson", "Nick Robinson (Head Coach, Men's Soccer)", "Florida", "NCAA D2",
         "Congratulations on the Sunshine State Conference regular season title this fall, the program's first in 33 years. A trip in 2027 or 2028 could take the players to Spain, training at the clubs themselves, as a preseason or a spring trip.",
         "2026: 9-4-4, 7-1-2 en la SSC; campeón de la liga regular (crónica del 28/10 titulada como el primer título de la liga regular de la SSC en 33 años), con 2-1 a Clayton State (n.º 13) y 3-0 a Florida Southern (n.º 17); cuartos del torneo de la SSC, 1-2 en la prórroga en Rollins el 3/11 (floridatechsports.com, calendario 2026). El texto no nombra a Florida Southern (red de Joel, Ashley Holmes). El femenino (fitwsoc, Katy Freels) es otro entrenador. Sin gira al extranjero localizada. D2.",
         "floridatechsports.com/sports/mens-soccer/coaches / floridatechsports.com/sports/mens-soccer/schedule/2026", D(2027, 1, 26)),
    _uni("middwsoc", "Middlebury College (Women's Soccer)", "Middlebury", "wsoc@middlebury.edu", "Kim", "Peter Kim (Head Women's Soccer Coach); buzón del programa", "Vermont", "NCAA D3",
         "Congratulations on the run to the NCAA Final Four this season, with two overtime wins along the way. A trip in 2027 or 2028 could take the players to Spain, training at the clubs themselves, as a preseason or a spring trip.",
         "2026: 13-5-4; semifinal de la NESCAC (0-2 en Williams el 7/11). En la NCAA, 3-1 a NYU, 2-1 en la prórroga en Penn State Behrend, 2-1 a Emory, 2-1 en la prórroga a Swarthmore en cuartos el 22/11 y 1-3 con Calvin en la semifinal del 3/12 en Columbus (athletics.middlebury.edu, calendario 2026). Viaje a Francia en 2019 con un partido del Mundial femenino (middleburycampus.com, 2019; no va en el texto). El texto no nombra a Swarthmore (tanda 12). Correo: buzón del programa, en la fila de Kim. D3.",
         "athletics.middlebury.edu/sports/womens-soccer/coaches / athletics.middlebury.edu/sports/womens-soccer/schedule/2026 / middleburycampus.com/article/2019/05/allez-les-bleus-womens-soccer-heads-to-france", D(2027, 1, 27)),
    _uni("mitwsoc", "Massachusetts Institute of Technology (Women's Soccer)", "MIT", "mjd@mit.edu", "Desmarais", "Martin Desmarais (Head Coach, Women's Soccer)", "Massachusetts", "NCAA D3",
         "Congratulations on a 21-3-1 season, unbeaten in NEWMAC play and closed with the NEWMAC title, 4-0 in the final. A trip in 2027 or 2028 could take the players to Spain, training at the clubs themselves, as a preseason or a spring trip.",
         "2026: 21-3-1, 11-0 en la NEWMAC; campeonas del torneo (3-0 a Springfield, 2-1 a WPI y 4-0 a Salve Regina el 7/11). En la NCAA, 4-0 a Eastern Connecticut y 0-1 con Messiah (n.º 9) el 15/11 (mitathletics.com, calendario 2026). Sin gira al extranjero localizada. D3.",
         "mitathletics.com/sports/womens-soccer/coaches / mitathletics.com/sports/womens-soccer/schedule/2026", D(2027, 1, 27)),
    # Tanda 15 (17/12/2026, turno diario, agente de prospección): programas D1 con gira al extranjero en 2023 y el mismo entrenador.
    # Correo de Virginia leído con WebFetch en su ficha oficial; los otros cinco, literales en el buscador sobre la página oficial de
    # coaches o roster (Sidearm no se deja leer con WebFetch). Si alguno rebota, se para y se busca en la web.
    _uni("uvawsoc", "University of Virginia (Women's Soccer)", "Virginia", "ss4ub@virginia.edu", "Swanson", "Steve Swanson (Women's Soccer Head Coach)", "Virginia", "NCAA D1",
         "I saw you took the team to Italy in 2023, with games against AS Roma Primavera, Ternana and Como. With the NCAA now allowing Division I programs a foreign tour every year, a trip back could fit your 2027 or 2028 plans, as a preseason or a spring trip.",
         "Gira por Italia del 26/05 al 07/06/2023 (Roma, Florencia y Como) contra AS Roma Primavera, Ternana Women y Como Women, con Swanson (virginiasports.com, 25/05/2023). Correo comprobado con WebFetch en su ficha de staff 2026-27.",
         "virginiasports.com/news/2023/05/25/virginia-womens-soccer-embarks-on-exhibition-tour-of-italy / virginiasports.com/sports/wsoc/roster/season/2026-27/staff/steve-swanson", D(2027, 1, 28)),
    _uni("wfuwsoc", "Wake Forest University (Women's Soccer)", "Wake Forest", "daluz@wfu.edu", "da Luz", "Tony da Luz (Head Coach, Women's Soccer)", "Carolina del Norte", "NCAA D1",
         "I saw you took the team to Spain in March 2023, with stops in Madrid, Valencia and Barcelona. With the NCAA now allowing Division I programs a foreign tour every year, a trip back could fit your 2027 or 2028 plans, as a preseason or a spring trip.",
         "Gira de 9 días por España en marzo de 2023 (Madrid, Valencia y Barcelona), con da Luz (godeacs.com, 17/02/2023). Un PDF de 2026 pone Sian Hudson en la cabecera, pero la página de coaches y el staff dicen da Luz. Correo visto en el buscador sobre la página oficial.",
         "godeacs.com/news/2023/2/17/womens-soccer-wake-forest-womens-soccer-to-embark-on-international-journey-to-spain / godeacs.com/sports/womens-soccer/coaches", D(2027, 1, 28)),
    _uni("umdmsoc", "University of Maryland (Men's Soccer)", "Maryland", "sasho@umd.edu", "Cirovski", "Sasho Cirovski (Head Coach, Men's Soccer)", "Maryland", "NCAA D1",
         "I saw you took the team to Portugal in March 2023, with games against the U23 sides of Vitória, Braga and Benfica. With the NCAA now allowing Division I programs a foreign tour every year, a trip back could fit your 2027 or 2028 plans, as a preseason or a spring trip.",
         "Gira por Portugal del 16 al 26/03/2023 (Oporto, Braga y Lisboa) contra los sub-23 del Vitória, el Braga y el Benfica, con Cirovski (umterps.com, 23/03/2023). Correo visto en el buscador sobre el roster oficial 2026.",
         "umterps.com/news/2023/3/23/mens-soccer-terps-take-portugal / umterps.com/sports/mens-soccer/roster", D(2027, 1, 29)),
    _uni("syrmsoc", "Syracuse University (Men's Soccer)", "Syracuse", "ismcinty@syr.edu", "McIntyre", "Ian McIntyre (Head Coach, Men's Soccer)", "Nueva York", "NCAA D1",
         "I saw you took the team on a 10 day tour of England in 2023, playing Premier League U21 sides after the national title. With the NCAA now allowing Division I programs a foreign tour every year, a trip back could fit your 2027 or 2028 plans, as a preseason or a spring trip.",
         "Gira de 10 días por Inglaterra en mayo de 2023 contra sub-21 de la Premier, tras el título nacional de 2022, con McIntyre (cuse.com, 21/04/2023; Daily Orange, agosto de 2023). La organizó Vertex Soccer (competidor). Correo visto en el buscador sobre la página oficial.",
         "cuse.com/news/2023/4/21/mens-soccer-celebrates-historic-2022-season-at-banquet-and-ring-ceremony / cuse.com/sports/mens-soccer/coaches", D(2027, 1, 29)),
    _uni("gtwsoc", "Georgetown University (Women's Soccer)", "Georgetown", "dmn@georgetown.edu", "Nolan", "Dave Nolan (Head Coach, Women's Soccer)", "Washington D.C.", "NCAA D1",
         "I saw you took the team to Italy in March 2023, finishing the trip in Rome. With the NCAA now allowing Division I programs a foreign tour every year, a trip back could fit your 2027 or 2028 plans, as a preseason or a spring trip.",
         "Gira de primavera por Italia en marzo de 2023, terminada en Roma, con Nolan (guhoyas.com, 14/02 y 14/03/2023). Correo visto en el buscador sobre el directorio oficial.",
         "guhoyas.com/news/2023/2/14/womens-soccer-womens-soccer-announces-2023-spring-schedule / guhoyas.com/sports/womens-soccer/coaches", D(2027, 2, 1)),
    _uni("brownwsoc", "Brown University (Women's Soccer)", "Brown", "kia_mcneill@brown.edu", "McNeill", "Kia McNeill (Messing Family Head Coach, Women's Soccer)", "Rhode Island", "NCAA D1",
         "I saw you took the team to Italy in June 2023, with a game against Como Women and stops in Florence and Rome. With the NCAA now allowing Division I programs a foreign tour every year, a trip back could fit your 2027 or 2028 plans, as a preseason or a spring trip.",
         "Gira por Italia del 2 al 10/06/2023, con partido contra Como Women el 4/06, Florencia y Roma, con McNeill (brownbears.com, 14/06/2023). Correo visto en el buscador sobre el roster oficial 2026.",
         "brownbears.com/news/2023/6/14/recapping-womens-soccers-trip-to-italy / brownbears.com/sports/womens-soccer/roster", D(2027, 2, 1)),
]
PROSPECTS_US += UNIVERSIDADES

# Enlaces directos (4/11/2026). "Alta": perfil leído o club visible en el buscador. "Media": abrir y comprobar el club antes de conectar.
LINKS = {
    "Dan Lester": ("https://www.linkedin.com/in/dan-lester-4079253b2/", "Confirmado el 4/11 en su perfil: Director & Head of Education en FEA Sports Group, que opera Holbeach United Football & Education Academy."),
    "Callum Lawe": ("https://www.linkedin.com/in/callum-lawe-19ba7b190/", "Confirmado el 4/11 en su perfil: Co-Founder at Masar Athletic, Lincolnshire."),
    "Jerry Losson": ("https://www.linkedin.com/in/jerry-losson-9b945a87/", "Alta: el buscador lo muestra en Ballistic United Soccer Club."),
    "Christian Gonzalez": ("https://www.linkedin.com/in/christian-gonzalez-33751515/", "Alta: el buscador lo muestra en New York Soccer Club (Port Chester). Hay otros con este nombre: usa este enlace."),
    "Federico Bianchi": ("https://www.linkedin.com/in/federico-bianchi-1b8767308/", "Alta: Executive Director at ALBION SC Santa Monica, según el buscador."),
    "Ken Donohoe": ("https://www.linkedin.com/in/ken-donohoe-9a979582/", "Media: el buscador mezcla datos (St Kevin's y Pfizer). Conecta solo si el perfil dice St Kevin's."),
    "David Spruce": ("https://www.linkedin.com/in/securedloans/", "Media: vive en Bollington y trabaja en una building society, sin mención al club. Conecta solo si el perfil menciona Bollington United."),
}
for _p in PROSPECTS + PROSPECTS_US:
    _l = _p.get("linkedin")
    if not _l:
        continue
    _items = _l if isinstance(_l, list) else [_l]
    _nuevo = [(i[0], i[1], LINKS[i[1]][0], LINKS[i[1]][1]) + tuple(i[4:]) if i[1] in LINKS else i for i in _items]
    _p["linkedin"] = _nuevo if isinstance(_l, list) else _nuevo[0]

LINKEDIN_EXTRA = [dict(date=D(2026, 11, 3), club="Networking", kind="LinkedIn conectar", to="Richard Clarke", subj="(nota de conexión)",
                       body="Hi Richard, I'm Joel, one of the students from your talk in my class. Your path from Arsenal to the Rapids and beyond really stayed with me. I'm building Always Up, a small football brand taking youth teams to Spain, and I'd love to stay in touch. Joel",
                       tz=None, key="clarke", li_link="https://www.linkedin.com/in/mrrichardclarke/", li_conf="Alta: es el enlace que me diste. No es un cliente: es un contacto para aprender y abrir puertas.",
                       person_txt="Consultor de contenidos deportivos; ex Managing Editor del Arsenal (2002 a 2015) y comunicación del Colorado Rapids")]


def ajusta(d, us=False):
    """No enviar a EEUU en Acción de Gracias ni a nadie en Navidad."""
    if us and D(2026, 11, 25) <= d <= D(2026, 11, 27):
        return D(2026, 12, 1)
    if D(2026, 12, 19) <= d <= D(2027, 1, 6):
        return D(2027, 1, 7)
    return d


# ---------------------------------------------------------------- plantillas
T = {
"en": dict(
FU1="""{greet}

Just following up on my email from last week in case it got buried.

To give you an idea, a typical week is five days in Madrid. Training sessions, matches against local academy teams, a tour of the Metropolitano and the stadium museum, and accommodation and meals all sorted by us.

If you're thinking about Easter or summer 2027, now is a good time to look at dates.

Happy to jump on a quick call, or send the details by email if that's easier.

Best,
{sig}""",
FU1_RIGHT="""{greet}

Just following up on my email from last week in case it got buried.

I'm trying to reach whoever organises trips for the youth teams. If that's not you, a name or a quick forward would be really appreciated.

In short, it's five days in Madrid with training sessions, matches against local academy teams, a tour of the Metropolitano, and accommodation and meals all sorted by us.

I can also send our presentation or jump on a quick video call, no commitment.

Thanks a lot,
{sig}""",
FU2="""{greet}

I'll keep this short. A lot of clubs aren't sure at first whether a trip like this would work for their families and their calendar, which is completely fair.

A 15 minute call is usually enough to see if it makes sense, with no commitment. And if now isn't the right time, just tell me and I'll check back in the new year.

Best,
{sig}""",
BU="""{greet}

I haven't heard back, so I'll assume the timing isn't right and I won't keep emailing.

If anything changes, or you'd like the details for later, just reply here.

Wishing {short} a great season.

Best,
{sig}""",
LI="Hi {first}, I'm Joel, I run Always Up. We take youth teams to Spain to train with Atlético de Madrid and Real Sociedad. I emailed you this week and thought I'd connect here too. Joel",
DM="Hi! I'm Joel from Always Up. We take youth teams to Spain for training weeks (Atlético de Madrid, Real Sociedad). I emailed the club recently. Who would be the best person to speak to about trips for your youth teams?"),
"fr": dict(
FU1="""{greet}

Je me permets de revenir vers vous au cas où mon message de la semaine dernière se serait perdu.

Pour vous donner une idée, une semaine type dure cinq jours à Madrid : séances d'entraînement, matchs contre des équipes de centres de formation locaux, visite du Metropolitano et de son musée, hébergement et repas pris en charge par nos soins.

Si vous pensez à Pâques ou à l'été 2027, c'est le bon moment pour regarder les dates.

Je suis disponible pour un court appel, ou je peux vous envoyer les détails par email si c'est plus simple.

Cordialement,
{sig}""",
FU1_RIGHT=None,
FU2="""{greet}

Je serai bref. Beaucoup de clubs ne savent pas au début si un voyage comme celui-ci est réaliste pour leurs familles et leur calendrier, et c'est tout à fait normal.

Un appel de 15 minutes suffit généralement pour voir si cela a du sens, sans engagement. Et si ce n'est pas le bon moment, dites-le-moi et je reviendrai vers vous en début d'année.

Cordialement,
{sig}""",
BU="""{greet}

Je n'ai pas eu de retour, je suppose donc que le moment n'est pas le bon et je ne vous écrirai plus.

Si les choses changent, ou si vous souhaitez recevoir les détails pour plus tard, répondez simplement à ce message.

Je souhaite à {short} une très belle saison.

Cordialement,
{sig}""",
LI="Bonjour {first}, je suis Joel, je dirige Always Up. Nous emmenons des équipes de jeunes en Espagne pour s'entraîner avec l'Atlético de Madrid et la Real Sociedad. Je vous ai écrit cette semaine et je me connecte aussi ici. Joel",
DM="Bonjour ! Je suis Joel d'Always Up. Nous emmenons des équipes de jeunes en Espagne pour des semaines d'entraînement (Atlético de Madrid, Real Sociedad). J'ai écrit au club récemment. Qui serait la bonne personne pour parler des déplacements des équipes de jeunes ?"),
}

HOW_EMAIL = ("En Mail: correo nuevo desde joel.martinez@alwaysup.es. Pega Para, Asunto y Texto tal cual (la firma ya va dentro). Sin adjuntos. "
             "Pon tu Gmail en CCO. Flecha junto a Enviar > Enviar más tarde > fecha y la hora de la columna C. Una vez programado, no lo envíes a mano.")
HOW_FU = ("Busca el correo original por destinatario (Outlook buscador > All folders, o Mail > Enviados) y pulsa Responder para que quede en el mismo hilo. Pega el texto. Sin adjuntos. "
          "Envíalo más tarde a la hora de la columna C. Antes, mira en el CRM que no haya contestado por otro canal.")
HOW_FORM = "Formulario de la web del club: pega el texto y deja tu correo. No hay hilo, así que no hay follow-ups: si responden, pasa a Respuestas tipo."
HOW_LI = ("A mano en LinkedIn: perfil de la persona > Conectar > Añadir nota > pegar el texto (máx. 300 caracteres). "
          "Si no deja añadir nota, conecta sin nota y manda el texto cuando acepte.")
HOW_DM = "A mano desde la cuenta de la red indicada. Solo si no ha contestado al follow-up 2. Sin enlaces."


def label(club):
    return re.sub(r"\s*\(.*?\)", "", club)


def local_to_ny(day, tzname, h=9, m=30):
    loc = dt.datetime(day.year, day.month, day.day, h, m, tzinfo=ZoneInfo(tzname))
    return loc.astimezone(NY).strftime("%H:%M")


def spanish_day(d):
    return ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"][d.weekday()]


def build_sends():
    rows = []
    import json as _j
    _E1_HECHOS = {e["key"] for e in _j.load(open(os.path.join(HERE, "registro.json"), encoding="utf-8")).get("envios", [])
                  if e.get("kind") in ("Email 1", "Formulario web")}
    for p in PROSPECTS + (PROSPECTS_US if ADDRESS else []):
        t = T[p["lang"]]
        sg = dict(sig=(SIG_US if p.get("us") else SIG), greet=p["greet"], short=p["short"])
        base = p["e1"]
        right = p.get("right", False)
        subj_re = "Re: " + p["subj"]
        if not p["sent"] and not (p["key"] in PARADOS and p["key"] not in _E1_HECHOS):  # 17/12 (turno): PARADOS también frena el Email 1 que no ha salido (el de Stevenson seguía programado el 18/12)
            if p.get("form"):
                rows.append(dict(date=base, club=p["club"], kind="Formulario web", to=p["to"], subj=p["subj"], body=p["e1_body"].format(**sg),
                                 how=HOW_FORM, tz=None, key=p["key"]))
            else:
                rows.append(dict(date=base, club=p["club"], kind="Email 1", to=p["to"], subj=p["subj"], body=p["e1_body"].format(**sg),
                                 how=HOW_EMAIL, tz=p["tz"], key=p["key"]))
        lis = p["linkedin"]
        if lis:
            lis = lis if isinstance(lis, list) else [lis]
            for item in lis:
                d, who, how_, conf_ = item[0], item[1], item[2], item[3]
                note_ = item[4] if len(item) > 4 else t["LI"].format(first=who.split()[0])
                rows.append(dict(date=d, club=p["club"], kind="LinkedIn conectar", to=who, subj="(nota de conexión)",
                                 body=note_, how=HOW_LI, tz=None, key=p["key"], li_link=how_, li_conf=conf_))
        if p.get("uni") and p["key"] not in PARADOS:  # universidades: un solo follow-up propio, aprobado por Joel el 19/11
            rows.append(dict(date=ajusta(base + dt.timedelta(days=7), True), club=p["club"], kind="Follow-up 1", to=p["to"], subj=subj_re,
                             body=FU1_UNI.format(**sg), how=HOW_FU, tz=p["tz"], key=p["key"]))
        if p.get("stop_after_e1") or p["key"] in PARADOS:  # PARADOS: contestaron o la dirección no sirve
            continue
        fu1 = (t["FU1_RIGHT"] if right and t["FU1_RIGHT"] else t["FU1"]).format(**sg)
        f1 = p.get("fu1_date", base + dt.timedelta(days=7))
        if p.get("fu1_date"):
            fu1 = fu1.replace("my email from last week", "my email from a few weeks ago")
        us = p.get("us", False)
        if p["key"] == "porte":
            fu1 = fu1.replace("in case it got buried.", "in case it got buried. Sorry for switching to English, I don't speak French. We can talk in English or Spanish, whichever is easier for you.")
        rows.append(dict(date=ajusta(f1, us), club=p["club"], kind="Follow-up 1", to=p["to"], subj=subj_re, body=fu1,
                         how=HOW_FU, tz=p["tz"], key=p["key"]))
        if p["key"] in ("homefarm", "stkevins"):  # contestaron (Home Farm el 5/11; St Kevin's, Alan Caffrey, el 2/12): se para la cadencia automática
            continue
        rows.append(dict(date=ajusta(f1 + dt.timedelta(days=7), us), club=p["club"], kind="Follow-up 2", to=p["to"], subj=subj_re,
                         body=t["FU2"].format(**sg), how=HOW_FU, tz=p["tz"], key=p["key"]))
        rows.append(dict(date=ajusta(f1 + dt.timedelta(days=8), us), club=p["club"], kind="DM en redes", to=p["dm"], subj="(mensaje directo)",
                         body=t["DM"], how=HOW_DM, tz=None, key=p["key"], optional=True))
        rows.append(dict(date=ajusta(f1 + dt.timedelta(days=14), us), club=p["club"], kind="Cierre", to=p["to"], subj=subj_re,
                         body=t["BU"].format(**sg), how=HOW_FU, tz=p["tz"], key=p["key"]))
    for x in LINKEDIN_EXTRA:
        rows.append(dict(x, how=HOW_LI))
    # 17/11: los turnos automáticos no pudieron enviar del 11 al 17/11 (sin permisos). Lo pendiente de esos días se reparte desde el 18/11.
    import json as _json
    _reg = _json.load(open(os.path.join(HERE, "registro.json"), encoding="utf-8"))
    _hechos = {(e["key"], e["kind"]) for e in _reg.get("envios", [])}
    _delta = {}
    for r in rows:
        if r["kind"] in ("Email 1", "Formulario web") and D(2026, 11, 11) <= r["date"] <= D(2026, 11, 17) and (r["key"], r["kind"]) not in _hechos:
            _nuevo = D(2026, 11, 17) if r["key"] in ("nj14", "nysc") else D(2026, 11, 18)  # 17/11: se aprovecha el hueco de hoy para los dos primeros correos de EEUU
            _delta[r["key"]] = _nuevo - r["date"]
            r["date"] = _nuevo
    for r in rows:
        if r["key"] in _delta and r["kind"] not in ("Email 1", "Formulario web", "LinkedIn conectar") and (r["key"], r["kind"]) not in _hechos:
            r["date"] = r["date"] + _delta[r["key"]]
        elif r["key"] not in _delta and r["kind"] in ENVIOS and D(2026, 11, 11) <= r["date"] <= D(2026, 11, 17) and (r["key"], r["kind"]) not in _hechos:
            r["date"] = D(2026, 11, 18)
    rows.sort(key=lambda r: (r["date"], r["club"]))
    rows.sort(key=lambda r: (r["date"], r["club"]))
    # 18/11: la sesión de las 4:30 se quedó esperando un permiso y no envió los correos de Europa. Ese día queda cerrado
    # con lo que sí salió (registro.json) y lo pendiente se reparte desde el 19/11 con el tope diario.
    _fechas = {(e["key"], e["kind"]): D(*map(int, e["date"].split("-"))) for e in _reg.get("envios", []) if e.get("date")}
    return nivela(rows, fijos=_fechas, cerrado_hasta=CERRADO_HASTA)


PARADOS = {"seacoast", "carrigaline", "bollington", "colorado", "ballistic", "wisconsin", "cincyunited", "dusc", "stevwsoc", "ifa", "albion", "husmsoc"}  # husmsoc (17/12, turno 2): Carlos Bermudez contesta en español, están haciendo fundraising para el campo y pregunta si cada jugador tendría que pagar mucho; borrador 2026-12-17-husson.txt para Joel  # albion (08/12, bandeja): Federico Bianchi contesta "We are not interested", no; respondido dejando la puerta abierta para 2027/2028  # ifa (07/12, bandeja): Matt Hardiman contesta "We are all set. Thanks", no; respondido dejando la puerta abierta para 2027/2028  # stevwsoc (07/12, turno): Tati Korba anuncia en LinkedIn (hace unas 2 semanas) que deja el banquillo tras 24 años; la web de Stevenson aún la lista. Se para el Email 1 del 17/12 hasta saber quién la sustituye  # dusc (05/12, turno): info@dusc.net solo dio la respuesta automática que remite a Werner Dasbach; se para su cadencia y sigue solo el Email 1 a Werner (duscwerner, OK de Joel del 23/11). Así deja de salir dos veces Downtown United y no se frenan los envíos del día (pasó el 04/12)  # cincyunited: Reece Hands contestó el 03/12, no, ya trabajan con otro proveedor; volver a escribir en otoño de 2027  # wisconsin: contestó el 23/11, interesado, pide resumen y precio (borrador 2026-11-23-wisconsin.txt)  # ballistic: jerrylosson@busc.org rebotó el 20/11 (cuenta inactiva); buscar otro decisor antes de reanudar  # colorado: Jeff Oleck contestó el 19/11, contrato exclusivo con WorldStrides hasta abril de 2028; volver a escribir en septiembre de 2027  # bollington: David Spruce contestó por LinkedIn el 17/11 (pide póster o web para reenviar)  # 17/11: Seacoast viaja solo con WorldStrides; el correo de Carrigaline no se lee (contacto: Joe Giltenan)
CAP_DIA = 6  # correos y formularios al día como máximo (dominio joven y poco tiempo de Joel)
CAP_DIA_DESDE_DIC = 8  # 19/11: Joel pide más carga; desde el 1/12, con un mes de envíos sin rebotes, hasta 8 al día
SUBE_CAP = D(2026, 12, 1)


CAP_DIA_ALCANCE = 12  # 22/11: Joel pide el máximo alcance. 12 al día de lunes a viernes desde el 23/11 (dominio con 6 semanas enviando, 2 rebotes por direcciones malas y ninguno por reputación).
ALCANCE_DESDE = D(2026, 11, 23)  # Siguiente escalón (20 al día) solo si en la semana del 30/11 hay menos de un 3 % de rebotes y nada en spam.


def cap_dia(d):
    d = d.date() if isinstance(d, dt.datetime) else d
    if d >= ALCANCE_DESDE:
        return CAP_DIA_ALCANCE
    return CAP_DIA_DESDE_DIC if d >= SUBE_CAP else CAP_DIA
ENVIOS = ("Email 1", "Formulario web", "Follow-up 1", "Follow-up 2", "Cierre")


LI_ADELANTO = {"Jeff Oleck": D(2026, 11, 11), "Iain Scott": D(2026, 11, 11),
               "Jerry Losson": D(2026, 11, 12), "Jose Luis Rebay": D(2026, 11, 12), "Matt Hardiman": D(2026, 11, 12), "Christian Gonzalez": D(2026, 11, 12),
               "Ryan Youngblood": D(2026, 11, 13), "Jeff Zaun": D(2026, 11, 13), "Mani Salimpour": D(2026, 11, 13),
               "Federico Bianchi": D(2026, 11, 16), "Matt Mueller": D(2026, 11, 16), "Steve Trittschuh": D(2026, 11, 16),
               "Reece Hands": D(2026, 11, 17), "Fernando Gonzalez": D(2026, 11, 17), "Derek Biss": D(2026, 11, 17),
               "Thiago Oliveira": D(2026, 11, 18), "Mo Hijazi": D(2026, 11, 18)}


LUNES_A_VIERNES_DESDE = D(2026, 11, 19)  # 18/11: Joel pide más alcance; desde el 19/11 se envía de lunes a viernes (máx. CAP_DIA al día)
CERRADO_HASTA = D(2026, 12, 18)  # 18/12 (turno): las dos sesiones de envíos del 18/12 arrancaron con más de 3 horas de retraso (la de América a las 15:57) y no salió ninguno de los 12 atrasados; como del 19/12 al 06/01 no salen correos en frío, todo lo pendiente va desde el 07/01. Antes, 17/12 (turno): el 15 y el 16/12 no corrió ninguna sesión (registro y bandeja sin nada esos días) y el 17/12 la sesión de América mandó 10 de 12 (la de Europa no corrió). Lo pendiente va a los siguientes huecos: 18/12 y, tras la pausa de Navidad, desde el 07/01. Antes, 12/12 (turno): el 11/12 no corrió ninguna sesión (ni turno ni envíos; Enviados no tiene nada de ese día). Hartwick, Harvard, Hood y Penn College (Email 1), y Letterkenny, Ross y Virtu (Europa) pasan a los siguientes huecos desde el 14/12. Antes, 10/12 (turno): la sesión de América del 09/12 no se ejecutó (Enviados no tiene nada de ese día) y siguen sin salir Letterkenny (FU2), Ross y Virtu (cierres) y Southern Connecticut (FU1) del 07/12 y United PDX (FU2) del 08/12. Lo no enviado va desde el 10/12; lo europeo desde el 11/12 (EUROPA_CERRADO_HASTA), porque la sesión de Europa del 10/12 ya había corrido. Antes, 05/12 (turno): el 04/12 no salió ningún correo de outreach (Downtown United duplicado); los 8 pendientes (Clemson, Fort Lauderdale, IFA FU1, Ithaca, Tampa Bay, Trine, Buffalo y Werner Dasbach) pasan a los siguientes huecos desde el 07/12. Antes, 03/12 (turno): la sesión de envíos arrancó a las 8:40 (Mac dormido) con el generador anterior y mandó 11 (los del 03 y parte del 04/12); los 7 que quedan (Tampa Bay, Buffalo, Fort Lauderdale, Downtown United x2, IFA FU1 y el cierre de Hastings) pasan al 04/12. Antes: el 02/12 se cerró con lo que salió (6 de Europa y 5 de América, tope de 12); Tampa Bay United, Buffalo, Fort Lauderdale United, Downtown United (Werner Dasbach) y el FU1 de IFA van a los siguientes huecos. 02/12: la sesión de envíos de América del 01/12 no se ejecutó (Enviados solo tiene los de Europa); lo no enviado va a los siguientes huecos. Antes, 27/11. 28/11: el Mac estuvo apagado del 24/11 (tarde) al 27/11 y no salieron 17 correos; se reparten desde el 30/11. Días ya pasados: lo enviado se queda en su fecha real y lo pendiente va después

EUROPA_CERRADO_HASTA = D(2026, 12, 18)  # 18/12 (turno): la sesión de Europa del 18/12 tampoco envió (arrancó tarde); lo europeo va desde el 07/01. Antes, 17/12 (turno): la sesión de Europa no corrió el 15, 16 ni 17/12; lo europeo pendiente va desde el 18/12. Antes, 12/12 (turno): el 11/12 no corrió la sesión de Europa; lo europeo pendiente va desde el 14/12. Antes, 10/12 (turno): la sesión de Europa (4:30) de este día ya corrió; lo europeo sin enviar va después


def nivela(rows, fijos=None, cerrado_hasta=None):
    """Reparte los envíos: máximo CAP_DIA al día, de martes a jueves, y al menos 5 días entre correos a un mismo club.
    fijos: {(key, kind): fecha real de envío} para lo ya enviado desde cerrado_hasta; lo no enviado nunca cae en cerrado_hasta o antes."""
    fijos = fijos or {}
    us = {p["club"] for p in PROSPECTS_US}
    carga, ultimo = {}, {}
    orden = sorted(rows, key=lambda r: (r["date"], r["kind"] in ("Email 1", "Formulario web"), r["club"]))
    # 10/12 (turno): lo ya enviado cuenta en el tope de su día desde el principio (antes se contaba al llegar a su fila
    # y un día podía quedar con más envíos que el tope; el script de envío paraba los que sobraban y se quedaban atrás).
    for r in orden:
        if r["kind"] in ENVIOS and (r["key"], r["kind"]) in fijos:
            d0 = fijos[(r["key"], r["kind"])]
            carga[d0] = carga.get(d0, 0) + 1
    for r in orden:
        if r["kind"] == "DM en redes":
            continue
        if r["kind"] not in ENVIOS:
            continue
        if (r["key"], r["kind"]) in fijos:
            d = fijos[(r["key"], r["kind"])]
            r["date"] = d
            ultimo[r["club"]] = max(ultimo.get(r["club"], d), d)
            continue
        d = r["date"]
        if cerrado_hasta and r["date"] >= cerrado_hasta - dt.timedelta(days=7) and d <= cerrado_hasta:
            d = cerrado_hasta + dt.timedelta(days=1)
        if d == DIA_PROGRAMADO:
            carga[d] = carga.get(d, 0) + 1
            ultimo[r["club"]] = d
            continue
        if r["club"] in ultimo:
            d = max(d, ultimo[r["club"]] + dt.timedelta(days=5))
        # 28/11: los correos de cadencia que, tras el espaciado de 5 días, caían en días ya cerrados (Hastings, Ross, Søreide...) van después
        if cerrado_hasta and d <= cerrado_hasta and r["kind"] != "Formulario web" and r["date"] >= cerrado_hasta - dt.timedelta(days=14):
            d = cerrado_hasta + dt.timedelta(days=1)
        while True:
            d2 = ajusta(d, r["club"] in us)
            if d2 != d:
                d = d2
                continue
            if (d <= EUROPA_CERRADO_HASTA and r["kind"] != "Formulario web" and d >= D(2026, 12, 7)
                    and str(r.get("tz", "")).startswith(("Europe/", "Atlantic/"))):
                d = EUROPA_CERRADO_HASTA + dt.timedelta(days=1)
                continue
            if (d.weekday() in (1, 2, 3) or d == VIERNES_PUENTE or (d >= LUNES_A_VIERNES_DESDE and d.weekday() < 5)) and carga.get(d, 0) < cap_dia(d):
                break
            d += dt.timedelta(days=1)
        r["date"] = d
        carga[d] = carga.get(d, 0) + 1
        ultimo[r["club"]] = d
    primero = {r["club"]: r["date"] for r in rows if r["kind"] in ("Email 1", "Formulario web")}
    for r in rows:
        if r["kind"] == "LinkedIn conectar" and r["club"] in primero and r["date"] < primero[r["club"]] and r["date"] >= D(2026, 11, 5):
            r["date"] = primero[r["club"]] + dt.timedelta(days=2)
        if r["kind"] == "DM en redes":
            fu2 = [x["date"] for x in rows if x["club"] == r["club"] and x["kind"] == "Follow-up 2"]
            if fu2:
                r["date"] = fu2[0] + dt.timedelta(days=1)
    for r in rows:  # 10/11: conexiones adelantadas (objetivo de 5 a 8 al día, 2 o 3 personas por club)
        if r["kind"] == "LinkedIn conectar" and r["to"] in LI_ADELANTO:
            r["date"] = LI_ADELANTO[r["to"]]
    rows.sort(key=lambda r: (r["date"], r["club"]))
    return rows


# ------------------------------------------------------- plantillas de respuesta
REPLIES = [
    ("Responde: quiere hablar", "Great, thanks for getting back to me. Would {A} or {B} work for a call? Those are your local times. If neither suits, tell me what does and I'll adapt. I'll send an invite as soon as we pick one.\n\nBest,\n" + SIG,
     "Menos de 4 horas. Sustituye {A} y {B} por dos horarios de la tabla de LEEME convertidos a su hora. Si prefiere elegir él: ofrece el enlace de Calendly."),
    ("Responde: pide información", "Of course. I've attached our company overview and the programme sheet for Team Experience. If it's easier to talk it through, I'm happy to jump on a quick call as well, just tell me what time suits you.\n\nBest,\n" + SIG,
     "Adjunta Always-Up-Company-Deck.pdf y Always-Up-Team-Experience.pdf (02-sales/assets). Menos de 4 horas."),
    ("Responde: pregunta el precio", "It depends on the dates and the size of the group. As a reference, the five day programme starts at around $1,500 per player. A 15 minute call would let me give you an exact figure for your squad.\n\nBest,\n" + SIG,
     "Decisión tuya: dar la referencia (recomendado) o dejar el precio para la llamada."),
    ("Responde: ahora no", "No problem at all, and thanks for letting me know. Would it be okay if I check back in January, when most clubs start planning Easter and summer 2027?\n\nBest,\n" + SIG,
     "Apunta en el CRM: Retomar enero 2027, con fecha."),
    ("Responde: no soy la persona", "Thanks, that's really helpful. Could you share their name and email? I'll mention that you pointed me their way.\n\nBest,\n" + SIG,
     "Luego escribe al nombre que te den (usa un email 1 con su nombre) y menciona a quien te derivó."),
    ("Daniel (MLS NEXT): follow-up por Instagram", "Hola Daniel, ¿qué tal? Hace unas semanas hablamos de tu duda entre 1º y 2º de Bachillerato y de cómo encajaría con el proceso universitario en EEUU. Te escribo solo para saber si sigues con ganas de explorarlo.\n\nSi es así, mándame tu posición y, si tienes, un vídeo o enlace de algún partido de la MLS NEXT, y te cuento con calma qué opciones reales habría en tu caso. Cuanto antes lo veamos, más margen hay para decidir bien lo del curso.\n\nY si ahora no es el momento, no pasa nada, dímelo y lo dejamos aquí.",
     "Instagram. Un solo follow-up. Si no contesta en 7 días, pasa a Frío en el CRM. No pidas más datos en este mensaje."),
    ("Greystones 1: WhatsApp a Patrick (lo manda Joel)", "Hi Patrick, it's Joel, Enrique's son. First of all, congratulations on Alexia, I hope you're all doing well and getting a bit of sleep.\n\nAs my dad mentioned, we're building up the Always Up brand and a new website, and what we did together with Greystones is the best example we have. There's no rush at all, whenever you have a quiet moment, could I ask you for a few small things?\n\n1. Two or three lines from you about what the experience meant for the players and the club. Or, if it's easier, a 30 second video on your phone.\n\n2. We have this line from the club after the league title: \"No doubt our Atletico de Madrid Experience helped us win our league title... it gives players the belief they are special.\" Would you be happy for us to use it, with the club's name?\n\n3. If you know other clubs who'd enjoy a trip like yours, an introduction from you would mean a lot.\n\nIf it helps, I can write a draft and you just change whatever you like. Thanks so much Patrick, and all the best to you and the family.\n\nJoel",
     "WhatsApp. Enrique ya le avisó de que le escribirías. Antes de enviar, comprueba con Enrique quién dijo la frase del punto 2. Detalles y usos en 02-sales/greystones-testimonio-y-referidos.md."),
    ("Greystones 2: respuesta a Patrick con el borrador (WhatsApp, hoy)", "Ha, fair enough amigo! So glad you're all doing well, she's a lucky girl.\n\nThanks for all of this. Here's a draft for you, change anything you like, it has to sound like you and everything in it has to be true:\n\n\"We've been travelling to Spain with Always Up since 2024, with our teams and our coaches. The players train at Atlético de Madrid's facilities, play local academy sides and live like professionals for a week, and it gives them the belief that they're special. In 2026 we won the first league title in the club's history, and there's no doubt the Atlético experience played its part. Everything is organised for you from start to finish, which means a lot when you're responsible for a group of kids. I'd recommend Always Up to any club.\"\n\nIf you're happy with it, just tell me how you'd like your name and title to appear, and whether we can use the club's name and crest.\n\nThanks for the heads up on Lee, we'll leave him out completely and keep it to the club and the experience.\n\nAnd on number 3, no rush and no pressure at all. If someone comes to mind, let me know and I'll make it easy for you.\n\nGive Alexia a hug from us.\n\nJoel",
     "Cópialo tal cual. Lee no se nombra en ningún sitio. El texto no se publica hasta que Patrick lo apruebe por escrito. Cuando conteste, pégamelo."),
    ("Greystones 3: cuando apruebe el texto", "Brilliant, thanks Patrick. Last two small things, only if they're easy. Do you have a photo from one of the trips we could use? Only if the parents have agreed to photos being shared. And if a club ever wants to ask what it was really like, would you be okay chatting with them for ten minutes?\n\nJoel",
     "Solo después de que apruebe el testimonio. No le pidas nada más hasta entonces."),
    ("Greystones 4: cuando acepte presentar a otros clubes", "Thank you Patrick. Whoever you think is a good fit, a short message from you introducing us works best, something like: \"I'd like to introduce you to Joel from Always Up, who organised our trips to Spain. Worth a quick chat.\" Then we take it from there, and we'll always mention that you pointed us their way.\n\nJoel",
     "Cuando te den un nombre, escribe al club citando a Greystones en la primera línea."),
    ("Omar: respuesta a los vídeos (WhatsApp, hoy)", "Hola Omar, muchas gracias, ya los tengo. Hoy mismo se los paso al equipo que hace la evaluación para que vean a Gabriel y a Rafael.\n\nPara que sea completa me faltan tres cosas de cada uno:\n\n1. Las calificaciones de los dos últimos años (una foto sirve).\n2. En qué año terminan la preparatoria.\n3. Qué nivel de inglés tienen, y si ya hicieron algún examen como TOEFL, Duolingo o SAT.\n\nY una pregunta: ¿buscan la misma universidad para los dos, o estarían abiertos a universidades distintas si a alguno le conviene más?\n\nEn cuanto tenga la valoración te escribo.\n\nJoel",
     "No des fecha de la valoración hasta que David la confirme. No prometas beca ni división, y no vuelvas a hablar de precio: la oferta del 18/09 sigue siendo la misma."),
    ("David (University Soccer): pedir la valoración de los gemelos (hoy)", "Hola David, ¿qué tal? Ha vuelto un lead de becas que se había enfriado: Omar Escamilla, de Monterrey, padre de los gemelos Gabriel (lateral izquierdo) y Rafael (medio). Tienen 17 años, miden 1,82, juegan en la filial mexicana del Club Dallas FC y el objetivo es agosto de 2027.\n\nMe acaba de mandar los vídeos de octubre:\nGabriel: https://youtube.com/@gabrielescamillaquiroga (empieza por Highlights mix SEP/OCT)\nRafael: https://youtube.com/@rafaelescamillaquiroga-t3x (empieza por Octuber 14,23,28 MIX)\n\nAntes de decidir, el padre quiere saber a qué división y a qué tipo de beca pueden aspirar. Ya le he pedido notas e inglés. ¿Me puedes dar tu valoración de cada uno para el lunes 9? Con el precio le ofrecimos en septiembre 2.000 $ en un pago o 250 $ + 2.500 $ por jugador, por si quieres tenerlo en cuenta.\n\nGracias,\nJoel",
     "Es para David, no para Omar. Cuando te conteste, pégamelo y te preparo el mensaje a Omar."),
    ("Gonzalo Lamas: retomar el lunes 9/11 (WhatsApp)", "Hola Gonzalo, ¿qué tal? Espero que el viaje a Barcelona con el club haya ido muy bien y que ya estés de vuelta en Buenos Aires.\n\nComo quedamos, te escribo para retomar. ¿Pudiste mirar la propuesta? Me encantaría saber qué te pareció y qué formato ves más útil para tu gente. ¿Te viene bien que hablemos 20 minutos esta semana? Dime qué día te encaja y me adapto a tu horario.\n\nUn abrazo,\nJoel",
     "Envíalo a las 10:00 de Nueva York (12:00 en Buenos Aires). Si dice que sí: guion en 02-sales/guion-llamada-socio-argentina.md. Antes de la llamada hace falta que Enrique cierre modelo y comisión (sesión del 6/11)."),
    ("Becas: reactivar a Pavel Gomez (Instagram @paixvi.b)", "Hola Pavel, soy Joel de Always Up. Hablamos en verano sobre seguir compitiendo en la universidad. Como eres de la clase de 2027, los entrenadores ya están mirando a jugadores de tu año, así que quería saber cómo estás. ¿Sigue en pie la idea? Si es así, hablamos 15 minutos esta semana. Y si ya lo tienes resuelto, dímelo sin problema y me alegro.",
     "El más urgente: ya vive en EEUU y se gradúa en 2027. Un solo mensaje, sin insistir."),
    ("Becas: reactivar a Francisco Ferreira (Instagram @francisco_7ferreira)", "Hola Francisco, soy Joel de Always Up. Hablamos en verano y me mandaste tu vídeo. Me contaste que dudabas entre ir a EEUU en 2027 o quedarte estudiando en Portugal. ¿Has podido decidir algo? Si EEUU sigue siendo una opción, te cuento los siguientes pasos. Y si te quedas en Portugal, me lo dices sin problema.",
     "Un solo mensaje, sin insistir."),
    ("Becas: reactivar a Gonzalo Caro (Instagram @gonzalocarocontreras)", "Hola Gonzalo, soy Joel de Always Up. En verano intentamos cuadrar una llamada sobre EEUU y al final no se cerró, perdona. ¿Sigue en pie la idea? Si es así, dime un día de esta semana y lo hablamos. Y si ya no, me lo dices sin problema.",
     "Un solo intento."),
    ("Becas: reactivar a Tania Coeto (Instagram @tania_coeto)", "Hola Tania, soy Joel de Always Up. En verano intentamos cuadrar una llamada sobre EEUU y al final no se cerró, perdona. ¿Sigue en pie la idea? Si es así, dime un día de esta semana y lo hablamos. Y si ya no, me lo dices sin problema.",
     "Un solo intento."),
    ("Pavel: fijar la llamada (Instagram, 9/11)", "¡Genial, Pavel! Me alegro mucho. ¿Te viene bien el miércoles 11 o el jueves 12 a las 7 de la tarde, hora de Nueva York? Si prefieres otra hora, dime y me adapto. Y si quieres que esté también tu padre o tu madre, mejor todavía, así resolvemos las dudas de todos. ¿Te llamo por aquí o por WhatsApp?",
     "Cambia la hora si tienes partido o entreno. Que estén los padres ayuda mucho: son los que deciden y pagan. Guion en 02-sales/guion-llamada-pavel.md."),
    ("Pavel: cambiar la llamada (Instagram, 10/11)", "¡Hola Pavel! Perdona, al final el miércoles no puedo porque estoy de viaje todo el día. ¿Te viene bien hoy a las 7? Si no, podría ser el jueves, pero todavía no te puedo confirmar la hora porque de miércoles a sábado estoy de viaje con el equipo. Y si esta semana no nos cuadra, la que viene la tengo totalmente libre, así que vamos hablando y lo cerramos. La hacemos por Zoom o por videollamada de WhatsApp, lo que te sea más cómodo.\n\nPara ir preparándola: ¿qué es lo que más te interesa hablar o qué dudas tienes?", "Línea opcional sobre los padres: «Lo de tus papás no te preocupes: si la semana que viene les viene mejor, buscamos un hueco en el que puedan estar, aunque sean 10 minutos.»"),
    ("Omar: después de la llamada (WhatsApp, 10/11)", "Gracias por la llamada, Omar. Como hablamos, lo dejamos para diciembre, cuando Gabriel y Rafael terminen el semestre. Para que entonces sea fácil decidir, si te viene bien ve guardándome las notas de este semestre y un partido completo de cada uno: con eso cerramos la valoración en pocos días. Cualquier duda mientras tanto, aquí estoy.",
     "Sin presión ni urgencia inventada. El siguiente contacto es el 1/12."),
    ("Omar: contacto de principios de diciembre (WhatsApp, 1/12)", "Hola Omar, ¿qué tal van Gabriel y Rafael con el final del semestre? Te escribo para ir organizando: cuando terminen, ¿te parece que hablemos 15 minutos para ver cómo queréis seguir? Si ya tienes las notas o algún partido completo, mándamelos y lo voy adelantando.",
     "Si contesta con fecha, la llamada va al calendario."),
    ("Pavel: confirmar el jueves (Instagram, 10/11)", "¡Perfecto, Pavel! Entonces el jueves a las 7. Te llamo por videollamada, aquí por Instagram o por WhatsApp, como prefieras (si es por WhatsApp, pásame tu número). Para aprovechar la llamada, si puedes mándame antes un vídeo de esta temporada y tus últimas notas. Así vemos qué opciones reales hay en JUCO y NAIA, sobre todo en Florida, y hablamos también de costes, que entiendo que es importante para vosotros.",
     "No prometer beca ni universidad. Precio solo en la llamada y si pregunta."),
    ("LinkedIn: mensaje a Tyler Botte cuando acepte (EDP North Atlantic League Director)", "Thanks for connecting, Tyler. I'm Joel, I run Always Up here in New York. We take youth teams for training weeks in Spain, at Atlético de Madrid and Real Sociedad. I'd love to hear how EDP clubs usually plan trips abroad, and whether something like this could help some of your clubs. Open to a quick call whenever suits you. Joel",
     "Es un director de liga, no de un club: no le vendemos un viaje, le pedimos consejo. Si contesta, lo que buscamos es que nos presente a 2 o 3 clubes de su liga."),
    ("Tania: despedida (Instagram, 9/11)", "Gracias por contestar, Tania. Mucha suerte con todo, y si en algún momento te vuelve a interesar, aquí estoy.",
     "Y se cierra. No se vuelve a escribir."),
    ("Gonzalo Caro: cuenta equivocada (Instagram, 9/11)", "Perdona la confusión y muchas gracias por contestar. ¡Un saludo!",
     "Después busca en tus mensajes de Instagram y WhatsApp de verano el hilo del Gonzalo de verdad. Si lo encuentras, pásame el usuario."),
    ("Becas: reactivar a Anita (Instagram @ani_0487)", "Hola Anita, soy Joel de Always Up. En verano me preguntaste por la inscripción y creo que la respuesta se quedó pendiente, perdona. Empezamos con una evaluación, con un vídeo reciente jugando y las notas, y con eso vemos qué nivel de universidad tiene sentido. ¿Sigue en pie la idea? Si es así, mándame lo que tengas de vídeo.",
     "Si ya le contestaste entonces, sáltate este. Un solo intento."),
    ("Home Farm: respuesta (5/11), en el mismo hilo", "Thanks for letting me know, that's great.\n\nI've attached a short sheet with what a week looks like, in case it's useful for the coaches. If any of them would like to talk it through, I'm happy to jump on a quick video call, no commitment.\n\nDo you know which age groups are having a look? Then I can send the right details.\n\nBest,\n" + SIG,
     "Adjunta 02-sales/assets/Always-Up-Team-Experience.pdf. Cancela lo demás de la secuencia: Home Farm ya no recibe más follow-ups automáticos."),
    ("Omar: pedir las notas (WhatsApp, 5/11)", "Perfecto Omar, muchas gracias, es justo lo que necesitaba. Ya solo me faltan las calificaciones de los dos últimos años de cada uno (una foto sirve). En cuanto las tenga, lo paso todo junto al equipo de evaluación.\n\nJoel",
     "No comentes qué significa el Duolingo ni a qué universidades da acceso: eso lo valora David."),
    ("David: datos de los gemelos (5/11)", "Hola David, más datos de los gemelos Escamilla. Terminan la prepa en junio de 2027. Duolingo: Rafael 105 y Gabriel 110. Prefieren la misma universidad, pero están abiertos a universidades distintas si les beneficia. Las notas me las pasa Omar y te las reenvío en cuanto las tenga. ¿Sigue bien lo de la valoración para el lunes?\n\nGracias,\nJoel",
     "Es para David. Cuando conteste, pégamelo."),
    ("William Vielle-Peter: primera respuesta (International Program, correo, 5/11)", "Asunto: Tu solicitud al International Residential Program\n\nHola William,\n\nGracias por escribirnos y por contarnos tu trayectoria con tanto detalle. Lo hemos leído con atención.\n\nTe adelanto lo que ya está confirmado: el programa se desarrolla en Zubieta, la ciudad deportiva de la Real Sociedad, con entrenadores del club, y la próxima incorporación sería, como pronto, para la temporada 2027/28. El resto de tus preguntas te las contesto en breve.\n\nMientras tanto, ¿te viene bien que hablemos por teléfono en los próximos días? Dime si te puedo llamar al número que nos dejaste o si prefieres WhatsApp, y qué días y horas te vienen mejor.\n\nSi quieres, puedes ir mandándome un vídeo reciente jugando para que vayamos estudiando tu perfil.\n\nUn saludo,\n" + SIG,
     "Versión pactada con Enrique: solo agradecer, lo confirmado (Zubieta, entrenadores de la Real, temporada 2027/28 como pronto) y pedir la llamada. Ni precio ni plazas individuales hasta cerrarlo."),
    ("Enrique: preguntas para responder a William (WhatsApp, 5/11)", "Papá, ha entrado un chico por la web de la Real Sociedad: 19 años, francés, juega en Labenne en Regional 3, y quiere el programa de 5 meses. Le contesto hoy mismo y le pido vídeo, pero necesito que me confirmes:\n\n1. ¿Sigue siendo 25.000 € los 5 meses?\n2. ¿Puede entrar un jugador solo o hace falta el grupo de 9 o 10?\n3. ¿Cuándo empieza el próximo grupo de mayores de edad, enero o febrero de 2027 o ya la temporada 2027/28?\n4. ¿Es real lo de entrenar con un equipo de la Real Sociedad y jugar partidos de liga? Lo dice la web y él lo pregunta.\n5. ¿Quién decide si entra, y qué comisión nos queda?",
     "Mándaselo antes de contestar a William, pero no esperes a Enrique para contestar: el texto no compromete fechas ni equipo."),
    ("Omar: valoración orientativa y propuesta de llamada (WhatsApp)", "Hola Omar, ya tengo la primera valoración del equipo con los vídeos de octubre.\n\nTe cuento lo que nos dicen para que lo tengas claro desde ya. Es orientativo: todavía no hemos movido los perfiles de Gabriel y Rafael con entrenadores, así que nada está cerrado, ni confirmado ni descartado.\n\nCon lo que se ve en los vídeos, ahora mismo las opciones más realistas serían:\n\n1. Junior college (NJCAA): dos años, y después pueden pasar a una universidad de cuatro años. El coste orientativo del primer año estaría entre 15.000 y 18.000 dólares por jugador.\n\n2. NCAA División III: universidad de cuatro años. En esta división no hay becas deportivas, las ayudas son académicas, y por eso las notas cuentan mucho. El coste orientativo del primer año rondaría los 25.000 dólares por jugador.\n\nSon costes de la universidad, no de nuestro servicio. Con las notas lo podremos afinar más.\n\n¿Te parece si hablamos 20 minutos y te resuelvo todas las dudas? ¿Te viene bien el lunes o el martes? Dime la hora que mejor te encaje.\n\nJoel",
     "Versión de Joel: clara y por escrito. Si no tienes claro que el precio de David sea por jugador y año, pregúntaselo antes en una línea. Si Omar pregunta por alojamiento o por becas, contéstale en la llamada. Nunca hables de beca garantizada."),
    ("Itrupo: decir que no (Instagram)", "Hola Miguel, muchas gracias por pensar en mí. Ahora mismo no puedo aceptar colaboraciones con comisión, así que paso esta vez. ¡Mucha suerte con el proyecto!\n\nJoel",
     "Decisión tuya. Yo diría que no: es muy poco dinero y no ayuda a vender viajes."),
    ("Richard Clarke: mensaje cuando acepte en LinkedIn", "Thanks for connecting, Richard. I really enjoyed your talk, especially hearing how many clubs you've worked with around the world. It showed me you can build a life in football almost anywhere, and that stayed with me.\n\nI'm a student here in New York and I'm also building Always Up with my dad: we take youth teams to train at clubs like Atlético de Madrid and Real Sociedad. We're at the very start with content and I'd value your advice. Would you have 15 minutes in the next few weeks? I'd love to hear what you'd focus on first if you were in our position. No pitch, I promise.\n\nJoel",
     "LinkedIn, mensaje directo. Ya lleva la frase de su charla que te gustó. No le vendas nada. Si contesta, pégamelo."),
    ("Caso PR: cambios en el Anexo I antes de mandarlo (para Enrique, 9/11)", "Papá, he leído la autorización y está muy bien hecha. Antes de mandarla esta noche, cambiaría tres cosas:\n\n1. En la cláusula 10 queda sin rellenar el correo de contacto. Pon el tuyo o info@alwaysup.es.\n2. Pone \"Linkedln\" con l en vez de I.\n3. El organizador eres tú como persona, pero lo publicaremos en las cuentas de Always Up y en la mía (@Joel_alwaysup). En la cláusula 3, después de Instagram, añadiría: \"(cuentas de Always Up, de Quality Servix Premium SL, y @Joel_alwaysup)\".\n\nSi algún día queremos promocionar un vídeo con anuncios, habría que pedírselo aparte, porque no lo cubre.",
     "WhatsApp a Enrique, hoy antes de que lo mande. El punto 3 es el importante: sin él, publicar en tu cuenta o en la de Always Up no queda claro."),
    ("Caso PR: ratificación al cumplir 18 (WhatsApp al jugador, 5/1/2027)", "¡Felicidades por tus 18! Una cosa rápida: ahora que eres mayor de edad, ¿nos confirmas por escrito que sigues de acuerdo con la autorización de imagen que firmasteis en noviembre? Con un \"sí, estoy de acuerdo\" por aquí basta. ¡Un abrazo!",
     "Lo manda Enrique o Joel. Sin esta respuesta no se publica nada nuevo (cláusula 9). Guarda una captura."),
    ("Calentar el dominio 1: opinión sobre la web (familia o amigo)", "Asunto: Una opinión sobre la web\n\nHola [nombre], ¿qué tal todo?\n\nEstoy revisando la web de Always Up y me viene bien la opinión de alguien que la vea con ojos nuevos. ¿Puedes entrar un momento en alwaysup.es y decirme qué entiendes que hacemos y qué es lo primero que cambiarías? Con dos líneas me vale.\n\nUn abrazo,\nJoel Martinez\nFounder, Always Up\njoel.martinez@alwaysup.es | +1 (814) 329 1929 | alwaysup.es",
     "Desde joel.martinez@alwaysup.es, a una sola persona. Cambia [nombre]. Sin adjuntos."),
    ("Calentar el dominio 2: ¿conoces algún club? (amigo del fútbol)", "Asunto: ¿Conoces algún club o entrenador?\n\nHola [nombre], ¿cómo va la temporada?\n\nTe escribo desde el correo de Always Up porque estoy buscando clubes de fútbol base que suelan viajar con sus equipos. ¿Conoces a algún entrenador o club que lo haga, o que le pueda interesar venir a España? Si no se te ocurre nadie, dímelo también y no pasa nada.\n\nGracias y un abrazo,\nJoel Martinez\nFounder, Always Up\njoel.martinez@alwaysup.es | +1 (814) 329 1929 | alwaysup.es",
     "Desde joel.martinez@alwaysup.es, a una sola persona. Es real: si te dan un nombre, pásamelo y lo investigo."),
    ("Calentar el dominio 3: en inglés (compañero de equipo o de clase)", "Subject: Quick question about your old club\n\nHi [nombre], hope the season's going well.\n\nI'm doing a bit of research for Always Up and I had a quick question. Did your youth club ever travel abroad with the team, and do you remember who organised it? Even a one line answer would really help.\n\nThanks a lot,\nJoel Martinez\nFounder, Always Up\njoel.martinez@alwaysup.es | +1 (814) 329 1929 | alwaysup.es",
     "Mejor a alguien con Outlook o Hotmail, si puedes: es el filtro más estricto. Una sola persona por correo."),
    ("Calentar el dominio: WhatsApp a esa persona", "Te acabo de mandar un correo desde joel.martinez@alwaysup.es. ¿Me dices si te ha llegado a la bandeja o al spam? Si está en spam, márcalo como \"No es spam\" y muévelo. Y respóndeme aunque sea una línea, que eso es lo que más ayuda. Ah, ¿qué correo usas: Gmail, Outlook, iCloud? Gracias.",
     "Mándalo justo después de cada correo."),
]

BANNED = [r"—", r"–", r" - ", r"\bdelve\b", r"\bleverage\b", r"\bseamless", r"\btailored\b", r"\bjourney\b", r"\bunlock\b", r"I hope this email finds you",
          r"\bsynerg", r"\bcutting-edge\b", r"\bworld-class\b", r"\belevate\b", r"\bgame-changer\b"]


def validate(rows):
    bad = []
    for r in rows:
        if r["kind"] in ("LinkedIn conectar", "DM en redes", "Plantilla"):
            texts = [r["body"]]
        else:
            texts = [r["body"], r["subj"]]
        for tx in texts:
            for pat in BANNED:
                if re.search(pat, tx, flags=re.I):
                    bad.append((r["club"], r["kind"], "patrón no permitido: %s" % pat))
            if r["kind"] != "Plantilla" and re.search(r"\{[^}]*\}|\[[A-Za-z ]+\]", tx):
                bad.append((r["club"], r["kind"], "placeholder sin rellenar"))
        if re.search(r"^(Hi|Hello) [^\n,]+ ?(/|&|\band\b) ", r["body"], flags=re.M):
            bad.append((r["club"], r["kind"], "saludo múltiple"))
        _sinfirma = r["body"].split("Joel Martinez\nFounder")[0]  # la firma legal de EEUU no cuenta
        if r["kind"] == "Email 1" and len(_sinfirma.split()) > 160:
            bad.append((r["club"], r["kind"], "email 1 demasiado largo: %d palabras sin firma" % len(_sinfirma.split())))
        if r["kind"] == "LinkedIn conectar" and len(r["body"]) > 200 and r.get("key") != "clarke":  # límite real de la cuenta de Joel
            bad.append((r["club"], r["kind"], "nota de LinkedIn >200 caracteres"))
        if r["kind"] != "Plantilla" and r["kind"] not in ("LinkedIn conectar", "DM en redes") and "Joel Martinez\nFounder" not in r["body"]:
            bad.append((r["club"], r["kind"], "falta la firma"))
    return bad


# ---------------------------------------------------------------- calendario
def build_calendar(sends):
    """Devuelve lista de dicts: date, time (HH:MM NY o texto), sortkey, svc, task, how, where, mins."""
    C = []

    def add(d, t, sk, svc, task, how, where="", mins=10, resp=None, prio=None):
        C.append(dict(date=d, time=t, sk=sk, svc=svc, task=task, how=how, where=where, mins=mins, resp=resp, prio=prio))

    start, end = D(2026, 10, 13), D(2026, 12, 18)
    d = start
    while d <= end:
        wd = d.weekday()
        if wd < 5:
            add(d, "8:00", 480, "Todos", "Revisión diaria: bandeja, Instagram, WhatsApp",
                "1) Outlook: mira Recibidos y busca rebotes (correos del sistema que dicen 'Undeliverable' o 'permanent fatal errors'). 2) Instagram y WhatsApp: responde a todo lo que haya entrado, máximo 12 h de espera. 3) Si un club ha contestado: para su cadencia y usa 'Respuestas tipo' en la hoja Textos para copiar.",
                "Textos para copiar (final de la hoja)", 15)
        d += dt.timedelta(days=1)

    # --- envíos por fecha: se programan la víspera en Apple Mail; se confirman a las 08:00
    by_date = {}
    for s in sends:
        if s["tz"] and s["date"] >= TODAY_BUILD:
            by_date.setdefault(s["date"], []).append(s)
    for dd, items in sorted(by_date.items()):
        if dd > end:
            continue
        lines = ["• %s | %s | programar para las %s hora Nueva York (09:30 allí)" % (label(x["club"]), x["kind"], local_to_ny(x["date"], x["tz"])) for x in items]
        prev = max(dd - dt.timedelta(days=1), D(2026, 10, 14))
        if dd == VIERNES_PUENTE:
            prev = D(2026, 11, 5)
        if dd > D(2026, 10, 14):
            add(prev, "Tarde", 1200, "Team/Coach", "Programar en Apple Mail los envíos del %s %s" % (spanish_day(dd), dd.strftime("%d/%m")),
                "Para cada correo: copia Para, Asunto y Texto de la hoja 'Textos para copiar' (filtra por la fecha %s). Revisa en 30 segundos: saludo, nombre del club, firma, sin adjuntos. En Mail: flecha junto a Enviar > Enviar más tarde > fecha y hora indicadas.\n%s\nDeja el Mac enchufado y sin reposo: el 5/11 tres correos no salieron hasta abrir el ordenador. Regla: una vez programado, NO lo envíes a mano (se duplicaría). Si a las 08:00 no aparece enviado, mira primero el buzón Enviar más tarde." % (dd.strftime("%d/%m"), "\n".join(lines)),
                "Textos para copiar", 15 + 5 * len(items))
        add(dd, "8:00", 481, "Team/Coach", "Confirmar que salieron los correos de hoy y mirar rebotes",
            "Para cada correo: en Outlook, buscador > escribe el destinatario > 'All folders' (el correo puede estar en 'INBOX.Sent' o 'Sent Messages', no solo en 'Sent'); o en Mail, mira el buzón Enviados. Si aparece: marca Hecho en 'Textos para copiar'. Si NO aparece: envíalo ya a mano. Después mira Recibidos por si hay rebote ('Undeliverable' o 'permanent fatal errors'); si lo hay, anótalo y avísame.",
            "Outlook buscador / Mail Enviados", 10)
    for s in sends:
        if s["date"] < TODAY_BUILD or s["date"] > end:
            continue
        if s["kind"] == "LinkedIn conectar":
            busca = s["li_link"] if not str(s["li_link"]).startswith("Pega en el buscador") else "busca «%s» en LinkedIn > Personas" % label(s["club"])
            add(s["date"], "Libre", 700, "Team/Coach", "LinkedIn: conectar con %s (%s) y 1 o 2 decisores más del club" % (s["to"], label(s["club"])),
                "Sin nota. Perfil: %s. Si no aparece, conecta con el Director of Coaching, Technical Director o Executive Director. Apunta en la pestaña LinkedIn con quién conectas. Cuando acepten, el mensaje está en la columna F." % busca, "LinkedIn - Conexiones", 5)
        if s["kind"] == "Formulario web":
            add(s["date"], "Libre", 690, "Team/Coach", "Formulario web: %s" % label(s["club"]), "Abre %s, pega el texto de 'Textos para copiar' y envíalo. Deja tu correo. Sin follow-ups: no hay hilo." % s["to"].replace("Formulario: ", ""), "Textos para copiar", 5)
        if s["kind"] == "DM en redes":
            add(s["date"], "Libre", 710, "Team/Coach", "Opcional: DM a %s (%s)" % (s["to"], label(s["club"])),
                "Solo si el club no ha respondido a nada. " + s["how"] + " Texto: «%s»" % s["body"], "Textos para copiar", 5)
        if s["kind"] in ("Email 1", "Follow-up 1", "Follow-up 2", "Cierre"):
            who = label(s["club"])
            loc = dt.datetime(s["date"].year, s["date"].month, s["date"].day, 7, 30, tzinfo=NY).astimezone(ZoneInfo(s["tz"])).strftime("%H:%M")
            nyt = local_to_ny(s["date"], s["tz"])
            if s["date"] == HOY_A_MANO:
                add(s["date"], "Ahora", 690, "Team/Coach", "ENVIAR %s a %s" % (s["kind"].lower(), who),
                    "A mano, en cuanto abras el Excel (no lo programes). Texto en 'Textos para copiar', filtra por 04/11. Con tu Gmail en CCO. Si es follow-up, responde dentro del hilo del correo original (búscalo por destinatario).", "Textos para copiar", 5)
                continue
            add(s["date"], nyt, int(nyt[:2]) * 60 + int(nyt[3:]), "Team/Coach", "ENVIAR %s a %s" % (s["kind"].lower(), who),
                "Sale a las %s hora Nueva York (09:30 allí) si lo programaste la víspera. No hace falta hacer nada a esta hora. Si es follow-up, se envía respondiendo al correo original (búscalo por destinatario en Outlook o Mail y pulsa Responder)." % nyt,
                "Textos para copiar", 0)

    # --- tareas puntuales
    A = add
    A(D(2026, 10, 13), "Tarde", 1000, "Becas", "Omar: anotado el follow-up enviado hoy", "Nada que hacer. Si responde, pásame su mensaje. Si no, el 20/10 envías el último mensaje (ver ese día).", "Segmento C - Becas, fila Omar", 0)
    A(D(2026, 10, 13), "21:00", 1260, "Transversal", "Prueba de entregabilidad (por qué tus correos caen en spam)",
      "1) Desde joel.martinez@alwaysup.es manda a tu Gmail personal un correo con texto normal (pega el de Holbeach) y asunto normal. 2) Ábrelo en Gmail > tres puntos > Mostrar original: copia lo que ponga en SPF, DKIM y DMARC (deben decir PASS). 3) Entra en mail-tester.com, copia la dirección que te da, mándale desde alwaysup.es el mismo texto y pulsa 'Then check your score'. Pásame la nota y el resultado de SPF, DKIM y DMARC. No pegues nada más.", "Chat con Claude", 15)
    A(D(2026, 10, 14), "Libre", 650, "Transversal", "Opcional: pruebas de envío programado en Apple Mail (máx. 15 min)", "Programa un correo a ti mismo a 10 minutos con (1) Mail abierto y el Mac despierto, (2) Mail cerrado, (3) Mac en reposo. Anota cuál sale. Si ninguno funciona con el Mac apagado, no se programa: se envía a mano a las 07:30.", "Mail de Apple", 15)
    A(D(2026, 10, 14), "Libre", 640, "Team/Coach", "Comprobar si Søreide y Holbeach recibieron el correo una o dos veces", "En Outlook: buscador > 'fotball@soreideil.no' y luego 'callum@holbeachunitedacademy.com' > All folders. Cuenta cuántas copias hay y a qué hora salió cada una. Dime el resultado: si hay duplicado, no escribas nada al club (disculparse llama más la atención); solo se responde con naturalidad si ellos lo mencionan.", "Outlook buscador", 5)
    A(D(2026, 10, 14), "Libre", 655, "Transversal", "Prueba de spam con Microsoft (antes del lote del jueves)",
      "Tres de los cinco clubes del jueves y Hastings usan correo Microsoft 365, que es el filtro más estricto con dominios nuevos. Manda el correo de Whitehaven (texto normal) a una cuenta Outlook o Hotmail (la tuya, de un amigo o una gratuita que crees tú) y mira si cae en Recibidos o en Correo no deseado. Cuéntame el resultado. Si cae en spam, lo marcas 'No es spam' y repetimos mañana.", "Chat con Claude", 10)
    A(D(2026, 10, 15), "Libre", 655, "Transversal", "Calentar el dominio: 2 o 3 correos reales más a gente de confianza (ya hiciste 3)",
      "Escribe desde alwaysup.es a 2 o 3 personas más (familia, amigos, conocidos con Gmail, Outlook o iCloud) un correo normal con una pregunta, y pídeles que respondan. Si caen en spam, que lo marquen como 'No es spam'. Es la forma más rápida de mejorar la reputación de un dominio nuevo.", "", 15)
    A(D(2026, 10, 14), "12:00", 720, "Becas", "Daniel (MLS NEXT): enviar el follow-up por Instagram", "No contestó a tu mensaje del 21/09. Mi consejo: un único follow-up corto con salida fácil, y si no responde en 7 días, pasarlo a 'Frío'. Texto en 'Respuestas tipo' (Daniel). Mejor entre las 12:00 y las 14:00 de Nueva York (18:00 a 20:00 en España, cuando está libre de clase). Después apunta en el CRM la fecha de envío.", "Textos para copiar (Respuestas tipo)", 5)
    A(D(2026, 10, 15), "Libre", 640, "Becas", "Darme tu feedback sobre la ficha de Becas EEUU", "Ábrela (02-sales/assets/Always-Up-Becas-EEUU.pdf) y dime qué cambiarías. Antes de cambiar nada te digo si me parece buena idea.", "02-sales/assets", 15)
    A(D(2026, 11, 2), "Libre", 645, "Team/Coach", "Greystones: preguntar a Enrique si ya pidió el testimonio y las presentaciones", "Decidido el 19/10 con Enrique: se hace sí o sí. Nuestro contacto está de baja por paternidad, así que Enrique le escribirá en unas dos semanas. Esta semana no hay nada que hacer. Hoy solo preguntas a Enrique cómo va; si ya contestó, pásame lo que haya dicho. El texto base está en 'Textos para copiar' (Respuestas tipo).", "Textos para copiar (Respuestas tipo)", 5)
    A(D(2026, 10, 16), "Libre", 640, "Todos", "Revisión semanal 1: qué ha pasado esta semana", "Mira la hoja Hoy y anota respuestas, rebotes y llamadas. Pásame un resumen de tres líneas: yo ajusto el plan.", "Hoy", 20)
    rr = [(D(2026, 11, 4), 45, "Definir la estrategia y los pilares de contenido con la sesión de agentes y decidir qué se publica primero. Objetivo: plan v1 listo el 7/11."),
          (D(2026, 11, 7), 60, "Cerrar el plan v1 y montar el calendario de contenido de las 2 primeras semanas."), (D(2026, 11, 11), 30, "Preparar o programar las publicaciones de la semana."),
          (D(2026, 11, 14), 60, "Grabar o editar el contenido de la semana siguiente."), (D(2026, 11, 18), 30, "Preparar o programar las publicaciones."),
          (D(2026, 11, 21), 60, "Grabar o editar contenido y revisar métricas de las 2 primeras semanas."), (D(2026, 11, 25), 30, "Preparar o programar las publicaciones."),
          (D(2026, 11, 28), 60, "Grabar o editar contenido."), (D(2026, 12, 2), 30, "Preparar o programar las publicaciones."),
          (D(2026, 12, 5), 60, "Grabar o editar contenido y revisar métricas."), (D(2026, 12, 9), 30, "Preparar o programar las publicaciones."),
          (D(2026, 12, 12), 60, "Grabar o editar contenido."), (D(2026, 12, 16), 30, "Preparar el contenido de Navidad.")]
    for dd, mins, txt in rr:
        A(dd, "Libre", 600, "Instagram", "Bloque de redes sociales (%d min)" % mins, txt + " La meta sigue siendo 10.000 seguidores a fin de año; partimos de 2.150. Mide cada semana seguidores nuevos y mensajes de familias o clubes.", "Chat con Claude / sesión de agentes", mins)
    for dd in (D(2026, 10, 19), D(2026, 10, 26), D(2026, 11, 2), D(2026, 11, 9), D(2026, 11, 16), D(2026, 11, 23), D(2026, 11, 30), D(2026, 12, 7), D(2026, 12, 14)):
        A(dd, "Libre", 500, "Team/Coach", "Pedirme: «investiga 10 clubes más» (Europa, EEUU o los dos) para la siguiente tanda", "Escríbeme esa frase. Yo verifico decisor y email en la web del club y te dejo los correos listos en esta hoja antes del jueves.", "Chat con Claude", 5)
        A(dd, "Libre", 520, "Becas", "Revisar leads de becas con acción vencida", "Pestaña Segmento C - Becas: ordena por 'Próxima acción'. Contesta o actualiza todo lo atrasado. Aplica las 4 preguntas de cualificación.", "Segmento C - Becas", 20)
    A(D(2026, 10, 19), "Libre", 800, "Team/Coach", "LinkedIn: 10 minutos de actividad", "Acepta conexiones, comenta tres publicaciones de entrenadores o clubes con algo de valor (no publicidad). Eso hace que te vean antes de que llegue el email.", "", 10)
    A(D(2026, 10, 20), "Libre", 650, "Becas", "Omar: último mensaje corto si sigue sin contestar", "«Hola Omar, no quiero atosigarte. Si en este momento no es prioridad, no pasa nada, lo dejamos aquí y lo retomamos cuando te venga bien. Si quieres seguir, mándame lo que tengas del vídeo y empezamos.» Después pásalo a 'Frío' en el CRM.", "Segmento C - Becas", 5)
    A(D(2026, 10, 22), "Libre", 640, "Team/Coach", "Preguntar a Atlético y Real Sociedad por las fechas reales de Semana Santa y verano 2027", "Necesitamos saber qué semanas hay disponibles y hasta cuándo se pueden reservar. Con eso tendremos urgencia real y honesta para los follow-ups (hoy no la tenemos). Puede hacerlo Enrique.", "", 20)
    A(D(2026, 10, 23), "Libre", 640, "Todos", "Sesión con Enrique: Team Experience, International Program y opciones de Bélgica", "Añadido el 5/11: International Program: precio y comisión por cerrar, si se hace con un club asociado y si seguimos con la Real Sociedad (Enrique: no se fía mucho). Ya decidido el 16/10: Campus Internacional (firma Always Up con el Atlético, precio fijo, sin adelantar dinero, seguros del Atlético). Pendiente de hablar: (1) Team Experience: anticipo para reservar fechas (sugiero 20 a 30 %) y condiciones de cancelación por escrito, más contrato y seguros con menores; (2) International Program: precio por jugador y nuestra comisión; (3) Bélgica: qué opciones ha propuesto el contacto y si pedimos a la Real Sociedad una propuesta más flexible; (4) si se confirmó la tecnificación en Zubieta del 22 al 28 de noviembre. Detalle en 00-company/decisiones-pendientes-enrique.md.", "plan-outreach-30-dias.md sección 7", 45)
    A(D(2026, 10, 23), "Libre", 650, "International Program", "Cerrar el precio y la comisión del International Program con Enrique", "Es lo único que falta para poder preparar una ficha y hablar con SADE: precio por jugador y qué cobra Always Up. Ya sabemos: mínimo 9 o 10 jugadores, se reserva antes de la temporada y Always Up cobra y luego paga a la Real Sociedad.", "", 10)
    A(D(2026, 10, 24), "Libre", 600, "GEE / Fichas", "Revisar las nuevas fichas (GEE, Campus Internacional, International Program)", "Las preparo yo tras tu feedback de la ficha de Becas. Tú revisas y me dices qué cambiar.", "02-sales/assets", 30)
    A(D(2026, 10, 26), "Libre", 640, "Campus Internacional", "Campus Internacional: contarme las opciones que proponga el contacto de Bélgica", "Cuando las tengas, dímelas y vemos si salen las cuentas. No hacemos outreach frío ni ficha de este servicio hasta entonces.", "Oportunidades y notas", 15)
    A(D(2026, 10, 27), "Libre", 640, "Team/Coach", "Enviar la tanda 3 de emails (los textos los tengo listos tras tu petición del 19/10)", "Aparecerán en la hoja Textos para copiar con su hora de programación.", "Textos para copiar", 20)
    A(D(2026, 10, 28), "Libre", 640, "Becas", "Piloto: 5 mensajes a entrenadores de club o instituto que tengan jugadores de 15 a 18 años", "Yo investigo la lista y los textos (se entregan el 26/10). La idea: un entrenador que recomienda la ficha de Becas trae varias familias a la vez. Los textos nunca nombran al partner ni prometen becas.", "Textos para copiar", 25)
    A(D(2026, 11, 3), "Libre", 640, "Team/Coach", "Enviar la tanda 4 de emails", "Mismo proceso. Los textos estarán en la hoja tras tu petición del 26/10.", "Textos para copiar", 20)
    A(D(2026, 11, 6), "Libre", 640, "Todos", "Revisión semanal 4: qué asunto y qué mensaje funcionan mejor", "Con ya 20 o 30 emails enviados se puede empezar a comparar. Pásame respuestas por email para ajustar.", "Hoy", 20)
    A(D(2026, 11, 9), "Libre", 640, "Todos", "Revisión del mes con Claude (45 min)", "Resultados, qué cambiamos, qué dejamos y plan del segundo mes. Comprobamos si llegamos a la primera venta real. Valoramos también la automatización del envío (objetivo de Joel: cientos de correos a la semana): Google Workspace, herramienta de envíos con calentamiento y qué se puede delegar.", "Chat con Claude", 45)
    for dd in (D(2026, 10, 16), D(2026, 10, 23), D(2026, 10, 30), D(2026, 11, 6), D(2026, 11, 13), D(2026, 11, 20), D(2026, 11, 27), D(2026, 12, 4), D(2026, 12, 11), D(2026, 12, 18)):
        A(dd, "Libre", 990, "Todos", "Actualizar el CRM con lo que ha pasado esta semana", "Estado y fecha de último contacto de cada club o lead. Así la hoja Hoy cuenta bien.", "Segmento A, B, C", 15)
    # --- replanificación del 2/11/2026: lo que sigue pendiente se mueve; lo que ya no aplica se quita
    drop = ("Revisar las nuevas fichas", "Enviar la tanda 3", "Enviar la tanda 4", "Greystones: preguntar a Enrique", "Pasarme la dirección postal", "Revisión semanal 4")
    drop += ("Revisar leads de becas", "Pedirme: «investiga 10 clubes más»")  # desde el 4/11 los lleva Claude en la revisión semanal
    C[:] = [x for x in C if not x["task"].startswith(drop)]
    mover = {"Calentar el dominio": D(2026, 11, 4), "Sesión con Enrique": D(2026, 11, 6), "Cerrar el precio": D(2026, 11, 6), "Preguntar a Atlético y Real Sociedad": D(2026, 11, 6),
             "Campus Internacional: contarme": D(2026, 11, 6), "Piloto: 5 mensajes": D(2026, 11, 18), "Revisión del mes con Claude": D(2026, 11, 16)}
    for x in C:
        for k, v in mover.items():
            if x["task"].startswith(k) and x["date"] < v:
                x["date"] = v
        if x["task"].startswith("Calentar el dominio"):
            x["task"] = "Calentar el dominio: 2 o 3 correos reales a amigos y familia"
            x["how"] = "Los textos están en 'Textos para copiar', al final (Calentar el dominio 1, 2 y 3, y el WhatsApp que va con ellos). Uno por persona, desde alwaysup.es. Apunta quién lo recibió en bandeja o en spam y qué proveedor usa, y cuéntamelo."
            x["where"] = "Textos para copiar (Respuestas tipo)"
    add(D(2026, 11, 4), "Libre", 500, "Team/Coach", "URGENTE: pasarme la dirección postal fiscal de Quality Servix Premium SL", "Es el domicilio social de la empresa: sale en las facturas o en el Registro Mercantil; si no, pregúntaselo a Enrique o a la gestoría. La ley de EEUU la exige en cada email comercial. Sin ella no se generan los correos a EEUU, que empiezan el 10/11.", "Chat con Claude", 5)
    add(D(2026, 11, 4), "Libre", 510, "Team/Coach", "Decirme si Gonzalo Lamas ya tiene la propuesta y si salió algo desde el 20/10", "El Excel no muestra ningún envío desde el 15/10, así que lo he replanificado como si nada hubiera salido. Si algo sí salió, dímelo para no duplicar. Y si la propuesta a Gonzalo sigue sin enviar, es lo primero de esta semana.", "Chat con Claude", 5)
    add(D(2026, 11, 3), "Libre", 640, "Team/Coach", "Greystones: mandar el WhatsApp a Patrick", "Enrique ya le avisó. Antes, confirma con Enrique quién dijo la frase del título de liga. Texto en 'Respuestas tipo' (Greystones 1). Si contesta, me pasas lo que diga y te doy el mensaje 2.", "Textos para copiar (Respuestas tipo)", 10)
    add(D(2026, 11, 6), "Libre", 630, "Team/Coach", "Richard Clarke: mandarle el mensaje; mirar si Patrick contestó", "Richard aceptó el 4/11. Mándale el mensaje de 'Respuestas tipo', añadiendo algo concreto de su charla (si me dices qué te llamó la atención, te lo dejo escrito). Patrick: si aprobó el texto, 'Greystones 3' y pégame lo que dijo. Si aún no contesta, no insistas: acaba de ser padre.", "Textos para copiar (Respuestas tipo)", 5)
    for dd in (D(2026, 11, 6), D(2026, 11, 13), D(2026, 11, 20), D(2026, 11, 27), D(2026, 12, 4), D(2026, 12, 11), D(2026, 12, 18)):
        add(dd, "Libre", 640, "Todos", "Revisión semanal: cuéntame respuestas, rebotes y llamadas", "Tres líneas por el chat bastan. Pega también cualquier mensaje de becas que te haya llegado por Instagram o WhatsApp. Con eso actualizo el Excel y preparo las respuestas, los seguimientos y 10 clubes más.", "Chat con Claude", 10)
    add(D(2026, 11, 4), "Ahora", 20, "Team/Coach", "Patrick: contestarle con el borrador del testimonio", "WhatsApp. Texto listo: copia y pega. Lee no se nombra. Cuando conteste, pégame lo que diga.", "Textos para copiar (Respuestas tipo): Greystones 2", 3)
    add(D(2026, 11, 4), "Ahora", 21, "Becas", "Omar: contestarle y pedir notas e inglés", "WhatsApp. Texto listo. Sin prometer beca ni división.", "Textos para copiar (Respuestas tipo): Omar", 3)
    add(D(2026, 11, 4), "Ahora", 22, "Becas", "David: pasarle los vídeos de los gemelos para la valoración", "Por donde hables con David. Texto listo, con los enlaces. Cuando conteste, pégamelo.", "Textos para copiar (Respuestas tipo): David", 3)
    add(D(2026, 11, 5), "8:00", 482, "Team/Coach", "Mirar que salieron los correos de hoy", "Salieron 9: Porte, Søreide, Ballymun, Ross, Whitehaven, Hastings, Home Farm, Dan Lester y Virtu. St Kevin's no salió: pasa al viernes. Mira los rebotes y cuéntame.", "Mail Enviados", 10)
    add(D(2026, 11, 5), "Ahora", 20, "Team/Coach", "Home Farm: contestar en el mismo hilo y adjuntar la ficha", "Primera respuesta de un club. Texto listo y adjunta Always-Up-Team-Experience.pdf. Pégame lo que digan.", "Textos para copiar (Respuestas tipo): Home Farm", 3)
    add(D(2026, 11, 5), "Ahora", 21, "Becas", "Omar: pedirle las notas", "WhatsApp. Texto listo.", "Textos para copiar (Respuestas tipo): Omar", 2)
    add(D(2026, 11, 5), "Ahora", 22, "Becas", "David: pasarle los datos de los gemelos", "Texto listo.", "Textos para copiar (Respuestas tipo): David", 2)
    add(D(2026, 11, 5), "Ahora", 23, "International Program", "William (Francia, 19 años): contestar hoy por correo", "Texto acordado con Enrique: agradecer, lo confirmado y pedir la llamada. Sin precio.", "Textos para copiar (Respuestas tipo): William", 3)
    add(D(2026, 11, 6), "Libre", 615, "International Program", "Web realsociedadirp.com: corregir lo que no podemos cumplir", "Decidirlo con Enrique en la sesión. La web promete integración con un equipo de la Real Sociedad, partidos de liga y programa de 1 mes todo el año. Enrique dice que no hay programas individuales y que no hay incorporaciones antes de 2027/28. Propuesta: poner 'Próxima convocatoria: temporada 2027/28' y 'entrenamientos en Zubieta con entrenadores de la Real Sociedad, compitiendo con un club asociado'. Yo te preparo los textos.", "Chat con Claude", 15)
    add(D(2026, 11, 5), "Ahora", 24, "International Program", "Enrique: mandarle las 5 preguntas sobre el programa", "WhatsApp. Sin esas respuestas no podemos cerrar ni fechas ni condiciones con William.", "Textos para copiar (Respuestas tipo): Enrique", 2)
    add(D(2026, 11, 5), "Libre", 620, "Instagram", "Itrupo: decidir y contestar", "Decisión tuya. Yo diría que no: es muy poco dinero y no ayuda a vender viajes. Texto listo.", "Textos para copiar (Respuestas tipo): Itrupo", 1)
    add(D(2026, 11, 19), "Libre", 620, "Team/Coach", "Home Farm: preguntar qué dijeron los entrenadores", "Solo si no han contestado desde el 5/11. Un mensaje corto en el mismo hilo: «Hi, did the coaches get a chance to look at it? Happy to answer any questions.»", "Aquí mismo", 2)
    add(D(2026, 11, 6), "Libre", 620, "Becas", "Becas: un último mensaje a 5 leads de verano", "Instagram. Un mensaje a cada uno: Pavel Gomez, Francisco Ferreira, Gonzalo Caro, Tania Coeto y Anita. Si sabes que alguno no es cliente, sáltalo. Omar ha vuelto tras 5 semanas en silencio, y esto cuesta 10 minutos. Solo un intento. Pégame lo que contesten.", "Textos para copiar (Respuestas tipo): Becas", 10)
    add(D(2026, 11, 9), "10:00", 480, "Team/Coach", "Gonzalo Lamas: escribirle para retomar", "WhatsApp, 10:00 de Nueva York (12:00 en Buenos Aires). Ya habrá vuelto de Barcelona. Texto listo. Si acepta la llamada, avísame y repasamos el guion.", "Textos para copiar (Respuestas tipo): Gonzalo Lamas", 3)
    add(D(2026, 11, 5), "Ahora", 25, "Becas", "David: contestarle sobre la valoración", "", "", 2)
    add(D(2026, 11, 5), "Ahora", 26, "Becas", "Omar: mandarle la valoración orientativa y proponer llamada", "WhatsApp. Texto listo. Cuando conteste con día y hora, avísame y te preparo un guion corto para la llamada.", "Textos para copiar (Respuestas tipo): Omar", 3)
    add(D(2026, 11, 5), "Ahora", 27, "Becas", "Omar: fijar la hora de la llamada del martes", "WhatsApp: «Perfecto Omar. ¿Te viene bien el martes a las 4 o a las 5 de la tarde, hora de Monterrey? Te llamo por WhatsApp a este número.» Son las 17:00 o 18:00 de Nueva York: comprueba antes que estás libre.", "Aquí mismo", 2)
    add(D(2026, 11, 9), "Libre", 620, "Becas", "Preparar la llamada con Omar: pregunta a David y guion", "Pregunta a David en una línea: «¿Esos precios son por jugador y año, y con alojamiento?». Lee el guion (10 minutos).", "02-sales/guion-llamada-omar.md", 15)
    add(D(2026, 11, 10), "Tarde", 1100, "Becas", "LLAMADA con Omar (WhatsApp)", "A la hora que fijasteis (Monterrey va 1 hora por detrás de Nueva York). Sigue el guion. Después, pégame en el chat lo que se habló.", "02-sales/guion-llamada-omar.md", 25)
    add(D(2026, 11, 16), "Libre", 620, "Team/Coach", "Patrick: si no ha contestado al borrador, recordárselo una vez", "«Hi Patrick, no rush at all, just checking you saw the draft. Change whatever you like.» Solo si sigue sin contestar. Si ya aprobó, no hace falta nada.", "Aquí mismo", 2)
    # --- lo del viernes 6 y el sábado 7/11 que Joel deja para el lunes 9/11
    for x in C:
        if x["date"] in (D(2026, 11, 6), D(2026, 11, 7)) and not x["task"].startswith(("ENVIAR", "Revisión diaria", "Confirmar que salieron", "Bloque de redes")):
            x["date"] = D(2026, 11, 9)
    # --- llamada con Enrique del 9/11: sustituye a las tareas sueltas para él que quedaron del viernes
    C[:] = [x for x in C if not (x["date"] == D(2026, 11, 9) and x["task"].startswith(("Sesión con Enrique", "Preguntar a Atlético y Real Sociedad", "Campus Internacional: contarme", "Cerrar el precio y la comisión del International", "Web realsociedadirp.com", "Revisión semanal", "Actualizar el CRM")))]
    add(D(2026, 11, 9), "Libre", 590, "Todos", "LLAMADA con Enrique (jugador de Puerto Rico, Gonzalo, International Program, Team Experience)", "Sigue el guion y apunta las respuestas. Después, mándale por WhatsApp su lista de la semana con el chico (está en el guion) y pásame a mí lo que hayáis decidido.", "00-company/llamada-enrique-2026-11-09.md", 50)
    # --- caso del jugador de Puerto Rico (plan en 04-marketing/caso-jugador-puerto-rico-nov-2026.md)
    PR = "04-marketing/caso-jugador-puerto-rico-nov-2026.md"
    add(D(2026, 11, 9), "Libre", 600, "Instagram", "Caso PR: crear la carpeta de Drive «2026-11 Puerto Rico» y compartirla", "Con Naiara y con Enrique, con permiso para subir archivos. Nombres de archivo: fecha_lugar_tipo (20261110_entreno_clip01). Nada de este material va al repo.", PR, 5)


    add(D(2026, 11, 9), "Noche", 1300, "Instagram", "Caso PR: revisar lo que Naiara suba del Metropolitano y contármelo", "¿Está el momento de entrar a la grada? ¿Las preguntas se oyen bien? Dime qué hay y qué falta.", "Carpeta de Drive", 10)
    add(D(2026, 11, 10), "Libre", 603, "Instagram", "Caso PR: pasar a Naiara (o a Enrique) la lista del entrenamiento para el día que grabe", "La lista está en el documento del caso (apartado B). Solo si el club ha dado permiso.", PR, 3)
    add(D(2026, 11, 13), "Libre", 600, "Instagram", "Caso PR: confirmar quién hace la entrevista final y cuándo", "El último día del jugador (confírmalo en la llamada del lunes). Pasa la guía a Naiara o a Enrique, y que tengan la camiseta preparada.", "04-marketing/caso-pr-entrevista-final-y-familia.md", 5)
    add(D(2026, 11, 15), "Libre", 600, "Instagram", "Caso PR: entrevista final, fotos y mensaje a la madre", "Entrevista de 10 a 15 minutos siguiendo la guía, frases cortas a cámara y fotos (con la camiseta y con Enrique). Ese día Enrique manda a la madre el mensaje del vídeo, la autorización y las fotos de pequeño.", "04-marketing/caso-pr-entrevista-final-y-familia.md", 30)
    add(D(2026, 11, 16), "Libre", 600, "Instagram", "Caso PR: pasarme el inventario del material", "Dime en el chat qué hay: cuántos clips de cada momento, si están el diario, la entrevista y el vídeo de los padres, y qué ha salido bien o mal. Yo elijo los clips de cada pieza y escribo los textos.", "Chat con Claude", 10)
    add(D(2026, 11, 18), "Libre", 610, "Instagram", "Caso PR: montar el reel 1 (Del showcase al Metropolitano)", "En CapCut, de 15 a 25 segundos, vertical y con subtítulos. Guárdalo como borrador: no se publica hasta tener la autorización.", PR, 45)
    add(D(2026, 11, 25), "Libre", 610, "Instagram", "Caso PR: montar el reel 2 (una semana entrenando en España) y el carrusel", "Mismo proceso. Los textos te los dejo yo.", PR, 60)
    add(D(2026, 12, 2), "Libre", 610, "Instagram", "Caso PR: montar el testimonio (jugador y padres)", "De 30 a 60 segundos. Es la pieza más valiosa: cuida el audio y los subtítulos.", PR, 45)
    add(D(2026, 12, 9), "Libre", 610, "Instagram", "Caso PR: grabarte a cámara contando el caso", "De 45 a 60 segundos. Te dejo el guion antes. Sin prometer nada.", PR, 30)
    add(D(2026, 12, 16), "Libre", 610, "Instagram", "Caso PR: confirmar con Enrique la autorización firmada", "Cumple 18 a finales de diciembre. Sin firma no se publica. Pregunta también cómo acabaron las pruebas, para el vídeo de qué pasó después.", "", 5)
    for dd, txt in ((D(2027, 1, 7), "Publicar el reel 1, las historias del diario y la destacada «Casos reales»"), (D(2027, 1, 14), "Publicar el reel 2 y el carrusel"),
                    (D(2027, 1, 21), "Publicar tu vídeo a cámara y el post de LinkedIn"), (D(2027, 1, 28), "Publicar el testimonio y la página del caso en la web")):
        add(dd, "Libre", 610, "Instagram", "Caso PR: " + txt, "Solo si la autorización está firmada. Publicación conjunta entre @Joel_alwaysup y Always Up. Cierre: «Si quieres vivir algo así, escríbeme ESPAÑA». Pégame los mensajes que lleguen.", PR, 20)
    # --- 9/11 (tarde): lo que cambia tras la llamada con Enrique
    C[:] = [x for x in C if not x["task"].startswith("Caso PR: pasar a Naiara (o a Enrique) la lista")]
    for x in C:
        if x["task"].startswith("Bloque de redes sociales") and x["date"] in (D(2026, 11, 11), D(2026, 11, 14)):
            x["task"] = "Redes: avanzar tu plan de agentes de redes sociales (%d min)" % x["mins"]
            x["how"] = "Lo construyes tú esta semana. Cuando tengas la v1, pásamela y la reviso con dos números en mente: seguidores (de 2.150 hacia 10.000) y mensajes de familias o clubes, que es lo que acaba en ventas. El caso del jugador de Puerto Rico es el primer contenido fuerte: publicación desde el 7/1."
        if x["task"].startswith("Caso PR: confirmar quién hace la entrevista final"):
            x["task"] = "Caso PR: confirmar la fecha de la entrevista final y mandar a Enrique el mensaje para la madre"
            x["how"] = "La estancia en el Real Unión es del 10 al 22/11. Con el planning, fija el día (el último o el último fin de semana, por si puede ir Naiara). Manda a Enrique el Mensaje 3 (para la madre): él decide si lo envía ya o el 22/11."
            x["where"] = "04-marketing/caso-pr-entrevista-final-y-familia.md (Mensaje 3)"
        if x["task"].startswith("Caso PR: entrevista final, fotos"):
            x["date"] = D(2026, 11, 21)
            x["task"] = "Caso PR: entrevista final y fotos (fecha provisional)"
            x["how"] = "Enrique, o Naiara si puede ir ese fin de semana. Sigue el Mensaje 2: de 10 a 15 minutos, frases cortas a cámara y tres fotos (con la camiseta, con Enrique, con la bolsa o las botas). Todo a la carpeta de Drive."
        if x["task"].startswith("Caso PR: pasarme el inventario"):
            x["date"] = D(2026, 11, 23)
            x["how"] = "Dime en el chat qué hay: clips del Metropolitano y del entrenamiento, la entrevista, el vídeo de los padres y las fotos, y qué ha salido bien o mal. Yo elijo los clips de cada pieza y escribo los textos."
        if x["task"].startswith("Caso PR: confirmar con Enrique la autorización firmada"):
            x["task"] = "Caso PR: comprobar el Anexo I firmado y cómo acabó la prueba"
            x["how"] = "Que esté firmado por padre, madre y jugador, con una copia en Drive (no en el repo). Pregunta cómo acabó la prueba: el resultado no se publica sin permiso escrito de los padres (cláusula 5e). Cumple 18 el 5/1/2027."
        if x["task"].startswith("Caso PR: Publicar"):
            x["how"] = "Antes: (1) desde el 5/1, ratificación por escrito del jugador (cláusula 9); (2) manda la pieza a los padres y al jugador por WhatsApp y espera el visto bueno (cláusula 7). Publicación conjunta entre @Joel_alwaysup y Always Up. Cierre: «Si quieres vivir algo así, escríbeme ESPAÑA». Pégame los mensajes que lleguen."
    add(D(2026, 11, 9), "Ahora", 30, "Instagram", "Caso PR: mandar a Enrique los cambios del Anexo I (antes de que lo mande esta noche)", "WhatsApp. Tres cambios: correo de contacto sin rellenar, «Linkedln» y que la autorización cubra las cuentas de Always Up y @Joel_alwaysup.", "Textos para copiar (Respuestas tipo): Anexo I", 3)
    add(D(2026, 11, 9), "Ahora", 31, "Instagram", "Caso PR: mandar a Enrique los mensajes 1 y 2 (qué grabar y la entrevista final)", "WhatsApp, copia y pega los dos bloques. El mensaje a la madre (Mensaje 3) va el viernes 13/11.", "04-marketing/caso-pr-entrevista-final-y-familia.md", 3)
    add(D(2026, 11, 10), "Noche", 1100, "Becas", "Omar: mensaje después de la llamada", "WhatsApp. Texto listo. Deciden en diciembre, cuando los gemelos acaben el semestre.", "Textos para copiar (Respuestas tipo): Omar después de la llamada", 2)
    add(D(2026, 12, 1), "Libre", 640, "Becas", "Omar: contacto de principios de diciembre", "WhatsApp. Texto listo. Objetivo: fijar la llamada de decisión cuando acaben el semestre.", "Textos para copiar (Respuestas tipo): Omar 1/12", 3)
    add(D(2026, 11, 11), "Libre", 640, "Becas", "Pavel: decidir el precio que le ofreces el jueves", "Le preocupa el coste. Recomendación: pago en dos partes en vez de uno único. Dímelo y lo dejo en el guion.", "02-sales/guion-llamada-pavel.md", 5)
    add(D(2026, 11, 10), "Noche", 1290, "Todos", "Enrique: cómo fue Donosti (planning del club, grabar y nombrar, Iñigo y los servicios)", "Pregúntale y pégame lo que diga: (1) el planning del 10 al 22/11; (2) si se puede grabar y nombrar al club; (3) qué cerró con Iñigo de cada servicio. Para las pruebas pagadas necesito tres datos: precio, duración y qué incluye. Con eso te hago la ficha.", "Chat con Claude", 10)
    add(D(2026, 11, 12), "Noche", 1290, "Team/Coach", "Enrique: qué salió del Deportivo y de Daniel Aceval", "Pregúntale qué ofrecen, en qué condiciones y si hay algo que podamos vender ya. El Deportivo está en negociación desde agosto: lo que buscamos es un acuerdo concreto. Pégame lo que diga.", "Chat con Claude", 10)
    add(D(2026, 11, 16), "Libre", 621, "Team/Coach", "Greystones 2027: decidir con Enrique cómo y cuándo se les pregunta", "Es el único cliente que ha repetido y no tiene nada para 2027. Propuesta: cuando Patrick apruebe el testimonio, Enrique (que tiene la relación) le pregunta qué planes tienen para Semana Santa o verano 2027.", "", 5)
    add(D(2027, 1, 5), "Libre", 600, "Instagram", "Caso PR: pedir al jugador la ratificación por escrito (cumple 18 hoy)", "Sin su respuesta no se publica nada nuevo (cláusula 9). Guarda una captura en Drive.", "Textos para copiar (Respuestas tipo): ratificación", 3)
    # --- 9/11 (noche): respuestas de becas y documento de reuniones de Enrique
    C[:] = [x for x in C if not x["task"].startswith("Enrique: qué salió del Deportivo")]
    add(D(2026, 11, 9), "Ahora", 32, "Todos", "Enrique: mandarle lo que añadimos a su documento de reuniones", "WhatsApp o correo. Texto listo. Incluye lo de los 60 niños cuando me cuentes qué es.", "00-company/reuniones-enrique-semana-2026-11-09.md", 3)
    add(D(2026, 11, 9), "Ahora", 33, "Becas", "Pavel: proponerle día y hora para la llamada", "Instagram. Texto listo. Cuando confirme, dímelo y lo pongo en el calendario.", "Textos para copiar (Respuestas tipo): Pavel", 2)
    add(D(2026, 11, 9), "Ahora", 34, "Becas", "Tania y Gonzalo Caro: cerrar con un mensaje corto", "Instagram. Textos listos. Busca también en tus mensajes de verano el hilo del Gonzalo de verdad.", "Textos para copiar (Respuestas tipo)", 3)
    add(D(2026, 11, 12), "Tarde", 1140, "Becas", "LLAMADA con Pavel (jueves a las 7 de la tarde)", "Quiere JUCO o NAIA, sobre todo en Florida, y los agentes le parecen caros: lleva el precio decidido. Sus padres no estarán: al final, cierra una llamada corta con ellos la semana que viene. Sigue el guion. Después pégame lo que se habló.", "02-sales/guion-llamada-pavel.md", 20)
    add(D(2026, 11, 13), "Noche", 1290, "Todos", "Enrique: resultado de las reuniones (David, Iñigo, Daniel Aceval y el Deportivo)", "Pídele lo que salió de cada una: precio, siguiente paso, quién y fecha. Para las pruebas pagadas necesito precio, duración y qué incluye. Si conoce a Luis Gendive (Arlington Soccer Club), que nos presente. Pégame lo que diga.", "00-company/reuniones-enrique-semana-2026-11-09.md", 15)
    # --- 9/11 (noche): respuesta de Enrique, formularios que no existen y material de Naiara
    add(D(2026, 11, 10), "Noche", 1291, "Todos", "Enrique: hablar del precio del showcase para SADE y la referencia de precio de las pruebas", "Esta noche, en la misma conversación de Donosti (no por separado). Si quieres, usa el texto que te dejé el 10/11. Lo que necesitamos de él: la tarifa del club por entrenador y día.", "02-sales/precio-showcase-sade.md y 02-sales/referencia-precio-pruebas.md", 3)
    # --- 9/11 (noche): plan de contenido completo del caso (04-marketing/caso-pr-plan-contenido.md)
    C[:] = [x for x in C if not (x["task"].startswith("Caso PR: montar ") or x["task"].startswith("Caso PR: grabarte a cámara") or x["task"].startswith("Caso PR: Publicar"))]
    PLAN = "04-marketing/caso-pr-plan-contenido.md"
    for dd, tk, hw, mm in (
        (D(2026, 11, 18), "Caso PR: montar P1, el reel principal (Del showcase al Metropolitano)", "En CapCut, 9:16, con los clips 01 a 10 y la foto 15 en el orden del plan (apartado 3). Sube el borrador a la carpeta «Borradores» de Drive y dime «subido»: te lo reviso.", 45),
        (D(2026, 11, 25), "Caso PR: montar P2 (la estrella) y P3 (POV: tu primer partido en España)", "Los dos son cortos (10 a 12 s). Clips y textos en el plan. Borradores a Drive.", 45),
        (D(2026, 12, 2), "Caso PR: montar P4 (carrusel del Metropolitano) y P5 (semana de entrenamiento)", "P4: 7 imágenes en 4:5 con las fotos 15, 22, 21, 23, 17 y 19. P5: con los clips que yo elija del entrenamiento (inventario del 23/11).", 60),
        (D(2026, 12, 9), "Caso PR: montar P7 (testimonio del jugador) y P8 (los padres)", "De 30 a 45 s cada uno, con subtítulos. Yo te marco las respuestas que van. Cuida el audio.", 60),
        (D(2026, 12, 12), "Caso PR: grabarte a cámara (P9) con el guion", "45 a 60 s, luz de ventana, móvil a la altura de los ojos. El guion te lo dejo antes en el chat. Sin prometer nada.", 30),
        (D(2026, 12, 16), "Caso PR: mandar todas las piezas a los padres para su visto bueno (cláusula 7)", "Por WhatsApp, vía Enrique o directamente. Que respondan por escrito. Si piden quitar algo, se quita. Guarda las respuestas en Drive.", 10),
        (D(2026, 12, 19), "Caso PR: montar P6 (carrusel «Cómo es una prueba en un club español»)", "Con los textos que te dejo antes y fotos del entrenamiento. 6 imágenes en 4:5.", 45),
        (D(2026, 12, 30), "Redes: preparar el perfil para la vuelta (biografía, destacadas y portadas)", "Biografía con «Escríbeme ESPAÑA», destacadas «Casos reales», «Cómo funciona» y «Servicios», y portadas de los reels a juego. Te dejo los textos antes.", 30),
    ):
        add(dd, "Libre", 610, "Instagram", tk, hw, PLAN, mm)
    for dd, tk in ((D(2027, 1, 7), "P1 (reel principal), historias y destacada «Casos reales»"), (D(2027, 1, 10), "P2 (la estrella)"), (D(2027, 1, 14), "P4 (carrusel del Metropolitano)"),
                   (D(2027, 1, 17), "P3 (POV)"), (D(2027, 1, 21), "P5 (entrenamiento) y el post de LinkedIn"), (D(2027, 1, 24), "P9 (tú a cámara)"),
                   (D(2027, 1, 28), "P7 (testimonio) y la página de la web"), (D(2027, 1, 31), "P8 (los padres)")):
        add(dd, "Libre", 610, "Instagram", "Caso PR: publicar " + tk, "Solo con el visto bueno de los padres a esa pieza y, desde el 5/1, la ratificación del jugador. Publicación conjunta entre @Joel_alwaysup y Always Up. 3 o 4 historias el mismo día. Pégame los mensajes que lleguen con «ESPAÑA».", PLAN, 20)
    add(D(2026, 11, 10), "Libre", 650, "Instagram", "Caso PR: descargar la carpeta del Metropolitano a Descargas para que Claude revise los vídeos", "En Drive, abre la carpeta «2026-11 Puerto Rico», selecciona todo (Cmd+A), clic derecho y Descargar. Llega un .zip a Descargas: dime «descargado» y reviso los 25 vídeos enteros (duración, sonido y qué pasa en cada uno). Los 23 mejores ya están renombrados (01_ a 23_).", "Drive y chat con Claude", 3)
    add(D(2026, 11, 10), "Libre", 700, "Team/Coach", "LinkedIn: conectar con Rob Mannino (NY Empire FC, Club President)", "El formulario de su web es para eventos y no deja escribir mensaje, así que cambiamos de canal. Busca «Rob Mannino NY Empire» y comprueba que el perfil dice NY Empire. Nota (182 caracteres): «Hi Rob, I'm Joel, I run Always Up here in New York. We take youth teams to train at Atlético de Madrid and Real Sociedad. I saw ISX takes teams abroad and would love to connect. Joel». Ojo: sus juveniles (ISX) ya van a Brasil en 2027; lo nuestro sería para otro equipo o para 2028.", "LinkedIn", 5)
    add(D(2026, 11, 11), "Libre", 615, "International Program", "Web realsociedadirp.com: mandar los cambios a quien la lleve", "Acordado con Enrique: quitar lo que no podemos cumplir y poner «Próxima convocatoria: temporada 2027/28» con lista de espera. Textos en inglés y español, listos para pegar.", "06-web/realsociedadirp-cambios-2026-11.md", 10)
    # --- 22/11/2026: el Despacho de Joel lee esta hoja. Responsable y prioridad en cada fila; fuera lo que ya no hace Joel.
    # Desde el 17/11 los correos los envía y comprueba el turno de Claude con correo_smtp.py: ya no se programan en Apple Mail.
    C[:] = [x for x in C if not (x["date"] >= D(2026, 11, 16) and x["task"].startswith("Programar en Apple Mail"))]
    # El contenido y las redes los lleva el Content Studio (Always Up HQ): fuera los bloques genéricos de redes desde hoy.
    C[:] = [x for x in C if not (x["date"] >= D(2026, 11, 22) and x["task"].startswith(("Bloque de redes sociales", "Redes: avanzar")))]
    for x in C:
        if x["date"] >= D(2026, 11, 17) and x["task"].startswith("ENVIAR"):
            x["how"] = "Lo envía el turno de Claude con correo_smtp.py y lo comprueba en Enviados. No tienes que hacer nada. Si un club contesta, te llega en el informe con la respuesta preparada."
            x["resp"] = "Turno"
        if x["date"] >= D(2026, 11, 17) and x["task"].startswith("Confirmar que salieron"):
            x["how"] = "Lo hace el turno de Claude: comprueba que cada correo está en Enviados y mira rebotes. Si hay un rebote, sale en el informe del día."
            x["resp"] = "Turno"
        if x["date"] >= D(2026, 11, 11) and x["task"].startswith("Revisión diaria"):
            x["resp"] = "Turno"
            x["how"] = "Turno de Claude a las 7:30 (y revisiones a las 11, 14, 17 y 20 h): bandeja, rebotes y LinkedIn. Lo que necesite tu OK o tu cuenta sale en «Tus tareas» del informe del día (03-operations/informes/)."
    A, AU, PL, CE = add, "02-sales/campanas-2027/README.md", "00-company/plan-plazas-2027.md", "01-clients/leads/coach-experience-asociaciones-eeuu.md"
    GZ = "01-clients/propuestas/gonzalo-2027-opciones.md"
    # Semana del 23/11
    A(D(2026, 11, 22), "Libre", 500, "Team/Coach", "Ballistic United: decir «OK Ballistic» (o no)", "El correo a Jerry Losson rebotó: ya no está en el club. Nuevo decisor comprobado en el directorio del club: Brady Taylor, que lleva la formación de entrenadores. Mismo primer correo, solo cambia el saludo. Con tu OK lo pongo en la cola.", "03-operations/informes/2026-11-21.md", 1, "Joel", "media")
    A(D(2026, 11, 23), "7:30", 450, "Todos", "Dejar visible el panel del navegador de la app durante el turno", "Cmd+Shift+B en la app de Claude. Con el panel oculto, LinkedIn no abre el diálogo de invitación y llevamos dos días sin conexiones (Stephenson, Robertson, Bradbury, Meana y Brady Taylor esperan).", "", 1, "Joel", "media")
    A(D(2026, 12, 3), "Libre", 460, "Programa 12 días", "Iniciar sesión en Google en el navegador de la app para publicar el formulario de solicitud", "Pasada al 03/12 para que el formulario cuadre con el acuerdo por escrito del Real Unión (llega el 02/12). Usa tu Gmail, no la cuenta de la universidad: esa se pierde al graduarte. Entra con tu contraseña en la pestaña de Google Forms del panel y di «hecho». Claude lo publica y conecta las respuestas a una hoja. El enlace va en la ficha y en los mensajes (no en contenido público hasta la validación legal).", "02-sales/campanas-2027/programa-12-dias.md", 3, "Joel", "alta")
    A(D(2026, 11, 23), "Libre", 470, "Socios", "Preparar con Enrique la llamada con Gonzalo", "Con el documento de opciones. Decisiones que salen de aquí: modelo A (precio neto de socio) o B (comisión), qué productos se le ofrecen y con qué precio orientativo. Si cambia algo, Claude rehace el PDF esa misma tarde.", GZ, 45, "Joel", "alta")
    A(D(2026, 11, 23), "Libre", 480, "Team/Coach", "Greystones: Enrique pregunta a Patrick cómo está el club y qué pasó con el equipo de chicas", "Solo un mensaje personal, sin propuesta ni precio. La propuesta va cuando tengamos las tarifas (tras la reunión del 26/11 al 3/12), con alternativas por si es cuestión de precio. Si hay ocasión, pedir el testimonio corto y la confirmación del consentimiento de imágenes de los padres (texto «Greystones 2»). Semana Santa se confirma antes del 15/01.", "01-clients/propuestas/greystones-2027.md", 10, "Enrique", "alta")
    A(D(2026, 11, 23), "Libre", 490, "Becas", "Omar (gemelos): pedir a David la valoración", "Sin la valoración no se puede preparar la propuesta. Contacto de principios de diciembre con Omar ya en el calendario (1/12).", "", 5, "Enrique", "media")
    A(D(2026, 12, 7), "Libre", 495, "Programa 12 días", "Matthew Davis (Mount Aloysius): escribirle en persona sobre el programa de 12 días", "Pasada del 23/11. Lo conoces: mejor un mensaje tuyo o en persona que el texto frío. Idea: sus jugadores de último año que quieren seguir jugando. Ficha en inglés en 02-sales/assets/.", "02-sales/campanas-2027/programa-12-dias.md", 5, "Joel", "media")
    A(D(2026, 11, 23), "10:30", 630, "Programa 12 días", "Correos a entrenadores de JUCO y D2 (Herkimer, Mercer County y Georgian Court)", "Salen solos con envio_campana.py (tarea programada). Texto A1 aprobado el 20/11. El turno comprueba el envío y apunta las respuestas.", "07-automations/outreach/campanas_envios.json", 0, "Turno", "media")
    A(D(2026, 11, 23), "Libre", 640, "Becas", "Lista de reactivación de leads antiguos de becas", "Sacar del CRM (Segmento C) los leads de 2025/26 que no cerraron, con el texto de reactivación aprobado. Joel los envía desde su Instagram.", "02-sales/campana-becas-2027-28.md", 0, "Turno", "media")
    A(D(2026, 11, 23), "Libre", 645, "Programa 12 días", "Comprobar el correo de 6 entrenadores más (Brookdale, Westchester, Caldwell, Molloy, Monroe y Suffolk)", "En la web de atletismo de cada universidad. Los que salgan bien entran en campanas_envios.json para la semana del 30/11.", "02-sales/campanas-2027/programa-12-dias.md", 0, "Turno", "media")
    A(D(2026, 11, 24), "Libre", 470, "Socios", "LLAMADA con Gonzalo Lamas (Argentina): oferta 2027", "Objetivo: que elija 1 o 2 productos de 2027 con número de personas y mes, y que acepte el modelo de trabajo. Guion corto en el documento. Sin negociar precio en la llamada. Después, pégame lo que se habló y preparo la propuesta.", GZ, 45, "Joel", "alta")
    A(D(2026, 11, 24), "10:30", 630, "Programa 12 días", "Correos a entrenadores de JUCO (Nassau, Bergen y Mohawk Valley)", "Salen solos con envio_campana.py (tarea programada). El turno comprueba el envío.", "07-automations/outreach/campanas_envios.json", 0, "Turno", "media")
    A(D(2026, 11, 24), "Libre", 650, "Coach Experience", "Preparar la ficha «Coach Education Week» y los textos para federaciones", "Para la sesión del miércoles: ficha de una página, gancho y seguimientos para EPYSA, NorCal y Eastern New York, y comprobar los contactos de Cal North y CJSA.", CE, 0, "Turno", "alta")
    A(D(2026, 11, 25), "Libre", 470, "Coach Experience", "SESIÓN de Coach Experience con Claude", "Salimos con: (1) una frase publicable de qué incluye la Coach Experience (la necesita el envío del 1/12 y el contenido); (2) el precio de grupo que se puede decir; (3) el OK a los textos para las federaciones.", CE, 45, "Joel", "alta")
    A(D(2026, 12, 3), "Libre", 480, "Todos", "Contestar los datos de Always Up que se pueden decir en público", "Claude ha dejado la propuesta cerrada: cargo, clubes que se nombran, Greystones, Coach Experience y lo que nunca se dice. Repásala con Enrique (solo 2 decisiones: los cargos y si sale él en el contenido) y pega el bloque en el Content Studio antes de publicar las primeras 10.", "04-marketing/datos-publicos-always-up.md", 10, "Joel", "alta")
    A(D(2026, 11, 25), "Libre", 640, "Team/Coach", "Home Farm: último intento con la llamada de 15 minutos", "Texto B de la campaña de Team Experience, en el mismo hilo. Sale con el OK de Joel.", "02-sales/campanas-2027/team-experience.md", 0, "Turno", "media")
    A(D(2026, 11, 26), "Libre", 640, "Team/Coach", "Bollington: ofrecer la llamada a sus entrenadores", "Han reenviado la ficha a sus equipos. Mensaje corto en el mismo hilo con el texto B. Sale con el OK de Joel.", "02-sales/campanas-2027/team-experience.md", 0, "Turno", "media")
    A(D(2026, 11, 26), "Libre", 480, "Todos", "Reunión de Enrique con los clubes (del 26/11 al 3/12): precio de 5 días del Atlético y alojamiento de entrenadores", "Sin el precio de 5 días, los 1.500 € de Team Experience son una estimación y el margen no está claro. Preguntar también si la Real Sociedad acepta grupos de touroperador y a qué precio.", PL, 0, "Enrique", "alta")
    A(D(2026, 12, 20), "Libre", 460, "Eventos", "Decidir si vas a la convención de United Soccer Coaches (Kansas City, 20 al 23/01)", "Acordado el 01/12: decidir el 20/12 según las citas que tengamos (mínimo 5). Recomendación: solo la feria, viernes y sábado (50 a 75 $ al día en la puerta), unos 600 a 900 $ en total. 565 $ el pase completo hasta el 16/01. Si es sí: te inscribes tú (Claude no mete datos de pago) y Claude prepara 10 o 15 citas con nuestras listas. Si es un gasto grande, consúltalo con Enrique. Por el F1, ir a conocer gente no es trabajar; si dudas, pregunta en la oficina internacional.", "02-sales/eventos-2027.md", 5, "Joel", "alta")
    A(D(2026, 12, 1), "10:00", 600, "Coach Experience", "Envío a federaciones de EEUU (EPYSA, NorCal, Eastern New York y el resto de la lista)", "Con los textos aprobados en la sesión del 25/11. Los envía el turno con correo_smtp.py y comprueba cada uno. Incluye el correo a Shawn Burke.", CE, 0, "Turno", "alta")
    A(D(2026, 12, 5), "Libre", 480, "Programa 12 días", "Acuerdo con el Real Unión (reparto 50/50 y precio final)", "Sin el acuerdo, los 2.300 € siguen sin confirmar y no se abren reservas.", "02-sales/campanas-2027/programa-12-dias.md", 0, "Enrique", "alta")
    A(D(2026, 12, 15), "Libre", 480, "Todos", "Abogado, seguro y forma de cobro listos (contrato revisado y validación legal)", "Sin esto no se cobra la reserva del 30 % ni se publica contenido del programa de 12 días ni de becas.", PL, 0, "Enrique", "alta")
    # --- 22/11/2026 (respuestas de Joel a las tareas antiguas)
    # El contenido del caso PR lo lleva el Content Studio (Always Up HQ). Aquí solo quedan las tareas legales del caso.
    C[:] = [x for x in C if not (x["date"] >= D(2026, 11, 22) and (x["task"].startswith(("Caso PR: montar", "Caso PR: grabarte", "Caso PR: publicar", "Caso PR: pasarme el inventario", "Redes: preparar el perfil para la vuelta"))))]
    for x in C:
        if x["task"].startswith("Caso PR: entrevista final y fotos"):
            x["date"] = D(2026, 11, 24)
            x["task"] = "Caso PR: entrevista final y fotos de Adrián"
            x["how"] = "La hace Enrique el martes, con Naiara si puede. Guía nueva con el Metropolitano, el Real Unión, Ávila, Donosti y Anoeta: 04-marketing/caso-pr-entrevista-final-v2.md. De 15 minutos con la guía, frases cortas a cámara y tres fotos (con la camiseta, con Enrique, con la bolsa o las botas). Todo a la carpeta de Drive, nada al repo. El material lo trabaja después el Content Studio."
            x["where"] = "04-marketing/caso-pr-entrevista-final-y-familia.md"
            x["resp"], x["prio"] = "Enrique", "alta"
        if x["task"].startswith("Greystones: Enrique pregunta a Patrick"):
            x["how"] += " Contexto: Patrick dejó en visto el borrador del testimonio que le mandó Joel; acaba de ser padre, así que el silencio es normal. No se le insiste: si sale el tema, Enrique solo pregunta si pudo verlo."
        if x["task"].startswith("Lista de reactivación de leads antiguos de becas"):
            x["how"] += " Incluye a Pavel Gomez: la llamada del 12/11 no se hizo y sigue siendo un lead fuerte (17 años, ya en EEUU, clase de 2027)."
    add(D(2026, 11, 26), "Libre", 660, "International Program", "Web realsociedadirp.com: mandar los cambios a quien la lleve", "Sigue sin hacerse (11/11) y la web promete cosas que no podemos cumplir: integración en un equipo de la Real Sociedad, partidos de liga y programa de un mes todo el año. Pregunta a Enrique quién la lleva y mándale los textos (inglés y español, listos para pegar).", "06-web/realsociedadirp-cambios-2026-11.md", 10, "Joel", "media")
    # --- 22/11/2026 (tarde): más alcance, brief para el Content Studio y plan maestro de ventas
    add(D(2026, 11, 22), "Libre", 520, "Todos", "Pegar el brief del CEO en la conversación del Content Studio (Always Up HQ)", "Copia el mensaje entero (desde la línea de separación) y pégalo en la otra conversación. Le dice qué tiene que vender el contenido, a quién, con qué límites y cómo se mide.", "04-marketing/brief-content-studio-2026-11-22.md", 3, "Joel", "alta")
    for dd in (D(2026, 11, 23), D(2026, 11, 26), D(2026, 11, 30), D(2026, 12, 3), D(2026, 12, 7), D(2026, 12, 10), D(2026, 12, 14), D(2026, 12, 17)):
        add(dd, "Libre", 655, "Team/Coach", "Investigar 25 contactos nuevos con correo comprobado para la cola", "Clubes de Irlanda y Reino Unido (Semana Santa) y de EEUU (verano), y universidades para el programa de 12 días. Decisor y correo comprobados en la web de cada club. Con el tope de 12 al día, la cola de primeros correos se acaba el 4/12 si no entran contactos nuevos.", "07-automations/outreach/generar_outreach.py", 0, "Turno", "alta")
    add(D(2026, 11, 27), "Libre", 660, "Todos", "Plan maestro de ventas 2027, versión 1", "Objetivo por producto y trimestre, las cuentas del embudo (correos, respuestas, llamadas, propuestas y ventas), canales, calendario de venta y lo que falta. La versión 2, con los precios de Enrique, el 4/12.", "02-sales/plan-ventas-maestro.md", 0, "Turno", "alta")
    add(D(2026, 12, 4), "Libre", 665, "Todos", "Revisar el tope de correos: ¿pasar de 12 a 20 al día?", "Solo si en la semana del 30/11 hay menos de un 3 % de rebotes y nada cae en spam. Para más de 20 al día hace falta un segundo dominio de envío (decisión de Joel y Enrique).", "07-automations/outreach/generar_outreach.py (cap_dia)", 0, "Turno", "media")
    # --- 23/11/2026: presentación de Enrique para Argentina, William y lo que falta para el plan maestro de ventas 2027
    GZ2 = "01-clients/propuestas/gonzalo-2027-revision-presentacion-enrique.md"
    add(D(2026, 11, 23), "Ahora", 40, "Socios", "Contestar a Enrique la hora para preparar lo de Gonzalo", "Él prefiere lo más tarde posible: España va 6 horas por delante. Propuesta: 15:00 de Nueva York (21:00 en España). Antes de hablar, lee la revisión de su presentación: hay dos precios distintos para el mismo socio que hay que unificar hoy.", GZ2, 2, "Joel", "alta")
    add(D(2026, 11, 23), "Libre", 465, "Socios", "Revisar con Enrique su presentación para grupos de Argentina (v2) y decidir los precios para Gonzalo", "Seis decisiones, con la recomendación de Claude en cada una: (1) precio de 5 días: 1.950 € en su presentación y unos 1.500 € en la nuestra; (2) precio de socio o precio final para las familias (modelo A o B); (3) si Gonzalo puede llevar grupos en 2027 o solo en 2028 (2027 lo tiene con el Barça); (4) quitar «clubes de EEUU y Reino Unido» de la portada interior; (5) qué incluye de verdad: seguro, médico, coordinador las 24 h y certificado; (6) los pagos 30/40/30 no encajan con reservas de Semana Santa en enero. Si cambia algo, Claude rehace la presentación esa tarde.", GZ2, 45, "Joel", "alta")
    add(D(2026, 11, 23), "Libre", 475, "Programa 12 días", "William (19, Francia): contestarle por WhatsApp sobre los vídeos y la llamada", "Texto listo en el documento. No hablamos francés: se le ofrece la llamada en inglés o en español despacio, con un resumen por escrito. Se le pide que marque en cada clip su número y su camiseta, o un partido completo aunque sea grabado con el móvil. Es el candidato más claro del programa de 12 días.", "01-clients/leads/william-2026-11.md", 3, "Joel", "alta")
    add(D(2026, 11, 23), "Libre", 525, "Todos", "Pegar el mensaje actualizado en la conversación del Content Studio", "Sustituye al del 22/11. Incluye todo lo que pediste: el community manager experto, la auditoría de las cuentas, el plan de redes de 2027, cómo usar los 5 agentes, el calendario de publicaciones aparte, la cuenta de Always Up, una campaña por producto empezando por el caso de Adrián y tus notas de marca personal.", "04-marketing/brief-content-studio-2026-11-22.md", 3, "Joel", "alta")
    add(D(2026, 11, 24), "Libre", 680, "Socios", "Propuesta a Gonzalo con lo que elija en la llamada", "Con la decisión de Enrique y Joel sobre el modelo y los precios. Una sola presentación unificada, no dos.", GZ2, 0, "Turno", "alta")
    add(D(2026, 12, 1), "Libre", 477, "Programa 12 días", "William: contestarle por WhatsApp (esguince)", "Texto listo en el documento: que se recupere sin prisa, partido entero grabado cuando vuelva y llamada en español despacio la semana del 11/01. Su fecha realista pasa a marzo o abril.", "01-clients/leads/william-2026-11.md", 2, "Joel", "media")
    add(D(2026, 12, 2), "Libre", 478, "Programa 12 días", "Real Unión: pasar a Claude el acuerdo por escrito en cuanto llegue", "Enrique lo recibe el 02/12. Claude lo revisa (precio, 500 € por jugador, fechas, qué incluye, cancelación y quién responde de qué) y lo pasa al objetivo común, a la ficha y al formulario.", "02-sales/ficha-prueba-real-union.md", 5, "Joel", "alta")
    add(D(2026, 12, 2), "Libre", 479, "Socios", "RC Deportivo: pasar a Enrique las preguntas para Alejandro", "Sobre todo la 1 (precio de socio y clientes protegidos) y la 4 (Semana Santa y verano). Con las respuestas, Claude hace la ficha de Team Experience en el Depor para la campaña de Semana Santa y para Gonzalo.", "01-clients/propuestas/deportivo-catalogo-2027-analisis.md", 5, "Joel", "alta")
    add(D(2026, 12, 4), "Libre", 482, "Team Experience", "Ficha «Team Experience en el RC Deportivo» (5 y 7 días, Semana Santa y verano), sin precio de venta", "Con lo que ya sabemos del catálogo (coste de 150 a 170 € por jugador y día, hueco en Semana Santa y verano) y la tabla de quién se encarga de qué. El precio lo fija Enrique. Sirve para la campaña de Semana Santa de enero y para Gonzalo el 10/12.", "01-clients/propuestas/deportivo-catalogo-2027-analisis.md", 0, "Turno", "alta")
    add(D(2027, 1, 11), "Libre", 481, "Programa 12 días", "William: retomar la conversación y fijar la llamada", "Solo si no ha escrito antes. Preguntar cómo va el tobillo y cuándo vuelve a jugar.", "01-clients/leads/william-2026-11.md", 3, "Joel", "media")
    add(D(2026, 12, 2), "Libre", 484, "Programa 12 días", "Pedro Sousa (Essex County College) por LinkedIn: mensaje A1", "Ya sois contactos (mensaje del 20/11). Texto A1 de 02-sales/campanas-2027/programa-12-dias.md, aprobado el 20/11. Lo manda el turno.", "02-sales/campanas-2027/programa-12-dias.md", 0, "Turno", "media")
    add(D(2026, 12, 3), "Libre", 485, "Programa 12 días", "Publicar el formulario de solicitud (con el acuerdo del Real Unión)", "Ya está organizado en la carpeta privada de Drive y conectado a su hoja. Cuando pases a Claude el acuerdo escrito, Claude ajusta los turnos y el texto, lo publica (desde el chat, con tu sesión de Google en el navegador) y pone el enlace en las fichas y en los mensajes. Nada en público hasta la validación legal.", "02-sales/programa-12-dias/formulario-solicitud.md", 5, "Joel", "alta")
    add(D(2026, 12, 3), "Libre", 483, "Programa 12 días", "Chris Megaloudis (Adelphi) por LinkedIn: mensaje E3", "OK de Joel el 01/12; lo manda el turno. Si no sois contactos, invitación sin nota y el mensaje cuando acepte.", "01-clients/leads/programa-12-dias-canales.md", 0, "Turno", "media")
    add(D(2026, 12, 14), "Libre", 476, "Todos", "Abrir las conversaciones por tema y cerrar la conversación larga", "Joel la abre más adelante (01/12). Empieza por la conversación 1 (Ventas: respuestas y cierres) con el primer mensaje del documento. Las demás se abren cuando haga falta. Así cada mensaje gasta una fracción del límite de uso.", "03-operations/conversaciones-por-tema.md", 10, "Joel", "alta")
    add(D(2026, 12, 4), "Libre", 661, "Todos", "Plan maestro de ventas 2027, versión 2 (con los precios de Enrique)", "Precios cerrados por producto, margen real y el plan de ventas por trimestre ya con números finales.", "02-sales/plan-ventas-maestro.md", 0, "Turno", "alta")
    add(D(2026, 12, 10), "Libre", 662, "Todos", "Fichas oficiales 2027: regenerarlas con lo decidido el 09/12 (14 archivos, inglés y español)", "Team (con el Depor), Coach, programa de jugadores (18 o más y menores), becas, International Program, campus y presentación. Joel elige las fotos el 10 y el 11/12, Enrique revisa del 12 al 14/12 y el 15/12 son las oficiales.", "02-sales/fichas-2027-revision.md", 0, "Turno", "alta")
    add(D(2026, 12, 9), "Libre", 480, "Todos", "Sesión con Enrique: las decisiones abiertas de 2027", "Primero, los precios de venta desde de cada club con las respuestas de los clubes (02-sales/precios-2027-pendientes.md, punto 6). Después: Deportivo de la Coruña, International Program con la Real Sociedad, Staff Program, oportunidades profesionales en Alemania y segundo dominio de envío. Una hora. Claude prepara el orden del día con una recomendación en cada punto.", "02-sales/plan-ventas-maestro.md", 60, "Joel", "alta")
    add(D(2026, 12, 10), "Libre", 663, "Todos", "Textos de una página por producto para la web", "Claude los escribe en inglés y en español; Joel los sube. Sin precio hasta que el club lo confirme.", "06-web/", 0, "Turno", "media")
    add(D(2026, 12, 15), "Libre", 485, "Todos", "Contratos tipo: club (Team y Coach Experience) y jugador (programa de 12 días)", "Con el abogado: reserva, cancelación, seguro y consentimiento de imagen. Sin esto no se cobra ninguna reserva.", PL, 0, "Enrique", "alta")
    # --- 23/11/2026 (tarde): v4 de Enrique, entrevista de Adrián y guion de Gonzalo
    for x in C:
        if x["task"].startswith("LLAMADA con Gonzalo Lamas"):
            x["how"] = "Guion completo, con qué decir, precios por opción, preguntas difíciles y lo que no se dice. Antes, 10 minutos: confirmar con Enrique el modelo A o B y si los precios de su presentación (2.200 € y 1.500 €) son para Gonzalo o para el cliente final. Después, pegar en el chat lo que se habló."
            x["where"] = "01-clients/propuestas/gonzalo-llamada-2026-11-24.md"
    add(D(2026, 11, 23), "Ahora", 41, "Socios", "Mandar a Enrique la v5 de su presentación y la lista de cambios", "Archivo Always_Up_Propuesta_Grupos_Argentina_v5.pptx: su v4 con 3 cambios de texto (ATLÉTICO con tilde, Greystones sin nombre, International Program desde 2027/28). Y las 5 cosas que decide él: los precios (margen del 8 % con 1.500 € los 5 días), Semana Santa el 15/01 o el 15/02, el Deportivo, los pagos y el médico.", "01-clients/propuestas/gonzalo-2027-revision-presentacion-enrique.md", 3, "Joel", "alta")
    add(D(2026, 11, 23), "Ahora", 42, "Programa 12 días", "Mandar a Enrique y a Naiara la entrevista final de Adrián (martes 24/11)", "Copiar el bloque del documento y mandarlo por WhatsApp. Antes de empezar, que Enrique pida permiso al Diocesano de Ávila para nombrarlo. Incluye 2 o 3 respuestas en inglés para las familias de EEUU.", "04-marketing/caso-pr-entrevista-final-v2.md", 3, "Joel", "alta")
    # --- 28/11/2026: lead del International Program y llamada con Gonzalo
    add(D(2026, 11, 28), "Ahora", 30, "International Program", "Jay (padre, Florida, hijo de 15 años): OK a la respuesta del formulario de realsociedadirp.com", "Texto listo. El International Program es para 16 a 23 años y desde la 2027/28, así que marzo a junio de 2027 no encaja; se le ofrece una llamada y se le piden datos. Sale en cuanto des el OK.", "01-clients/leads/international-program-jay-2026-11.md", 2, "Joel", "alta")
    add(D(2026, 11, 28), "Ahora", 31, "Socios", "Contarme cómo fue la llamada con Gonzalo del 24/11", "Qué eligió, cuántos, qué meses, el modelo A o B y qué le preocupa. Sin eso no sale la propuesta.", "01-clients/propuestas/gonzalo-llamada-2026-11-24.md", 5, "Joel", "alta")
    for x in C:
        if x["task"].startswith(("Jay (padre, Florida", "Contarme cómo fue la llamada con Gonzalo")) and x["date"] == D(2026, 11, 28):
            x["resp"] = "Joel"
    add(D(2026, 12, 21), "Libre", 470, "Socios", "Gonzalo: mandarle de nuevo los paquetes cerrados de 2027 y 2028", "Joel (03/12): se le escribe cuando estén definidas las plazas de 2027 (precios 1 a 9 de 02-sales/precios-2027-pendientes.md). Si el 21/12 aún no están, se mueve. En la llamada del 24/11 vio la Team Experience para 2028 y la Coach Experience como buena idea para valorar con sus socios. Con las fichas y los precios cerrados (7/12), un correo corto y una propuesta concreta de un grupo de entrenadores.", "01-clients/propuestas/gonzalo-2027-opciones.md", 0, "Turno", "media")
    add(D(2026, 12, 4), "Ahora", 40, "Todos", "Mandar a Enrique el mensaje de precios, fichas y fotos", "WhatsApp. Un solo mensaje con 14 puntos (sustituye a los dos anteriores), en el apartado 5. Adjunta 02-sales/opciones-precios-2027.md. Las respuestas, en la sesión del 09/12.", "02-sales/fichas-2027-revision.md", 5, "Joel", "alta")

    add(D(2026, 12, 15), "Libre", 470, "Team/Coach", "Greystones 2027: proponer a Patrick una videollamada para ver sus planes de 2027", "Joel ya está en España. Enrique y Joel le escriben para hacer una videollamada (decidido el 03/12). Antes, Claude prepara el guion y la propuesta con los precios de Enrique. Semana Santa se reserva antes del 15/01.", "01-clients/propuestas/greystones-2027.md", 10, "Joel", "alta")
    C.sort(key=lambda x: (x["date"], x["sk"]))
    return C


# ----------------------------------------------------------------- utilidades
def est_height(text, width, minh=18, line=14.5):
    if text is None:
        return minh
    lines = 0
    for ln in str(text).split("\n"):
        lines += max(1, math.ceil(len(ln) / max(width * 1.05, 1)))
    return max(minh, lines * line + 4)


def head(ws, row, labels, widths=None):
    for i, h in enumerate(labels, 1):
        c = ws.cell(row=row, column=i, value=h)
        c.fill = PatternFill("solid", fgColor=NAVY)
        c.font = Font(bold=True, color="FFFFFF", size=10)
        c.alignment = Alignment(wrap_text=True, vertical="center")
        c.border = BORDER
    if widths:
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = w
    ws.row_dimensions[row].height = 30


def title(ws, text, sub=None, span=10):
    ws["A1"] = text
    ws["A1"].font = Font(bold=True, size=15, color=NAVY)
    ws.row_dimensions[1].height = 26
    if sub:
        ws["A2"] = sub
        ws["A2"].alignment = Alignment(wrap_text=True, vertical="top")
        ws["A2"].font = Font(size=10, color="444444")
        ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=span)
        ws.row_dimensions[2].height = 46


def fresh(wb, name, idx=None):
    if name in wb.sheetnames:
        del wb[name]
    return wb.create_sheet(name, idx) if idx is not None else wb.create_sheet(name)


def dig_mx(domain):
    try:
        out = subprocess.run(["dig", "+short", "MX", domain], capture_output=True, text=True, timeout=8).stdout.strip()
        return "Sí" if out else "No responde (revisar)"
    except Exception:
        return "No comprobado"


# ------------------------------------------------------------------- hojas
def read_saved(wb, sheet, key_cols, val_cols, header_row=4):
    """Lee lo que Joel ha rellenado a mano para conservarlo al regenerar."""
    saved = {}
    if sheet not in wb.sheetnames:
        return saved
    ws = wb[sheet]
    for r in range(header_row + 1, ws.max_row + 1):
        key = tuple(str(ws.cell(row=r, column=c).value) for c in key_cols)
        vals = tuple(ws.cell(row=r, column=c).value for c in val_cols)
        if any(v not in (None, "", "Pendiente", "Automático") for v in vals):
            saved[key] = vals
    return saved


def _resp_prio(t):
    """Responsable y prioridad para el Despacho de Joel (22/11/2026). Lo explícito manda; si no, se deduce."""
    task = t["task"]
    resp = t.get("resp")
    if not resp:
        resp = "Turno" if (task.startswith(("ENVIAR", "Confirmar que salieron", "LinkedIn: conectar", "Actualizar el CRM")) and t["date"] >= D(2026, 11, 17)) else "Joel"
    prio = t.get("prio")
    if not prio:
        if task.startswith(("LLAMADA", "URGENTE", "SESIÓN")):
            prio = "alta"
        elif task.startswith(("Opcional", "Bloque de redes", "Redes:", "Revisión diaria", "Confirmar que salieron", "ENVIAR", "Programar en Apple Mail")):
            prio = "baja"
        else:
            prio = "media"
    return resp, prio


def sheet_calendar(wb, cal):
    saved = read_saved(wb, "Calendario diario", (1, 5), (9, 10))
    # Lo saltado de semanas pasadas ya no se enseña: confundía con tareas pendientes (4/11/2026).
    import json
    _reg = json.load(open(os.path.join(HERE, "registro.json"), encoding="utf-8")).get("tareas", [])
    def _hecha(t):
        if (saved.get((str(t["date"]) + " 00:00:00", t["task"])) or (None,))[0] == "Hecho":
            return True
        return any(e["date"] == t["date"].strftime("%Y-%m-%d") and t["task"].startswith(e["task"]) for e in _reg)
    cal = [t for t in cal if t["date"] >= REBASE or _hecha(t)]
    unicas = {}
    for t in cal:
        unicas[t["task"]] = unicas.get(t["task"], 0) + 1
    por_tarea = {k[1]: k for k in saved}
    ws = fresh(wb, "Calendario diario", 0)
    title(ws, "Calendario diario (versión %s)" % VERSION,
          "Qué haces tú cada día, a qué hora y cómo. Las horas son de Nueva York. Los correos se programan la víspera en Apple Mail (Enviar más tarde) para las 09:30 de cada club; a las 08:00 compruebas que salieron. "
          "Cambia la columna Estado a Hecho al terminar. Hoy se marca en amarillo. Si algo queda Pendiente de un día anterior, sale en rojo. Responsable: Joel, Enrique o Turno (Claude).", span=12)
    head(ws, 4, ["Fecha", "Día", "Hora (NY)", "Servicio", "Tarea", "Cómo se hace, paso a paso", "Dónde está el texto", "Min", "Estado"],
         [11, 11, 9, 16, 40, 78, 24, 6, 12])
    ws.cell(row=4, column=10, value="Notas / resultado")
    c = ws.cell(row=4, column=10)
    c.fill = PatternFill("solid", fgColor=NAVY); c.font = Font(bold=True, color="FFFFFF"); c.border = BORDER
    ws.column_dimensions["J"].width = 36
    for col, lab, w in ((11, "Responsable", 12), (12, "Prioridad", 10)):
        c = ws.cell(row=4, column=col, value=lab)
        c.fill = PatternFill("solid", fgColor=NAVY); c.font = Font(bold=True, color="FFFFFF"); c.border = BORDER
        ws.column_dimensions[openpyxl.utils.get_column_letter(col)].width = w
    svc_col = {"Team/Coach": LBLUE, "Becas": LGRN, "Instagram": "F3E8FF", "Brasil/Campus": LYEL, "Campus Internacional": LYEL,
               "International Program": LYEL, "GEE / Fichas": LYEL, "Todos": GREY, "Transversal": GREY}
    r = 5
    last_week = None
    dv = DataValidation(type="list", formula1='"Pendiente,Hecho,Saltado,No encontrado"', allow_blank=True)
    ws.add_data_validation(dv)
    dv_resp = DataValidation(type="list", formula1='"Joel,Enrique,Turno"', allow_blank=True)
    dv_prio = DataValidation(type="list", formula1='"alta,media,baja"', allow_blank=True)
    ws.add_data_validation(dv_resp); ws.add_data_validation(dv_prio)
    first = r
    for t in cal:
        wk = t["date"].isocalendar()[1]
        if wk != last_week:
            monday = t["date"] - dt.timedelta(days=t["date"].weekday())
            sunday = monday + dt.timedelta(days=6)
            ws.cell(row=r, column=1, value="SEMANA  %s a %s" % (monday.strftime("%d/%m"), sunday.strftime("%d/%m")))
            ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=12)
            ws.cell(row=r, column=1).fill = PatternFill("solid", fgColor=RED)
            ws.cell(row=r, column=1).font = Font(bold=True, color="FFFFFF", size=11)
            ws.row_dimensions[r].height = 22
            r += 1
            last_week = wk
        vals = [t["date"], spanish_day(t["date"]).capitalize(), t["time"], t["svc"], t["task"], t["how"], t["where"], t["mins"] or None, "Pendiente", None] + list(_resp_prio(t))
        informative = False
        for i, v in enumerate(vals, 1):
            cell = ws.cell(row=r, column=i, value=v)
            cell.alignment = Alignment(wrap_text=True, vertical="top")
            cell.border = BORDER
            cell.font = Font(size=10, italic=informative, color=("777777" if informative else "000000"))
            if i == 4:
                cell.fill = PatternFill("solid", fgColor=svc_col.get(t["svc"], GREY))
            if i == 5 and not informative:
                cell.font = Font(size=10, bold=True)
        ws.cell(row=r, column=1).number_format = "DD/MM/YYYY"
        ws.cell(row=r, column=3).alignment = Alignment(horizontal="center", vertical="top")
        key = (str(t["date"]) + " 00:00:00", t["task"])
        if key not in saved and unicas.get(t["task"]) == 1 and t["task"] in por_tarea:
            key = por_tarea[t["task"]]  # la tarea cambió de fecha: conserva lo que Joel marcó
        if key in saved:
            ws.cell(row=r, column=9, value=saved[key][0] or "Pendiente")
            ws.cell(row=r, column=10, value=saved[key][1])
        elif t["date"] < REBASE:
            ws.cell(row=r, column=9, value="Saltado")
        if informative:
            ws.cell(row=r, column=9, value="Automático")
        else:
            dv.add(ws.cell(row=r, column=9))
        dv_resp.add(ws.cell(row=r, column=11)); dv_prio.add(ws.cell(row=r, column=12))
        ws.row_dimensions[r].height = min(max(est_height(t["how"], 78), est_height(t["task"], 40), 30), 330)
        r += 1
    last = r - 1
    rng = "A%d:L%d" % (first, last)
    ws.conditional_formatting.add(rng, FormulaRule(formula=["$I%d=\"Hecho\"" % first], font=Font(color="999999", strike=True), stopIfTrue=True))
    ws.conditional_formatting.add(rng, FormulaRule(formula=["$A%d=TODAY()" % first], fill=PatternFill("solid", bgColor="FFF2CC", fgColor="FFF2CC")))
    ws.conditional_formatting.add("I%d:I%d" % (first, last), FormulaRule(formula=["AND(ISNUMBER($A%d),$A%d<TODAY(),$I%d=\"Pendiente\")" % (first, first, first)],
                                  font=Font(color="C00000", bold=True)))
    ws.freeze_panes = "A5"
    ws.conditional_formatting.add("L%d:L%d" % (first, last), FormulaRule(formula=["$L%d=\"alta\"" % first], font=Font(color="C00000", bold=True)))
    ws.auto_filter.ref = "A4:L%d" % last
    ws.sheet_properties.tabColor = RED


def sheet_texts(wb, sends):
    saved = read_saved(wb, "Textos para copiar", (4, 5, 6), (10, 8))  # club, tipo y destinatario: no depende de la fecha
    ws = fresh(wb, "Textos para copiar", 1)
    title(ws, "Textos para copiar y pegar",
          "Una fila por envío, ordenada por fecha. Filtra la columna Fecha para ver solo el día que toca. Copia Para, Asunto y Texto sin cambiar nada: la firma ya va incluida. "
          "Hora = a qué hora de Nueva York programar el envío (son las 09:30 en el país del club). Los textos están revisados por Claude: sin guiones largos, sin placeholders, saludo a una sola persona.", span=11)
    head(ws, 4, ["Fecha", "Día", "Programar para (NY)", "Club", "Tipo", "Para", "Asunto", "Texto para pegar", "Cómo enviarlo", "Hecho (fecha real)", "Qué hacer si..."],
         [11, 9, 14, 26, 15, 30, 34, 78, 44, 14, 36])
    col = {"Email 1": LBLUE, "Follow-up 1": LYEL, "Follow-up 2": LORG, "Cierre": "EEEEEE", "LinkedIn conectar": "F3E8FF", "DM en redes": "F3E8FF"}
    ifs = {"Email 1": "Rebota: avísame y busco otra dirección. Contesta: para la cadencia y mira 'Respuestas tipo' abajo.",
           "Follow-up 1": "Si ya contestó por otro canal, no lo envíes.", "Follow-up 2": "Si contestó, no lo envíes.",
           "Cierre": "Tras este correo, pasa el club a 'Retomar en enero 2027' en el CRM.",
           "LinkedIn conectar": "Conecta sin nota. Cuando acepte, mándale el mensaje de la pestaña LinkedIn (columna F).", "DM en redes": "Solo si no hay respuesta a nada."}
    r = 5
    for s in sends:
        if s["date"] < TODAY_BUILD:
            continue
        ny = ("%s (09:30 allí)" % local_to_ny(s["date"], s["tz"])) if s["tz"] else "Libre"
        if s["tz"] and s["date"] == HOY_A_MANO:
            ny = "Hoy, a mano"
        vals = [s["date"], spanish_day(s["date"]).capitalize(), ny, s["club"], s["kind"], s["to"], s["subj"], s["body"], s["how"], None, ifs.get(s["kind"], "")]
        for i, v in enumerate(vals, 1):
            c = ws.cell(row=r, column=i, value=v)
            c.alignment = Alignment(wrap_text=True, vertical="top")
            c.border = BORDER
            c.font = Font(size=10)
            c.fill = PatternFill("solid", fgColor=col.get(s["kind"], GREY))
        k = (s["club"], s["kind"], s["to"])
        if k in saved and saved[k][0]:  # lo hecho no se toca: ni la marca ni el texto que salió
            ws.cell(row=r, column=10, value=saved[k][0])
            ws.cell(row=r, column=8, value=saved[k][1])
        ws.cell(row=r, column=1).number_format = "DD/MM/YYYY"
        ws.cell(row=r, column=3).alignment = Alignment(horizontal="center", vertical="top")
        ws.row_dimensions[r].height = min(max(est_height(s["body"], 78), est_height(s["how"], 44), 60), 330)
        r += 1
    last = r - 1
    r += 2
    ws.cell(row=r, column=1, value="RESPUESTAS TIPO Y OTROS TEXTOS (para cuando contestan o para casos concretos)")
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=11)
    ws.cell(row=r, column=1).fill = PatternFill("solid", fgColor=RED)
    ws.cell(row=r, column=1).font = Font(bold=True, color="FFFFFF", size=11)
    r += 1
    for name, body, note in REPLIES:
        ws.cell(row=r, column=4, value=name)
        ws.cell(row=r, column=8, value=body)
        ws.cell(row=r, column=9, value=note)
        for i in (4, 8, 9):
            ws.cell(row=r, column=i).alignment = Alignment(wrap_text=True, vertical="top")
            ws.cell(row=r, column=i).border = BORDER
            ws.cell(row=r, column=i).font = Font(size=10, bold=(i == 4))
        ws.row_dimensions[r].height = min(max(est_height(body, 78), est_height(note, 44), 40), 300)
        r += 1
    ws.freeze_panes = "A5"
    ws.auto_filter.ref = "A4:K%d" % last
    ws.sheet_properties.tabColor = NAVY


def sheet_services(wb):
    ws = fresh(wb, "Plan por servicio", 3)
    title(ws, "Plan de captación por servicio",
          "Un único plan para conseguir clientes en todos los servicios, con prioridades. Con 10 a 20 horas semanales no se pueden empujar siete líneas a la vez: "
          "se trabajan a fondo las dos primeras, se cuida el resto con contactos cálidos y se documenta lo demás. Detalle completo en 02-sales/plan-captacion-todos-los-servicios.md.", span=9)
    head(ws, 4, ["Servicio", "Prioridad", "Quién compra", "Dónde lo encontramos (por orden de rendimiento)", "Qué decimos en el primer mensaje",
                 "Qué se hace cada semana", "Objetivo a 30 días", "Material", "Límites y riesgos"],
         [24, 11, 28, 46, 40, 44, 30, 26, 40])
    rows = [
        ("Team Experience", "1 (principal)", "Club o comité de equipos de 12 a 18 años, preferiblemente de los que ya viajan",
         "1) Email con nombre y apellido (Claude investiga).\n2) Referidos del club irlandés.\n3) LinkedIn al decisor.\n4) DM de Instagram o Facebook del club.\n5) Listas de participantes de torneos en España.",
         "Una semana de entrenamiento en las instalaciones de Atlético y Real Sociedad. Pregunta de dos opciones: llamada corta o resumen.",
         "Tanda nueva de 5 a 8 clubes. Follow-ups según calendario. 5 conexiones de LinkedIn. Una petición de referidos.",
         "25 clubes contactados con nombre, 3 a 5 respuestas, 2 llamadas.",
         "Ficha Team Experience y deck de empresa (solo tras respuesta).",
         "Ciclo largo: el cierre probable es de noviembre a enero. Mucha lista de torneos no sirve: clubes ya inactivos o sin contacto."),
        ("Coach Experience", "1 (junto a Team)", "Director técnico o entrenadores de los mismos clubes",
         "Se vende en la misma conversación que Team Experience. Después: asociaciones de entrenadores y cursos.",
         "En la llamada: «¿os interesaría también que vuestros entrenadores se formen con la metodología del club?»",
         "Mencionarlo en el 100 % de las llamadas. Una publicación en LinkedIn sobre formación de entrenadores.",
         "Que salga en todas las propuestas como opción.", "Ficha Coach Experience.",
         "No hace falta outreach propio todavía. No lo dispersemos."),
        ("Becas EEUU (Study & Play USA)", "1 (el que cierra antes)", "Familias de jugadores de 14 a 22 años, y sus entrenadores",
         "1) DMs entrantes de Instagram y WhatsApp.\n2) Contenido de Instagram.\n3) Entrenadores y academias que recomiendan a sus jugadores.\n4) Referidos de familias que ya hablaron con nosotros.",
         "Las 4 preguntas de cualificación (nivel, vídeo, notas, presupuesto del año en EEUU). Nunca prometer beca ni nombrar al partner.",
         "Responder todo en menos de 12 h. Seguimiento a cada lead según etapa. 2 o 3 contenidos. Desde la semana 3: 5 mensajes a entrenadores prescriptores.",
         "10 leads cualificados, 3 llamadas, 1 cierre (Omar, Daniel o el del béisbol son los más avanzados).",
         "Ficha Becas EEUU + vídeo del jugador.",
         "Depende del nivel real del jugador. No descontar como primera respuesta: primero diagnosticar la objeción."),
        ("Campus Internacional (ATM y Real Sociedad fuera de España)", "3 (en pausa)", "Academias o clubes extranjeros con 140 o más niños capaces de pagar unos 130 a 200 € por niño",
         "Solo contactos cálidos: el contacto de Bélgica, SADE Puerto Rico. Sin outreach frío.",
         "No hay primer mensaje: solo conversaciones con contactos cálidos.",
         "Esperar las opciones que proponga el contacto belga. Hipótesis a explorar: pedir a la Real Sociedad una propuesta más flexible (menos entrenadores, formato más ligero).",
         "Ninguno: no hay ficha ni outreach hasta que una versión de la propuesta salga las cuentas.", "Diapositiva del deck.",
         "Bélgica: el contacto dice que no le salen las cuentas (tope de 300 € por niño y los costes de entrenadores, campo, vuelos, alojamiento y comida de los entrenadores del Atlético). Decisiones tomadas el 16/10: firma Always Up con el Atlético, precio fijo a la academia, no se adelanta dinero y los seguros del campus los pone el Atlético."),
        ("International Program (Real Sociedad)", "2", "Un club de origen o academia con un grupo de 9 a 10 jugadores, o varias familias que se agrupen",
         "Academias con volumen (por ejemplo SADE Puerto Rico, que reunió a 140 jugadores en su showcase), clubes de origen con los que ya hablamos y, para llegar a 9 o 10, familias de Instagram.",
         "Una temporada completa de entrenamiento y vida en la Real Sociedad. Siempre se habla de un grupo, no de un jugador suelto.",
         "Recoger interés. Hablar con SADE. Cerrar con Enrique el precio por jugador y nuestra comisión.", "Comisión y precio definidos y una conversación con SADE.", "Diapositiva del deck. Ficha para clubes y academias cuando haya precio.",
         "Mínimo viable: 9 o 10 jugadores. Se reserva antes de la temporada. Nosotros cobramos y luego pagamos a la Real Sociedad, con contrato con el club de origen y con el destino. Devoluciones 0. Con familias consumidoras esa cláusula puede no ser válida: revisar con abogado. Precio y comisión por definir."),
        ("GEE (colegios privados en EEUU)", "3", "Familias de jugadores de 14 a 17 años que buscan high school privado en EEUU",
         "Dentro de la cualificación de Becas, como opción cuando encaja. Es un partner externo.",
         "Se menciona en la conversación de becas, no es un primer mensaje.",
         "Nada propio. Ficha aparte.", "Ficha GEE creada.", "Ficha pendiente.", "Dependemos del partner. Comprador distinto al de becas universitarias: ficha separada."),
        ("Oportunidades profesionales (Alemania y España) y Player Development", "4 (sin estructurar)", "Jugadores 16 a 22 años con nivel profesional posible",
         "No hay outreach. Se recoge interés que llegue por Instagram.", "Ninguno todavía.", "Apuntar interés en 'Oportunidades y notas'.", "Ninguno.", "Ninguno.",
         "Exposición legal con agentes FIFA y menores: usar siempre agente licenciado y abogado. No empezar hasta tener estructura."),
        ("Transversal: marca y canales", "Constante", "Todos",
         "Instagram (10.000 seguidores a fin de 2026), LinkedIn (perfil terminado y deck público subido), web alwaysup.es, Calendly (pendiente de tu horario).",
         "Siempre la misma promesa: experiencias reales con clubes profesionales.", "3 stories o posts por semana. 10 minutos de LinkedIn en días alternos.",
         "Sesión de redes el 17/10 y plan de 4 semanas.", "Perfiles y deck.", "Sin fotos de menores identificables."),
    ]
    for i, row in enumerate(rows, 5):
        for j, v in enumerate(row, 1):
            c = ws.cell(row=i, column=j, value=v)
            c.alignment = Alignment(wrap_text=True, vertical="top")
            c.border = BORDER
            c.font = Font(size=10, bold=(j == 1))
        ws.cell(row=i, column=2).fill = PatternFill("solid", fgColor=(LGRN if row[1].startswith("1") else LYEL if row[1].startswith("2") else GREY))
        ws.row_dimensions[i].height = max(est_height(row[3], 46), est_height(row[5], 44), est_height(row[8], 40), 60)
    ws.freeze_panes = "B5"
    ws.sheet_properties.tabColor = NAVY


VERIF = [
    ("Keadue Rovers FC (Girls)", "keadueroversfc@gmail.com", "keadueroversfc.com, web activa el 30/10/2026", "Pendiente", "Alta (correo del club)", "Facebook del club"),
    ("Carrigaline United AFC", "cuafc.sec@gmail.com", "carrigaline.clubzap.com/about", "Pendiente", "Alta (correo del club)", "Redes del club"),
    ("Letterkenny Rovers FC", "info@letterkennyroversfc.ie", "Pie de letterkennyroversfc.ie; dominio con MX", "Pendiente", "Alta (correo del club)", "Redes del club"),
    ("Dalkey United FC", "chairman@dalkeyunited.ie", "Boletín del club de 2024; dominio con MX", "Pendiente", "Media (correo de 2024; mirar rebote)", "media@dalkeyunited.ie"),
    ("Pannal Ash JFC", "Formulario: pannal-ash.co.uk/contact", "Comité en pannal-ash.co.uk/about-us/club-contacts; sin email publicado", "Pendiente", "Alta (formulario)", "Redes del club"),
    ("New York Soccer Club", "christian.gonzalez@newyorksoccerclub.org", "newyorksoccerclub.org/staff; dominio con MX", "Pendiente", "Alta", "LinkedIn; info@newyorksoccerclub.org"),
    ("Downtown United Soccer Club", "info@dusc.net", "dusc.net/about-us/contact; directores en dusc.net/about-us/staff/directors", "Pendiente", "Alta (correo del club)", "LinkedIn de Jose Luis Rebay"),
    ("Wisconsin International Soccer", "wisinternationalsoccer@gmail.com", "wisconsininternationalsoccer.com", "Pendiente", "Alta (correo del club)", "Formulario de su web"),
    ("United PDX", "info.unitedpdx@gmail.com", "unitedpdx.com/contact; directivos en unitedpdx.com/directors", "Pendiente", "Alta (correo del club)", "LinkedIn de Ryan Youngblood"),
    ("Colorado Rapids Youth Soccer (CRYSC International)", "jeff.oleck@rapidsyouthsoccer.org", "Página de giras internacionales del club (rapidsyouthsoccer.org/resources/international-soccer-tours); dominio con MX", "Pendiente", "Alta", "info@coloradostorm.com"),
    ("Home Farm FC", "homefarmfc@gmail.com", "Email del club en dbsportstours; enviado 13/10", "Entregado (sin rebote a las 21:30 de España)", "Alta", "Facebook del club"),
    ("Hastings United", "georgia.townsend@hastingsunited.com", "Directorio de la academia; enviado 13/10", "Entregado (sin rebote)", "Alta", "Instagram del club"),
    ("Søreide IL", "fotball@soreideil.no", "soreideil.no/fotball/kontaktinformasjon (publicado por el club)", "Pendiente de enviar", "Alta", "Facebook del club"),
    ("Holbeach United (Callum Lawe)", "callum@holbeachunitedacademy.com", "holbeachunitedcsa.org.uk/contact. ATENCIÓN: Callum Lawe dejó el club (lincsonline, ago 2026) y se fue a Abu Dhabi", "Enviado 14/10, probablemente sin lector", "Baja: persona ya no está", "dan@holbeachunitedacademy.com (Dan Lester)"),
    ("Holbeach United (Dan Lester)", "dan@holbeachunitedacademy.com", "Director y responsable de educación de la academia (búsqueda; coincide con el dominio de la academia)", "Pendiente de enviar el 21/10", "Media", "info@holbeachunitedcsa.org.uk"),
    ("Walnut Creek Surf (EEUU)", "mani@wcsc.org", "Página de staff del club (wcsc.org/club-operations)", "Pendiente: falta dirección postal de la empresa", "Alta", "Contacto del club en wcsc.org"),
    ("Chicago FC United (EEUU)", "info@chicagofcunited.com", "Contacto general del club; Jeff DeGroot es MLS Next Academy Director, sin email personal publicado", "Pendiente: falta dirección postal de la empresa", "Alta (general)", "Teléfono 847-386-6579"),
    ("Whitehaven AFC", "Luke.johnston@whitehavenafc.com", "Aparece como email de contacto del club en dos búsquedas. La web no lo muestra en texto (lo comprobé abriendo la página).", "Pendiente de enviar", "Media", "Facebook de Whitehaven AFC o teléfono +44 1946 692211"),
    ("Maidstone United", "info@maidstoneunited.co.uk", "Contacto general del club (búsqueda)", "Pendiente de enviar", "Media", "Teléfono 078 3585 4704 (Girls Development Centre) o redes"),
    ("IA Akranes", "kfia@ia.is", "Contacto del club (kfia.is y búsqueda)", "Pendiente de enviar", "Media-alta", "Facebook del club"),
    ("Virtu Academy", "info@virtuacademy.co.uk", "virtuacademy.co.uk (búsqueda)", "Pendiente de enviar", "Media", "Instagram del club"),
    ("Seacoast United (EEUU)", "iscott@seacoastunited.com", "Director de coaching según directorios de terceros (búsqueda); la web no lo publica en texto", "Pendiente: falta dirección postal de la empresa", "Media", "questions@seacoastunited.com"),
    ("Cedar Stars Academy (EEUU)", "phil.swenda@cedarstars.com", "Página de staff de Monmouth (cedarstars.com/monmouth-staff)", "Pendiente: falta dirección postal de la empresa", "Media-alta", "contactus@cedarstars.com"),
    ("IFA New England (EEUU)", "mhardiman@ifanewengland.com", "Contacto publicado por el club para consultas de chicos", "Pendiente: falta dirección postal de la empresa", "Media-alta", "Formulario de ifanewengland.com/contact-us"),
    ("Ballistic United (EEUU)", "jerrylosson@busc.org", "Página de staff MLS NEXT (busc.org/mls-next/staff)", "Pendiente: falta dirección postal de la empresa", "Media-alta", "Directorio busc.org/about/directory"),
    ("FC Delco (EEUU)", "info@fcdelco.org", "Contacto general publicado; Jeff Zaun es Director de MLS NEXT, email personal no encontrado", "Pendiente: falta dirección postal de la empresa", "Alta (general)", "Formulario de fcdelco.org/administration/contact-us"),
    ("Michigan Jaguars (EEUU)", "mo.hijazi@michiganjaguarsfc.com", "Página de staff de la sede de Dearborn; el club tiene varias sedes", "Pendiente: falta dirección postal de la empresa", "Media", "michiganjaguarsfc.com/club/staff"),
    ("Lou Fusz Athletic (EEUU)", "matt.mueller@loufuszathletic.com", "Directorio de staff del club (búsqueda)", "Pendiente: falta dirección postal de la empresa", "Media-alta", "loufuszathletic.com/inside-lfa/staff"),
    ("St. Louis Scott Gallagher (EEUU)", "strittschuh@slsgsoccer.com", "Página de MLS NEXT del club (slsgsoccer.com)", "Pendiente: falta dirección postal de la empresa", "Media-alta", "Formulario del club"),
    ("Cincinnati United (EEUU)", "rhands@cincinnatiunitedsc.com", "Directorio de coaching del club (búsqueda)", "Pendiente: falta dirección postal de la empresa", "Media", "cincinnatiunitedsc.com/contact-us"),
    ("Tampa Bay United (EEUU)", "fgonzalez@tbusc.com", "Directorio de staff del club (búsqueda)", "Pendiente: falta dirección postal de la empresa", "Media", "tbusc.com/about/staff"),
    ("Bethesda SC (EEUU)", "dbiss@bethesdasoccer.org", "Página del club (bethesdasoccer.org/derek-biss)", "Pendiente: falta dirección postal de la empresa", "Alta", "Contacto general del club"),
    ("Sockers FC Chicago (EEUU)", "admin@sockersfcchicago.com", "Contacto general publicado; Oleg Vatchev lleva MLS NEXT, email personal no encontrado", "Pendiente: falta dirección postal de la empresa", "Alta (general)", "sockersfcchicago.com/contact-us"),
    ("Ross Juniors FC", "info@rossjuniorsfc.com", "rossjuniorsfc.com/committee, comité 2026/27 (Jim Loftus, presidente). Comprobado en la web el 2/11.", "Pendiente de enviar", "Alta", "Formulario de rossjuniorsfc.com/location"),
    ("St Kevin's FC (Dublín)", "admin@skbfc.com", "stkfc.ie/club-contacts (Sharon Mitchell, administradora; Ken Donohoe, Football & Facilities Director). Comprobado el 2/11.", "Pendiente de enviar", "Alta", "neilfox@skbfc.com (relaciones públicas)"),
    ("Ballymun United FC", "boconnor@ballymununitedfc.com", "Directorios DDSL y Dublin GAA; la web oculta el email y no nombra cargos", "Pendiente de enviar", "Media", "Teléfono 01 8427311 o Facebook del club"),
    ("Bollington United FC", "chair@bollingtonunited.co.uk", "bollingtonunited.co.uk/bollington-united-committee (David Spruce, Chairperson). Comprobado el 2/11.", "Pendiente de enviar", "Alta", "hello@bollingtonunited.co.uk"),
    ("Cramond FC (Girls)", "Solo formulario", "cramondfootballclub.com/contact no publica email ni nombres", "Pendiente de enviar", "Alta (formulario)", "Facebook de Cramond FC"),
    ("NJ14 International (EEUU)", "international@nj14soccerclub.com", "nj14international.com (según buscador); la web no se pudo leer entera", "Pendiente: falta dirección postal de la empresa", "Media-alta", "ashley@nj14soccerclub.com (entrenadora)"),
    ("NY Empire FC (EEUU)", "Solo formulario", "nyempirefc.com/about (Rob Mannino, presidente). Sin email publicado.", "Pendiente: falta dirección postal de la empresa", "Alta (formulario)", "LinkedIn de Rob Mannino"),
    ("ALBION SC Santa Monica (EEUU)", "info@albionscsantamonica.org", "albionscsantamonica.org (Federico Bianchi, Executive Director). Comprobado el 2/11.", "Pendiente: falta dirección postal de la empresa", "Alta", "Teléfono (310) 954-0803"),
    ("Capital Valley FC (EEUU)", "info@capvalleyfc.com", "Web del club según buscador (Dan Cox, Director of Coaching); no se pudo abrir", "Pendiente: falta dirección postal de la empresa", "Media", "Redes del club"),
    ("Fort Lauderdale United (EEUU)", "thiago@ftlutd.com", "Página de contacto y nota de prensa del club según buscador (Thiago Oliveira, Academy Director)", "Pendiente: falta dirección postal de la empresa", "Media", "youth@ftlutd.com"),
    ("FC Porte d'Aquitaine", "math.bachowski.mb@gmail.com", "Responsable técnico de jóvenes según directorio (búsqueda). Gmail personal.", "Pendiente de enviar", "Media", "Email oficial del club en la FFF: 560792@lfna.fr"),
]


def sheet_verif(wb):
    ws = fresh(wb, "Verificación", 4)
    title(ws, "Verificación de contactos (control de calidad)",
          "Qué he comprobado de cada dirección y con qué fiabilidad. Importante: ningún método permite saber al 100 % que un buzón existe hasta enviar. "
          "Por eso, tras cada envío miras los rebotes a los pocos minutos (tarea diaria del calendario). «Dominio recibe correo» significa que el dominio tiene servidor de correo activo.", span=7)
    head(ws, 4, ["Club", "Email", "Fuente", "Dominio recibe correo", "Estado", "Fiabilidad", "Plan B si falla"], [24, 36, 56, 18, 28, 12, 46])
    for i, (club, em, src, st, conf, planb) in enumerate(VERIF, 5):
        mx = dig_mx(em.split("@")[1]) if "@" in em else "No aplica"
        vals = [club, em, src, mx, st, conf, planb]
        for j, v in enumerate(vals, 1):
            c = ws.cell(row=i, column=j, value=v)
            c.alignment = Alignment(wrap_text=True, vertical="top")
            c.border = BORDER
            c.font = Font(size=10)
        ws.cell(row=i, column=6).fill = PatternFill("solid", fgColor=(LGRN if conf == "Alta" else LYEL))
        ws.row_dimensions[i].height = est_height(src, 56, 30)
    r = 5 + len(VERIF) + 1
    notes = ["A revisar antes de su envío (4/11): Tampa Bay United. En LinkedIn aparece Jorge Zavala como Director of the MLS NEXT Homegrown Program, así que Fernando Gonzalez puede haber cambiado de puesto.", "Descartados el 4/11 por no tener email verificable: West Cork Academy (David Hall, buen perfil: probar por Facebook), Strikers FC Irvine, Ballymoney United, Moyola Park, Chapeltown Juniors y MEK Galaxy.", "Descartados el 2/11: Washington United (la web del club está caída y no hay certeza de que sea el de la Costa Daurada), Athy Town AFC (email antiguo sin confirmar; probar por Facebook), Lower Ormond (sin contacto), South Bay United y California Republic SC (sin datos fiables).", "Descartados tras investigar (13/10): Morecambe Hawks United (equipo local pequeño, no encaja), Team ALTI (sin datos fiables), Lower Ormond (existe en la lista de Semana Santa pero no encuentro contacto).",
             "Excelsior Rotterdam: club profesional con academia (Joep Breimer, jefe de desarrollo de la cantera). Perfil distinto, prioridad baja."]
    for n in notes:
        ws.cell(row=r, column=1, value=n)
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=7)
        ws.cell(row=r, column=1).alignment = Alignment(wrap_text=True, vertical="top")
        ws.row_dimensions[r].height = 32
        r += 1
    ws.sheet_properties.tabColor = NAVY


def sheet_linkedin(wb, sends):
    saved = read_saved(wb, "LinkedIn - Conexiones", (2, 3), (8, 9))
    ws = fresh(wb, "LinkedIn - Conexiones", 4)
    title(ws, "LinkedIn: conexiones con decisores (se hacen a mano)",
          "Método desde el 10/11: conecta SIN nota (la cuenta gratis tiene pocas notas). Si la columna D tiene enlace, entra directo. Si no, busca el club en LinkedIn, abre la pestaña Personas y conecta con 2 o 3 decisores (Director of Coaching, Technical Director, Executive Director o Club Director). "
          "Cuando acepten, mándales el mensaje de la columna F (los mensajes a contactos son gratis). Apunta en Notas con quién has conectado. Se puede conectar antes de la fecha, pero el mensaje se manda después de que salga el email al club. No se automatiza.", span=9)
    head(ws, 4, ["Fecha", "Persona", "Club", "Perfil (enlace o qué buscar)", "Fiabilidad", "Mensaje cuando acepte (copiar y pegar)", "Cargo / quién es", "Hecho", "Notas"],
         [11, 20, 26, 52, 38, 70, 34, 12, 30])
    people = {}
    for p in PROSPECTS + PROSPECTS_US:
        people[p["key"]] = p
    r = 5
    for x in sends:
        if x["kind"] != "LinkedIn conectar" or x["date"] < D(2026, 10, 19):
            continue
        p = people.get(x["key"], {})
        link = x["li_link"]
        if str(link).startswith("Pega en el buscador"):
            link = "Busca «%s» en LinkedIn > Personas. Conecta con %s si aparece y con 1 o 2 decisores más (Director of Coaching, Technical Director, Executive Director, Club Director)." % (label(x["club"]), x["to"])
        us = p in PROSPECTS_US
        msg = ("Thanks for connecting! I'm Joel, I run Always Up%s. We take youth teams for training weeks in Spain, at Atlético de Madrid and Real Sociedad, with games against Spanish academy teams. "
               "Would a trip like that fit any of your teams in 2027? Happy to send the details. Joel") % (" here in New York" if us else "")
        vals = [x["date"], x["to"], label(x["club"]), link, x["li_conf"], msg, p.get("person", "") or x.get("person_txt", ""), None, None]
        k = (x["to"], label(x["club"]))
        old = saved.get(k)
        if old:
            vals[7], vals[8] = old
        for i, v in enumerate(vals, 1):
            c = ws.cell(row=r, column=i, value=v)
            c.alignment = Alignment(wrap_text=True, vertical="top"); c.border = BORDER; c.font = Font(size=10)
        ws.cell(row=r, column=1).number_format = "DD/MM/YYYY"
        ws.cell(row=r, column=1).fill = PatternFill("solid", fgColor="F3E8FF")
        ws.row_dimensions[r].height = max(est_height(msg, 70), est_height(link, 52), est_height(x["li_conf"], 38), 48)
        r += 1
    dv = DataValidation(type="list", formula1='"Pendiente,Hecho,Saltado"', allow_blank=True)
    ws.add_data_validation(dv)
    for rr in range(5, r):
        if ws.cell(row=rr, column=8).value is None:
            ws.cell(row=rr, column=8, value="Pendiente")
        dv.add(ws.cell(row=rr, column=8))
    ws.freeze_panes = "A5"
    ws.sheet_properties.tabColor = "7B3FA0"


def apply_registro(wb):
    """Aplica registro.json (lo que ha pasado de verdad) al Excel: estados de clubes, 'Hecho' en textos y tareas hechas."""
    import json
    path = os.path.join(HERE, "registro.json")
    if not os.path.exists(path):
        return
    reg = json.load(open(path, encoding="utf-8"))
    people = {p["key"]: p for p in PROSPECTS + PROSPECTS_US}
    sa, sb, tx, cal = wb["Segmento A - Clubes"], wb["Segmento B - America"], wb["Textos para copiar"], wb["Calendario diario"]
    for e in reg.get("envios", []):
        p = people.get(e["key"])
        if not p:
            continue
        d = dt.datetime.strptime(e["date"], "%Y-%m-%d")
        for ws, col_estado in ((sa, 9), (sb, 8)):
            for r in range(6, ws.max_row + 1):
                if ws.cell(row=r, column=1).value == p["club"]:
                    ws.cell(row=r, column=col_estado, value="Enviado")
                    cf = 13 if ws is sa else 12
                    ws.cell(row=r, column=cf, value=d); ws.cell(row=r, column=cf + 1, value=d)
                    ws.cell(row=r, column=cf).number_format = "DD/MM/YYYY"; ws.cell(row=r, column=cf + 1).number_format = "DD/MM/YYYY"
        for r in range(5, tx.max_row + 1):
            if tx.cell(row=r, column=4).value == p["club"] and tx.cell(row=r, column=5).value == e["kind"]:
                tx.cell(row=r, column=10, value=d); tx.cell(row=r, column=10).number_format = "DD/MM/YYYY"
    for e in reg.get("textos", []):
        for r in range(5, tx.max_row + 1):
            if tx.cell(row=r, column=4).value == e["club"] and tx.cell(row=r, column=6).value == e["to"]:
                if e.get("date"):
                    tx.cell(row=r, column=10, value=dt.datetime.strptime(e["date"], "%Y-%m-%d")); tx.cell(row=r, column=10).number_format = "DD/MM/YYYY"
                if e.get("nota"):
                    tx.cell(row=r, column=11, value=e["nota"])
        li = wb["LinkedIn - Conexiones"]
        for r in range(5, li.max_row + 1):
            if li.cell(row=r, column=2).value == e["to"]:
                if e.get("date"):
                    li.cell(row=r, column=8, value="Hecho")
                if e.get("nota"):
                    li.cell(row=r, column=9, value=e["nota"])
    for club, estado, nota in reg.get("clubes", []):
        for r in range(6, sa.max_row + 1):
            if sa.cell(row=r, column=1).value == club:
                sa.cell(row=r, column=9, value=estado)
                old = str(sa.cell(row=r, column=15).value or "")
                if nota not in old:
                    sa.cell(row=r, column=15, value=(old + " | " + nota).strip(" |"))
    # 22/11/2026: cada envío del registro cierra su fila «ENVIAR ...» del calendario (misma fecha o anterior), sin apuntarlo dos veces.
    for e in reg.get("envios", []):
        p = people.get(e["key"])
        if not p:
            continue
        d = dt.datetime.strptime(e["date"], "%Y-%m-%d").date()
        tarea = "ENVIAR %s a %s" % (e["kind"].lower(), label(p["club"]))
        for r in range(5, cal.max_row + 1):
            a = cal.cell(row=r, column=1).value
            fecha = a.date() if isinstance(a, dt.datetime) else a
            if isinstance(fecha, dt.date) and fecha <= d and cal.cell(row=r, column=5).value == tarea and cal.cell(row=r, column=9).value == "Pendiente":
                cal.cell(row=r, column=9, value="Hecho")
                if not cal.cell(row=r, column=10).value:
                    cal.cell(row=r, column=10, value=e.get("nota"))
    # 23/11/2026: lo que hace el Turno se cierra solo con pruebas (envíos registrados, informe del día, correos de campaña).
    dias_envio = {e["date"] for e in reg.get("envios", [])}
    inf_dir = os.path.join(HERE, "..", "..", "03-operations", "informes")
    dias_informe = {f[:10] for f in os.listdir(inf_dir) if re.fullmatch(r"\d{4}-\d{2}-\d{2}\.md", f)} if os.path.isdir(inf_dir) else set()
    camp = os.path.join(HERE, "campanas_enviados.json")
    dias_campana = {h["fecha"] for h in json.load(open(camp, encoding="utf-8"))} if os.path.exists(camp) else set()
    reglas = (("Confirmar que salieron los correos de hoy", dias_envio, "Comprobado por el turno: los envíos del día están en Enviados y en registro.json"),
              ("Revisión diaria", dias_informe, "Hecha por el turno: ver el informe del día en 03-operations/informes/"),
              ("Correos a entrenadores de JUCO", dias_campana, "Enviados por envio_campana.py: ver campanas_enviados.json"))
    for r in range(5, cal.max_row + 1):
        a_ = cal.cell(row=r, column=1).value
        fecha = a_.date() if isinstance(a_, dt.datetime) else a_
        if not isinstance(fecha, dt.date) or cal.cell(row=r, column=9).value != "Pendiente":
            continue
        for pref, dias, nota in reglas:
            if (cal.cell(row=r, column=5).value or "").startswith(pref) and fecha.isoformat() in dias:
                cal.cell(row=r, column=9, value="Hecho")
                if not cal.cell(row=r, column=10).value:
                    cal.cell(row=r, column=10, value=nota)
    for t in reg.get("tareas", []):
        d = dt.datetime.strptime(t["date"], "%Y-%m-%d").date()
        for r in range(5, cal.max_row + 1):
            a = cal.cell(row=r, column=1).value
            title_ = cal.cell(row=r, column=5).value or ""
            fecha = a.date() if isinstance(a, dt.datetime) else a
            if fecha == d and title_.startswith(t["task"]):
                cal.cell(row=r, column=9, value=t.get("estado", "Hecho"))
                if not cal.cell(row=r, column=10).value:
                    cal.cell(row=r, column=10, value=t.get("nota"))


def sheet_readme(wb):
    ws = fresh(wb, "LEEME", 0)
    ws.column_dimensions["A"].width = 24
    ws.column_dimensions["B"].width = 110
    ws["A1"] = "Always Up: CRM y plan de captación"
    ws["A1"].font = Font(bold=True, size=16, color=NAVY)
    ws["A2"] = "VERSIÓN %s. Si no ves esta fecha, tienes una copia antigua: cierra Excel sin guardar y abre 01-clients/crm-ventas.xlsx. Empieza por la pestaña Calendario diario." % VERSION
    ws["A2"].font = Font(italic=True, color="555555")
    blocks = [
        ("TU RUTINA", ""),
        ("Cada mañana (15 min)", "Abre Calendario diario. Hoy sale en amarillo. Haz lo que diga, marca Hecho. Revisa bandeja, Instagram y WhatsApp."),
        ("La víspera (20 min)", "Prepara los correos del día siguiente. Si tu correo permite programar, déjalos programados. Si no, los envías a mano a las 07:30 de Nueva York. El calendario te dice cuáles y de dónde copiar el texto."),
        ("Cada viernes (20 min)", "Revisión semanal: cuéntame respuestas, rebotes y llamadas. Yo actualizo el plan y preparo la siguiente tanda."),
        ("Becas e investigación", "Los llevo yo. Tú me pegas por el chat lo que te llegue por Instagram o WhatsApp, y te devuelvo la respuesta, la próxima acción y la fecha para copiar y pegar. En cada revisión del viernes añado más clubes."),
        ("PESTAÑAS", ""),
        ("Calendario diario", "Tu lista de tareas por día, con hora, pasos y dónde está el texto. Es lo único que necesitas mirar a diario."),
        ("Textos para copiar", "Todos los correos, notas de LinkedIn y mensajes, listos para pegar. Incluye respuestas tipo para cuando contesten."),
        ("LinkedIn - Conexiones", "Las personas con las que conectar en LinkedIn: enlace o qué buscar, nota para copiar y fecha. Se hacen a mano."),
        ("Hoy", "Panel con números (se calculan solos desde las pestañas de segmento)."),
        ("Plan por servicio", "Cómo conseguimos clientes en cada servicio y en qué orden."),
        ("Verificación", "De dónde sale cada email y qué tan fiable es."),
        ("Segmento A / B / C", "Las listas de clubes (A), universidades y clubes de América (B) y leads de becas (C). Actualiza Estado y Fecha de último contacto."),
        ("Dashboard, LinkedIn, Oportunidades", "Fotos del embudo, registro de LinkedIn y notas sueltas."),
        ("COMO Y CUANDO ENVIAR", ""),
        ("Qué se ha comprobado (14/10/2026)", "El envío programado con Mail de Apple SÍ sale: llegó con Mail abierto, con Mail cerrado y con el Mac en reposo. Puede retrasarse unos 10 minutos y no avisa. Los correos programados del 14/10 sí salieron (Holbeach, 04:41)."),
        ("Por qué parecía que no salían", "El correo enviado se guarda en carpetas distintas según el programa: 'Sent' (Outlook), 'INBOX.Sent' (servidor) y 'Sent Messages' (Mail). No lo ves donde miras. Para comprobar: Outlook > buscador > escribe el destinatario > All folders."),
        ("Cómo se programa", "Mail: correo nuevo, pega todo, flecha junto a Enviar > Enviar más tarde > fecha y hora de la columna 'Programar para (NY)'. Se programa la víspera por la tarde."),
        ("Regla para no duplicar", "Una vez programado un correo, no lo envíes a mano. A las 08:00 busca al destinatario en todas las carpetas: si aparece, marca Hecho; solo si no aparece, lo envías a mano."),
        ("Control", "La fuente de verdad es esta hoja: columna 'Hecho (fecha real)' de 'Textos para copiar' y el CRM. No dependas de la carpeta Enviados de ningún programa."),
        ("Truco opcional", "Pon tu Gmail personal en copia oculta (CCO) de cada correo a un club: recibirás una copia como prueba de que salió, y verás en Gmail si entra en bandeja. El club no lo ve."),
        ("TUS FRANJAS DE LLAMADA", ""),
        ("Lo que tienes en Calendly (hora Nueva York)", "Dom 12:00 a 17:00 | Lun 17:30 a 21:00 | Mar 13:00 a 19:00 | Mié 11:00 a 12:30 | Jue 17:00 a 21:00 | Vie 14:00 a 18:00 | Sáb no disponible."),
        ("Clubes de Europa (+5 h en UK e Irlanda, +6 h en Noruega, Francia y Países Bajos; +4 y +5 del 25 al 31/10)", "Sirven: Martes 13:00 a 15:00 (18:00 a 20:00 en UK, buen horario para comités de voluntarios) y Miércoles 11:00 a 12:30 (16:00 a 17:30 en UK). Mal: Lunes y Jueves por la tarde (ya es de madrugada allí), Viernes (noche) y Domingo (tarde de domingo)."),
        ("Familias de América (México, Latinoamérica, EEUU)", "Sirven: Lunes y Jueves por la tarde y Martes 17:00 a 19:00."),
        ("Calendly: no hace falta tocarlo", "Calendly enseña a cada persona los huecos en SU hora, y elige ella. Para familias de becas sirve tal cual. Para clubes, lo normal es proponer tú dos horarios concretos de esta tabla en el email de respuesta (más cómodo para ellos y sin herramienta). El enlace queda como alternativa."),
        ("REGLAS QUE NO SE ROMPEN", ""),
        ("Nunca", "Adjuntos en el primer correo. Nombrar al partner de becas. Prometer becas o fichajes. Inventar urgencia. Discutir precio por escrito sin tu decisión."),
        ("Si contestan", "Paras la cadencia de ese club y abres 'Respuestas tipo' (hoja Textos para copiar). Menos de 4 horas de respuesta en horario del club."),
        ("Si un correo rebota", "Me lo dices; busco otra dirección del club y te la dejo preparada."),
        ("Colores", "Azul claro = email 1, amarillo = follow-up 1, naranja = follow-up 2, gris = cierre, lila = LinkedIn o redes, rojo = pendiente atrasado."),
    ]
    r = 4
    for a, b in blocks:
        if b == "":
            ws.cell(row=r, column=1, value=a)
            ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=2)
            ws.cell(row=r, column=1).fill = PatternFill("solid", fgColor=NAVY)
            ws.cell(row=r, column=1).font = Font(bold=True, color="FFFFFF")
            ws.row_dimensions[r].height = 22
        else:
            ws.cell(row=r, column=1, value=a).font = Font(bold=True, size=10)
            ws.cell(row=r, column=2, value=b).font = Font(size=10)
            for cc in (1, 2):
                ws.cell(row=r, column=cc).alignment = Alignment(wrap_text=True, vertical="top")
                ws.cell(row=r, column=cc).border = BORDER
            ws.row_dimensions[r].height = est_height(b, 110, 20)
        r += 1
    ws.sheet_properties.tabColor = RED


def update_segment_a(wb, sends):
    sa = wb["Segmento A - Clubes"]
    by_name = {sa.cell(row=r, column=1).value: r for r in range(6, 60) if sa.cell(row=r, column=1).value}
    next_row = max(by_name.values()) + 1
    for p in PROSPECTS:
        r = by_name.get(p["club"])
        if r is None:
            r = next_row
            next_row += 1
            for cidx in range(1, 17):
                src, dst = sa.cell(row=16, column=cidx), sa.cell(row=r, column=cidx)
                dst._style = copy_style(src._style)
            sa.cell(row=r, column=1, value=p["club"])
            sa.cell(row=r, column=2, value=p.get("pais"))
            sa.cell(row=r, column=3, value=p.get("cat"))
            sa.cell(row=r, column=4, value=p.get("motivo"))
            sa.cell(row=r, column=5, value=p.get("fuente"))
            sa.cell(row=r, column=16, value="1er email: nada adjunto, solo texto con firma. Si pide información: deck de empresa + ficha Team Experience. Tras la llamada: propuesta escrita.")
        mine = [x for x in sends if x["key"] == p["key"]]
        e1 = next((x for x in mine if x["kind"] in ("Email 1", "Formulario web")), None)
        fu1 = next((x for x in mine if x["kind"] == "Follow-up 1"), None)
        sa.cell(row=r, column=7, value=p["to"])
        if p.get("person"):
            sa.cell(row=r, column=6, value=p["person"])
        sa.cell(row=r, column=11, value=p["subj"])
        advanced = sa.cell(row=r, column=9).value in ("Enviado", "Respondido", "Llamada agendada", "Llamada realizada", "Cerrado", "Perdido", "En negociación", "Solo info")
        if advanced:
            if sa.cell(row=r, column=9).value == "Enviado" and fu1:
                sa.cell(row=r, column=10, value="Follow-up 1 el %s en el mismo hilo. Textos en la hoja 'Textos para copiar'." % fu1["date"].strftime("%d/%m/%Y"))
        elif e1:
            sa.cell(row=r, column=9, value="Listo para enviar")
            sa.cell(row=r, column=10, value="Enviar el %s. Hora y textos en la hoja 'Textos para copiar'." % e1["date"].strftime("%d/%m/%Y"))
            sa.cell(row=r, column=12, value=e1["body"])
        elif fu1:
            sa.cell(row=r, column=10, value="Follow-up 1 el %s en el mismo hilo. Textos en la hoja 'Textos para copiar'." % fu1["date"].strftime("%d/%m/%Y"))
    # notas puntuales
    def setnote(name, text, append=False):
        r = by_name.get(name)
        if r:
            old = sa.cell(row=r, column=15).value or ""
            sa.cell(row=r, column=15, value=(old + " | " + text) if (append and old) else text)
    setnote("Søreide IL", "13/10/2026: el email 1 REBOTÓ (ungdomsutvalget@soreideil.no reenvía a una cuenta inexistente en bergensskolen.com). Contactos reales en soreideil.no/fotball/kontaktinformasjon. Reenvío el 14/10 a fotball@soreideil.no.")
    setnote("Whitehaven AFC (Juniors Girls U13-U15)", "Confirmado el 4/11/2026 que sigue de Chairman y director (Companies House y web del club). Email de Luke Johnston (presidente) sacado de buscadores; la web no lo muestra. Si rebota: Facebook o teléfono +44 1946 692211.")
    setnote("Lower Ormond", "13/10/2026: aparece como club de Inglaterra en la edición de Semana Santa de la Costa Daurada Cup. No encuentro contacto fiable.", True)
    setnote("Excelsior Rotterdam", "13/10/2026: club profesional con academia. Perfil distinto, prioridad baja.")
    setnote("Morecambe Hawks", "13/10/2026: solo equipo local pequeño de liga amateur. Descartado.")
    r = by_name.get("Leonardo Uren / equipo (Brasil) — posible partner, no solo cliente")
    if r:
        sa.cell(row=r, column=9, value="Perdido")
        sa.cell(row=r, column=10, value="Decisión de Joel (13/10/2026): no insistir. Reabrir solo si él escribe.")
        sa.cell(row=r, column=15, value=(sa.cell(row=r, column=15).value or "") + " | 13/10/2026: Joel decide no reactivar: varios intentos y las dos últimas sin respuesta.")
    # Segmento B: clubes de EEUU preparados
    sb = wb["Segmento B - America"]
    exist = {sb.cell(row=r, column=1).value: r for r in range(6, 80) if sb.cell(row=r, column=1).value}
    nxt = max(exist.values()) + 1 if exist else 6
    for p in PROSPECTS_US:
        r = exist.get(p["club"])
        if r is None:
            r = nxt; nxt += 1
            for cidx in range(1, 16):
                src, dst = sb.cell(row=6, column=cidx), sb.cell(row=r, column=cidx)
                dst._style = copy_style(src._style)
        mine = [x for x in sends if x["key"] == p["key"]]
        e1 = next((x for x in mine if x["kind"] in ("Email 1", "Formulario web")), None)
        sb.cell(row=r, column=1, value=p["club"]); sb.cell(row=r, column=2, value=p["pais"]); sb.cell(row=r, column=3, value=p["cat"])
        sb.cell(row=r, column=4, value=p["motivo"]); sb.cell(row=r, column=5, value=p["fuente"]); sb.cell(row=r, column=6, value=p["person"]); sb.cell(row=r, column=7, value=p["to"])
        cur = sb.cell(row=r, column=8).value
        if cur not in ("Enviado", "Respondido", "Llamada agendada", "Llamada realizada", "Cerrado", "Perdido"):
            if e1:
                sb.cell(row=r, column=8, value="Listo para enviar")
                sb.cell(row=r, column=9, value="Enviar el %s. Hora y textos en 'Textos para copiar'." % p["e1"].strftime("%d/%m/%Y"))
                sb.cell(row=r, column=10, value=p["subj"]); sb.cell(row=r, column=11, value=e1["body"])
            else:
                sb.cell(row=r, column=8, value="Pendiente investigar")
                sb.cell(row=r, column=9, value="Falta la dirección postal de Quality Servix Premium SL para poder enviar a EEUU (ley CAN-SPAM). Fecha prevista: %s." % p["e1"].strftime("%d/%m/%Y"))
        sb.cell(row=r, column=15, value="1er email: nada adjunto, solo texto. Si pide información: deck de empresa + ficha Team Experience.")
    # Hoy: metas realistas
    h = wb["Hoy"]
    h["A11"].value = "Métrica"; h["B11"].value = "Meta semanal"
    h["A12"].value = "Nuevos clubes/academias investigados con decisor y email verificados"; h["B12"].value = "10"
    h["A13"].value = "Emails de outreach nuevos enviados"; h["B13"].value = "5 a 8"
    h["A14"].value = "Conexiones de LinkedIn con nota personalizada"; h["B14"].value = "5"


def update_segment_c(wb):
    """Estado real de los leads de becas (4/11/2026). Joel: no hay conversaciones activas salvo Omar."""
    ws = wb["Segmento C - Becas"]
    hoy = dt.datetime(2026, 11, 4)
    OMAR = "4/11: Omar reaparece y manda vídeos de octubre de los dos (canales de YouTube de Gabriel y Rafael). Se pasan a David para la valoración y se le piden notas, año de graduación e inglés. | Omar contesta el 4/11: terminan la prepa en junio de 2027; Duolingo Rafael 105 y Gabriel 110; prefieren la misma universidad, abiertos a distintas si les beneficia. Faltan las notas. | 5/11: valoración de David: \"son duritos\"; opciones NJCAA por 15 a 18k o NCAA DIII por 25k (pendiente aclarar si es coste anual por jugador para la familia)."
    cambios = {
        "Omar Escamilla": ("Llamada realizada", "10/11: llamada hecha. Esperaba unas opciones parecidas a las que le mandamos. Los gemelos terminan el semestre en diciembre y deciden entonces; seguimos en contacto. Faltan las notas y un partido completo de cada uno.", OMAR),
        "Pavel Gomez": ("Cualificado", "10/11: llamada el jueves 12/11 a las 7. Busca JUCO o NAIA, sobre todo en Florida; los agentes le parecen caros. Padres no estarán. Joel decide el precio antes. Guion en 02-sales/guion-llamada-pavel.md.", "9/11: responde que la idea sigue en pie."),
        "Francisco Ferreira": ("Cualificado", "Último mensaje el 9/11. Si no contesta antes del 16/11, Perdido.", None),
        "Gonzalo Caro": ("Perdido", "La cuenta de Instagram no es la del lead. Joel busca el hilo de verano; si no aparece, se queda en Perdido.", "9/11: la cuenta contesta que no es Gonzalo y que no tiene su contacto."),
        "Tania Coeto": ("Perdido", "Cerrado. Despedida amable el 9/11.", "9/11: 'ya los planes cambiaron'."),
        "Anita": ("Cualificado", "Último mensaje el 9/11. Si no contesta antes del 16/11, Perdido.", None),
    }
    for r in range(5, ws.max_row + 1):
        nombre = str(ws.cell(row=r, column=1).value or "")
        if not nombre or nombre.startswith("Nombre"):
            continue
        hit = next((k for k in cambios if nombre.startswith(k)), None)
        if hit:
            etapa, prox, nota = cambios[hit]
            ws.cell(row=r, column=5, value=etapa); ws.cell(row=r, column=8, value=prox); ws.cell(row=r, column=9, value=hoy)
            if hit == "Omar Escamilla":
                ws.cell(row=r, column=6, value="Sí: vídeos de octubre de los dos")
            if nota and nota not in str(ws.cell(row=r, column=10).value or ""):
                ws.cell(row=r, column=10, value=(str(ws.cell(row=r, column=10).value or "") + " | " + nota).strip(" |"))
        elif ws.cell(row=r, column=5).value != "Perdido":
            ws.cell(row=r, column=5, value="Perdido")
            ws.cell(row=r, column=8, value="Frío: sin conversación activa (Joel, 4/11/2026). Si vuelve a escribir, pégaselo a Claude.")
            ws.cell(row=r, column=9, value=hoy)
    if not any(str(ws.cell(row=r, column=1).value or "").startswith("William Vielle-Peter") for r in range(5, ws.max_row + 1)):
        fila = ws.max_row + 1
        vals = ["William Vielle-Peter / viellepeterwilliam@gmail.com / 0749157716 (formulario de realsociedadirp.com)", "19", "Francia (juega en Labenne, a unos 50 km de San Sebastián)", "Regional 3 (R3)", "Nuevo", "Pedido", "Sin confirmar: falta vídeo", "Contestar hoy; esperar vídeo y datos. Respuestas de Enrique sobre precio, grupo y fechas.", hoy, "INTERNATIONAL PROGRAM, no becas. Pide 5 meses en San Sebastián (25.000 €). Pregunta admisión, precio, fechas, equipo y competición.", "Sin adjuntos hasta tener las respuestas de Enrique."]
        for i, v in enumerate(vals, 1):
            c = ws.cell(row=fila, column=i, value=v)
            if ws.max_row > 6:
                c._style = copy_style(ws.cell(row=fila - 1, column=i)._style)
    ws2 = wb["Oportunidades y notas"]
    for r in range(1, ws2.max_row + 1):
        if "Richard Clarke" in str(ws2.cell(row=r, column=3).value or ""):
            ws2.cell(row=r, column=5, value="Aceptó la conexión el 4/11. Mensaje pidiéndole 15 minutos el 6/11, sin vender nada.")
            ws2.cell(row=r, column=6, value="Conectado")
        if "Gonzalo Lamas" in str(ws2.cell(row=r, column=3).value or ""):
            ws2.cell(row=r, column=5, value="Tiene la propuesta. Estaba 10 días en Barcelona con un club. Joel le escribe el lunes 9/11, cuando haya vuelto a Buenos Aires.")
            ws2.cell(row=r, column=6, value="Propuesta enviada")


def main():
    sends = build_sends()
    rep_rows = [dict(club="-", kind="Plantilla", body=b, subj="") for _, b, _ in REPLIES]
    problems = validate(sends + rep_rows)
    if problems:
        for p in problems:
            print("PROBLEMA:", p)
        raise SystemExit("Corrige los textos antes de generar.")
    cal = build_calendar(sends)
    wb = openpyxl.load_workbook(CRM)
    if "Outreach - Copiar y pegar" in wb.sheetnames:
        del wb["Outreach - Copiar y pegar"]
    update_segment_a(wb, sends)
    update_segment_c(wb)
    sheet_calendar(wb, cal)
    sheet_texts(wb, sends)
    sheet_linkedin(wb, sends)
    sheet_services(wb)
    sheet_verif(wb)
    sheet_readme(wb)
    apply_registro(wb)
    order = ["LEEME", "Calendario diario", "Hoy", "Textos para copiar", "LinkedIn - Conexiones", "Plan por servicio", "Verificación", "Segmento A - Clubes",
             "Segmento B - America", "Segmento C - Becas", "Dashboard", "LinkedIn - Plan diario", "Oportunidades y notas"]
    wb._sheets = [wb[n] for n in order if n in wb.sheetnames] + [s for s in wb._sheets if s.title not in order]
    wb.active = 1
    wb.save(CRM)
    # md resumen
    out = os.path.join(HERE, "..", "..", "02-sales", "outreach-textos-generados.md")
    L = ["# Textos de outreach (generado)", "", "> Generado por `07-automations/outreach/generar_outreach.py`. No editar a mano: cambiar el script y ejecutarlo de nuevo. "
         "Los mismos textos están, ordenados por fecha, en la hoja `Textos para copiar` del CRM.", ""]
    for s in sends:
        if s["kind"] == "Email 1":
            L += ["## %s: email 1 (enviar %s a las %s hora Nueva York)" % (s["club"], s["date"].strftime("%d/%m/%Y"), local_to_ny(s["date"], s["tz"])), "",
                  "**Para:** %s" % s["to"], "", "**Asunto:** %s" % s["subj"], "", "```", s["body"], "```", ""]
    open(out, "w", encoding="utf-8").write("\n".join(L))
    print("OK. Tareas en calendario: %d, envíos: %d" % (len(cal), len(sends)))


def excel_abierto():
    """True si Joel tiene el Excel abierto (archivo de bloqueo ~$ o proceso con el archivo abierto)."""
    import subprocess
    if os.path.exists(os.path.join(os.path.dirname(CRM), "~$crm-ventas.xlsx")):
        return True
    try:
        r = subprocess.run(["lsof", "-t", os.path.abspath(CRM)], capture_output=True, text=True, timeout=60)
        return bool(r.stdout.strip())
    except Exception:
        return False


if __name__ == "__main__":
    import sys
    # --si-cerrado: lo usa el turno automático. No regenera nada si Joel tiene el Excel abierto (18/11/2026).
    if "--si-cerrado" in sys.argv and excel_abierto():
        print("NO REGENERADO: el Excel está abierto. No se toca.")
        sys.exit(0)
    main()

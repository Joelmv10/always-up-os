# Greystones 2027: propuesta y correo (19/11/2026)

> Greystones es nuestro único cliente recurrente (2024: Coach Experience y primera Team Experience; 2025: 4 equipos, 105.000 €). No tiene nada cerrado para 2027. Contacto: **Patrick** (tuvo a su hija Alexia a primeros de noviembre). Lo manda **Joel**, como el resto de mensajes a Patrick.

**Estado (Joel, 19/11/2026, noche): la propuesta NO sale de momento. 20/11: Enrique tiene que escribir ya (texto abajo).** Enrique les escribe primero para ver si quieren hacer algo en 2027. Precio orientativo que da Joel: **unos 1.500 $ por jugador, 5 días con el Atlético** (por confirmar). Cuando haya respuesta de Greystones, se ajusta el PDF con ese precio y con los cambios de Joel, y solo sale con su OK.

**PDF:** `01-clients/propuestas/Always-Up-Greystones-2027-Proposal.pdf` (2 páginas, 1,6 MB). Se genera con `07-automations/materiales/materiales.py greystones`; los precios están en `GREY_P5`, `GREY_P7` y siguientes.

## 20/11/2026: Enrique escribe ya (decisión de Joel)
Joel: "que Enrique escriba a Greystones lo antes posible". Semana Santa se reserva antes del 15/01, así que diciembre es el último mes útil. Sin precio por escrito: solo sondear equipos, fechas y número de jugadores. La propuesta en PDF sale después, con el OK de Joel.

**Correo o WhatsApp de Enrique a Patrick (inglés):**
```
Hi Patrick,

Congratulations again on Alexia, I hope you are all doing well.

We are starting to plan 2027 with Atlético and I wanted to check with you first. Would Greystones like to travel again next year, at Easter or in the summer? If Easter is an option, the club needs us to confirm by mid January so we can hold the residence.

If you can give me a first idea of which teams and roughly how many players, we will put together a proposal for you. Happy to have a quick call whenever it suits you.

Best regards,
Enrique
```

## Antes de mandarla: dos cosas que decide Enrique
1. **El precio de 5 días.** La propuesta pone "desde 1.950 € por jugador", que sale de la tarifa 2027 del Atlético (1.600 € la semana; 5 días, unos 1.250 € prorrateando) con nuestro margen del 35 %. **Ojo:** el ticket medio de las Team Experience rondaba los 1.500 $ por jugador (unos 1.400 €; dato de CLAUDE.md) y unos 26.250 € por equipo. 1.950 € es una subida de alrededor de un 35 a 40 %. Opciones:
   - Mantener 1.950 € y explicar que el Atlético ha subido su tarifa.
   - Precio de cliente fiel, por ejemplo 1.750 € (margen de un 29 %), a cambio de reservar Semana Santa antes del 15/01.
   - Esperar al precio real de 5 días que Enrique ha pedido al Atlético y recalcular.
2. **Que el Atlético tenga fechas** en Semana Santa (Domingo de Pascua: 28/03/2027) y en junio.

Cuando Enrique decida, se cambia el precio en el generador, se regenera el PDF (1 minuto) y se manda.

## Correo para Patrick (inglés)
**Asunto:** Greystones 2027: Easter and June at Atlético

```
Hi Patrick,

Hope you, Alexia and the family are all doing well.

I wanted to get ahead on 2027 for you. Atlético have sent us their programme for next year, so I've put together a short proposal for Greystones: the Madrid Week for your teams (5 or 7 days) and an option for your coaches to spend a couple of days with Atlético's coaching staff while the teams train. It's attached.

If Easter is on the cards, the club asks us to confirm by mid-January so we can hold the residence, so it would help to have a first idea before Christmas of which teams might travel and roughly how many players.

Would a quick call next week suit you? Happy to work around your schedule.

Best,
Joel
```

## Si prefiere WhatsApp (corto)
```
Hi Patrick, hope you're all doing well with Alexia! I've put together a short proposal for Greystones for 2027 (Easter and June at Atlético, plus an option for your coaches). Sending it over here. If Easter is a possibility, Atlético need us to confirm by mid-January. Happy to have a quick call whenever suits you.
```

## Después
- Si contesta: llamada de 15 minutos. Preguntas: qué equipos y edades, cuántos jugadores, fechas, presupuesto por jugador y si los entrenadores quieren el Staff Program.
- En la misma llamada, retomar lo que dejó pendiente el 4/11: presentarnos a 2 clubes de su liga y su testimonio firmado.

## 22/11/2026: estado del testimonio
- Patrick dejó en visto el último mensaje de Joel. Era el borrador del testimonio, con dos preguntas: cómo quiere que aparezcan su nombre y su cargo, y si podemos usar el nombre y el escudo del club. Acaba de ser padre, así que el silencio es normal.
- Joel no le vuelve a escribir. Enrique retoma la relación el 23/11 preguntando cómo está el club. Si sale el tema, solo pregunta si pudo ver el borrador. **Hasta que Patrick lo apruebe por escrito, no se usa el testimonio** ni la frase de Greystones en los correos de seguimiento.

## 23/11/2026: Patrick da permiso para usar el nombre del club
- Joel, 23/11: Patrick le ha dado a Enrique el OK para **usar el nombre de Greystones**. Desde hoy se puede nombrar al club en propuestas, presentaciones, correos y contenido. Ejemplo: "Greystones, en Irlanda, viaja con nosotros desde 2024".
- **Falta todavía confirmar dos cosas,** que Enrique puede preguntar cuando hable con él:
  - si podemos usar **la cita del testimonio** (el borrador que le mandó Joel) y con qué nombre y cargo;
  - si acepta que **otro club le contacte como referencia** ("Happy to put you in touch with them").
- El escudo del club, solo si lo autoriza expresamente.

## 24/11/2026: Patrick aprueba el testimonio con un cambio (Joel lo pasa el 28/11)
Patrick, palabra por palabra: "Change it to we gained promotion to the Major division for the first time ever. We had other teams win leagues. So don't want them to be pissed off lol."

- **No fue la primera liga:** fue **el primer ascenso a la Major division** de la historia del club. Otros equipos del club sí habían ganado ligas. El 28/11 se ha corregido en todos los textos: los correos del generador, las fichas en PDF, el deck, la presentación para socios y los documentos de ventas. Los correos que ya salieron antes llevaban la frase anterior, y eso no se puede cambiar.
- **El club se llama Sporting Greystones FC.** Patrick Woods, Director of Football, según su firma.
- **Testimonio aprobado:**
  > We've been travelling to Spain with Always Up since 2024, with our teams and our coaches. The players train at Atlético de Madrid's facilities, play local academy sides and live like professionals for a week, and it gives them the belief that they're special. In 2026 we gained promotion to the Major division for the first time ever, and there's no doubt the Atlético experience played its part. Everything is organised for you from start to finish, which means a lot when you're responsible for a group of kids. I'd recommend Always Up to any club.
  >
  > Patrick Woods, Director of Football, Sporting Greystones FC
- **Falta todavía:**
  - el escudo del club;
  - si acepta que otro club le contacte como referencia.

## 07/12/2026: guion de la videollamada con Patrick (a partir del 15/12, Joel ya en España)
> Preparado por el turno de Claude. Es la llamada con más dinero detrás de todo el objetivo común: 4 equipos en 2025 fueron 105.000 €. Dura 25 minutos. Habla Joel; Enrique entra en precio y fechas del Atlético.

**Antes de la llamada (Joel, el día antes):**
- Tener el precio de 5 y 7 días que sale de la sesión de precios del 09/12. Política: en la videollamada se da el precio exacto; la propuesta por escrito va después.
- Confirmar con Enrique que el Atlético tiene plazas en Semana Santa (Domingo de Pascua, 28/03/2027) y en junio.
- Tener abierto el PDF de la propuesta (`Always-Up-Greystones-2027-Proposal.pdf`) para enseñarlo en pantalla, no para mandarlo antes.

**1. Abrir (2 min).** Alexia, el ascenso a la Major division y cómo va la temporada. Nada de ventas todavía.

**2. Qué quieren en 2027 (8 min). Preguntas, en este orden:**
1. "Which teams are you thinking of bringing in 2027, and roughly how many players in each?"
2. "Easter or June? What works better for the families?"
3. "Last time, what did the parents value most, and what would you change?" (aquí salen las objeciones reales)
4. "What budget per player do the families feel comfortable with?" (dejar que hable él primero)
5. "Would any of your coaches want to come for the coaching part with Atlético's staff?"

**3. Propuesta (8 min).** Enseñar el PDF en pantalla. Precio por jugador desde 15 jugadores, una sesión con el Atlético cada día. Si compara con otros operadores: MSG vende 4 noches con solo 2 sesiones del Atlético por 1.368 £ con vuelo (ver `08-knowledge-base/competencia.md`, 30/11). Vender sesiones por día, no el precio total.

**4. Cierre (5 min).** Pedir un paso concreto con fecha, no un "lo pienso":
- "If Easter is the plan, could we hold the residence with a list of teams and a deposit by 15 January?"
- Si duda entre Semana Santa y junio: reservar Semana Santa con depósito y pasar a junio si no llegan a jugadores.

**5. Lo que Greystones nos puede dar (2 min).**
- Si acepta que otro club le llame como referencia.
- Dos clubes de su liga a los que nos pueda presentar: "Is there a club in your league you think would enjoy this? An intro from you would mean a lot."
- **17/12:** en vez de la pregunta abierta, enseñarle la lista de 13 clubes de la DDSL y de Wicklow y preguntar cuáles conoce. Lista, texto para que Patrick reenvíe y correo en frío de reserva en `01-clients/leads/clubes-liga-greystones-2026-12-17.md`.
- El escudo, solo si lo autoriza.

**Después (el mismo día):** Claude prepara la propuesta por escrito con lo hablado y el correo de resumen para el OK de Joel; la reunión y lo que se acuerde entran en el Calendario diario.

# Wisconsin International Soccer: propuesta Donosti Cup 2027 + Real Sociedad

> Preparado el 28/11/2026 (sesión de crecimiento). Frente 3 del objetivo común (clubes que ya han contestado), producto Team Experience. Es la **única respuesta positiva de un club** que tenemos viva: el 23/11 pidieron "el resumen corto para ver el precio" y **llevan 5 días sin respuesta nuestra**.

## 1. Quiénes son (con fuentes)
- **Programa de selección estatal**, no un club normal: junta a jugadores competitivos de todo Wisconsin para ir a la Donosti Cup. Lo fundó un pediatra de Wisconsin, Walter Howard. Han ido 17 o 18 veces (la fuente se contradice) y tienen un título; en 2016 perdieron la final contra el Rayo Vallecano. ([Donosti Cup](https://www.donosticup.com/en/yoshi-ono-join-donosti-cup-wisconsin-international-soccer-squad), [UW Oshkosh 2023](https://uwosh.edu/today/116679/coppernoll-to-coach-wisconsin-international-soccer-team-at-donosti-cup/))
- **Varios equipos por año:** en 2024 fueron tres (U17 chicas, U14 chicas y U15 chicos). En 2026, al menos una G14. ([UW Oshkosh 2024](https://www.uwosh.edu/today/123981/uwo-womens-soccer-coach-to-lead-u17-girls-team-represent-wisconsin-at-tournament-in-spain/))
- **De 16 a 17 jugadores por equipo.** ([NBC26](https://www.nbc26.com/oshkosh/middle-school-soccer-team-learns-valuable-lessons-from-spanish-tournament), UW Oshkosh 2024)
- **Llegan antes del torneo:** en 2024 la entrenadora salió el 28/06 y el torneo acabó el 7/07; en 2023 viajó del 2 al 11/07 con el torneo del 3 al 9. **Ya pasan unos días en San Sebastián antes de empezar: son justo los días que les proponemos llenar.** (UW Oshkosh 2023 y 2024)
- **Viajan las familias:** el reportaje de NBC26 cuenta que las jugadoras estuvieron con sus familias haciendo surf y turismo. Hay que ofrecer opción de hotel y actividades para familias.
- Entrenadores: Erin Coppernoll (primera entrenadora del equipo femenino de UW Oshkosh) llevó equipos en 2023 y 2024. Web: wisconsininternationalsoccer.com. Contacto que nos respondió: wisinternationalsoccer@gmail.com (no sabemos todavía quién firma).
- Donosti Cup 2027: del 5 al 11/07, cuota sin alojamiento de 150 € por persona ([Donosti Cup, precios 2027](https://www.donosticup.com/en/prices-2027)).

**Lo que significa:** no es una venta de un equipo, pueden ser **2 o 3 equipos** (unos 35 a 50 jugadores). Con el precio "desde" del catálogo (950 € por jugador, 3 días), eso son **de 32.000 a 48.000 € de venta**, más que todo lo facturado con Greystones en una temporada parcial. Es la venta más cercana a la meta de una Team Experience antes del 31/01.

## 2. El producto que les ofrecemos: "Real Sociedad Pre-Cup Camp"
Sale de la ficha A2 del catálogo (`00-company/catalogo-productos-2027.md`).

| | |
|---|---|
| Fechas | Llegada el jueves 1/07/2027, entrenamientos el 2, 3 y 4/07, entrada al alojamiento del torneo el lunes 5/07 |
| Versión corta | 2 días (llegada el 2/07, entrenamientos el 3 y el 4) |
| Programa | 1 entrenamiento al día con técnicos de la Real en Zubieta, 1 amistoso contra un club guipuzcoano (por confirmar), visita a Anoeta (por confirmar), tarde de playa y ciudad |
| Incluye | Alojamiento con pensión completa del 1 al 5/07, traslados (aeropuerto, Zubieta, torneo), seguro, coordinador de Always Up 24 horas, fotos diarias para las familias, certificado del club |
| No incluye | Vuelos, la inscripción y el alojamiento del torneo, gastos personales |
| Familias | Les buscamos hotel cerca y pueden ver los entrenamientos (si la Real lo permite) y una actividad de ciudad. Se cobra aparte |
| Alternativa | Unos días en el Atlético de Madrid antes de subir a San Sebastián (tarifa real: 1.600 € la semana con residencia; 1.250 € por entrenamiento y grupo sin alojamiento) |

## 3. Precio (interno, no se escribe al cliente hasta que Enrique lo confirme)
- **Catálogo:** desde 950 € por jugador (3 días), coste estimado de unos 620 €. **La tarifa de la Real para el 2 al 4/07 sigue sin confirmar:** la pedimos el 23/11 y no ha llegado.
- **Ejemplo con un equipo de 17 jugadores y 2 entrenadores** (1 plaza gratis por cada 15 jugadores): 17 × 950 € = 16.150 €; coste unos 17 × 620 € + 1 entrenador gratis ≈ 11.160 €; margen ≈ 5.000 € (31 %). Con 3 equipos, unos 15.000 € de margen.
- **Plazos (propuesta del catálogo):** 30 % al reservar, 40 % a 90 días, 30 % a 30 días.
- **Por qué hay prisa:** las agencias de la Donosti cobran el segundo pago el 15/01/2027 y a partir de ahí el programa no cambia. Wisconsin cobra a sus familias con antelación, así que tenemos que estar en su presupuesto **antes de mediados de enero**.

## 4. Cómo se cierra (pasos y fechas)
| Cuándo | Qué | Quién |
|---|---|---|
| Lunes 30/11 | Enviar la respuesta (texto A) | Joel aprueba, sale con correo_smtp.py |
| Lunes 30/11 | Precio de la Real para el 2 al 4/07 y si el amistoso y la visita a Anoeta están confirmados | Enrique (en la reunión del 26/11 al 3/12) |
| Cuando contesten con los 3 datos | Plan con precio total por equipo (plantilla en el apartado 6) | Claude lo prepara en el día, Joel lo aprueba |
| Antes del 15/12 | Llamada de 15 minutos (guion en el apartado 5) | Joel |
| Antes del 15/01 | Reserva con el 30 % | Wisconsin |

## 5. Guion de llamada (15 minutos, Joel)
1. **Ellos (5 min):** ¿cuántos equipos y edades van en 2027? ¿Cuándo llegáis a San Sebastián y qué hacéis esos días? ¿Viajan las familias? ¿Quién decide y cuándo cobráis a las familias?
2. **Nosotros (5 min):** los días antes del torneo, entrenando en Zubieta con técnicos de la Real, lo que no ofrece ninguna agencia de la Donosti. Greystones (Irlanda) lleva varios años con nosotros y logró su primer ascenso a la Major division. Lo organizamos todo y un coordinador nuestro está con ellos.
3. **Cierre (5 min):** "Si te mando el plan con el precio por equipo esta semana, ¿lo podéis ver antes de cobrar a las familias?" Fecha concreta para la siguiente conversación.
- **No decir:** "agencia", ni prometer que la Real "ojea" o ficha a nadie, ni negociar precio en la llamada: "te lo confirmo por escrito con el plan".

## 6. Plantilla del plan con precio (para cuando manden los datos; no sale sin el precio de Enrique)
```
Hi [name],

Thanks for the details. Here's a plan for [number] teams ([ages]) before the Donosti Cup 2027.

Thursday 1 July: arrival in San Sebastián, airport pick up and check in.
Friday 2 to Sunday 4 July: one training session a day with Real Sociedad coaches at Zubieta, a friendly against a local side and a visit to the stadium, plus an afternoon at the beach and in the old town.
Monday 5 July: transfer to your tournament accommodation.

Included: accommodation with full board from 1 to 5 July, all transport, insurance, a member of our team with you 24 hours a day, daily photos for families and a Real Sociedad certificate for every player.
Not included: flights, the Donosti Cup registration and accommodation, and personal expenses.

Price: [X] € per player, with one free place for a coach for every 15 players. Families can stay at a hotel nearby and we can arrange it for them separately.
Payment: 30% to book, 40% 90 days before and 30% 30 days before the trip.

Happy to talk it through on a call.

Best,
Joel
```

# Ruta Catracha · Cinemáticas del capítulo 1 · Guion técnico

Flujo ElevenLabs `gTp0eagm71kCARoy9U9N`. Cuadros: `gemini-nano-banana-3` (9:16, 2K). Animación: `bytedance-seedance-v2.6` (1080p, sin audio, cuadro inicial conectado). Etalonaje común: sombras verde azulado/violeta, luces ámbar. El jade siempre es verde dorado.

| Toma | Plano y cámara | Acción | Nodo cuadro | Nodo video |
|---|---|---|---|---|
| ap_1 | General, avance lento a ras del muelle | La feria al anochecer; el Corazón late en su pedestal | PoCCjRNxC9Kx2FNm1l2z | YjcT5mD4mKxtYDe86fVc + `corazon.py` |
| ap_2 | Primer plano | Don Guazalo presume, se le resbala, "Ups" | PGfHqtW4AhkdDZz5Udji | xvogvUtyeRHZ0rojJTlR |
| ap_3 | General en contrapicado, sube con las luces | El Corazón estalla en 6 cometas | J3A4nVewJD2bVBwvvYdR | P3Asxpmhj48ZlbQHbvjd |
| ap_4 | Contraplano, primer plano | Colmillín grita, la luz verde le cruza la cara | ygO6sPqw2vO1JNFSs8oY | vok9sRt8dZr5jyiTpIwi |
| ap_5 | Persecución desde atrás | Colmillín corre por el muelle (enlaza con la misión 1) | hSUIhh5Gl4HSTn6nEIX4 | 2gDp7ED7L98HWcRzMqnQ |
| ri_1 | Bajo, a ras del agua | La Chatarra arranca; Don Guazalo se burla | CqoqPNxQEkTKUt9oh2Hq | hYCkodzxJTIUGTOc3MQA |
| ri_2 | Contraplano medio | Colmillín empapado y ofendido | GXzDzdUG1g2APkLNPMUC | mOFYKLqV3t2ffXtIFS4V |
| ri_3 | General en la línea del agua | Se cae la olla; mar turquesa (enlaza con la misión 2) | mkyGSRfPxqvHgWxTRKCy | YTmBwE39KDWSxpkrmvIO |
| an_1 | General, avance tenso | Niebla y ojo de luz de jade | D5JjFPjOvOdswwpNP9aO | QNCOem0jrpvsIG2mO9Gj |
| an_2 | Primer plano | Colmillín escondido, susurra | CzKO4f85pJTnyZaiOk3W | HzJioMxWow32lYVXUvqY |
| an_3 | Contrapicado frontal | La Chatarra rompe la niebla hacia cámara | U71tJwa8bA3QomMR4pIQ | 0GTJ84r4Lxp2e93c9Va2 |
| fi_1 | Medio, avance | La pieza encaja y vuelve el color | ngxhe24hTCijzAQkAAkr | xDMSsj4rZpZ7JzSX49yF |
| fi_2 | Primer plano a ras de suelo | Don Guazalo se hace el muerto, abre un ojo y susurra | PMhykJtLXMgsC0C6Ic1H | ITbvPgW7AajoKEzydNYr |
| fi_3 | Primer plano, contraplano | La sombra le pasa por la cara a Colmillín | LV4X0KmVKlGTrfri5rfN | w61CNgocm8uFq1tf9lq1 |
| fi_4 | Aéreo | La sombra enorme cubre la selva; corte a negro | BCYMgftIymXVkfMeeGhO | A8V8kZ14gxG8RrCF3e6a |

`c1_apertura` lleva 5 tomas (una más de lo pedido) porque el estallido necesita su plano general y su contraplano.
Montaje y mezcla: `montar.py` (tiempos, etalonaje, voces, efectos, música y subtítulos en un solo lugar).
Tomas originales a 1080p: en los nodos de video del flujo (no se suben por peso). Referencias: `../ref/guazalo.png` (nodo ivWCRL9cAEJ2J0CPZhVR), `../ref/chatarra.png` (pUAFEOte5mD9SuTGJqtk), Corazón de Jade (nXnswWRArMhvEqkgT8cf).
Rehacer solo el sonido: `SOLO_AUDIO=1 python3 montar.py TOMAS TRABAJO`. Corte para mostrar y hoja: `corte.py`.
Corazón de Jade: siempre 6 piezas (2 columnas por 3 filas), grecas escalonadas y vetas de oro. En `ap_1` se fija con `corazon.py` y el cuadro `../ref/corazon_cuadro.jpg` (nodo ybPRVFfNQPRy4ZT8QxvD).

## Videos guía (Colmillín le habla a la cámara)
Van solos entre escenas: `guia_inicio` después de `inicio_corazon`; `guia_oak`, `guia_copan` y `guia_mosquitia` después del prólogo de cada lugar y antes de su práctica.
Gestos y reglas confirmados por Juego (v19), todo con un dedo. No se prometen boletos ni premios. Abajo a la derecha queda libre para «Saltar» y abajo, para los subtítulos.
Cuadros: `guias/guia_*.jpg`. Las tomas de juego son reales, con la mano animada encima. El texto grande va arriba, nunca sobre la cara.

| Video | Segundos | Imagen | Voz (es) | Voz (en) | Texto grande (es / en) |
|---|---|---|---|---|---|
| guia_inicio (15,37 s) | 0–3,8 | Muelle de la feria: se voltea y mira a la cámara | ¿Viste eso? ¡Ey, vos! Sí, a vos te hablo. | Did you see that? Hey, you! Yes, I’m talking to you. | |
| | 3,8–8,2 | Sigue, más serio | Soy Colmillín. Sin esos pedazos, Honduras pierde sus colores. | I’m Colmillín. Without those pieces, Honduras loses its colors. | |
| | 8,2–12 | Tomas reales cortas: tabla, mototaxi, vuelo | ¡Ayudame a recuperarlos! Vamos a surfear, manejar y volar. | Help me get them back! We’ll surf, drive and fly. | SURFEÁ · MANEJÁ · VOLÁ / SURF · DRIVE · FLY |
| | 12–14 | Vuelve a él, guiña un ojo | No te preocupés: yo te enseño. | Don’t worry: I’ll teach you. | |
| guia_oak (14,83 s) | 0–3,6 | Sobre la tabla, en Oak Ridge | ¡Don Guazalo se lleva el jade! Vamos a alcanzarlo. | Don Guazalo is taking the jade! Let’s catch him. | |
| | 3,6–5,9 | Juego: la mano va de lado a lado y la tabla la sigue | Mové el dedo y yo te sigo. | Move me with your finger. | MOVÉ EL DEDO / MOVE YOUR FINGER |
| | 5,9–7,8 | Juego: la mano toca una vez y salta | Tocá, ¡y salto! | Tap, and I jump! | TOCÁ PARA SALTAR / TAP TO JUMP |
| | 7,8–11,2 | Juego: la luz verde adelante; se aleja y todo se apaga | Seguí la luz verde. Si se aleja mucho, perdemos. | Follow the green light. If it gets too far, we lose. | SEGUÍ LA LUZ / FOLLOW THE LIGHT |
| | 11,2–12,5 | Vuelve a él | ¡Ahora practiquemos! | Now let’s practice! | |
| guia_copan (15,2 s) | 0–3,6 | Asomado del mototaxi | ¡Aquí se maneja! Don Guazalo va adelante con el jade. | Time to drive! Don Guazalo is up ahead with the jade. | |
| | 3,6–6,1 | Juego: la mano va de lado a lado y el mototaxi gira | Llevá el dedo a los lados y manejás. | Slide your finger side to side to steer. | MOVÉ EL DEDO / MOVE YOUR FINGER |
| | 6,1–8,3 | Juego: la mano toca y salta el charco | Tocá, ¡y saltamos los charcos! | Tap, and we jump over puddles! | TOCÁ PARA SALTAR / TAP TO JUMP |
| | 8,3–11,7 | Juego: la luz verde se aleja y todo se apaga | Seguí la luz verde. Si se aleja mucho, perdemos. | Follow the green light. If it gets too far, we lose. | SEGUÍ LA LUZ / FOLLOW THE LIGHT |
| | 11,7–13 | Vuelve a él | ¡Ahora practiquemos! | Now let’s practice! | |
| guia_mosquitia (16,33 s) | 0–3,3 | En la proa del pipante, con Apawsa | Él es Apawsa. ¡Llevémoslo a la casa de Nely! | This is Apawsa. Let’s take him to Nely’s house! | |
| | 3,3–6,5 | Juego: silbido y pluma a la izquierda; la mano desliza a la izquierda | Él silba lo que viene. Repetilo con el dedo. | He whistles what’s coming. Repeat it with your finger. | REPETÍ EL SILBIDO / REPEAT THE WHISTLE |
| | 6,5–9,8 | Juego: la mano desliza arriba y salta; después abajo y se agachan | ¿Arriba? ¡Saltamos! … ¿Abajo? ¡Nos agachamos! | Up? We jump! … Down? We duck! | ARRIBA: SALTÁ · ABAJO: AGACHATE / UP: JUMP · DOWN: DUCK |
| | 9,8–12,4 | Juego: un silbido sin contestar y Apawsa pierde color | Si no le contestás, pierde color. | If you don’t answer him, he loses his color. | ¡CONTESTALE! / ANSWER HIM! |
| | 12,4–14 | Vuelve a él | ¡Ahora practiquemos! | Now let’s practice! | |

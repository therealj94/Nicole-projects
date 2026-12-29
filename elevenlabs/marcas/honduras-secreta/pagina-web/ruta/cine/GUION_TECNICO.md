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

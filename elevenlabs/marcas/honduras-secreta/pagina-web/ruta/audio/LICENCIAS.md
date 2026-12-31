# Licencias del audio · Ruta Catracha
Revisado el 29 de diciembre de 2026 con los términos oficiales de ElevenLabs (versión del 9 de octubre de 2026) y los datos de cada voz pedidos al sistema ese día. No es una opinión legal. Lo que no tiene prueba dice **sin confirmar**.

## Qué falta para lanzar
| # | Asunto | Estado | Quién lo resuelve |
|---|---|---|---|
| 1 | **El juego es para niños.** ElevenLabs prohíbe las aplicaciones "dirigidas a menores de 18" salvo que ella las evalúe y apruebe **por escrito** (política de uso, sección 1). Nuestros documentos dicen "es para niños" y "contenido infantil". Afecta voces, efectos y música. | **sin confirmar: no encontré esa aprobación** | La dueña de la cuenta la pide a ElevenLabs |
| 2 | **Estado de la cuenta:** plan Enterprise, con estado `past_due` (pago pendiente). El uso comercial exige plan de pago. | **sin confirmar** qué efecto tiene | La dueña de la cuenta |
| 3 | **Contrato Enterprise:** si hay uno firmado, manda sobre los términos públicos citados aquí. | **sin confirmar:** no lo he visto | La dueña de la cuenta |
| 4 | **Voz de Colmillín:** es un clon hecho a partir de una grabación ("Jose latam"). No es de catálogo. | **sin confirmar** de quién es la voz ni su permiso | La usuaria: permiso por escrito de esa persona, que incluya juego y uso comercial |

## Reglas que aplican
- **Uso comercial:** permitido con plan de pago ("you may use the Services for commercial purposes"). Entre el cliente y ElevenLabs, los derechos sobre lo generado son del cliente. [Términos](https://elevenlabs.io/terms-of-use), 1(c) y 4(c). Los términos de voz no nombran los juegos, ni para permitirlos ni para prohibirlos.
- **Si el dueño retira una voz del catálogo:** los audios ya generados siguen existiendo y se pueden usar ("will continue to exist and remain available for use thereafter"). [Anexo del catálogo](https://elevenlabs.io/vla), sección 4. Lo que se pierde es grabar líneas nuevas: quien ya la usó tiene el plazo de aviso (columna "Aviso"). [Qué es el plazo](https://elevenlabs.io/docs/help-center/product/voices/voice-library/what-is-a-notice-period).
- **Excepción:** ElevenLabs puede quitar una voz en cualquier momento y sin aviso (anexo, sección 8). No dice qué pasa con lo ya generado en ese caso: **sin confirmar**.
- **Niños:** no se puede crear una voz con grabaciones de menores de 18, **ni con permiso de los padres**: la regla no trae excepción. [Política de uso](https://elevenlabs.io/use-policy), sección 1.
- **Avisar que es IA:** obligatorio donde lo pida la ley o si callarlo engaña. Conviene una línea en los créditos: "Voces, música y efectos creados con inteligencia artificial, salvo el canto de Rosa".

## Voces
Todas las de catálogo seguían publicadas el día de la revisión y ninguna tenía fecha de retiro. "Permiso" se refiere a las reglas de arriba y depende de los puntos 1 a 3.

| Personaje | Voz · id | Origen | Aviso | Permiso | Dónde |
|---|---|---|---|---|---|
| Colmillín | Jose latam · `5rpOswWClIYBLr0xKelj` | **Clon de una grabación** | no aplica | **sin confirmar** (punto 4) | todos |
| Don Guazalo | Don Guazalo - Ruta Catracha · `Qhbp8SQ9mTHPRWTDOvBm` | Diseñada para el juego | no aplica | comercial con plan de pago | todos |
| Doña Mina | Doña Mina opción 1 · `lAAMgdmSFDX9YjFySHvd` | Diseñada para el juego | no aplica | comercial con plan de pago | Copán |
| Beto | Natalia · `zJtOCbdQjTZt7YZtkRDP` | Catálogo | 730 días | comercial con plan de pago | Copán |
| Mamá de Don Guazalo | Amparo P · `wAYEahsBfCwardPsJGC0` | Catálogo | 730 días | comercial con plan de pago | Oak Ridge |
| Miss Ivy | Paulette · `Q9Vh1SycNbxygVIup9vI` | Catálogo | 730 días | comercial con plan de pago | Oak Ridge, Islas |
| Junior | Annakay · `RRIjxt3K1iKEkfsLGRXU` | Catálogo | **180 días** | comercial con plan de pago | Oak Ridge |
| Lanchero | Donovan Wilson · `GLpuYaUYNnusyOVvP3PM` | Catálogo | 730 días | comercial con plan de pago | Oak Ridge |
| Apawsa | Thorthugo · `WOY6pnQ1WCg0mrOZ54lM` | Catálogo; la misma de la serie | 730 días | comercial con plan de pago | Mosquitia |
| Dulce | Blue · `xYrwTY3IRh6VBodoZUNN` | Catálogo; la misma de la serie | 730 días | comercial con plan de pago | Mosquitia |
| Nely | Katalina · `w5PKY7huSJMqJYezgUtI` | Catálogo; aprobada por la usuaria | 730 días | comercial con plan de pago | Mosquitia |
| Abuelo Fermín | Juan Carlos · `YExhVa4bZONzeingloMX` | Catálogo; la misma de la serie | 730 días | comercial con plan de pago | Islas |
| Yeyo | Kevin · Honduras Secreta · `H2VB6CdqpxIvCmfeEgjO` | Diseñada para la serie | no aplica | comercial con plan de pago | Islas |
| Samuel | Ricky Morales · `NcsYuFDomtPipTwqZ4Dc` | Catálogo; de la serie (antes del clon) | 730 días | comercial con plan de pago | Islas |
| Capitana Nora | Dr. Sheila McKenzie · `Mixqa5Edc5YiKtR1Z6NG` | Catálogo; aprobada por la usuaria | 730 días | comercial con plan de pago | Islas |
| Mr. Wes | Damion · `SpRW2POSc7NSHo2Dtnex` | Catálogo; aprobada por la usuaria | 730 días | comercial con plan de pago | Islas |
| Rosa | su voz real, sin IA | Grabación propia | no aplica | permiso dado a la usuaria, **solo para la app**; conviene tenerlo por escrito (**sin confirmar** que exista papel). No usar en anuncios ni en otros productos | Copán |

"Catálogo" y "diseñada" salen del campo `category` de cada voz (`professional`, `generated`, `cloned`); el aviso, de `notice_period`. Página pública del catálogo: https://elevenlabs.io/voice-library

**No usar en el juego: "Samuel Roatan (clon nino)".** Su ficha dice que es el clon de un niño real, autorizado por su mamá para Rutas Secretas. No está en el juego. La política actual no permite crear voces con grabaciones de menores, así que la autorización de la mamá no lo resuelve. El episodio 1 de Roatán, parte 3, sí la usa: hay que revisarlo aparte.

## Música
| Archivos (`borrador/snd/ruta/mus/`) | Origen | Permiso |
|---|---|---|
| feria, arrecife, tormenta, tortugas, persecucion_1 a 3, oakridge_1 a 3 y oakridge_gris, piratas, mapa, infinito, copan_1 a 3 y copan_gris, carrera_gris | Generada con ElevenLabs Music | Juegos: **sí, mientras sea "Indie Game"**: el juego con menos de 500 000 USD de ingresos desde su lanzamiento y quien lo publica con menos de 1 000 000 USD al año en juegos. Si los pasa, hay 60 días para tener un plan que cubra "Studio Games". No se puede ofrecer como biblioteca de música. [Términos de música](https://elevenlabs.io/music-terms), 4.2, 4.7, 4.8 y anexo A |
| tonada_guitarra, tonada_caja, tonada_completa, tonada_mina_marimba, tema_copan_marimba, mos_melodia, mos_cama | Melodía propia, tocada con el banco de sonidos FluidR3 (licencia MIT, Frank Wen; `/usr/share/doc/fluid-soundfont-gm/copyright`). En mos_melodia suena también una cama de agua generada con ElevenLabs | comercial permitido |
| tonada_tarareo, tonada_tarareo_manglar, tonada_mina_tarareo, tonada_mina_jade | Melodía propia, tarareada con las voces de la mamá y de Doña Mina | como esas voces |
| himno_mina_tarareo | Himno Nacional, tarareado con la voz de Doña Mina. Música de Carlos Hartling, muerto en 1920. La ley hondureña protege la vida del autor y 75 años más ([Decreto 4-99-E, art. 44](https://www.tsc.gob.hn/web/leyes/Ley%20de%20Derecho%20de%20Autor%20y%20Derechos%20Conexos%20D%20%204-99%20E.pdf)), así que la composición ya es libre. Las grabaciones antiguas solo sirvieron para leer la melodía; no suenan en el juego | derechos de autor: libre. Reglas sobre el uso comercial de símbolos patrios: **sin confirmar** |

## Efectos
| Archivos (`borrador/snd/ruta/fx/`) | Origen | Permiso |
|---|---|---|
| Casi todos (motores, agua, animales, ambientes, golpes) | Generados con ElevenLabs Sound Effects | **Sí, los juegos están nombrados** ("films, trailers, advertising, video, games, applications"), con plan comercial y combinados con otro material. No se pueden vender ni ofrecer sueltos, ni como biblioteca: nada de botones para descargar los sonidos. [Términos creativos](https://elevenlabs.io/creative-terms), anexo 4, sección 2 |
| combo_1 a 5, latido_loop, mos_silbo_*, mos_eco_* | Hechos por nosotros con código, sin IA | propio |
| mos_risas | Voces de Nely, Dulce y Colmillín | como esas voces |
| mos_trompetilla, mos_tambor_corta | Mezcla de sonido propio y efectos de ElevenLabs | como los efectos |

## Fuera de esta revisión
- Los sonidos de `borrador/snd/` que no están en `ruta/` (mascota, tour, boletos, juegos): **sin confirmar**.
- Las imágenes y los videos.

## Acento hondureño: decisión de voces y modelo

- **Nely y Apawsa, en español:** la usuaria escogió la "opción 2" de `muestra_acento.mp3`: la misma voz, grabada con `eleven_multilingual_v2`. Con `eleven_v3` la entonación salía rioplatense. Script: `acento_mos.py`. En inglés siguen con `eleven_v3`.
- **Apawsa:** la voz no cambia respecto a la serie; el modelo cambia solo en el juego.
- **No escribir "Honduran accent" en `eleven_v3`:** en la prueba con la voz de Nely, el parecido con el acento rioplatense subió de 0,46 a 0,65.
- **Cómo se mide:** clasificador `Jzuluaga/accent-id-commonaccent_xlsr-es-spanish` (licencia MIT), que corre aquí sin mandar audio a nadie. No tiene clase de Centroamérica: dice si suena rioplatense, no si suena hondureño. En frases de menos de 2 s es solo una pista.
- **Voces diseñadas y no usadas** (se pueden borrar de la cuenta): `YkNoRUrXvhGNbcQcohCE`, `692cJKY8yax0pymWUIVS`, `QOpGGBYktTTpzs6Cj4gf`.
- **Auditoría de acento de los demás** (medidas en `acento_medidas.json`): solo cambiaron `cop_v2_voz_2` (Doña Mina), `oak_golpe_2` y `oak_pir_lab_2_c` (Don Guazalo). En el resto el arreglo alejaba la voz, le cambiaba el ritmo o no bajaba bastante el acento. Colmillín queda sin tocar: 112 de 279 líneas miden rioplatense, sobre todo exclamaciones cortas.

## Carrera (`borrador/snd/carrera/`)
- **Voces:** las mismas de la tabla para Colmillín, Don Guazalo, Apawsa, Dulce y Beto. Además: Kevin · `H2VB6CdqpxIvCmfeEgjO` (diseñada para la serie), Camila · Denisse `JLjbyFxQ9y50fnjDTvoD` y Lucía · Lía `anxpogu2yu4T91ajAsSp` (catálogo; su aviso de retiro está **sin confirmar**). Las tres son las de la serie. Rosa no aparece.
- **Música:** capas `_1` y `_2`, ElevenLabs Music (misma condición de "Indie Game"); capas `_3` y `_4`, compuestas aquí con FluidR3 y percusión propia.
- **Efectos:** ElevenLabs Sound Effects, solos o mezclados con sonido propio. Motores: sintetizados por código con el timbre de esos efectos.

**Lucía y Camila, arreglo de acento** (`carrera/audio/acento_lucia.py`): las 6 frases de Lucía en español son la misma voz con `eleven_multilingual_v2`. "¡Mirá por dónde vas!" de Camila la actúa otra voz del catálogo ya usada en el juego y se convierte a la voz de Camila. Las opciones 2 y 3 de `carrera/audio/muestra_lucia.mp3` son voces del catálogo de ElevenLabs y no están en el juego.

**Gran Premio Catracho (V2 de la carrera)**: música y efectos originales, generados con ElevenLabs o compuestos y sintetizados en `carrera/audio/*_v2.py`. No se tomó ningún sonido ni melodía de otros juegos. Los temas `circuito_*` son los mismos de cada lugar, llevados a un solo tempo.

# Copán Ruinas · Guion de voces del capítulo 2

> **Versión 2 de la historia.** Mandan `../BIBLIA_CAP2.md` (versión 2) y `../../AUDITORIA_HISTORIA.md`. Los textos nuevos (`cop_v2_*`, `cop_regla_*`, `prac_*`, frases cortas `*_c` y las nuevas de Oak Ridge) viven en `../../audio/auditoria.py`. Donde abajo dice `[FRASE CH'ORTI']`, ahora canta Rosa.

## 0. Versión 2: orden de voces
| Escena | Voces |
|---|---|
| Prólogo | `mus/himno_mina_tarareo` · cop_v2_pro_1 a _6 |
| Robo | cop_rosa_lejos · cop_v2_robo_0 · cop_robo_2 (Don Guazalo) · cop_v2_robo_1 |
| Girasoles y carrera | cop_regla_1 · cop_regla_2 · canto: cop_rosa_jade |
| Libro | cop_v2_libro |
| Alcanza | cop_alc_1 · cop_v2_alc_2 · cop_v2_alc_3 · cop_alc_4 · cop_alc_5 · cop_alc_6 |
| Voz | cop_rosa_canto, sola y sin música · cop_v2_voz_1 a _4 |
| Color | cop_v2_color_1 · cop_color_6 · cop_color_8 · cop_color_9 · cop_v2_fin_1 |
| Cierre real | cop_rosa_canto |

**Rosa:** voz real de Rosa, de La Pintada, con su permiso solo para la app. Limpia, nunca clonada, cambiada ni completada. Subtítulo: "(Rosa canta el Himno Nacional en maya ch'orti')", sin traducir la letra.
**Retiradas por la versión 2:** cop_pro_1 a _5, cop_robo_1, cop_robo_3, cop_libro_1 a _3, cop_alc_2, cop_alc_3, cop_voz_1 a _6, cop_color_2. Los archivos siguen para no romper nada; en `voces.json` llevan `retirada`.

**Estado: grabado**, menos `cop_tip_gris` (Juego confirma la mecánica) y todo lo que lleva la frase en ch'orti'. Archivos en `borrador/snd/ruta/`. Manda `../BIBLIA_CAP2.md`.
C = Colmillín · G = Don Guazalo · M = Doña Mina · B = Beto. Archivos: `<id>_<es|en>.mp3`.

**Reglas**
- Doña Mina y Beto hablan español catracho y **suenan igual en los dos idiomas**, con subtítulo, como la mamá del capítulo 1. En sus filas, la columna English es subtítulo.
- `[FRASE CH'ORTI']` = la da y la graba una persona hablante. Hasta entonces suena solo `mus/tonada_mina_jade.mp3`. No se inventa, no se traduce con máquina, no se genera con IA. Tampoco el intento torpe de Colmillín ni el de Beto: se graban con esa persona presente.
- Se dice "casi nadie la habla ya", nunca "desapareció".
- Una voz a la vez: peligro > historia > dato > acierto. El dato suena en un trozo tranquilo del tramo y se calla si hay peligro.
- Avisos de peligro: menos de 1,5 s.
- **Don Guazalo no provoca.** Cada frase suya suena a amenaza la primera vez y a súplica la segunda. Voz ronca, apurada, sin burla. Desde `cop_alcanza`, bajito.

## 1. Escenas
| id | Quién | Español | English | Cuándo |
|---|---|---|---|---|
| cop_pro_1 | B | ¿Y eso qué dice, abuela? | What does that mean, Grandma? | `cop_prologo`, tras el tarareo |
| cop_pro_2 | M | ¡Ay, este cipote preguntón! Dice… | Oh, you and your questions! It means… | se ríe, va a contestar |
| cop_pro_3 | M | …Fijate que no sé. | …You know what? I don't know. | se le va la risa |
| cop_pro_4 | M | Así me cantaba mi mamá. | It's how my mama used to sing to me. | vuelve a moler, más despacio |
| cop_risa_m, cop_risa_b | M / B | (risa corta) | (laugh) | para Cine |
| cop_pro_5 | C | Mi abuela decía que las palabras… que las palabras… | My grandma used to say that words… that words… | en la ventana; no se acuerda cómo sigue |
| cop_robo_1 | C | ¿Otra vez vos? | You again? | `cop_robo` |
| cop_robo_2 | G | ¡Quitate, que no hay tiempo! | Move! There's no time! | arranca el jade y corre |
| cop_robo_3 | C | ¡Pero si me lo habías devuelto! | But you gave it back! | se queda con el ala estirada |
| cop_prest_1 | B | ¿Lo querés alcanzar así, a pie? | You're gonna catch him on foot? | `cop_prestado`, trapo en mano |
| cop_prest_2 | B | Llevátelo pues, ¡pero me lo devolvés! | Go on, take it. But you bring it back! | palmada al mototaxi |
| cop_prest_3 | C | ¡Sin un rayón! | Not a scratch! | arranca y le raspa un macetero |
| cop_prest_4 | B | …Papi me va a matar. | …Dad's gonna kill me. | mirando el macetero |
| cop_libro_1 | C | Mirá esta escalinata. Es el texto maya más largo que se conoce. | Look at this stairway. It's the longest Maya text known. | `cop_libro`, sin tocarla |
| cop_libro_2 | C | Cuando se cayó, la volvieron a armar sin poder leerla toda. | When it fell, they put it back together without being able to read it all. | plano de los glifos |
| cop_libro_3 | C | Imaginate escribir algo para que nadie lo olvide… y que un día nadie lo pueda leer. | Imagine writing something so no one forgets… and one day, no one can read it. | se queda callado |
| cop_alc_1 | C | ¡Ya no tenés para dónde! ¡Dame ese jade! | Nowhere left to run! Hand over that jade! | `cop_alcanza` |
| cop_alc_2 | G | No es para mí. | It's not for me. | abre la pata: el jade casi apagado |
| cop_alc_3 | G | Se le está yendo la voz… y hay una señora que la conoce. | Its voice is fading… and there's a lady who knows it. | sin aire |
| cop_alc_4 | C | …¿Y por qué no me dijiste? | …Why didn't you just tell me? | baja el ala |
| cop_alc_5 | G | ¡Te lo vengo gritando desde la bajada! | I've been yelling it since the top of the hill! | vuelve el humor, corto |
| cop_alc_6 | C | Subite. | Get in. | silencio, y arranca |
| cop_voz_0 | (jade) | [FRASE CH'ORTI'] | [FRASE CH'ORTI'] | `cop_voz`; provisional: tarareo |
| cop_voz_1 | M | Es mi mamá. | That's my mama. | deja de moler; tres segundos de silencio antes |
| cop_voz_2 | B | ¿Qué dijo? | What did she say? | bajito |
| cop_voz_3 | M | Yo le preguntaba… Y ella se reía. "Mañana te digo", me decía. | I used to ask her… And she'd laugh. "I'll tell you tomorrow," she'd say. | no llora; sonríe |
| cop_voz_4 | G | Yo tampoco sé qué dice. | I don't know what it says either. | sin chiste |
| cop_voz_5 | G | Pero así no se habla de cosas. Así se le habla a alguien que uno quiere. | But that's not how you talk about things. That's how you talk to someone you love. | bajito |
| cop_voz_6 | M | …Entonces sí le entendí. | …Then I did understand her. | silencio largo después; sin música |
| cop_color_1 | B | [FRASE CH'ORTI', mal dicha] | [FRASE CH'ORTI', mal dicha] | `cop_color` |
| cop_color_2 | M | No, no. Así, oí: | No, no. Listen, like this: | y repite [FRASE CH'ORTI'] |
| cop_color_3 | B | [FRASE CH'ORTI', mejor] | [FRASE CH'ORTI', mejor] | la teja vuelve a ser roja |
| cop_color_4 | C | ¿Puedo yo? | Can I try? | |
| cop_color_5 | C | [FRASE CH'ORTI', se enreda él solo] | [FRASE CH'ORTI', se enreda él solo] | la gracia es su lengua trabada, nunca la lengua ch'orti' |
| cop_color_6 | M | ¡Ay, Dios! Comé y después practicás. | Oh, Lord! Eat first, practice later. | se ríe con ganas |
| cop_color_7 | G | Aquí va segura. | She'll be safe in here. | guarda el pedazo en la olla de su mamá |
| cop_color_8 | B | ¿Y el mototaxi? | And the mototaxi? | |
| cop_color_9 | C | Eh… ¿cuánto es sin un rayón? | Uh… how many scratches is "not a scratch"? | el mototaxi, lleno de lodo y flores |
| cop_pierde_1 | (jade) | (el tarareo se corta) | (the humming cuts off) | `cop_pierde` |
| cop_pierde_2 | C | No, no… Aguantá. ¡Otra vez! | No, no… Hang on. Again! | reintento inmediato |

**Texto de cierre (sin voz):** ¿Qué palabra de tu abuela ya no dice nadie en tu casa? / What word of your grandma's does no one say at home anymore?

## 2. Don Guazalo en carrera: el malentendido
| id | Español | English | Primera vez suena a… | De verdad es… |
|---|---|---|---|---|
| cop_gz_1 | ¡Quitate, plumero! | Out of my way, feathers! | desprecio | prisa |
| cop_gz_2 | ¡No me hagás parar! | Don't make me stop! | amenaza | si para, se apaga |
| cop_gz_3 | ¡Ya casi, ya casi…! | Almost there, almost there…! | se va a escapar | le habla al jade |
| cop_gz_4 | ¡No te me apagués! | Don't you quit on me! | le grita a su motor | le habla al jade |
| cop_gz_5 | ¡Si me alcanzás, se acabó! | If you catch me, it's over! | reto | la voz se pierde |
| cop_gz_6 | ¡Esto no es un juego! | This is not a game! | villano serio | la pura verdad |
| cop_gz_7 | ¡Vos no entendés nada! | You don't understand a thing! | insulto | nadie la entiende |
| cop_gz_8 | ¡Ella me está esperando! | She's waiting for me! | ¿un cómplice? | Doña Mina |
| cop_gz_9 | ¡Cuidado con la olla! | Mind the pot! | chiste conocido | ahí va lo que más cuida |
| cop_gz_10 | ¡Seguime, pues… pero no me choqués! | Follow me, then… just don't hit me! | burla | pista del giro, tramo 8 |

**Orden:** tramos 1–3 usan 1, 2, 4 y 9; tramos 4–6 usan 3, 5, 6 y 7; tramos 7–8 usan 8 y 10. No tira chatarra en el tramo 1: lo que se cae, se le cae solo.

## 3. Arranque de cada tramo (C)
| id | Español | English | Tramo |
|---|---|---|---|
| cop_tr_1 | ¡Agarrate, que es bajada! | Hold on, it's all downhill! | 1 calles empedradas |
| cop_tr_2 | ¡Con permiso, buenos días! | Excuse me! Good morning! | 2 mercado y parque |
| cop_tr_3 | Púchica… cuánto girasol. | Wow… look at all those sunflowers. | 3 Paseo de los Girasoles |
| cop_tr_4 | No se ve nada… pero huele a café. | Can't see a thing… but I smell coffee. | 4 cafetal con niebla |
| cop_tr_5 | ¿Es niebla? No… ¡está calientita! | Is that fog? Nope… it's warm! | 5 aguas termales |
| cop_tr_6 | El río viene crecido. ¡Despacito… o no! | River's running high. Nice and easy… or not! | 6 vado del río |
| cop_tr_7 | Aquí el mototaxi no entra. ¡Pero yo sí! | No mototaxis past here. But I've got wings! | 7 vuelo con guacamayas |
| cop_tr_8 | Está oscuro… Seguí la tonada. | It's dark… Follow the tune. | 8 túnel de Rosalila |
| cop_tr_9 | ¡Lo gris viene detrás! ¡Volá alto y no toqués nada! | The gray's right behind us! Fly high and don't touch a thing! | 9 plaza y Escalinata |
| cop_tr_10 | ¡A la cocina! ¡Aguantá, chiquito! | To the kitchen! Hang in there, little one! | 10 regreso, al jade |

## 4. Peligros (C)
| id | Español | English | Tramo |
|---|---|---|---|
| cop_ojo_charco | ¡Charco! | Watch the puddle! | 1 |
| cop_ojo_carreta | ¡Carreta! | Cart ahead! | 1, 2 |
| cop_ojo_piedra | ¡Ojo, piedra! | Watch it, rock! | 1, 4 |
| cop_ojo_puesto | ¡Los tomates no! | Not the tomatoes! | 2 |
| cop_ojo_perro | ¡Perrito! | Puppy! | 2: siempre cruza a salvo |
| cop_ojo_flor | ¡Por el camino, no por las flores! | On the path, not the flowers! | 3 |
| cop_ojo_abeja | ¡Abejas! Permiso, señoras… | Bees! Pardon me, ladies… | 3 |
| cop_ojo_curva | ¡Curva cerrada! | Sharp turn! | 4 |
| cop_ojo_rama | ¡Rama! ¡Agachate! | Branch! Duck! | 4 |
| cop_ojo_vapor | ¡No veo, no veo! | Can't see, can't see! | 5 |
| cop_ojo_chorro | ¡Chorro caliente! | Hot steam! | 5 |
| cop_ojo_tronco | ¡Tronco en el agua! | Log in the water! | 6 |
| cop_ojo_jala | ¡Nos jala el río! | The river's pulling us! | 6 |
| cop_ojo_ceiba | ¡Arriba, arriba! | Up, up, up! | 7 |
| cop_ojo_angosto | ¡Alas pegadas! | Tuck your wings! | 8 |
| cop_ojo_gris | ¡No mirés atrás! | Don't look back! | 9 |
| cop_ojo_jade_1 | ¡Se está apagando! | It's fading! | jade bajo |
| cop_ojo_jade_2 | ¡Ya casi no se oye! | I can barely hear it! | jade crítico |

## 5. Manejo, aciertos y caídas (C)
| id | Español | English | Cuándo |
|---|---|---|---|
| cop_man_1 | ¡Pi, pi! ¡Que voy! | Beep, beep! Coming through! | bocina |
| cop_man_2 | ¡Ay, mi sombrero! …Ya, ya lo tengo. | My hat! …Okay, got it. | se le vuela y lo agarra |
| cop_man_3 | ¡En dos ruedas! ¡Beto, no mirés! | On two wheels! Beto, don't look! | se inclina |
| cop_man_4 | ¡Qué derrapada, vos! | Oh, what a drift! | derrape perfecto |
| cop_bien_1 | ¡Eso! ¡Como si tuviera licencia! | Yes! Almost like I've got a license! | buena racha |
| cop_bien_2 | ¡Ya le veo la olla! | I can see the pot! | se acerca |
| cop_bien_3 | ¡Mirá, otra teja con color! | Look, another roof's got its color! | color sube |
| cop_bien_4 | ¡Buenos días, colegas! | Morning, coworkers! | vuela junto a las guacamayas |
| cop_control_1 | ¡Aquí ya no se apaga nada! | Nothing fades here anymore! | punto de control |
| cop_cae_1 | El mototaxi, bien. Yo… más o menos. | Mototaxi's fine. Me… so-so. | caída |
| cop_cae_2 | Eso ya venía rayado. | That scratch was already there. | caída |
| cop_cae_3 | ¡Arriba, que Beto nos está esperando! | Up we go, Beto's waiting! | caída |
| cop_cae_4 | ¡Glu…! Con jabón, y quedaba lavado. | Glub! Add soap and it's a car wash. | cae al río |
| cop_tip_calle | En la piedra mojada, frená antes de la curva. | On wet stone, brake before the turn. | perdió en 1–2 |
| cop_tip_niebla | Si no ves el camino, mirá los cercos. | Can't see the road? Watch the fences. | perdió en 4–5 |
| cop_tip_rio | No peleés con el río. Dejate llevar y salís. | Don't fight the river. Ride it, then steer out. | perdió en 6 |
| cop_tip_tunel | El jade alumbra más cuando te acercás. | The jade glows brighter as you get closer. | perdió en 8 |
| cop_tip_gris | Lo gris es lento en lo alto. ¡Subí! | The gray is slower up high. Climb! | perdió en 9 |

## 6. Premios y resultados (C)
| id | Español | English | Cuándo |
|---|---|---|---|
| cop_cacao_1 | ¡Cacao dorado entre los girasoles! | Golden cacao, right in the sunflowers! | lo agarra en 3 |
| cop_cacao_2 | ¡Otro cacao! ¡Qué buen ojo, vos! | Another cacao! Good eye! | lo agarra |
| cop_boleto | ¡No puede ser! ¡Un boleto! | No way! A ticket! | boleto escondido |
| cop_cofre | Un cofre… ¿y quién lo dejó aquí? | A chest… now who left this here? | cofre |
| cop_atajo | Este camino no sale en el mapa… | This road's not on the map… | atajo |
| cop_fin_bronce | ¡Bronce! Y Beto, contento. | Bronze! And Beto's happy. | medalla |
| cop_fin_plata | ¡Plata! El oro va una cuadra adelante. | Silver! Gold's one block ahead. | medalla |
| cop_fin_oro | ¡Oro! ¡Doña Mina, sirva otra! | Gold! Doña Mina, seconds, please! | medalla |
| cop_fin_jade | ¡Jade! ¡Púchica, ni el papá de Beto! | Jade! Wow, not even Beto's dad drives like that! | medalla |
| cop_fin_record | ¡Tu mejor tiempo! | Your best time! | se puede reusar `oak_fin_record` |

Del capítulo 1 se reusan sin regrabar: `oak_turbo_*`, `oak_cacao_ve`, `oak_bien_1`, `oak_fin_record`.

## 7. Un dato por tramo (C)
Verificados en `../LUGARES_CAP2.md` (sección 4). Los años van en letras porque así se graban; el subtítulo puede usar cifras.
| id | Tramo | Español | English | Fuente |
|---|---|---|---|---|
| cop_dato_1 | 1 calles | En mil ochocientos treinta y nueve, un viajero, John Lloyd Stephens, escribió que pagó cincuenta dólares por Copán. ¡Cincuenta! | In eighteen thirty-nine, a traveler named John Lloyd Stephens wrote that he paid fifty dollars for Copán. Fifty! | PBS NOVA cita su libro. No decir que compró las ruinas |
| cop_dato_2 | 2 mercado | La guara roja es el ave nacional de Honduras desde mil novecientos noventa y tres. ¡Pariente mía! | The scarlet macaw has been Honduras's national bird since nineteen ninety-three. That's family! | tunota, decreto 36-93 |
| cop_dato_3 | 3 girasoles | Este campo nació en la pandemia: sembraron girasoles para darles de comer a las vacas. | This field was born during the pandemic: they planted sunflowers to feed the cows. | El Heraldo, La Prensa |
| cop_dato_4 | 4 cafetal | Aquí el café crece a la sombra de otros árboles… y dicen que sabe a chocolate. | Coffee grows here in the shade of other trees… and they say it tastes like chocolate. | El Heraldo |
| cop_dato_5 | 5 termales | En Honduras no hay volcanes activos… y aun así, aquí el agua brota caliente de la tierra. | Honduras has no active volcanoes… and even so, here the water comes out of the ground hot. | El Heraldo, "Luna Jaguar, un lugar mítico"; La Prensa: "nacimiento de aguas termales" |
| cop_dato_5b | 5 termales | Eso que ves es vapor. Y las figuras mayas del camino son réplicas, hechas de piedra y cal. | That's steam you're seeing. And the Maya figures along the path are replicas, made of stone and lime. | El Heraldo, misma nota: "Réplicas mayas, un trabajo tallado con piedra y cal" |
| cop_dato_6 | 6 río | Hace siglos, este río se llevó un pedazo de la Acrópolis. | Centuries ago, this river carried away a piece of the Acropolis. | Ricardo Agurcia en El Heraldo |
| cop_dato_7 | 7 vuelo | Desde el dos mil once sueltan guaras en Copán… y ya nacen libres. | Since twenty eleven, macaws have been released in Copán… and now they're being born free. | Mongabay |
| cop_dato_8 | 8 túnel | A Rosalila no la botaron: la enterraron con cuidado. Ricardo Agurcia la encontró en mil novecientos ochenta y nueve. | They didn't tear Rosalila down: they buried it with care. Ricardo Agurcia found it in nineteen eighty-nine. | EFE/E&N |
| cop_dato_9 | 9 plaza | Solo los primeros quince escalones estaban en su lugar. | Only the first fifteen steps were still in place. | Penn Museum, Roby et al., La Prensa |
| cop_dato_10 | 10 regreso | En Honduras, el maya ch'orti' casi nadie lo habla ya… Pero hay ocho personas que lo aprendieron de nuevo, y en la escuela lo están enseñando. | In Honduras, almost no one speaks Maya Ch'orti' anymore… But eight people have learned it again, and they're teaching it at school. | FILAC |

**Sobre la Escalinata.** No decir "sin saber leerla" ni "nadie la puede leer": algo ya se leía, y hoy se ha recuperado buena parte del orden. `cop_libro_3` dice "imaginate" y no lo afirma de la Escalinata. No dar cifras de escalones ni de glifos: las fuentes no coinciden.

## 8. Música
Ya copiada con los efectos a `borrador/snd/ruta/mus/` y `fx/`, con sus datos en `mus/loops.json` y `fx.json`.
| Archivo (`mus/`) | Uso |
|---|---|
| tonada_mina_tarareo | la tararea Doña Mina o su mamá; seca, para mezclar |
| tonada_mina_jade | caja de música, el jade sin voz; donde se oye el canto va Rosa |
| himno_mina_tarareo | primera frase entera, 7,7 s, para el prólogo |
| tonada_mina_marimba | marimba sola: túnel, menú, prólogo |
| tema_copan_marimba | tema completo con banda; `cop_color` y resultados |
| copan_1, _2, _3 | música de carrera por capas, mismo inicio y largo: 1 marimba (siempre), 2 guitarra y bajo (velocidad), 3 tambores (peligro o cerca de alcanzarlo) |
| copan_gris | la misma carrera sin color; al perder color bajar 3, 2 y 1 y dejarla sola |
| carrera_gris | tramo 9, con el Olvido detrás |
| tonada_mina.mid / .json | partitura para tocarla con otros instrumentos |

Los bucles usan `mus/loops.json`. Las `tonada_mina_*`, `himno_mina_tarareo` y `tema_copan_marimba` son el **coro del Himno Nacional**, 8 primeros compases (música de Carlos Hartling, 1869-1920, dominio público), en el tono en que canta Rosa: sol, 28 centésimas abajo. La melodía salió de dos grabaciones de banda que coinciden. La de carrera (`copan_*`) es original. No imita música maya ni ch'orti'.

## 9. Efectos (`fx/`, datos en `fx.json`)
**Grabados.** Los `_loop` se usan con `loop_start`/`loop_end`, igual que en el capítulo 1.
- **Mototaxi:** `mototaxi_arranca`, `_ralenti_loop`, `_marcha_loop`, `_rapido_loop` (mezclar los tres según velocidad y mover `playbackRate` entre 0,85 y 1,2), `_derrape`, `_bocina`, `_frena`, `_dosruedas`, `_salta`, `_cae`; `empedrado_loop`, `tierra_loop`.
- **Golpes:** `llanta_charco`, `piedra_golpe`, `piedras_ruedan`, `toldo_rebota`, `rama_azota`, `caldera_revienta`.
- **Girasoles:** `girasoles_loop`, `girasoles_roza`, `abejas_loop`, `abejas_pasan`.
- **Termales:** `termales_loop`, `vapor_chorro`, `termales_burbuja`.
- **Río y túnel:** `rio_loop`, `rio_cruza`, `tunel_entra`, `tunel_loop`.
- **Lugares:** `cocina_loop`, `piedra_moler`, `mercado_loop`, `cafetal_loop`, `guacamayas_loop`, `guacamayas_vuelan`.
- **Historia:** `jade_debil`, `gris_avanza_loop`.

**Del capítulo 1:** `chatarra_loop`, `chatarra_desarma`, `olla`, `tronco_rueda`, `perro`, `vaca`, `choque`, `alas_*`, `planeo_*`, `turbo`, `jade`, `cacao_*`, `cofre_abre`, `color_vuelve`, `pueblo_apaga`, `latido_loop`, `cohetes_cielo`, `slowmo_*`.
- **Últimos:** `sombrero_vuela`, `carreta_pasa`, `carreta_esquiva`, `tomates_caen`, `teja_color`, `tejas_ola`, `girasoles_voltean`, `comal_loop`, `tortilla_palmea`.

## 10. Frases que no caben en su hueco (los dos lugares)
Cuenta hecha con `../../audio/huecos.py` en nivel Aventurero: el hueco es el tiempo hasta el próximo aviso de peligro con voz, la próxima frase o el final del tramo. Es una estimación: con el máximo de 2 avisos por partida, los huecos crecen.
**Uso:** si no cabe, la versión `_c`; si tampoco, esperar. Las reglas (`cop_regla_1`, `cop_regla_2`, `oak_regla_1`) y los datos merecen 4 a 6 s sin peligro: conviene mover el estorbo, no cortar la frase.

| Tramo | Frase | Empieza | Dura ES/EN | Hueco | Versión corta |
|---|---|---|---|---|---|
| llegada | oak_ruta_vuelta_2 | 0.3 s | 1.23/1.42 | 0.1 s | — |
| canales | oak_ruta_canal_1 | 8.3 s | 1.22/1.45 | 0.5 s | — |
| boca | oak_ruta_manglar_1 | 0.3 s | 0.98/1.43 | 0.1 s | — |
| boca | oak_regla_1 | 3 s | 3.69/3.94 | 0.5 s | oak_regla_1_c 1.53/1.41 |
| boca | oak_manglar_1 | 8.4 s | 2.09/3.16 | 0.2 s | oak_manglar_1_c 1.42/1.55 |
| boca | oak_manglar_2 | 10 s | 2.8/3.15 | 1.5 s | oak_manglar_2_c 1.2/1.51 |
| manglar | oak_ruta_manglar_1 | 0.3 s | 0.98/1.43 | 0.4 s | — |
| manglar | oak_pir_boca_1 | 2.2 s | 3.23/2.77 | 1.5 s | oak_pir_boca_1_c 2.06/2.36 |
| manglar | oak_pir_lab_2 | 10.6 s | 3.86/4.0 | 0.5 s | oak_pir_lab_2_c 1.26/1.65 |
| manglar | oak_pir_barco_1 | 15.3 s | 2.39/2.59 | 2.3 s | — |
| arrecife | oak_meta | 0.3 s | 2.01/2.11 | 0.4 s | — |
| cop_calle | cop_tr_1 | 0.3 s | 1.82/2.05 | 1.9 s | — |
| cop_calle | cop_regla_1 | 2.2 s | 4.31/4.12 | 1.3 s | cop_regla_1_c 2.07/2.5 |
| cop_calle | cop_dato_1 | 5 s | 8.1/7.99 | 4.1 s | cop_dato_1_c 4.32/3.62 |
| cop_parque | cop_tr_2 | 0.3 s | 2.14/2.12 | 0.9 s | — |
| cop_parque | cop_dato_2 | 2.6 s | 5.7/5.71 | 1.1 s | cop_dato_2_c 2.27/2.31 |
| cop_girasoles | cop_tr_3 | 0.3 s | 2.38/3.02 | 1.3 s | — |
| cop_girasoles | cop_dato_3 | 7.4 s | 4.75/5.58 | 0.1 s | cop_dato_3_c 3.17/2.91 |
| cop_cafetal | cop_tr_4 | 0.3 s | 2.5/3.94 | 1.0 s | cop_tr_4_c 1.35/1.86 |
| cop_cafetal | cop_dato_4 | 4 s | 4.6/5.66 | 2.3 s | cop_dato_4_c 1.71/1.79 |
| cop_termales | cop_tr_5 | 0.3 s | 3.76/2.64 | 2.7 s | cop_tr_5_c 1.55/2.15 |
| cop_termales | cop_dato_5 | 3 s | 5.54/5.81 | 3.2 s | cop_dato_5_c 2.64/3.1 |
| cop_vado | cop_tr_6 | 0.3 s | 3.94/3.59 | 3.1 s | cop_tr_6_c 1.61/1.63 |
| cop_vuelo | cop_bien_4 | 2.6 s | 1.81/1.27 | 0.9 s | — |
| cop_tunel | cop_tr_8 | 0.3 s | 2.78/2.38 | 2.7 s | — |
| cop_tunel | cop_dato_8 | 3 s | 6.64/6.75 | 5.8 s | cop_dato_8_c 2.37/2.09 |
| cop_plaza | cop_tr_9 | 0.3 s | 3.98/3.58 | 1.0 s | cop_tr_9_c 1.34/1.64 |
| cop_regreso | cop_tr_10 | 0.3 s | 2.38/2.73 | 2.1 s | — |
| cop_regreso | cop_dato_10 | 2.4 s | 7.36/7.5 | 1.2 s | cop_dato_10_c 2.86/2.55 |

## Por decidir
- Voces elegidas por la usuaria: **Doña Mina 1** (`lAAMgdmSFDX9YjFySHvd`) y **Beto 1** (`zJtOCbdQjTZt7YZtkRDP`).

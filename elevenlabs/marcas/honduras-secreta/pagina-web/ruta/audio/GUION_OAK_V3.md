# Oak Ridge V3 · Guion de voces 

**Estado: grabado.** Las frases y duraciones reales están en `snd/ruta/voces.json`.
C = Colmillín · G = Don Guazalo. Archivos: `snd/ruta/<id>_<es|en>.mp3`. Los ids con `_1 _2 _3` son variantes: sonar una al azar y no repetir la última.
Tono: G ronco, vanidoso y amenazante con gracia; nunca insulta ni aterra. C valiente y bromista; cuando avisa, frase corta y clara. El inglés adapta el chiste.

**Reglas para el motor**
- Una sola voz a la vez. Prioridad: aviso de ruta y peligro > historia > aciertos > provocaciones > datos del lugar.
- Provocaciones: mínimo 9 s entre una y otra, y nunca encima de un aviso.
- Las voces `lug_m1_*` ya grabadas suenan solo en tramos tranquilos; si hay peligro, se saltan.

## 1. Escenas
| id | Quién | Español | English | Cuándo |
|---|---|---|---|---|
| oak_intro_1 | C | Un pedazo del Corazón cayó en Oak Ridge… y todo se encendió. | A piece of the Heart fell on Oak Ridge… and everything lit up. | `oak_intro`, noche |
| oak_intro_2 | G | Qué brillo más lindo… ¡Lástima que ahora es mío! | Such a lovely glow… Too bad it's mine now! | arranca el pedazo |
| oak_intro_3 | C | ¡El pueblo se está quedando sin color! ¡Mi tabla, rápido! | The town is losing its color! My board, quick! | agarra la tabla |
| oak_meta | C | ¡Hay que alcanzarlo antes del arrecife! | We have to catch him before the reef! | primer segundo de juego |
| oak_manglar_1 | G | Aquí hasta la luz se pierde… | In here, even the light gets lost… | `oak_manglar` |
| oak_manglar_2 | C | Apagá lo que querás. ¡Yo sigo tu brillo! | Turn off whatever you like. I'll follow your glow! | al entrar |
| oak_gana_2 | C | Mirá, Oak Ridge… ahí está tu color. | Look, Oak Ridge… there's your color. | onda de color |
| oak_pierde_2 | C | No… Otra vez. ¡Vos podés! | No… One more time. You've got this! | botón de reintentar ya visible |

## 2. Avisos de ruta (C)
| id | Español | English | Cuándo |
|---|---|---|---|
| oak_ruta_canal_1 | ¡Seguí la luz verde! | Follow the green light! | inicio o desvío en canales |
| oak_ruta_canal_2 | ¡Entre las casas! | Between the houses! | desvío en canales |
| oak_ruta_manglar_1 | ¡Por el manglar! | Into the mangroves! | cambio de tramo o desvío |
| oak_ruta_manglar_2 | ¡Se ríe por allá! | I hear him! There! | desvío a oscuras |
| oak_ruta_ola_1 | ¡Agarrá esa ola! | Catch that wave! | cambio de tramo |
| oak_ruta_ola_2 | ¡Ahora, arriba! | Now! Go up! | momento justo de despegar |
| oak_ruta_bahia_1 | ¡A la bahía! | To the bay! | cambio de tramo |
| oak_ruta_vuelta_1 | ¡Al otro lado! | Other way! | va en contra |
| oak_ruta_vuelta_2 | ¡Seguí la guacamaya! | Follow the macaw! | 3 s desviado |

## 3. Peligros (C)
| id | Español | English | Cuándo |
|---|---|---|---|
| oak_ojo_nasa | ¡Ojo, nasas! | Watch out, fish traps! | suelta nasas |
| oak_ojo_boya | ¡Ojo, boyas! | Buoys in the water! | suelta boyas |
| oak_ojo_raiz | ¡Las raíces se cierran! | The roots are closing in! | manglar |
| oak_ojo_tiburon | ¡Aleta a la vista! | Fin ahead! | antes de que cruce el tiburón |
| oak_ojo_lejos_1 | ¡Se nos va! | He's getting away! | distancia alta |
| oak_ojo_lejos_2 | ¡El pueblo se apaga! ¡Más rápido! | The town is fading! Faster! | distancia crítica |
| oak_ojo_ultima | ¡Una caída más y se escapa! | One more fall and he's gone! | 2 caídas seguidas |

## 4. Provocaciones (G)
| id | Español | English | Cuándo |
|---|---|---|---|
| oak_prov_1 | ¡Alcanzame si podés, plumero con sombrero! | Catch me if you can, you feather duster in a hat! | inicio |
| oak_prov_2 | ¿Eso es todo, pajarito? | Is that all, little bird? | va lejos |
| oak_prov_3 | ¡Mi abuela rema más rápido! | My grandma paddles faster! | va lejos |
| oak_prov_4 | Mirá cómo se apaga tu pueblito… | Look at your little town fading… | color bajo |
| oak_prov_5 | ¡Un regalito para vos! | A little gift for you! | suelta un estorbo |
| oak_prov_6 | ¡Todo fríamente calculado! | All coldly calculated! | te caíste |
| oak_prov_7 | ¿Tenés miedo a la oscuridad? | Afraid of the dark? | manglar |
| oak_prov_8 | ¡Uy! ¿Te mojaste el sombrero? | Oops! Did your hat get wet? | te caíste |
| oak_risa_1, _2, _3 | (risa ronca: corta, larga y a lo lejos) | (igual, un solo archivo para los dos idiomas) | guía sonora |

## 5. Don Guazalo pierde terreno (G)
| id | Español | English | Cuándo |
|---|---|---|---|
| oak_nervio_1 | ¡No te me pegués tanto! | Back off, feathers! | muy cerca |
| oak_nervio_2 | ¿Todavía seguís ahí? | You're still there? | sale del manglar |
| oak_golpe_1 | ¡Eh, eso raspa! | Hey, watch the paint! | 1.ª embestida |
| oak_golpe_2 | ¡La olla de mi mamá no! | Not my mama's cooking pot! | 2.ª embestida |

## 6. Aciertos (C)
| id | Español | English | Cuándo |
|---|---|---|---|
| oak_bien_1 | ¡Eso, macizo! | Oh yeah, smooth! | buena maniobra |
| oak_bien_2 | ¡Ya casi lo tengo! | I've almost got him! | se acerca |
| oak_bien_3 | ¡Mirá, vuelve el color! | Look, the color's coming back! | color sube |
| oak_turbo_1 | ¡Con todo! | Full speed! | suelta el turbo |
| oak_turbo_2 | ¡Agárrense las plumas! | Hold on to your feathers! | suelta el turbo |
| oak_vuelo_1 | ¡Esto sí es volar! | Now this is flying! | despegue perfecto |
| oak_emb_1 | ¡Uno! ¡Faltan dos! | One! Two to go! | 1.ª embestida |
| oak_emb_2 | ¡Uno más y lo suelta! | One more and he drops it! | 2.ª embestida |
| oak_emb_3 | ¡Soltá ese Corazón! | Let go of that Heart! | 3.ª embestida |
| oak_control_1 | ¡Este tramo ya es nuestro! | This stretch is ours! | punto de control |

## 7. Caídas y derrota (C): anima y enseña
| id | Español | English | Cuándo |
|---|---|---|---|
| oak_cae_1 | ¡Arriba, que sigo aquí! | Up we go, I'm still here! | caída |
| oak_cae_2 | El sombrero, bien. Yo, mojado. | Hat's fine. Me, I'm soaked. | caída |
| oak_cae_3 | ¡Glu…! ¡Eso no cuenta! | Glub! That didn't count! | caída |
| oak_tip_canal | Fijate dónde cae cada nasa antes de girar. | Watch where each trap lands before you turn. | perdió en canales |
| oak_tip_manglar | En lo oscuro, seguí su brillo. | In the dark, follow his glow. | perdió en manglar |
| oak_tip_ola | Esperá a que la ola suba… y ahí saltás. | Wait for the wave to rise… then jump. | perdió en la ola |
| oak_tip_bahia | Dejalo tirar primero. Después, ¡vas vos! | Let him throw first. Then it's your turn! | perdió en la bahía |

## 8. Victoria y resultados (C)
| id | Español | English | Cuándo |
|---|---|---|---|
| oak_fin_oro | ¡Oro! ¡Qué bárbaro, vos! | Gold! You're unreal! | medalla de oro |
| oak_fin_jade | ¡Jade! ¡Púchica, sos leyenda! | Jade! Wow, you're a legend! | medalla de jade |
| oak_fin_plata | ¡Plata! El oro anda cerquita. | Silver! Gold's right around the corner. | medalla de plata |
| oak_fin_bronce | ¡Bronce! Y el pueblo, a todo color. | Bronze! And the town's in full color. | medalla de bronce |
| oak_fin_record | ¡Tu mejor tiempo! | Your best time! | récord propio |
| oak_fin_cofre | ¿Y este cofre? ¡Abrilo, abrilo! | What's this chest? Open it, open it! | encuentra cofre |

## 9. Explosiones, peligros nuevos y cacao
| id | Quién | Español | English | Cuándo |
|---|---|---|---|---|
| oak_ojo_barril | C | ¡Barriles! ¡Agachate! | Barrels! Duck! | antes de que reviente el muelle |
| oak_ojo_gas | C | ¡Gas de pantano! | Swamp gas! | burbujas en el manglar |
| oak_ojo_remolino | C | ¡Remolino! | Whirlpool! | remolino |
| oak_ojo_corriente | C | ¡Nos jala la corriente! | Strong current! | corriente |
| oak_ojo_puente | C | ¡Se cierra el puente! | Bridge closing! | puente levadizo |
| oak_ojo_tronco | C | ¡Tronco rodando! | Rolling log! | tronco |
| oak_ojo_red | C | ¡Una red! | Falling net! | red |
| oak_ojo_lancha | C | ¡Lancha cruzando! | Boat crossing! | lancha |
| oak_ojo_rafaga | C | ¡Viene una ráfaga! | Big gust coming! | viento en el vuelo |
| oak_ojo_rayo | C | ¡Ojo con el mástil! | Watch that mast! | rayo |
| oak_bum_1 | C | ¡Mi madre, qué bombazo! | Whoa, what a blast! | revienta el muelle |
| oak_bum_2 | C | ¡Ese muelle ya era viejo! | That dock was old anyway! | tras pasar |
| oak_bum_3 | G | ¡Eso… también estaba calculado! | That was… also calculated! | tras el muelle |
| oak_gas_1 | G | ¡Yo no fui! ¿O sí? | That wasn't me! Or was it? | ¡puf! verde |
| oak_cohetes_1 | G | ¡Mis cohetes no! | Not my fireworks! | se encienden solos |
| oak_cohetes_2 | C | ¡Fiesta en el cielo! | Party in the sky! | cohetes en la bahía |
| oak_cacao_ve | C | Algo brilla por ahí… | Something's shining over there… | cacao cerca |
| oak_cacao_1 | C | ¡Cacao dorado! ¡Qué suerte, vos! | Golden cacao! Lucky us! | lo agarra |
| oak_cacao_2 | C | ¡Una mazorca que brilla! | A cacao pod that glows! | lo agarra |
| oak_cacao_3 | C | ¡Esto no se halla todos los días! | You don't find this every day! | lo agarra |

## 10. El manglar de los piratas
Lo que tiene respaldo se dice como hecho; lo demás, con "cuentan que…". Fuentes en `ruta/PIRATAS_OAKRIDGE.md`.
| id | Quién | Español | English | Cuándo |
|---|---|---|---|---|
| oak_pir_boca_1 | C | Cuentan que por aquí se escondían los piratas… | They say pirates used to hide around here… | cortina de lianas (leyenda) |
| oak_pir_boca_2 | G | ¿Un camino? ¿Cuál camino? | A path? What path? | se mete por las lianas |
| oak_pir_lab_1 | C | Mirá las raíces… ¡tienen marcas! | Look at the roots… they've got marks! | entrada del laberinto |
| oak_pir_lab_2 | G | Izquierda, derecha… ¡Perdete, pajarito! | Left, right… Get lost, little bird! | laberinto |
| oak_pir_lab_3 | C | Por aquí es más largo… ¡pero mirá qué hay! | This way's longer… but look what's here! | camino equivocado |
| oak_pir_barco_1 | C | ¡Un barco hundido! Con permiso… | A sunken ship! Don't mind me… | entra al casco |
| oak_pir_barco_2 | C | ¡Se cae a pedazos! ¡A la proa! | It's falling apart! To the bow! | se desploma |
| oak_pir_refugio_1 | C | Un refugio… como el que tuvo Philip Ashton. | A shelter… like the one Philip Ashton had. | fogata |
| oak_pir_marca | C | ¡Otra marca del náufrago! | Another mark from the castaway! | cada una de las 3 marcas |
| oak_pir_cofre_1 | C | ¿Sin oro? ¡Esto es mejor: un mapa! | No gold? This is better: a map! | abre el cofre (ficción) |
| oak_pir_cofre_2 | G | ¡Llegué primero! Y me voy… ¡con estruendo! | I got here first! And I'm leaving… with a bang! | explosión de salida |

**Descubrimientos** (hechos; suenan al tocarlos, con el juego tranquilo)
| id | Quién | Español | English | Cuándo |
|---|---|---|---|---|
| oak_desc_ashton | C | Esto sí pasó: en 1723, el joven Philip Ashton se les escapó a los piratas aquí en Roatán. Al principio solo comía fruta… ¡y vivió para contarlo! | This one's true: in 1723, young Philip Ashton escaped from pirates right here on Roatán. At first he ate nothing but fruit… and he lived to tell the tale! | refugio |
| oak_desc_ensenadas | C | Los bucaneros pasaban el invierno en Roatán. Estas ensenadas hondas del sur eran su mejor refugio. | Buccaneers spent their winters on Roatán. These deep southern coves were their best shelter. | ensenada |
| oak_desc_iguana | C | ¡Hola, hermosa! Esta iguana solo vive en Roatán, en ningún otro lugar del mundo. Está en peligro: se mira y se cuida. | Hello, gorgeous! This iguana lives only on Roatán, nowhere else on Earth. She's endangered, so we look and we protect. | iguana |
| oak_desc_canal | C | Entre Roatán y Santa Elena hay un canal angostito que cruza el manglar. Mide unos quince metros… ¡mi tabla cabe! | Between Roatán and Santa Elena there's a skinny channel through the mangroves. About fifty feet wide… my board fits! | canal |
| oak_desc_port_royal | C | En 1782 hubo una batalla en Port Royal. Todavía quedan ruinas inglesas. | In 1782 there was a battle at Port Royal. You can still find English ruins there. | ruinas |

## 11. La historia con corazón
Manda `ruta/HISTORIA_CORAZON.md`. La mamá habla español catracho y suena igual en los dos idiomas.
| id | Quién | Español (subtítulo) | Inglés | Cuándo |
|---|---|---|---|---|
| cor_mama_1 | Mamá | Mijo… vení, ya está la comida. Se te va a enfriar. | (subtítulo) Honey… come on, food's ready. It's gonna get cold. | La voz (voz elegida por la usuaria) |
| cor_col_prologo | C | Mi abuela decía que un lugar no se muere cuando se cae… se muere cuando nadie lo cuenta. | My grandma used to say a place doesn't die when it falls down… it dies when nobody tells its story. | prólogo, en la ventana |
| cor_col_naufrago | C | Estuvo solo, aquí mismo. Y lo sabemos… porque él lo contó. | He was all alone, right here. And we know it… because he told the story. | El náufrago, después de `oak_desc_ashton` |
| cor_col_mornin | C | ¡Mornin', Miss Ivy! ¿Así se dice? | Mornin', Miss Ivy! Did I say it right? | aprende su palabra del lugar |
| cor_guaz_olla | G | ¡No! ¡La olla! | No! The pot! | 3.ª embestida: suelta el jade y se lanza |
| cor_guaz_voz_1 | G | Así sonaba… | That's how she sounded… | La voz |
| cor_guaz_voz_1b | G | Así sonaba mi mamá… | That's how my mama sounded… | La voz; deja claro de quién es la voz (en lugar de `cor_guaz_voz_1`) |
| cor_guaz_voz_2 | G | Ya se me estaba olvidando. | I was starting to forget. | La voz, tras una pausa larga |
| cor_guaz_color | G | Guardala vos. Yo ya la oí. | You keep it. I already heard her. | El color |
| cor_guaz_agua | G | ¿Llorando, yo? Me entró agua. | Crying? Me? I've got water in my eye. | El color, vuelve el humor |

**Inglés isleño · BORRADOR.** Falta que lo revise, y ojalá lo grabe, una persona de Oak Ridge. No publicar antes. Suena igual en los dos idiomas, siempre con subtítulo.
| id | Quién | Español (subtítulo) | Inglés | Cuándo |
|---|---|---|---|---|
| cor_ivy_1 | Miss Ivy | …y esa noche todo el mar brillaba, Junior. ¿Me estás oyendo, mi niño? | …and that night the whole sea was shinin', Junior. You hearin' me, child? | prólogo |
| cor_junior_1 | Junior | Ajá, abuela. | Mm-hm, Granny. | prólogo, sin ver |
| cor_ivy_2 | Miss Ivy | …No importa. | …Never mind. | prólogo, bajito |
| cor_junior_2 | Junior | Abuela… ¿me la contás otra vez? | Granny… tell me it again? | El color |
| cor_ivy_3 | Miss Ivy | ¿Desde el principio? | From the start? | El color |
| cor_junior_3 | Junior | Desde el principio. | From the start. | El color |
| cor_ivy_corte | Miss Ivy | …y esa noche, todo el mar… | …and that night, the whole sea was shinin' bright. | derrota: se corta a media frase |
| isla_saludo_1 | Miss Ivy | ¡Buenos días, mi niño! | Mornin', child! | casa con color |
| isla_saludo_2 | Junior | ¡Buenas, buenas! | Mornin'! Mornin'! | casa con color |
| isla_aviso_1 | Junior | ¡Cuidado con la lancha! | Watch the boat! | lancha cruzando |
| isla_aviso_2 | Miss Ivy | ¡Fijate por dónde vas, mi niño! | Watch your step, child! | muelle |
| isla_aviso_3 | Junior | ¡Se fue por allá, por el manglar! | He gone that way, by the mangrove! | señala el camino |
| isla_animo_1 | Miss Ivy | ¡Dale, mi niño! | Go on, child! | persecución |
| isla_animo_2 | Junior | ¡Ya casi! ¡Dale, dale! | Almost got him! Go, go! | cerca de alcanzarlo |
| isla_gracias | Miss Ivy | Gracias, mi niño. Vení a comer algo. | Thank you, child. Come eat somethin'. | color de vuelta |

**La tonada** (`mus/tonada_*.mp3`): `tarareo` y `tarareo_manglar` (Don Guazalo), `caja`, `guitarra`, `completa` (El color). Partitura en `ruta/audio/tonada/`; otro instrumento con `tonada.py instrumento <nombre> <número General MIDI> [bpm] [transporte]`.

## 12. Auditoría de la historia y voces isleñas
- Frases nuevas de Oak Ridge, práctica (`prac_*`) y versiones cortas (`*_c`): textos en `auditoria.py`; duraciones en `voces.json`.
- Prólogo: cor_ivy_1 · cor_junior_1 · cor_ivy_2 · cor_col_olvido · cor_col_jade_1 · cor_col_jade_2. Robo: cor_col_robo. Enlace: cor_guaz_copan · cor_col_copan.
- Miss Ivy, Junior y el lanchero (isla_aviso_1 y _3) se regrabaron con acento caribeño: `islenas.py`. Voces de la biblioteca de ElevenLabs: Paulette (Miss Ivy), Annakay con el tono subido 9 % (Junior), Donovan Wilson (lanchero). Muestra: `muestra_islenas.mp3` y `.srt`.
- El nombre Samuel no se usó: en las series ya es un niño isleño de 12 años con voz aprobada.

## Retiradas: no usar
Los archivos siguen en su lugar para no romper el juego; en `voces.json` llevan `retirada`.
| id | Quién | Español | English | Por qué |
|---|---|---|---|---|
| oak_gana_1 | C | ¡Este pedazo se queda en casa! | This piece is staying home! | el jade lo coloca Don Guazalo: `cor_guaz_color` |
| oak_gana_3 | G | No entendés, pajarito… yo lo estaba escondiendo. | You don't understand, little bird… I was hiding it. | contradice el giro nuevo |
| oak_olla_1 | G | Al menos… la olla flota. | At least… the pot floats. | la olla se hunde y él se lanza por ella: `cor_guaz_olla` |
| oak_pierde_1 | G | ¡Buenas noches, Oak Ridge! | Good night, Oak Ridge! | en la derrota se corta la voz de la abuela: `cor_ivy_corte` |
| oak_golpe_3 | G | ¡Esto no estaba calculado! | This was not calculated! | en la 3.ª embestida va `cor_guaz_olla` y se corta la música |
| c1_fi_2, c1_fi_3 | G / C | (cap. 1 viejo) | | hablan de "esconderlo"; ya no es la historia |

## Por decidir
- Revisado por Juego: los tramos son **Canales, Manglar, La ola y Bahía** y las medallas **bronce, plata, oro y jade**. Todo lo grabado coincide.
- Las frases viejas de G (`c1_ap_2`, `c1_ri_1`, `c1_fi_2`, `m5_*`, `burla_*`) se regraban con la voz elegida para que siga siendo una sola persona, y Cine vuelve a mezclar sus videos.

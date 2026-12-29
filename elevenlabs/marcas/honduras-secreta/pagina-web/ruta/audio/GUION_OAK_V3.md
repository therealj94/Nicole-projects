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
| oak_gana_1 | C | ¡Este pedazo se queda en casa! | This piece is staying home! | `oak_final_gana`, encaja |
| oak_gana_2 | C | Mirá, Oak Ridge… ahí está tu color. | Look, Oak Ridge… there's your color. | onda de color |
| oak_gana_3 | G | No entendés, pajarito… yo lo estaba escondiendo. | You don't understand, little bird… I was hiding it. | susurro serio (reemplaza a `c1_fi_2`) |
| oak_pierde_1 | G | ¡Buenas noches, Oak Ridge! | Good night, Oak Ridge! | `oak_final_pierde`, con risa que se aleja |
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
| oak_ojo_boya | ¡Boyas al agua! | Buoys in the water! | suelta boyas |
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
| oak_golpe_3 | ¡Esto no estaba calculado! | This was not calculated! | 3.ª embestida |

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
| oak_fin_jade | ¡Jade! ¡Púchica, sos leyenda! | Jade! Wow, you're a legend! | medalla de jade (existe en el juego y faltaba; por grabar) |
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
| oak_ojo_red | C | ¡Cae una red! | Falling net! | red |
| oak_ojo_lancha | C | ¡Lancha cruzando! | Boat crossing! | lancha |
| oak_ojo_rafaga | C | ¡Viene una ráfaga! | Big gust coming! | viento en el vuelo |
| oak_ojo_rayo | C | ¡Ojo con el mástil! | Watch that mast! | rayo |
| oak_bum_1 | C | ¡Mi madre, qué bombazo! | Whoa, what a blast! | revienta el muelle |
| oak_bum_2 | C | ¡Ese muelle ya era viejo! | That dock was old anyway! | tras pasar |
| oak_bum_3 | G | ¡Eso… también estaba calculado! | That was… also calculated! | tras el muelle |
| oak_gas_1 | G | ¡Yo no fui! ¿O sí? | That wasn't me! Or was it? | ¡puf! verde |
| oak_cohetes_1 | G | ¡Mis cohetes no! | Not my fireworks! | se encienden solos |
| oak_cohetes_2 | C | ¡Fiesta en el cielo! | Party in the sky! | cohetes en la bahía |
| oak_olla_1 | G | Al menos… la olla flota. | At least… the pot floats. | cae sentado en la olla |
| oak_cacao_ve | C | Algo brilla por ahí… | Something's shining over there… | cacao cerca |
| oak_cacao_1 | C | ¡Cacao dorado! ¡Qué suerte, vos! | Golden cacao! Lucky us! | lo agarra |
| oak_cacao_2 | C | ¡Una mazorca que brilla! | A cacao pod that glows! | lo agarra |
| oak_cacao_3 | C | ¡Esto no se halla todos los días! | You don't find this every day! | lo agarra |

## Por decidir
- Revisado por Juego: los tramos son **Canales, Manglar, La ola y Bahía** y las medallas **bronce, plata, oro y jade**. Todo lo grabado coincide; solo falta `oak_fin_jade`.
- Las frases viejas de G (`c1_ap_2`, `c1_ri_1`, `c1_fi_2`, `m5_*`, `burla_*`) se regraban con la voz elegida para que siga siendo una sola persona, y Cine vuelve a mezclar sus videos.

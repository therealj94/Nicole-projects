# Genera borrador/data/ruta_lugares.json (guion educativo por tramo)
import json,os
U='https://ich.unesco.org/en/RL/language-dance-and-music-of-the-garifuna-00001'
R='https://www.roughguides.com/destinations/central-america-and-the-caribbean/honduras/bay-islands/utila/utila-iguana-station'
O='https://thirdeyemom.com/2013/04/13/the-stilted-homes-of-roatan/'
BI='https://encyclopedia.com/humanities/encyclopedias-almanacs-transcripts-and-maps/bahia-islas-de'
RR='https://reefresilience.org/?p=2805'
PEW='https://www.pew.org/en/about/news-room/news/2011/06/24/honduras-creates-a-shark-sanctuary'
SAND='https://oceanservice.noaa.gov/facts/sand.html'
WS='https://oceanservice.noaa.gov/facts/waterspout.html'
FR='https://www.allaboutbirds.org/guide/Magnificent_Frigatebird/overview'
IP='https://iucn.org/es/node/41635'
LP='https://www.laprensa.hn/honduras/plaplaya-santuario-tortuga-marina-honduras-gracias-a-dios-GELP1181575'
NPS='https://www.nps.gov/drto/learn/nature/seaturtleslight.htm'
IU='https://worldheritageoutlook.iucn.org/node/991'
WH='https://whc.unesco.org/en/list/196'
FO='https://www.frommers.com/destinations/raista-belen/'
FB='https://www.frommers.com/destinations/brus-laguna/side-trips/'
MA='https://www.internationalparks.org/honduras/Sandy%20Bay-West%20End'
LPR='https://www.laprensa.hn/honduras/satuye-garifunas-honduras-punta_gorda-FDLP1171127'
T=[]
def t(id,m,n,ne,f,ve,vi,te,ti,d): T.append(dict(id=id,mision=m,nombre=n,nombre_en=ne,fuente=f,voz='lug_'+id,voz_es=ve,voz_en=vi,tarjeta_es=te,tarjeta_en=ti,descubre=[dict(id=a,es=b,en=c) for a,b,c in d]))
FB2='https://www.frommers.com/destinations/roatan/regions-in-brief'
FOR='https://www.fodors.com/world/mexico-and-central-america/honduras/roatan-and-the-bay-islands/places/roatan/oak-ridge'
MANG='https://floridakeys.noaa.gov/plants/mangroves.html'
MR='https://minorityrights.org/communities/bay-island-creoles/'
# --- M1: Oak Ridge, un solo recorrido (6 frases) ---
t('m1_llegada','1-1','Oak Ridge, Roatán','Oak Ridge, Roatán',[O,R,FOR],
 "Oak Ridge, Roatán. Aquí la calle principal… ¡es el agua!",
 "Oak Ridge, Roatán. Around here, Main Street is made of water!",
 "Oak Ridge: pueblo pescador de Roatán donde la lancha es el transporte de todos los días.",
 "Oak Ridge: a fishing town in Roatán where boats are everyday transport.",
 [('m1_lancha',"Lancha: en Oak Ridge se va en ella a trabajar, a comprar y a visitar.","Skiff: in Oak Ridge it takes you to work, to shop and to visit."),
  ('m1_barco',"Barcos pesqueros: Oak Ridge es pueblo pescador, y se nota.","Fishing boats: Oak Ridge is a fishing town, and it shows."),
  ('m1_boya',"Boya: flota arriba para acordarse de lo que quedó abajo.","Buoy: it floats up here to mark what was left down below.")])
t('m1_canales','1-1','Los canales','The channels',[O,R],
 "¡Casas con patas! El agua pasa por debajo… ¡y yo también!",
 "Houses with legs! The water goes right under them, and so do I!",
 "Las casas se levantan sobre pilotes: quedan arriba del agua y de los jejenes.",
 "Houses stand on stilts, up above the water and the sandflies.",
 [('m1_pilotes',"Pilotes: mirá la marca verde, hasta ahí sube el agua.","Stilts: see the green line? That is how high the water gets.")])
t('m1_familias','1-1','Familias isleñas','Island families',[MR,BI],
 "Muchas familias de aquí vinieron de las Islas Caimán hace casi doscientos años. ¡Y todavía hablan su inglés isleño!",
 "Many families here came from the Cayman Islands almost two hundred years ago, and they still speak their island English!",
 "Isleños: su lengua materna es el inglés de las Islas de la Bahía.",
 "Bay Islanders: their mother tongue is Bay Islands English.",
 [('m1_iglesia',"Iglesia de madera: en el pueblo se oye español e inglés isleño.","Wooden church: around town you hear Spanish and island English."),
  ('m1_corredor',"Corredor: aquí se platica, se descansa y se mira pasar la lancha.","Porch: the place to chat, rest and watch the boats go by."),
  ('m1_gato',"¡Un gato! Tiene la mejor vista del canal… y lo sabe.","A cat! Best view on the channel, and it knows it."),
  ('m1_red',"Red al sol: hoy descansa, mañana vuelve al agua.","Net in the sun: resting today, back in the water tomorrow.")])
t('m1_manglar','1-1','Túnel de manglar','Mangrove tunnel',[MANG,FB2],
 "Shhh… el manglar es la guardería de los peces. Entre estas raíces crecen los del arrecife.",
 "Shhh, the mangrove is a nursery. Baby reef fish grow up safe between these roots.",
 "Manglar: cría peces y cuida la costa de las tormentas.","Mangroves raise young fish and shield the coast from storms.",
 [('m1_mangle',"Mangle: sus raíces salen al aire para sostenerlo y respirar.","Mangrove: its roots rise into the air to hold it up and help it breathe.")])
t('m1_vuelo','1-1','El arrecife desde el aire','The reef from the air',[RR,'https://en.wikipedia.org/wiki/Mesoamerican_Barrier_Reef_System'],
 "¡Mirá esa línea turquesa! Es parte del segundo arrecife de barrera más grande del mundo.",
 "See that turquoise line? It's part of the second-largest barrier reef in the world!",
 "Arrecife Mesoamericano: pasa por México, Belice, Guatemala y Honduras.","The Mesoamerican Reef runs past Mexico, Belize, Guatemala and Honduras.",
 [('m1_arrecife',"Arrecife: está vivo. Se mira, no se toca.","Reef: it is alive. Look, don't touch.")])
t('m1_bahia','1-1','La bahía','The bay',[PEW],
 "En Honduras los tiburones están protegidos. ¡Pero a mí avísenme antes de saltar!",
 "Sharks are protected in Honduras. But could somebody warn me before they jump?",
 "Desde 2011, el mar de Honduras es santuario de tiburones: el primero de América.","Since 2011, Honduran waters are a shark sanctuary, the first in the Americas.",[])
# --- Guardados para otra misión (Punta Gorda, West End, West Bay) ---
t('g_punta_gorda','guardado','Punta Gorda, Roatán','Punta Gorda, Roatán',[U,LPR,R],
 "¡Oí esos tambores! Aquí en Punta Gorda desembarcaron los garífunas en 1797… ¡y la música no ha parado!",
 "Hear those drums? The Garifuna people landed right here in Punta Gorda in 1797, and the music never stopped!",
 "Punta Gorda: la comunidad garífuna más antigua de Honduras. Cada 12 de abril celebra su llegada.",
 "Punta Gorda: the oldest Garifuna community in Honduras. Every April 12 it celebrates its arrival.",
 [('g_tambor',"Tambores garífunas: su lengua, su danza y su música son patrimonio de la humanidad.","Garifuna drums: the language, dance and music are recognized heritage of humanity."),
  ('g_cayuco',"Cayuco: hacer canoas es un saber que los garífunas guardan hasta en sus canciones.","Cayuco: canoe-making is a skill the Garifuna keep alive even in their songs.")])
t('g_oak_ridge','guardado','Oak Ridge, Roatán','Oak Ridge, Roatán',[O,R,BI],
 "¡Púchica, casas con patas! En Oak Ridge salís a la puerta… y ahí nomás está la lancha.",
 "Whoa, houses with legs! In Oak Ridge you step out the front door, and there's your boat!",
 "Oak Ridge: pueblo pescador alrededor de una bahía, con casas de colores sobre pilotes.",
 "Oak Ridge: a fishing town around a bay, with colorful houses standing on stilts.",
 [('g_pilotes',"Casa sobre pilotes: levantada para quedar arriba del agua… y de los jejenes.","House on stilts: raised above the water, and above the sandflies!")])
t('g_half_moon','guardado','Half Moon Bay, West End','Half Moon Bay, West End',[R,MA],
 "Esta es Half Moon Bay: media luna de agua mansita. ¡Mansita ella, porque yo voy hecho un cohete!",
 "This is Half Moon Bay: a half-moon of calm, calm water. Calm for her, anyway. I'm in a hurry!",
 "Half Moon Bay: bahía resguardada de West End, junto a una reserva marina.",
 "Half Moon Bay: a sheltered bay in West End, beside a marine reserve.",
 [('g_lancha',"Lancha: por agua también se viaja entre West End y West Bay.","Lancha: small boats also carry people between West End and West Bay.")])
t('g_west_bay','guardado','West Bay, Roatán','West Bay, Roatán',[R,RR,'https://en.wikipedia.org/wiki/Mesoamerican_Barrier_Reef_System'],
 "¿Ves esas manchas en el agua? ¡Es arrecife vivo! Parte del segundo arrecife de barrera más grande del mundo.",
 "See those dark patches in the water? That's living reef, part of the second-largest barrier reef on Earth!",
 "West Bay: arena blanca y, a pocas brazadas, el Arrecife Mesoamericano.",
 "West Bay: white sand and, just a short swim away, the Mesoamerican Reef.",
 [('g_arrecife',"El arrecife está vivo: míralo sin tocarlo ni pararte encima.".replace('míralo','miralo'),"The reef is alive: look, but never touch it or stand on it.")])
t('m2_reserva','1-2','Reserva Sandy Bay–West End','Sandy Bay–West End Reserve',[MA,SAND],
 "¿Sabés quién ayuda a hacer esta arena? El pez loro: muerde coral… y lo demás no lo cuento en la mesa.",
 "Know who helps make this sand? The parrotfish. It munches coral, and the rest is not dinner talk.",
 "El pez loro raspa coral y lo devuelve al mar hecho arena blanca.","Parrotfish scrape coral and return it to the sea as white sand.",
 [('m2_pezloro',"Pez loro: con su pico raspa el coral y fabrica arena.","Parrotfish: its beak scrapes coral and makes sand.")])
t('m2_cordelia','1-2','Banco Cordelia','Cordelia Banks',[RR],
 "¡Mirá esos cuernos! Son corales cuerno de ciervo. En Cordelia todavía forman bosques bajo el mar.",
 "Look at those antlers! Staghorn coral. Here at Cordelia it still grows in underwater forests.",
 "Cordelia: protegido desde 2012 por su coral cuerno de ciervo, muy escaso hoy en el Caribe.","Cordelia: protected since 2012 for its staghorn coral, now very scarce in the Caribbean.",
 [('m2_cuerno',"Coral cuerno de ciervo: parece planta, pero es una colonia de animalitos.","Staghorn coral: it looks like a plant, but it is a colony of tiny animals."),
  ('m2_mero',"Meros y pargos se juntan aquí para reproducirse.","Groupers and snappers gather here to spawn.")])
t('m2_azul','1-2','El azul profundo','The deep blue',[PEW,RR],
 "Honduras protege a los tiburones en todo su mar. ¡Muy bonito! ¿Y a mí quién me protege?",
 "Honduras protects sharks in all of its waters. Lovely! And who's protecting me?",
 "Desde 2011, todo el mar de Honduras es santuario de tiburones: el primero de América.","Since 2011 all Honduran waters are a shark sanctuary, the first in the Americas.",
 [('m2_tiburon',"Tiburón de arrecife: vive en Roatán y está protegido.","Reef shark: it lives around Roatán and is protected.")])
t('m3_guanaja','1-3','Guanaja','Guanaja',[BI,R],
 "¡Guanaja allá abajo! Por ahí pasó Colón en 1502… y sin sombrero tan guapo como el mío.",
 "That's Guanaja down there! Columbus came by in 1502, and his hat wasn't half as handsome.",
 "Guanaja: Colón llegó en 1502. En Bonacca, las casas se levantan sobre el mar.","Guanaja: Columbus arrived in 1502. In Bonacca, houses stand over the sea.",
 [('m3_bonacca',"Bonacca: un pueblo de casas sobre pilotes frente a Guanaja.","Bonacca: a town of stilt houses just off Guanaja.")])
t('m3_abierto','1-3','Caribe abierto','Open Caribbean',[FR],
 "¡Cuidado con la merienda! Esa fragata les roba la comida a otras aves en pleno vuelo.",
 "Guard your snacks! That frigatebird steals food from other birds in midair.",
 "Fragata: le dicen pirata del cielo porque roba comida en el aire.","Frigatebird: called a pirate of the sky because it steals food in flight.",
 [('m3_fragata',"Fragata: alas larguísimas y cola en tijera.","Frigatebird: very long wings and a scissor tail.")])
t('m3_tromba','1-3','La tromba','The waterspout',[WS],
 "¡Eso es una tromba: un remolino de aire sobre el mar! De verdad, lejos. En el juego… ¡agarrate!",
 "That's a waterspout: a whirling column over the sea! In real life, stay far away. In the game, hold on!",
 "Tromba marina: columna de aire que gira sobre el agua. En la vida real, lejos.","Waterspout: a column of air spinning over water. In real life, keep well away.",
 [('m3_tromba_d',"Muchas trombas empiezan en el agua y crecen hacia arriba.","Many waterspouts start at the water and grow upward.")])
t('m4_plaplaya','1-4','Plaplaya, La Mosquitia','Plaplaya, La Mosquitia',[IP,LP],
 "Plaplaya, comunidad garífuna de La Mosquitia. Aquí llevan unos treinta años cuidando tortugas. ¡Eso es macizo!",
 "Plaplaya, a Garifuna community in La Mosquitia. They've cared for sea turtles for some thirty years. Respect!",
 "Plaplaya: comunidad garífuna que cuida 4 especies de tortugas marinas.","Plaplaya: a Garifuna community caring for 4 species of sea turtles.",
 [('m4_limpieza',"Playa limpia: las tortugas confunden el plástico con medusas.","Clean beach: turtles mistake plastic for jellyfish.")])
t('m4_nidos','1-4','Playa de anidación','Nesting beach',[NPS,IU],
 "Shhh… apagá esa luz. Las tortuguitas siguen el brillo del mar para llegar a casa.",
 "Shhh, lights off. Baby turtles follow the glow of the sea to find their way.",
 "Una luz en la playa puede desviar a las tortuguitas. A oscuras encuentran el mar.","A light on the beach can lead hatchlings astray. In the dark, they find the sea.",
 [('m4_huellas',"Huellas en la arena: por aquí pasó una mamá tortuga.","Tracks in the sand: a mother turtle came through here."),
  ('m4_baula',"Tortuga baula: visita estas costas y es la tortuga marina más grande del mundo.","Leatherback: it visits these shores and is the largest sea turtle in the world.")])
t('m4_ibans','1-4','Raista y Belén, laguna de Ibans','Raista and Belén, Ibans Lagoon',[FO],
 "Mirá qué lugar: de un lado el mar, del otro la laguna de Ibans, ¡y en medio, pueblos miskitos!",
 "What a spot: the sea on one side, Ibans Lagoon on the other, and Miskito towns in between!",
 "Raista y Belén: pueblos miskitos en una franja delgada entre el Caribe y la laguna.","Raista and Belén: Miskito towns on a thin strip between the Caribbean and the lagoon.",
 [('m4_casa',"Casas de madera, sombra de árboles y senderos entre la laguna y el mar.","Wooden houses, tree shade and footpaths between lagoon and sea.")])
t('m5_rio_bajo','1-5','Río Plátano, tierras bajas','Río Plátano lowlands',[WH,IU],
 "¡El río Plátano! Desde la montaña donde nace hasta el mar, todo su camino está en la reserva.",
 "The Río Plátano! From the mountains where it's born to the sea, its whole path is in the reserve.",
 "Biósfera del Río Plátano: Patrimonio Mundial desde 1982.","Río Plátano Biosphere: World Heritage since 1982.",
 [('m5_manati',"Manatí: grandote, tranquilo y vulnerable. Vive en lagunas y ríos de la costa.","Manatee: big, gentle and vulnerable. It lives in coastal lagoons and rivers."),
  ('m5_guara',"Guacamaya verde mayor: está en peligro y vive en esta selva.","Great green macaw: endangered, and at home in this forest.")])
t('m5_las_marias','1-5','Las Marías','Las Marías',[FB,IU],
 "Las Marías, pueblo de raíz pech, río adentro. Aquí se viaja en pipante, ¡y sin tirar llantas, Don Guazalo!",
 "Las Marías, a town with Pech roots, far upriver. Folks travel by pipante here, and nobody throws tires, Don Guazalo!",
 "Las Marías: comunidad tradicionalmente pech a orillas del río Plátano.","Las Marías: a traditionally Pech community on the banks of the Río Plátano.",
 [('m5_pipante',"Pipante: canoa larga y angosta para subir el río.","Pipante: a long, narrow canoe for going upriver.")])
t('m5_petroglifos','1-5','Petroglifos de Walpaulban Sirpi','Walpaulban Sirpi petroglyphs',[FB,WH],
 "¡Pará, pará! Esas piedras tienen dibujos muy antiguos. Se miran, se respetan y no se tocan.",
 "Whoa, whoa! Those rocks carry ancient carvings. We look, we respect, we don't touch.",
 "Walpaulban Sirpi: figuras talladas en piedra en medio del río.","Walpaulban Sirpi: figures carved in stone in the middle of the river.",
 [('m5_petro',"Petroglifo: dibujo tallado en la roca hace muchísimo tiempo.","Petroglyph: a picture carved into rock a very long time ago.")])
t('m5_pico_dama','1-5','Pico Dama','Pico Dama',['https://en.wikipedia.org/wiki/R%C3%ADo_Pl%C3%A1tano_Biosphere_Reserve',IU],
 "¡Ahí asoma Pico Dama! Una mole de granito parada sobre la selva. ¡Hoy no hay tiempo para la foto!",
 "There's Pico Dama! A giant of granite standing over the jungle. No time for a photo today!",
 "Pico Dama: gran formación de granito en la Biósfera del Río Plátano.","Pico Dama: a huge granite formation in the Río Plátano Biosphere.",
 [])
p=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../borrador/data/ruta_lugares.json')
json.dump(T,open(p,'w'),ensure_ascii=False,indent=1);print(len(T))

# Plan: que quien entra juegue, se registre e instale
Estado: PROPUESTA, sin aprobar ni programar.

## Datos (teléfonos, web sin instalar, visita sin cuenta previa, 26-30 dic 2026)
442 visitas nuevas; 195 duran menos de 10 s; 86 juegan; 41 crean cuenta; 21 tocan Instalar.
Registro de quien juega: 25 de 86 (29%). De quien no juega: 16 de 356 (4%).
Recorrido (todas las sesiones): 143 ven el primer paso, 56 el final.
Son sesiones, no personas; puede haber pruebas propias. Es una relación, no prueba de causa.

## Auditoría como persona nueva (app publicada, v27, navegador emulado)
1. Portada: no explica qué es, que es gratis ni el sorteo. Solo responde el botón.
2. Tras la intro se abre "Crear cuenta" antes de jugar: nombre, apodo, personaje, código, correo, contraseña y casillas.
3. Al cerrarla empieza un recorrido de 11 pasos.
4. El enlace #juegos también pasa por portada, intro y cuenta.
5. Inicio: Ruta Catracha no aparece; 61 botones/enlaces en la página; operadores vacío.
6. ?ruta=todo entra directo, pero hay ~95 s de video antes de la práctica (18,7+15,4+29,4+16,4+14,8).
7. Atrás justo cuando se abre la cuenta saca de la página (arreglado en v28_pendiente.patch).

## Entrada nueva
A. Portada: "Jugá gratis y participá por un viaje a Roatán"; botón "Jugar gratis"; "Ver intro" e "Iniciar sesión" pequeños. Aplican bases; jugar no garantiza premio.
B. Primer toque -> Vuelo, una partida corta con una sola instrucción. Sin formulario ni recorrido.
C. Final: puntos, puesto que tendría, "Guardar mi puntaje" / "Jugar otra vez" / "Ver más juegos".
D. Registro: apodo, correo, contraseña y la casilla legal actual. Personaje, código y avisos después. El puntaje de esa partida se guarda en la cuenta (validado en servidor).
E. Inicio para persona nueva: Ruta Catracha primero, luego los otros juegos, el sorteo, Mi Colmillín y turismo. Operadores se oculta mientras esté vacío; queda "Quiero ser aliado".
F. Recorrido: 3 avisos en su momento (juegos, premios, Mi Colmillín). El completo queda en ayuda.
G. Instalar: tras la segunda partida o al crear cuenta. Android, botón; iPhone, pasos con dibujos; navegador de redes, cómo abrir en Safari/Chrome. "Ahora no" y no insistir por 3 días.
H. Ruta para persona nueva: Corazón + bienvenida + guía y a jugar (~49 s, saltable); la abuela y Don Guazalo pasan a después de la primera carrera. REQUIERE decisión de la usuaria: cambia el orden de la historia.
I. Enlaces por red (?de=tiktok, instagram, facebook, whatsapp) y embudo diario en el panel.

## Fases
1. A, B, C, D, E y v28. 2. F, G, I. 3. Medir 3 días y decidir H y ajustes.
## Medida (visitas nuevas, igual método)
Juegan: 19% -> 45%. Crean cuenta: 9% -> 18%. Tocan instalar: 5% -> 12%. Son metas, no promesas.

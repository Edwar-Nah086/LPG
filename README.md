# LPG · Liga del Pulso

**Juego de lucha 2D arcade original — desarrollado por Nah086.**

En un circuito de arenas donde el Pulso convierte la voluntad en energía, cuatro luchadores distintos compiten por el dominio de la Liga. Este proyecto es una creación independiente: sus luchadores, escenarios, gráficos, textos, técnicas y efectos son propios del juego.

## Jugar en Windows

Descarga la versión portátil desde **Releases**. Descomprime completamente la carpeta del ZIP y ejecuta **LPG.exe**. Conserva `_internal` junto al ejecutable. No necesitas instalar Python ni descargar nada adicional para jugar.
El ejecutable no dispone de firma digital de editor; la publicación incluye un SHA-256 para comprobar la integridad.

## Novedades 0.4.0 — Identidades del Pulso

Los cuatro personajes ahora tienen proporciones, rostros, indumentaria y animaciones faciales propias. Zaira e Iria tienen una silueta atlética femenina; Bront y Nox, dos siluetas masculinas diferentes (robusta y esbelta). Bront conserva su yelmo abierto y Nox su máscara parcial; sus caras se ven durante el combate y en los retratos.

- Rasgos y equipamiento personales: Zaira (chaqueta técnica y trenza de cable), Bront (armadura de forja, barba y cicatriz), Nox (capucha, máscara partida y abrigo funerario), Iria (armadura ceremonial, tocado solar y tabardos).
- Expresiones en reposo, guardia, ataques, daño y derrota, parpadeo y retratos animados al hablar. El vencedor muestra satisfacción en el diálogo final.
- Cuatro **nuevas canciones instrumentales originales** con riffs, motivos, ritmos, melodías y arreglos independientes, más las cuatro pistas de menú/arenas anteriores. Audio estéreo.

| Luchador | Tema | Estilo |
| --- | --- | --- |
| Zaira Volt | Sobrecarga | Speed metal · 184 BPM |
| Bront Ferrum | El corazón del yunque | Groove metal · 112 BPM |
| Nox Vela | Réquiem sin luna | Doom / gothic metal · 130 BPM |
| Iria Prisma | La última aurora | Power metal · 158 BPM |

Al desplazarte por la selección de personajes se escucha la canción del luchador resaltado; al elegir arena se conserva su música. En el combate se alternan las canciones del rival (rondas impares) y del jugador 1 (rondas pares); la victoria queda acompañada por el tema del ganador. M sigue silenciando música y efectos.
Las pistas se generan localmente en la compilación, sin canciones de terceros ni conexión durante el juego.

No se han modificado los valores, hitboxes, controles, ataques, dificultad, diálogos ni lore de la versión anterior.

## Novedades 0.3.0 — La Fractura

- Cuatro combatientes de anatomía más alta y estilizada, piernas largas articuladas, poses de guardia, marcha, salto, barrido, patada, ataque ascendente y técnica definitiva; estelas, chispas y efectos propios de cada personaje.
- 32 técnicas en total: ocho por luchador (rápida, fuerte, Pulso, patada, barrido, ascendente, aérea y definitiva).
- Definitivas a 100% de Pulso: **Apagón Total**, **Juicio de la Forja**, **Eclipse Eterno** y **Sol del Último Día**. Consumirán la barra completa incluso si fallan. Pueden bloquearse y terminar una ronda por KO.
- Cada técnica tiene sonido sintetizado original; golpes, bloqueos e impactos definitivos cuentan con efectos separados.
- **Archivos de Arcadia**: diez páginas de historia, biografías y lugares. Desenlaces individuales al vencer y diálogos con la historia de la Fractura.
- Se conservan las cuatro canciones heavy metal, la CPU, el versus local y los diálogos de inicio y victoria.

## Novedades 0.2.0

- Rediseño de los cuatro combatientes con detalles, siluetas, armaduras y retratos propios.
- Cuatro pistas instrumentales originales inspiradas en el heavy metal: riffs saturados, bajo y batería sintetizados localmente. Música distinta para menú y cada arena.
- Ventanas de diálogo al iniciar y terminar cada encuentro: rivalidades específicas, humor negro ficticio y guiños a la cuarta pared. También hay diálogos de espejo.
- **Enter / A** completa y avanza el texto; **Esc / B** omite el diálogo. **M** silencia música y efectos.
- El motor de combate original de 60 Hz se mantiene.

## Modos de juego

- **Desafío VS CPU**, con dificultad fácil, normal y difícil.
- **Versus local**, dos jugadores en el mismo equipo.
- Selección de cuatro luchadores y tres arenas.
- Rondas de 60 segundos; gana quien consigue dos victorias.
- Ataque rápido, golpe fuerte, patada, barrido, ascendente, ataque aéreo, Pulso y técnica definitiva. Los especiales consumen energía; los impactos recuperan Pulso.
- Pausa, revancha, pantalla completa y efectos sonoros originales sintetizados por código.

## Combatientes

| Luchador | Estilo |
| --- | --- |
| Zaira Volt | Velocidad y descarga rápida de alcance medio |
| Bront Ferrum | Resistencia elevada y fuertes golpes cuerpo a cuerpo |
| Nox Vela | Ágil, con proyectil de sombra |
| Iria Prisma | Equilibrio, alcance y proyección de energía |

Arenas: Distrito Nébula, Santuario de Ceniza y Andén Boreal.

## Controles

| Acción | Jugador 1 | Jugador 2 | Mando típico Xbox |
| --- | --- | --- | --- |
| Mover | A / D | Flechas izquierda/derecha | Stick o cruceta |
| Saltar | W | Flecha arriba | A |
| Guardia | S | Flecha abajo | LB |
| Golpe rápido | F | J | X |
| Golpe fuerte | G | K | Y |
| Pulso | H | L | B |
| Dash | R | U | RB |
| Patada | C | , (coma) | RB + X |
| Barrido | V | . (punto) | LB + X |
| Ascendente | B | / (barra) | LB + Y |
| Aéreo | F / G durante salto | J / K durante salto | X / Y durante salto |
| Definitiva (100% Pulso) | T | I | RB + B |

Enter confirma, Escape retrocede o pausa, P pausa, F11 cambia pantalla completa y M silencia la música y los efectos. La asignación de botones de mandos depende del controlador y del sistema; siempre se puede jugar con el teclado.

## Desarrollo

Python 3.11 o 3.12, pygame-ce y renderizado procedimental con geometría propia, sin sprites ni canciones de otros juegos.

```powershell
git clone https://github.com/Edwar-Nah086/LPG.git
cd LPG
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m lpg.metal --output assets/music
.\.venv\Scripts\python.exe run.py
```

El motor de combate funciona a 60 Hz y no depende del renderizado.

```powershell
python -m unittest discover -s tests -v
python -m lpg.metal --output assets/music
python run.py --self-test
```

GitHub Actions compila y ejecuta el juego empaquetado con un display virtual, recorre los menús, dibuja las arenas y verifica el combate antes de publicar. El código no usa servicios de red ni incluye telemetría. El multijugador es local, no en línea.

**Nah086 · LPG 0.3.0**


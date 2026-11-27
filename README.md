# RetroBox ESP32

Consola de videojuegos retro con **ESP32**, pantalla **TFT ILI9341 240x320**, joystick analógico, dos botones y buzzer. Se simula en **Wokwi**.

Proyecto final UMAD. Integrantes: **Derek Ramírez Enriquez** y **Santiago Santos**.

## Funciones
- Arranque animado con logo propio, melodía original y nombres del equipo (A lo omite).
- Menú a color con iconos, navegable con joystick.
- Juegos: **Snake**, **Pong** contra CPU y **Breakout**.
- Puntaje, récord, pausa, game over, reinicio y salida al menú en cada juego.
- Dificultad progresiva (Snake acelera, Pong sube velocidad y puntería de la CPU, Breakout acelera y encoge la paleta).
- Récords y opción de sonido guardados con `Preferences`.
- Créditos.

## Controles
| Control | Menú | Juego | Pausa | Game over |
|---|---|---|---|---|
| Joystick | Mover | Mover | – | – |
| A (tecla `z` en Wokwi) | Aceptar | – | Continuar | Reiniciar |
| B (tecla `x` en Wokwi) | – | Pausa | Salir al menú | Salir al menú |

## Conexiones
| Componente | Pin del componente | GPIO ESP32 |
|---|---|---|
| TFT ILI9341 | CS | 5 |
| | RST | 26 |
| | D/C | 27 |
| | MOSI | 23 |
| | SCK | 18 |
| | MISO | 19 |
| | VCC / LED | 3V3 |
| | GND | GND |
| Joystick | HORZ | 35 (ADC1) |
| | VERT | 34 (ADC1) |
| | VCC / GND | 3V3 / GND |
| Botón A | 1.l / 2.l | 32 / GND |
| Botón B | 1.l / 2.l | 33 / GND |
| Buzzer | 2 (+) / 1 (−) | 25 / GND |

## Estructura
```
platformio.ini  wokwi.toml  diagram.json
include/config.h        pines, colores, constantes
src/main.cpp            máquina de estados (intro, menú, juego, créditos)
src/game.h/.cpp         interfaz común: estados, HUD, pausa, game over, récords
src/snake.cpp  pong.cpp  breakout.cpp   un archivo por juego
src/input.*             joystick (zona muerta) y botones (antirrebote)
src/sound.*             sonido no bloqueante
src/records.*           Preferences
src/menu.*              menú, arranque y créditos
```

## Cómo ejecutarlo
1. Instala [PlatformIO](https://platformio.org/) y compila: `pio run`.
2. Simulación en VS Code: instala la extensión **Wokwi for VS Code**, activa su licencia gratuita (*Wokwi: Request a new License*) y ejecuta *Wokwi: Start Simulator*.
3. Monitor serial a 115200 baudios (se registran cambios de estado, niveles y game over).

## Estado de las pruebas
- Compila correctamente con PlatformIO (`espressif32@6.9.0`).

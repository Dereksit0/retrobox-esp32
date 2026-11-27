# RetroBox ESP32

Consola de videojuegos retro con **ESP32**, pantalla **TFT ILI9341 240x320**, joystick analógico, dos botones y buzzer, programada en **MicroPython** y simulada en **Wokwi**.

Repositorio: https://github.com/Dereksit0/retrobox-esp32

Proyecto final UMAD. Integrantes: **Derek Ramírez Enriquez** y **Santiago Santos**.

## Funciones
- Arranque animado con logo propio, melodía original y nombres del equipo (A lo omite).
- Menú a color con iconos, navegable con joystick.
- Juegos: **Snake**, **Pong** contra CPU y **Breakout**.
- Puntaje, récord, pausa, game over, reinicio y salida al menú en cada juego.
- Dificultad progresiva (Snake acelera, Pong sube velocidad y puntería de la CPU, Breakout acelera y encoge la paleta).
- Récords y opción de sonido guardados en la memoria NVS del ESP32.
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

![Esquema del circuito](capturas/esquema_circuito.png)

## Estructura
```
main.py       máquina de estados principal (arranque, menú, juego, créditos)
config.py     pines, colores y constantes
ili9341.py    controlador de la pantalla (SPI): rectángulos, texto escalable, figuras
gfx.py        acceso global a la pantalla
inputs.py     joystick (zona muerta) y botones (antirrebote)
sound.py      sonido no bloqueante (PWM + ticks_ms)
records.py    récords y ajustes persistentes (NVS)
game.py       interfaz común: estados, HUD, pausa, game over, récords
snake.py  pong.py  breakout.py   un archivo por juego
menu.py       menú, arranque animado y créditos
diagram.json  circuito para Wokwi
```

## Cómo ejecutarlo
**En el simulador (recomendado):** abre el proyecto de Wokwi y presiona el botón verde de play:
https://wokwi.com/projects/481881412847754241

**Desde cero en Wokwi:** crea un proyecto *MicroPython on ESP32*, copia todos los archivos `.py` y el `diagram.json` de este repositorio y ejecuta.

**En una placa real:** instala MicroPython en el ESP32, copia los `.py` con `mpremote` (`mpremote cp *.py :`) o Thonny y reinicia. `main.py` arranca solo.

El monitor serial (115200 baudios) muestra los cambios de estado, niveles y game over.

## Técnicas usadas
- **Sin `sleep` en la lógica:** todo con `time.ticks_ms()` y máquinas de estados.
- **Sin parpadeo:** no hay framebuffer completo (no cabe en la RAM); cada juego redibuja solo lo que cambia.
- **Joystick** con zona muerta y **botones** con antirrebote.
- **Interfaz común de juegos** (`Game`) para pausa, game over, HUD y récords.
- Los juegos se importan solo al elegirlos (ahorra RAM); mientras compila se muestra «CARGANDO…».

## Estado de las pruebas
Probado en el simulador Wokwi (ver `capturas/`):
- Arranque animado, menú, créditos y silenciar sonido (el ajuste se guarda).
- Snake: movimiento, comer (+10), subida de nivel (se llegó al nivel 3), pausa, game over, reinicio, salida al menú y récord guardado.
- Pong: paletas, 3 vidas, gol (+10), pausa, game over y récord.
- Breakout: ladrillos y puntaje por fila, 3 vidas, pausa, game over y récord.

No comprobado: el sonido real del buzzer, la subida de nivel en Pong y Breakout, y el funcionamiento en una placa física.

Rendimiento: al elegir un juego por primera vez tarda unos segundos en cargar (compilación de MicroPython) y el menú tarda unos segundos en redibujarse.

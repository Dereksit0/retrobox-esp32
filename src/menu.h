// menu.h - Menú principal, arranque animado y créditos
#pragma once
#include <Arduino.h>

namespace Menu {
enum Action { NONE = -1, SNAKE = 0, PONG = 1, BREAKOUT = 2, SOUND = 3, CREDITS = 4 };
void begin();                    // dibuja el menú completo
Action update(uint32_t now);     // navega con joystick; A selecciona
}  // namespace Menu

namespace Intro {
void begin(uint32_t now);
bool update(uint32_t now);       // true cuando terminó (o se omitió con A)
}  // namespace Intro

namespace Credits {
void begin();
bool update();                   // true cuando se pide salir (B o A)
}  // namespace Credits

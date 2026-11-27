// input.h - Módulo de entradas: joystick con zona muerta y botones con antirrebote
#pragma once
#include <Arduino.h>

namespace Input {
void begin();
void update(uint32_t now);   // llamar una vez por vuelta de loop()

int  axisX();      // -100..100 (derecha positiva), 0 dentro de la zona muerta
int  axisY();      // -100..100 (abajo positiva)
int  dirX();       // -1, 0, 1 (digital, mantenido)
int  dirY();       // -1, 0, 1 (digital, mantenido)
int  stepX();      // evento: -1/0/1 al empujar (con auto-repetición)
int  stepY();      // evento: -1/0/1 al empujar (con auto-repetición)
bool pressedA();   // evento: A se acaba de presionar (un solo ciclo)
bool pressedB();   // evento: B se acaba de presionar (un solo ciclo)
}  // namespace Input

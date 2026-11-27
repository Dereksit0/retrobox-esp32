// input.cpp - Lectura de joystick y botones
#include "input.h"
#include "config.h"

namespace Input {

namespace {
int ax = 0, ay = 0;          // ejes normalizados
int dx = 0, dy = 0;          // direcciones digitales
int sx = 0, sy = 0;          // eventos de paso
uint32_t nextRepX = 0, nextRepY = 0;
int lastDx = 0, lastDy = 0;

// Botón con antirrebote: el estado solo cambia si se mantiene DEBOUNCE_MS
struct Btn {
  uint8_t pin;
  bool stable;       // true = presionado
  bool lastRaw;
  uint32_t since;
  bool event;
};
Btn btnA{PIN_BTN_A, false, false, 0, false};
Btn btnB{PIN_BTN_B, false, false, 0, false};

void updBtn(Btn& b, uint32_t now) {
  bool raw = (digitalRead(b.pin) == LOW);
  b.event = false;
  if (raw != b.lastRaw) { b.lastRaw = raw; b.since = now; }
  if (raw != b.stable && (now - b.since) >= DEBOUNCE_MS) {
    b.stable = raw;
    if (raw) b.event = true;          // flanco de bajada = pulsación
  }
}

// Convierte lectura ADC a -100..100 aplicando zona muerta.
int norm(int raw, bool inv) {
  int v = raw - ADC_CENTER;
  if (inv) v = -v;
  if (abs(v) < JOY_DEADZONE) return 0;
  int span = 2047 - JOY_DEADZONE;
  int s = (v > 0) ? (v - JOY_DEADZONE) : (v + JOY_DEADZONE);
  return constrain(s * 100 / span, -100, 100);
}

// Evento de paso con auto-repetición (400 ms la primera, luego 160 ms)
int stepEvent(int d, int& last, uint32_t& nextRep, uint32_t now) {
  if (d == 0) { last = 0; return 0; }
  if (d != last) { last = d; nextRep = now + 400; return d; }
  if (now >= nextRep) { nextRep = now + 160; return d; }
  return 0;
}
}  // namespace

void begin() {
  pinMode(PIN_BTN_A, INPUT_PULLUP);
  pinMode(PIN_BTN_B, INPUT_PULLUP);
  analogReadResolution(12);
  pinMode(PIN_JOY_X, INPUT);
  pinMode(PIN_JOY_Y, INPUT);
}

void update(uint32_t now) {
  // Promedio de 2 lecturas para reducir ruido
  int rx = (analogRead(PIN_JOY_X) + analogRead(PIN_JOY_X)) / 2;
  int ry = (analogRead(PIN_JOY_Y) + analogRead(PIN_JOY_Y)) / 2;
  // El joystick de Wokwi: HORZ 0 = derecha, VERT máximo = arriba.
  // Se invierten ambos para que derecha y abajo sean positivos.
  ax = norm(rx, true);
  ay = norm(ry, true);
  dx = (ax >= JOY_DIGITAL) ? 1 : (ax <= -JOY_DIGITAL) ? -1 : 0;
  dy = (ay >= JOY_DIGITAL) ? 1 : (ay <= -JOY_DIGITAL) ? -1 : 0;
  sx = stepEvent(dx, lastDx, nextRepX, now);
  sy = stepEvent(dy, lastDy, nextRepY, now);
  updBtn(btnA, now);
  updBtn(btnB, now);
}

int  axisX() { return ax; }
int  axisY() { return ay; }
int  dirX()  { return dx; }
int  dirY()  { return dy; }
int  stepX() { return sx; }
int  stepY() { return sy; }
bool pressedA() { return btnA.event; }
bool pressedB() { return btnB.event; }
}  // namespace Input

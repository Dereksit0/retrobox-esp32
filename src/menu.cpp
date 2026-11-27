// menu.cpp - Menú con iconos, arranque animado y créditos
#include "menu.h"
#include "display.h"
#include "input.h"
#include "sound.h"
#include "records.h"

// =====================================================================
//  MENÚ
// =====================================================================
namespace Menu {
namespace {
const int N = 5;
const int ROW_X = 12, ROW_W = 216, ROW_H = 46, ROW_Y0 = 58, ROW_STEP = 52;
const char* NAMES[N] = {"SNAKE", "PONG", "BREAKOUT", "SONIDO", "CREDITOS"};
const char* KEYS[3] = {"snake", "pong", "brk"};
const uint16_t COLS[N] = {C_GREEN, C_CYAN, C_ORANGE, C_YELLOW, C_MAGENTA};
int sel = 0;

int rowY(int i) { return ROW_Y0 + i * ROW_STEP; }

// Iconos de 28x28 dibujados con primitivas
void drawIcon(int i, int x, int y) {
  switch (i) {
    case 0:  // Snake: serpiente en S con ojo y comida
      tft.fillRect(x, y + 4, 20, 6, C_GREEN);
      tft.fillRect(x + 14, y + 4, 6, 14, C_GREEN);
      tft.fillRect(x + 4, y + 12, 16, 6, C_GREEN);
      tft.fillRect(x + 4, y + 12, 6, 14, C_DKGREEN);
      tft.fillRect(x + 1, y + 5, 2, 2, C_BG);
      tft.fillRect(x + 22, y + 22, 5, 5, C_RED);
      break;
    case 1:  // Pong: dos paletas y pelota
      tft.fillRect(x + 1, y + 4, 4, 16, C_CYAN);
      tft.fillRect(x + 23, y + 8, 4, 16, C_ORANGE);
      tft.fillRect(x + 12, y + 12, 5, 5, C_WHITE);
      for (int k = 0; k < 28; k += 6) tft.drawFastVLine(x + 14, y + k, 3, C_DKGRAY);
      break;
    case 2:  // Breakout: ladrillos, pelota y paleta
      for (int r = 0; r < 3; r++)
        for (int c = 0; c < 3; c++)
          tft.fillRect(x + c * 10, y + 1 + r * 6, 9, 5, r == 0 ? C_RED : r == 1 ? C_YELLOW : C_GREEN);
      tft.fillRect(x + 12, y + 18, 4, 4, C_WHITE);
      tft.fillRect(x + 6, y + 25, 16, 3, C_WHITE);
      break;
    case 3: {  // Sonido: bocina + ondas (o X si está silenciado)
      bool m = Sound::isMuted();
      uint16_t c = m ? C_GRAY : C_YELLOW;
      tft.fillRect(x + 2, y + 10, 6, 8, c);
      tft.fillTriangle(x + 8, y + 10, x + 8, y + 18, x + 16, y + 24, c);
      tft.fillTriangle(x + 8, y + 10, x + 16, y + 4, x + 16, y + 24, c);
      if (m) {
        tft.drawLine(x + 19, y + 9, x + 27, y + 19, C_RED);
        tft.drawLine(x + 19, y + 10, x + 27, y + 20, C_RED);
        tft.drawLine(x + 27, y + 9, x + 19, y + 19, C_RED);
        tft.drawLine(x + 27, y + 10, x + 19, y + 20, C_RED);
      } else {
        tft.drawCircleHelper(x + 14, y + 14, 8, 2 | 4, c);   // ondas a la derecha
        tft.drawCircleHelper(x + 14, y + 14, 12, 2 | 4, c);
      }
      break;
    }
    case 4:  // Créditos: estrella
      tft.fillTriangle(x + 14, y + 1, x + 4, y + 22, x + 24, y + 22, C_MAGENTA);
      tft.fillTriangle(x + 14, y + 27, x + 4, y + 8, x + 24, y + 8, C_PURPLE);
      break;
  }
}

// Dibuja una fila completa (se llama solo para las filas que cambian)
void drawRow(int i) {
  int y = rowY(i);
  bool on = (i == sel);
  tft.fillRect(ROW_X - 2, y - 2, ROW_W + 4, ROW_H + 4, C_BG);
  tft.fillRoundRect(ROW_X, y, ROW_W, ROW_H, 6, on ? C_PANEL : C_BG);
  tft.drawRoundRect(ROW_X, y, ROW_W, ROW_H, 6, on ? COLS[i] : C_DKGRAY);
  if (on) tft.drawRoundRect(ROW_X + 1, y + 1, ROW_W - 2, ROW_H - 2, 6, COLS[i]);
  drawIcon(i, ROW_X + 10, y + 9);
  tft.setTextSize(2);
  tft.setTextColor(on ? C_WHITE : C_GRAY);
  tft.setCursor(ROW_X + 52, y + (i < 3 ? 8 : 15));
  if (i == 3) tft.printf("SONIDO: %s", Sound::isMuted() ? "NO" : "SI");
  else tft.print(NAMES[i]);
  if (i < 3) {   // récord debajo del nombre
    tft.setTextSize(1);
    tft.setTextColor(on ? COLS[i] : C_DKGRAY);
    tft.setCursor(ROW_X + 52, y + 29);
    tft.printf("RECORD %lu", (unsigned long)Records::get(KEYS[i]));
  }
}
}  // namespace

void begin() {
  tft.fillScreen(C_BG);
  // Título con sombra
  tft.setTextSize(3);
  tft.setTextColor(C_PURPLE); tft.setCursor(37, 13); tft.print("RETROBOX");
  tft.setTextColor(C_YELLOW); tft.setCursor(35, 11); tft.print("RETROBOX");
  tft.drawFastHLine(10, 42, 220, C_DKGRAY);
  tft.setTextSize(1); tft.setTextColor(C_GRAY);
  tft.setCursor(10, 47); tft.print("Joystick: mover   A: aceptar");
  for (int i = 0; i < N; i++) drawRow(i);
}

Action update(uint32_t now) {
  int s = Input::stepY();
  if (s != 0) {
    int old = sel;
    sel = (sel + s + N) % N;
    drawRow(old); drawRow(sel);          // solo se redibujan 2 filas
    Sound::play(SFX_MOVE);
  }
  if (Input::pressedA()) {
    Sound::play(SFX_SELECT);
    if (sel == SOUND) {
      Sound::setMuted(!Sound::isMuted());
      if (!Sound::isMuted()) Sound::play(SFX_SELECT);
      drawRow(SOUND);
      Serial.printf("[MENU] sonido %s\n", Sound::isMuted() ? "silenciado" : "activo");
      return NONE;
    }
    return (Action)sel;
  }
  return NONE;
}
}  // namespace Menu

// =====================================================================
//  ARRANQUE ANIMADO (basado en millis, sin delay)
// =====================================================================
namespace Intro {
namespace {
uint32_t t0 = 0, lastStar = 0;
int shown = 0;            // elementos ya dibujados
int barW = 0;
const char* L1 = "RETRO";
const char* L2 = "BOX";
const uint16_t LC[5] = {C_RED, C_ORANGE, C_YELLOW, C_GREEN, C_CYAN};

// Logo propio: mando de consola pixelado
void drawPad(int x, int y) {
  tft.fillRoundRect(x, y, 80, 36, 10, C_PURPLE);
  tft.drawRoundRect(x, y, 80, 36, 10, C_MAGENTA);
  tft.fillRect(x + 12, y + 16, 20, 6, C_WHITE);       // cruceta
  tft.fillRect(x + 19, y + 9, 6, 20, C_WHITE);
  tft.fillCircle(x + 56, y + 20, 5, C_GREEN);         // botón A
  tft.fillCircle(x + 67, y + 13, 5, C_RED);           // botón B
  tft.fillRect(x + 34, y + 24, 12, 3, C_GRAY);
}
}  // namespace

void begin(uint32_t now) {
  t0 = now; lastStar = now; shown = 0; barW = 0;
  tft.fillScreen(C_BG);
  Sound::play(SFX_INTRO);
}

bool update(uint32_t now) {
  uint32_t t = now - t0;
  if (Input::pressedA() || t > 6200) { Sound::stop(); return true; }

  if (t > 300 && shown < 1) { drawPad(80, 40); shown = 1; }
  // Letras de RETRO una por una (tamaño 5 = 30 px de ancho cada una)
  for (int i = 0; i < 5; i++) {
    if (t > 900 + i * 250 && shown < 2 + i) {
      tft.setTextSize(5); tft.setTextColor(LC[i]);
      tft.setCursor(45 + i * 30, 100); tft.print(L1[i]);
      shown = 2 + i;
    }
  }
  for (int i = 0; i < 3; i++) {
    if (t > 2300 + i * 250 && shown < 7 + i) {
      tft.setTextSize(5); tft.setTextColor(C_WHITE);
      tft.setCursor(75 + i * 30, 145); tft.print(L2[i]);
      shown = 7 + i;
    }
  }
  // Barra arcoíris que crece
  if (t > 3200 && barW < 200) {
    int w = min(200, (int)((t - 3200) / 6));
    for (int x = barW; x < w; x++) tft.drawFastVLine(20 + x, 192, 5, tft.color565(
        128 + 127 * sin(x * 0.05f), 128 + 127 * sin(x * 0.05f + 2.1f), 128 + 127 * sin(x * 0.05f + 4.2f)));
    barW = w;
  }
  if (t > 3900 && shown < 10) {
    drawCentered("ESP32 EDITION", 208, 2, C_CYAN); shown = 10;
  }
  if (t > 4500 && shown < 11) {
    drawCentered("Derek Ramirez Enriquez", 250, 1, C_WHITE);
    drawCentered("Santiago Santos", 264, 1, C_WHITE);
    drawCentered("UMAD - Proyecto final", 284, 1, C_GRAY);
    shown = 11;
  }
  // Estrellas parpadeantes en las zonas libres
  if (now - lastStar > 70) {
    lastStar = now;
    int y = random(2) ? random(0, 36) : random(300, 320);
    tft.drawPixel(random(SCR_W), y, random(2) ? C_WHITE : C_DKGRAY);
  }
  return false;
}
}  // namespace Intro

// =====================================================================
//  CRÉDITOS
// =====================================================================
namespace Credits {
void begin() {
  tft.fillScreen(C_BG);
  drawCentered("CREDITOS", 14, 3, C_MAGENTA);
  tft.drawFastHLine(10, 46, 220, C_DKGRAY);
  drawCentered("RetroBox ESP32", 60, 2, C_YELLOW);
  drawCentered("Proyecto final UMAD", 86, 1, C_GRAY);
  drawCentered("DESARROLLADO POR", 120, 1, C_CYAN);
  drawCentered("Derek Ramirez", 138, 2, C_WHITE);
  drawCentered("Enriquez", 158, 2, C_WHITE);
  drawCentered("Santiago Santos", 188, 2, C_WHITE);
  drawCentered("TECNOLOGIA", 228, 1, C_CYAN);
  drawCentered("ESP32 + ILI9341 + Arduino", 244, 1, C_GRAY);
  drawCentered("Simulado en Wokwi", 258, 1, C_GRAY);
  drawCentered("B / A: volver", 296, 1, C_GREEN);
  Sound::play(SFX_RECORD);
}

bool update() {
  if (Input::pressedB() || Input::pressedA()) { Sound::play(SFX_BACK); return true; }
  return false;
}
}  // namespace Credits

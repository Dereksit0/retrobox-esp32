// game.cpp - Máquina de estados común y HUD de los juegos
#include "game.h"
#include "display.h"
#include "input.h"
#include "sound.h"
#include "records.h"

void drawCentered(const char* txt, int y, uint8_t size, uint16_t color) {
  int16_t x1, y1; uint16_t w, h;
  tft.setTextSize(size);
  tft.getTextBounds(txt, 0, 0, &x1, &y1, &w, &h);
  tft.setTextColor(color);
  tft.setCursor((SCR_W - w) / 2, y);
  tft.print(txt);
}

void Game::start() {
  _exit = false;
  _state = PLAYING;
  _newRecord = false;
  _score = 0; _level = 1; _lives = -1;
  _hi = Records::get(_key);
  tft.fillScreen(C_BG);
  _dScore = -1; _dLevel = -1; _dLives = -2; _dHi = 0xFFFFFFFF;
  onStart();
  drawHud(true);
  Serial.printf("[%s] partida iniciada (record=%lu)\n", _title, (unsigned long)_hi);
}

void Game::tick(uint32_t now) {
  switch (_state) {
    case PLAYING:
      if (Input::pressedB()) {                 // B = pausa
        _state = PAUSED;
        Sound::play(SFX_PAUSE);
        drawBox("PAUSA", C_YELLOW, "A: continuar", "B: menu");
        Serial.printf("[%s] pausa\n", _title);
        return;
      }
      onUpdate(now);
      break;

    case PAUSED:
      if (Input::pressedA()) {                 // A = continuar
        _state = PLAYING;
        Sound::play(SFX_SELECT);
        tft.fillScreen(C_BG);
        drawHud(true);
        onRedraw();
        onResume(now);
        Serial.printf("[%s] reanudar\n", _title);
      } else if (Input::pressedB()) {          // B = salir al menú
        Sound::play(SFX_BACK);
        _exit = true;
      }
      break;

    case OVER:
      if (Input::pressedA()) { Sound::play(SFX_SELECT); start(); }   // reiniciar
      else if (Input::pressedB()) { Sound::play(SFX_BACK); _exit = true; }
      break;
  }
}

void Game::addScore(int n) {
  _score += n;
  if ((uint32_t)_score > _hi) _hi = _score;    // el récord sube en vivo
  drawHud(false);
}

void Game::setLevel(int l) { _level = l; drawHud(false); }
void Game::setLives(int l) { _lives = l; drawHud(false); }

void Game::gameOver() {
  _state = OVER;
  _newRecord = false;
  uint32_t saved = Records::get(_key);
  if ((uint32_t)_score > saved) {
    Records::set(_key, _score);
    _newRecord = true;
  }
  if (_newRecord) Sound::play(SFX_RECORD); else Sound::play(SFX_OVER);
  char b[32];
  snprintf(b, sizeof(b), "Puntos: %d", _score);
  drawBox("GAME OVER", C_RED, b, _newRecord ? "NUEVO RECORD!" : "A:reiniciar  B:menu");
  Serial.printf("[%s] game over puntos=%d record=%lu nuevo=%d\n", _title, _score,
                (unsigned long)(_newRecord ? _score : saved), _newRecord);
}

// Barra superior: solo se redibuja el campo que cambió
void Game::drawHud(bool force) {
  char b[24];
  if (force) tft.drawFastHLine(0, HUD_H - 1, SCR_W, C_DKGRAY);
  if (force || _score != _dScore) {
    tft.fillRect(0, 0, 100, HUD_H - 2, C_BG);
    tft.setTextSize(2); tft.setTextColor(C_YELLOW);
    tft.setCursor(2, 5);
    snprintf(b, sizeof(b), "%d", _score);
    tft.print(b);
    _dScore = _score;
  }
  if (force || _hi != _dHi) {
    tft.fillRect(150, 0, 90, 12, C_BG);
    tft.setTextSize(1); tft.setTextColor(C_CYAN);
    tft.setCursor(152, 2);
    tft.printf("REC %lu", (unsigned long)_hi);
    _dHi = _hi;
  }
  if (force || _level != _dLevel) {
    tft.fillRect(150, 12, 90, 12, C_BG);
    tft.setTextSize(1); tft.setTextColor(C_GREEN);
    tft.setCursor(152, 14);
    tft.printf("NIVEL %d", _level);
    _dLevel = _level;
  }
  if (force || _lives != _dLives) {
    tft.fillRect(102, 0, 46, HUD_H - 2, C_BG);
    for (int i = 0; i < _lives; i++) tft.fillRect(104 + i * 14, 8, 10, 10, C_RED);
    _dLives = _lives;
  }
}

void Game::drawBox(const char* l1, uint16_t c1, const char* l2, const char* l3) {
  const int x = 20, y = 100, w = 200, h = 110;
  tft.fillRect(x, y, w, h, C_PANEL);
  tft.drawRect(x, y, w, h, C_WHITE);
  tft.drawRect(x + 2, y + 2, w - 4, h - 4, c1);
  drawCentered(l1, y + 14, 3, c1);
  drawCentered(l2, y + 52, 2, C_WHITE);
  drawCentered(l3, y + 82, 1, C_GRAY);
}

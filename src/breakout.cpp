// breakout.cpp - Breakout: ladrillos 8x5, tres vidas, niveles crecientes
#include "games.h"
#include "display.h"
#include "input.h"
#include "sound.h"

namespace {
const int BRK_C = 8, BRK_R = 5;                       // columnas y filas de ladrillos
const int BW = 28, BH = 10, GX = 30, GY = 12;   // tamaño y paso
const int BX0 = 1, BY0 = HUD_H + 14;
const int BALL = 6, PH = 6;
const int PAD_Y = SCR_H - 18;
const uint16_t ROWC[BRK_R] = {C_RED, C_ORANGE, C_YELLOW, C_GREEN, C_CYAN};

class Breakout : public Game {
 public:
  Breakout() : Game("brk", "BREAKOUT") {}

 protected:
  void onStart() override {
    setLives(3);
    padW = 52;
    buildLevel();
    padX = (SCR_W - padW) / 2.0f;
    resetBall(millis());
    onRedraw();
  }

  void onRedraw() override {
    for (int r = 0; r < BRK_R; r++)
      for (int c = 0; c < BRK_C; c++)
        if (bricks[r][c]) drawBrick(r, c, ROWC[r]);
    oldPad = (int)padX;
    tft.fillRect(oldPad, PAD_Y, padW, PH, C_WHITE);
    oldBx = (int)bx; oldBy = (int)by;
    tft.fillRect(oldBx, oldBy, BALL, BALL, C_YELLOW);
  }

  void onResume(uint32_t now) override { last = now; }

  void onUpdate(uint32_t now) override {
    float dt = (now - last) / 1000.0f;
    if (dt < 0.012f) return;
    if (dt > 0.05f) dt = 0.05f;
    last = now;

    padX += Input::axisX() * 3.6f * dt;
    padX = constrain(padX, 1.0f, (float)(SCR_W - padW - 1));

    if (!launched) {                            // la pelota espera sobre la paleta
      bx = padX + padW / 2.0f - BALL / 2.0f;
      by = PAD_Y - BALL - 1;
      if (now >= launchAt) {
        launched = true;
        float ang = random(-25, 26) * DEG_TO_RAD;
        vx = speed() * sinf(ang); vy = -speed() * cosf(ang);
      }
      draw();
      return;
    }

    // --- mover en X y revisar choques ---
    float nx = bx + vx * dt;
    if (nx < 0)             { nx = 0; vx = -vx; Sound::play(SFX_BOUNCE); }
    if (nx > SCR_W - BALL)  { nx = SCR_W - BALL; vx = -vx; Sound::play(SFX_BOUNCE); }
    if (hitBrick(nx + (vx > 0 ? BALL : 0), by + BALL / 2.0f)) { vx = -vx; nx = bx; }
    bx = nx;

    // --- mover en Y ---
    float ny = by + vy * dt;
    if (ny < HUD_H + 1) { ny = HUD_H + 1; vy = -vy; Sound::play(SFX_BOUNCE); }
    if (hitBrick(bx + BALL / 2.0f, ny + (vy > 0 ? BALL : 0))) { vy = -vy; ny = by; }
    by = ny;

    // --- paleta ---
    if (vy > 0 && by + BALL >= PAD_Y && by + BALL <= PAD_Y + PH + 6 &&
        bx + BALL >= padX && bx <= padX + padW) {
      by = PAD_Y - BALL;
      float rel = constrain(((bx + BALL / 2.0f) - (padX + padW / 2.0f)) / (padW / 2.0f), -1.0f, 1.0f);
      float sp = speed();
      vx = sp * rel * 0.85f;
      vy = -sqrtf(max(sp * sp - vx * vx, 60.0f * 60.0f));
      Sound::play(SFX_BOUNCE);
    }

    // --- pelota perdida ---
    if (by > SCR_H) {
      tft.fillRect(oldBx, oldBy, BALL, BALL, C_BG);
      Sound::play(SFX_LOSE);
      setLives(_lives - 1);
      Serial.printf("[BREAKOUT] pelota perdida, vidas=%d\n", _lives);
      if (_lives <= 0) { gameOver(); return; }
      resetBall(now);
      draw();
      return;
    }

    if (remaining == 0) nextLevel(now);
    draw();
  }

 private:
  bool bricks[BRK_R][BRK_C];
  int remaining = 0;
  float bx = 0, by = 0, vx = 0, vy = 0, padX = 0;
  int padW = 52, oldPad = 0, oldBx = 0, oldBy = 0;
  bool launched = false;
  uint32_t last = 0, launchAt = 0;

  float speed() const { return min(150.0f + 16.0f * _level, 310.0f); }

  void buildLevel() {
    for (int r = 0; r < BRK_R; r++) for (int c = 0; c < BRK_C; c++) bricks[r][c] = true;
    remaining = BRK_R * BRK_C;
  }

  void resetBall(uint32_t now) {
    launched = false; launchAt = now + 900; last = now;
    vx = vy = 0;
    bx = padX + padW / 2.0f - BALL / 2.0f; by = PAD_Y - BALL - 1;
  }

  void nextLevel(uint32_t now) {
    Sound::play(SFX_LEVEL);
    setLevel(_level + 1);
    padW = max(34, 52 - (_level - 1) * 4);      // la paleta se encoge con el nivel
    Serial.printf("[BREAKOUT] nivel %d\n", _level);
    tft.fillRect(0, HUD_H, SCR_W, SCR_H - HUD_H, C_BG);
    buildLevel();
    padX = constrain(padX, 1.0f, (float)(SCR_W - padW - 1));
    resetBall(now);
    onRedraw();
  }

  void drawBrick(int r, int c, uint16_t col) {
    tft.fillRect(BX0 + c * GX, BY0 + r * GY, BW, BH, col);
  }

  // Revisa si el punto (px,py) toca un ladrillo; si es así lo destruye
  bool hitBrick(float px, float py) {
    int c = (int)((px - BX0) / GX), r = (int)((py - BY0) / GY);
    if (px < BX0 || py < BY0 || c < 0 || c >= BRK_C || r < 0 || r >= BRK_R) return false;
    if (!bricks[r][c]) return false;
    // ¿cae en el hueco entre ladrillos?
    if ((px - BX0) - c * GX >= BW || (py - BY0) - r * GY >= BH) return false;
    bricks[r][c] = false;
    remaining--;
    tft.fillRect(BX0 + c * GX, BY0 + r * GY, BW, BH, C_BG);
    Sound::play(SFX_BRICK);
    addScore(10 * (BRK_R - r));
    return true;
  }

  // Dibujo incremental de pelota y paleta
  void draw() {
    int nbx = (int)bx, nby = (int)by, npad = (int)padX;
    if (nbx != oldBx || nby != oldBy) tft.fillRect(oldBx, oldBy, BALL, BALL, C_BG);
    if (npad != oldPad) {
      tft.fillRect(oldPad, PAD_Y, padW + 8, PH, C_BG);   // borra con margen (la paleta puede encogerse)
      oldPad = npad;
    }
    tft.fillRect(npad, PAD_Y, padW, PH, C_WHITE);
    tft.fillRect(nbx, nby, BALL, BALL, C_YELLOW);
    oldBx = nbx; oldBy = nby;
  }
};

Breakout breakout;
}  // namespace

Game* getBreakout() { return &breakout; }

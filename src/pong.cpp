// pong.cpp - Pong vertical contra la CPU (el jugador abajo, la CPU arriba)
// Reglas: cada gol a la CPU suma 10 puntos; cada gol de la CPU quita una vida.
#include "games.h"
#include "display.h"
#include "input.h"
#include "sound.h"

namespace {
const int PW = 44, PH = 6, BS = 6;              // paddle y pelota
const int CPU_Y = HUD_H + 8, PLY_Y = SCR_H - 16;
const int MID_Y = (HUD_H + SCR_H) / 2;

class Pong : public Game {
 public:
  Pong() : Game("pong", "PONG") {}

 protected:
  void onStart() override {
    setLives(3);
    plX = (SCR_W - PW) / 2.0f; cpuX = plX;
    points = 0;
    serve(millis());
    onRedraw();
    oldBx = (int)bx; oldBy = (int)by; oldPl = (int)plX; oldCpu = (int)cpuX;
  }

  void onRedraw() override {
    drawMid();
    tft.fillRect((int)plX, PLY_Y, PW, PH, C_CYAN);
    tft.fillRect((int)cpuX, CPU_Y, PW, PH, C_ORANGE);
    tft.fillRect((int)bx, (int)by, BS, BS, C_WHITE);
    oldBx = (int)bx; oldBy = (int)by; oldPl = (int)plX; oldCpu = (int)cpuX;
  }

  void onResume(uint32_t now) override { last = now; }

  void onUpdate(uint32_t now) override {
    float dt = (now - last) / 1000.0f;
    if (dt < 0.012f) return;                    // ~80 fps máx.
    if (dt > 0.05f) dt = 0.05f;
    last = now;

    // --- jugador: velocidad proporcional a la inclinación del joystick ---
    plX += Input::axisX() * 3.2f * dt;
    plX = constrain(plX, 2.0f, (float)(SCR_W - PW - 2));

    // --- CPU: sigue la pelota con velocidad y error según el nivel ---
    float target = bx + BS / 2.0f - PW / 2.0f + cpuErr;
    float cpuSpeed = 70.0f + 14.0f * _level;
    if (vy > 0) target = (SCR_W - PW) / 2.0f;   // si la pelota se aleja, vuelve al centro
    float diff = target - cpuX;
    float step = cpuSpeed * dt;
    if (fabs(diff) > 3) cpuX += (diff > 0 ? 1 : -1) * min(step, fabs(diff));
    cpuX = constrain(cpuX, 2.0f, (float)(SCR_W - PW - 2));

    if (now < serveUntil) { draw(); return; }   // pausa breve antes del saque

    bx += vx * dt; by += vy * dt;
    if (bx < 0)               { bx = 0; vx = -vx; Sound::play(SFX_BOUNCE); }
    if (bx > SCR_W - BS)      { bx = SCR_W - BS; vx = -vx; Sound::play(SFX_BOUNCE); }

    // Rebote con la paleta del jugador
    if (vy > 0 && by + BS >= PLY_Y && by + BS <= PLY_Y + PH + 6 &&
        bx + BS >= plX && bx <= plX + PW) {
      by = PLY_Y - BS;
      bounce(plX, -1);
    }
    // Rebote con la paleta de la CPU
    if (vy < 0 && by <= CPU_Y + PH && by >= CPU_Y - 6 &&
        bx + BS >= cpuX && bx <= cpuX + PW) {
      by = CPU_Y + PH;
      bounce(cpuX, 1);
      cpuErr = (float)random(-14, 15);          // error de puntería para el siguiente tiro
    }

    if (by > SCR_H) {                           // gol de la CPU
      Sound::play(SFX_LOSE);
      setLives(_lives - 1);
      Serial.printf("[PONG] punto para la CPU, vidas=%d\n", _lives);
      if (_lives <= 0) { eraseBall(); gameOver(); return; }
      eraseBall(); serve(now);
    } else if (by + BS < HUD_H) {               // gol del jugador
      Sound::play(SFX_LEVEL);
      addScore(10);
      points++;
      if (points % 3 == 0) {                    // dificultad progresiva
        setLevel(_level + 1);
        Serial.printf("[PONG] nivel %d\n", _level);
      }
      eraseBall(); serve(now);
    }
    draw();
  }

 private:
  float bx = 0, by = 0, vx = 0, vy = 0;
  float plX = 0, cpuX = 0, cpuErr = 0;
  int oldBx = 0, oldBy = 0, oldPl = 0, oldCpu = 0;
  int points = 0;
  uint32_t last = 0, serveUntil = 0;

  float speed() const { return min(150.0f + 14.0f * _level, 300.0f); }

  void serve(uint32_t now) {
    bx = SCR_W / 2.0f - BS / 2; by = MID_Y;
    float ang = random(-30, 31) * DEG_TO_RAD;
    vx = speed() * sinf(ang);
    vy = speed() * cosf(ang) * (random(2) ? 1 : -1);
    serveUntil = now + 700;
    last = now;
    cpuErr = 0;
  }

  // Ángulo de rebote según dónde pega en la paleta
  void bounce(float padX, int dirY) {
    float rel = ((bx + BS / 2.0f) - (padX + PW / 2.0f)) / (PW / 2.0f);   // -1..1
    rel = constrain(rel, -1.0f, 1.0f);
    float sp = min(speed() * 1.03f, 340.0f);
    vx = sp * rel * 0.8f;
    vy = dirY * sqrtf(max(sp * sp - vx * vx, 40.0f * 40.0f));
    Sound::play(SFX_BOUNCE);
  }

  void drawMid() {
    for (int x = 0; x < SCR_W; x += 16) tft.fillRect(x + 4, MID_Y + 2, 8, 2, C_DKGRAY);
  }
  void eraseBall() { tft.fillRect(oldBx, oldBy, BS, BS, C_BG); }

  // Dibujo incremental: borra solo lo que se movió
  void draw() {
    int nbx = (int)bx, nby = (int)by, npl = (int)plX, ncpu = (int)cpuX;
    bool ballMoved = (nbx != oldBx || nby != oldBy);
    if (ballMoved) {
      tft.fillRect(oldBx, oldBy, BS, BS, C_BG);
      if (abs(oldBy - MID_Y) < BS + 4) drawMid();           // restaurar línea central
    }
    if (npl != oldPl) {
      int ex = (npl > oldPl) ? oldPl : npl + PW;            // tira que se descubre
      tft.fillRect(ex, PLY_Y, abs(npl - oldPl), PH, C_BG);
      oldPl = npl;
    }
    if (ncpu != oldCpu) {
      int ex = (ncpu > oldCpu) ? oldCpu : ncpu + PW;
      tft.fillRect(ex, CPU_Y, abs(ncpu - oldCpu), PH, C_BG);
      oldCpu = ncpu;
    }
    tft.fillRect(npl, PLY_Y, PW, PH, C_CYAN);
    tft.fillRect(ncpu, CPU_Y, PW, PH, C_ORANGE);
    if (nby >= HUD_H && nby < SCR_H) tft.fillRect(nbx, nby, BS, BS, C_WHITE);
    oldBx = nbx; oldBy = nby;
  }
};

Pong pong;
}  // namespace

Game* getPong() { return &pong; }

// snake.cpp - Juego Snake (rejilla 20x24, celdas de 12 px)
#include "games.h"
#include "display.h"
#include "input.h"
#include "sound.h"

namespace {
const int CELL = 12, COLS = 20, ROWS = 24;
const int OY = HUD_H + 2;                 // origen vertical del tablero
const int MAXLEN = COLS * ROWS;

struct P { int8_t x, y; };

class Snake : public Game {
 public:
  Snake() : Game("snake", "SNAKE") {}

 protected:
  void onStart() override {
    memset(occ, 0, sizeof(occ));
    len = 4; head = 3;
    for (int i = 0; i < len; i++) {       // serpiente inicial hacia la derecha
      body[i] = {(int8_t)(5 + i), (int8_t)(ROWS / 2)};
      occ[body[i].x][body[i].y] = true;
    }
    dirX = 1; dirY = 0; nextX = 1; nextY = 0;
    eaten = 0; interval = 170;
    lastMove = millis();
    drawBoardFrame();
    for (int i = 0; i < len; i++) drawCell(body[i].x, body[i].y, i == len - 1 ? C_GREEN : C_DKGREEN);
    spawnFood();
  }

  void onRedraw() override {
    drawBoardFrame();
    for (int i = 0; i < len; i++) {
      P p = body[(head - len + 1 + i + MAXLEN) % MAXLEN];
      drawCell(p.x, p.y, i == len - 1 ? C_GREEN : C_DKGREEN);
    }
    drawFood();
  }

  void onResume(uint32_t now) override { lastMove = now; }

  void onUpdate(uint32_t now) override {
    // Se lee el joystick continuamente; el giro se aplica en el siguiente paso
    int dx = Input::dirX(), dy = Input::dirY();
    if (dx != 0 && dirX == 0) { nextX = dx; nextY = 0; }
    else if (dy != 0 && dirY == 0) { nextX = 0; nextY = dy; }

    if (now - lastMove < interval) return;
    lastMove = now;
    dirX = nextX; dirY = nextY;

    P h = body[head];
    int nx = h.x + dirX, ny = h.y + dirY;
    if (nx < 0 || ny < 0 || nx >= COLS || ny >= ROWS) { die(); return; }   // pared

    bool grow = (nx == food.x && ny == food.y);
    int tailIdx = (head - len + 1 + MAXLEN) % MAXLEN;
    P tail = body[tailIdx];
    // Chocar con el cuerpo (la cola se mueve, así que se permite entrar a su celda)
    if (occ[nx][ny] && !(nx == tail.x && ny == tail.y && !grow)) { die(); return; }

    if (!grow) {                          // mover: borrar cola
      occ[tail.x][tail.y] = false;
      eraseCell(tail.x, tail.y);
      len--;
    }
    drawCell(h.x, h.y, C_DKGREEN);        // la cabeza anterior pasa a cuerpo
    head = (head + 1) % MAXLEN;
    body[head] = {(int8_t)nx, (int8_t)ny};
    occ[nx][ny] = true;
    len++;
    drawCell(nx, ny, C_GREEN);

    if (grow) {
      Sound::play(SFX_EAT);
      addScore(10);
      eaten++;
      if (eaten % 5 == 0) {               // dificultad progresiva
        setLevel(_level + 1);
        interval = max(60, (int)interval - 14);
        Sound::play(SFX_LEVEL);
        Serial.printf("[SNAKE] nivel %d intervalo=%lu ms\n", _level, (unsigned long)interval);
      }
      if (len >= MAXLEN) { gameOver(); return; }
      spawnFood();
    }
  }

 private:
  P body[MAXLEN];
  bool occ[COLS][ROWS];
  int head = 0, len = 0;
  int dirX = 1, dirY = 0, nextX = 1, nextY = 0;
  P food{0, 0};
  int eaten = 0;
  uint32_t interval = 170, lastMove = 0;

  void die() { gameOver(); }

  void drawBoardFrame() { tft.drawFastHLine(0, OY - 1, SCR_W, C_DKGRAY);
                          tft.drawFastHLine(0, OY + ROWS * CELL, SCR_W, C_DKGRAY); }
  void drawCell(int x, int y, uint16_t c) { tft.fillRect(x * CELL + 1, OY + y * CELL + 1, CELL - 2, CELL - 2, c); }
  void eraseCell(int x, int y) { tft.fillRect(x * CELL, OY + y * CELL, CELL, CELL, C_BG); }
  void drawFood() {
    int px = food.x * CELL, py = OY + food.y * CELL;
    tft.fillRect(px + 2, py + 2, CELL - 4, CELL - 4, C_RED);
    tft.drawPixel(px + 4, py + 4, C_WHITE);
  }
  void spawnFood() {
    int x, y;
    do { x = random(COLS); y = random(ROWS); } while (occ[x][y]);
    food = {(int8_t)x, (int8_t)y};
    drawFood();
  }
};

Snake snake;
}  // namespace

Game* getSnake() { return &snake; }

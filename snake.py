# snake.py - Juego Snake (rejilla 20x24, celdas de 12 px)
import time
import random
import config
import gfx
import inputs
import sound
from game import Game

CELL = 12
COLS = 20
ROWS = 24
OY = config.HUD_H + 2          # origen vertical del tablero
MAXLEN = COLS * ROWS


class Snake(Game):
    def __init__(self):
        super().__init__("snake", "SNAKE")
        self.bx = [0] * MAXLEN         # cuerpo como anillo (cola ... cabeza)
        self.by = [0] * MAXLEN
        self.occ = bytearray(COLS * ROWS)
        self.head = 0
        self.length = 0
        self.dir_x = 1
        self.dir_y = 0
        self.next_x = 1
        self.next_y = 0
        self.food_x = 0
        self.food_y = 0
        self.eaten = 0
        self.interval = 170
        self.last_move = 0

    # ---------- dibujo ----------
    def _cell(self, x, y, color):
        gfx.tft.fill_rect(x * CELL + 1, OY + y * CELL + 1, CELL - 2, CELL - 2, color)

    def _erase(self, x, y):
        gfx.tft.fill_rect(x * CELL, OY + y * CELL, CELL, CELL, config.C_BG)

    def _frame(self):
        gfx.tft.hline(0, OY - 1, config.SCR_W, config.C_DKGRAY)
        gfx.tft.hline(0, OY + ROWS * CELL, config.SCR_W, config.C_DKGRAY)

    def _draw_food(self):
        px = self.food_x * CELL
        py = OY + self.food_y * CELL
        gfx.tft.fill_rect(px + 2, py + 2, CELL - 4, CELL - 4, config.C_RED)
        gfx.tft.pixel(px + 4, py + 4, config.C_WHITE)

    def _spawn_food(self):
        while True:
            x = random.randrange(COLS)
            y = random.randrange(ROWS)
            if not self.occ[y * COLS + x]:
                break
        self.food_x = x
        self.food_y = y
        self._draw_food()

    # ---------- interfaz Game ----------
    def on_start(self):
        for i in range(len(self.occ)):
            self.occ[i] = 0
        self.length = 4
        self.head = 3
        for i in range(4):               # serpiente inicial hacia la derecha
            self.bx[i] = 5 + i
            self.by[i] = ROWS // 2
            self.occ[(ROWS // 2) * COLS + 5 + i] = 1
        self.dir_x, self.dir_y, self.next_x, self.next_y = 1, 0, 1, 0
        self.eaten = 0
        self.interval = 170
        self.last_move = time.ticks_ms()
        self._frame()
        for i in range(4):
            self._cell(self.bx[i], self.by[i], config.C_GREEN if i == 3 else config.C_DKGREEN)
        self._spawn_food()

    def on_redraw(self):
        self._frame()
        for i in range(self.length):
            k = (self.head - self.length + 1 + i) % MAXLEN
            self._cell(self.bx[k], self.by[k],
                       config.C_GREEN if i == self.length - 1 else config.C_DKGREEN)
        self._draw_food()

    def on_resume(self, now):
        self.last_move = now

    def on_update(self, now):
        # El joystick se lee continuamente; el giro se aplica en el siguiente paso
        dx = inputs.dir_x()
        dy = inputs.dir_y()
        if dx != 0 and self.dir_x == 0:
            self.next_x, self.next_y = dx, 0
        elif dy != 0 and self.dir_y == 0:
            self.next_x, self.next_y = 0, dy

        if time.ticks_diff(now, self.last_move) < self.interval:
            return
        self.last_move = now
        self.dir_x, self.dir_y = self.next_x, self.next_y

        hx = self.bx[self.head]
        hy = self.by[self.head]
        nx = hx + self.dir_x
        ny = hy + self.dir_y
        if nx < 0 or ny < 0 or nx >= COLS or ny >= ROWS:    # choque con pared
            self.game_over()
            return

        grow = (nx == self.food_x and ny == self.food_y)
        tail = (self.head - self.length + 1) % MAXLEN
        tx = self.bx[tail]
        ty = self.by[tail]
        # Chocar con el cuerpo (la cola se mueve, asi que se permite entrar a su celda)
        if self.occ[ny * COLS + nx] and not (nx == tx and ny == ty and not grow):
            self.game_over()
            return

        if not grow:                      # mover: borrar cola
            self.occ[ty * COLS + tx] = 0
            self._erase(tx, ty)
            self.length -= 1
        self._cell(hx, hy, config.C_DKGREEN)          # la cabeza anterior pasa a cuerpo
        self.head = (self.head + 1) % MAXLEN
        self.bx[self.head] = nx
        self.by[self.head] = ny
        self.occ[ny * COLS + nx] = 1
        self.length += 1
        self._cell(nx, ny, config.C_GREEN)

        if grow:
            sound.play("eat")
            self.add_score(10)
            self.eaten += 1
            if self.eaten % 5 == 0:                   # dificultad progresiva
                self.set_level(self.level + 1)
                self.interval = max(60, self.interval - 14)
                sound.play("level")
                print("[SNAKE] nivel %d intervalo=%d ms" % (self.level, self.interval))
            if self.length >= MAXLEN:
                self.game_over()
                return
            self._spawn_food()


juego = Snake()

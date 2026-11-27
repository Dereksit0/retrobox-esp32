# breakout.py - Breakout: ladrillos 8x5, tres vidas, niveles crecientes
import time
import math
import random
import config
import gfx
import inputs
import sound
from game import Game

BRK_C = 8                     # columnas de ladrillos
BRK_R = 5                     # filas de ladrillos
BW, BH = 28, 10               # tamano del ladrillo
GX, GY = 30, 12               # paso entre ladrillos
BX0 = 1
BY0 = config.HUD_H + 14
BALL = 6
PH = 6
PAD_Y = config.SCR_H - 18
ROW_COLORS = (config.C_RED, config.C_ORANGE, config.C_YELLOW, config.C_GREEN, config.C_CYAN)
DEG = math.pi / 180


class Breakout(Game):
    def __init__(self):
        super().__init__("brk", "BREAKOUT")
        self.bricks = bytearray(BRK_R * BRK_C)
        self.remaining = 0
        self.bx = self.by = self.vx = self.vy = 0.0
        self.pad_x = 0.0
        self.pad_w = 52
        self.old_pad = self.old_bx = self.old_by = 0
        self.launched = False
        self.last = 0
        self.launch_at = 0

    def _speed(self):
        return min(150.0 + 16.0 * self.level, 310.0)

    def _build_level(self):
        for i in range(len(self.bricks)):
            self.bricks[i] = 1
        self.remaining = BRK_R * BRK_C

    def _reset_ball(self, now):
        self.launched = False
        self.launch_at = time.ticks_add(now, 900)
        self.last = now
        self.vx = self.vy = 0.0
        self.bx = self.pad_x + self.pad_w / 2 - BALL / 2
        self.by = float(PAD_Y - BALL - 1)

    def _next_level(self, now):
        sound.play("level")
        self.set_level(self.level + 1)
        self.pad_w = max(34, 52 - (self.level - 1) * 4)    # la paleta se encoge
        print("[BREAKOUT] nivel %d" % self.level)
        gfx.tft.fill_rect(0, config.HUD_H, config.SCR_W, config.SCR_H - config.HUD_H, config.C_BG)
        self._build_level()
        self.pad_x = max(1.0, min(float(config.SCR_W - self.pad_w - 1), self.pad_x))
        self._reset_ball(now)
        self.on_redraw()

    def _hit_brick(self, px, py):
        """Revisa si el punto (px,py) toca un ladrillo; si es asi lo destruye."""
        if px < BX0 or py < BY0:
            return False
        c = int((px - BX0) // GX)
        r = int((py - BY0) // GY)
        if c < 0 or c >= BRK_C or r < 0 or r >= BRK_R:
            return False
        if not self.bricks[r * BRK_C + c]:
            return False
        if (px - BX0) - c * GX >= BW or (py - BY0) - r * GY >= BH:   # hueco entre ladrillos
            return False
        self.bricks[r * BRK_C + c] = 0
        self.remaining -= 1
        gfx.tft.fill_rect(BX0 + c * GX, BY0 + r * GY, BW, BH, config.C_BG)
        sound.play("brick")
        self.add_score(10 * (BRK_R - r))
        return True

    def _draw(self):
        """Dibujo incremental de pelota y paleta."""
        t = gfx.tft
        nbx = int(self.bx)
        nby = int(self.by)
        npad = int(self.pad_x)
        # 1) paleta: solo si se movio
        if npad != self.old_pad:
            t.fill_rect(self.old_pad, PAD_Y, self.pad_w + 8, PH, config.C_BG)
            t.fill_rect(npad, PAD_Y, self.pad_w, PH, config.C_WHITE)
            self.old_pad = npad
        # 2) pelota: borrar y dibujar seguidos para que no parpadee
        if nbx != self.old_bx or nby != self.old_by:
            oby = self.old_by
            t.fill_rect(self.old_bx, oby, BALL, BALL, config.C_BG)
            t.fill_rect(nbx, nby, BALL, BALL, config.C_YELLOW)
            # 3) si la pelota toco la paleta, se repinta
            if oby + BALL >= PAD_Y - 1 or nby + BALL >= PAD_Y - 1:
                t.fill_rect(npad, PAD_Y, self.pad_w, PH, config.C_WHITE)
            self.old_bx = nbx
            self.old_by = nby

    # ---------- interfaz Game ----------
    def on_start(self):
        self.set_lives(3)
        self.pad_w = 52
        self._build_level()
        self.pad_x = (config.SCR_W - self.pad_w) / 2
        self._reset_ball(time.ticks_ms())
        self.on_redraw()

    def on_redraw(self):
        t = gfx.tft
        for r in range(BRK_R):
            for c in range(BRK_C):
                if self.bricks[r * BRK_C + c]:
                    t.fill_rect(BX0 + c * GX, BY0 + r * GY, BW, BH, ROW_COLORS[r])
        self.old_pad = int(self.pad_x)
        t.fill_rect(self.old_pad, PAD_Y, self.pad_w, PH, config.C_WHITE)
        self.old_bx = int(self.bx)
        self.old_by = int(self.by)
        t.fill_rect(self.old_bx, self.old_by, BALL, BALL, config.C_YELLOW)

    def on_resume(self, now):
        self.last = now

    def on_update(self, now):
        dt = time.ticks_diff(now, self.last) / 1000
        if dt < 0.012:
            return
        if dt > 0.05:
            dt = 0.05
        self.last = now

        self.pad_x += inputs.axis_x() * 3.6 * dt
        self.pad_x = max(1.0, min(float(config.SCR_W - self.pad_w - 1), self.pad_x))

        if not self.launched:            # la pelota espera sobre la paleta
            self.bx = self.pad_x + self.pad_w / 2 - BALL / 2
            self.by = float(PAD_Y - BALL - 1)
            if time.ticks_diff(now, self.launch_at) >= 0:
                self.launched = True
                ang = random.randrange(-25, 26) * DEG
                sp = self._speed()
                self.vx = sp * math.sin(ang)
                self.vy = -sp * math.cos(ang)
            self._draw()
            return

        # --- mover en X y revisar choques ---
        nx = self.bx + self.vx * dt
        if nx < 0:
            nx = 0.0
            self.vx = -self.vx
            sound.play("bounce")
        if nx > config.SCR_W - BALL:
            nx = float(config.SCR_W - BALL)
            self.vx = -self.vx
            sound.play("bounce")
        if self._hit_brick(nx + (BALL if self.vx > 0 else 0), self.by + BALL / 2):
            self.vx = -self.vx
            nx = self.bx
        self.bx = nx

        # --- mover en Y ---
        ny = self.by + self.vy * dt
        if ny < config.HUD_H + 1:
            ny = float(config.HUD_H + 1)
            self.vy = -self.vy
            sound.play("bounce")
        if self._hit_brick(self.bx + BALL / 2, ny + (BALL if self.vy > 0 else 0)):
            self.vy = -self.vy
            ny = self.by
        self.by = ny

        # --- paleta ---
        if (self.vy > 0 and self.by + BALL >= PAD_Y and self.by + BALL <= PAD_Y + PH + 6
                and self.bx + BALL >= self.pad_x and self.bx <= self.pad_x + self.pad_w):
            self.by = float(PAD_Y - BALL)
            rel = ((self.bx + BALL / 2) - (self.pad_x + self.pad_w / 2)) / (self.pad_w / 2)
            rel = max(-1.0, min(1.0, rel))
            sp = self._speed()
            self.vx = sp * rel * 0.85
            self.vy = -math.sqrt(max(sp * sp - self.vx * self.vx, 3600.0))
            sound.play("bounce")

        # --- pelota perdida ---
        if self.by > config.SCR_H:
            gfx.tft.fill_rect(self.old_bx, self.old_by, BALL, BALL, config.C_BG)
            sound.play("lose")
            self.set_lives(self.lives - 1)
            print("[BREAKOUT] pelota perdida, vidas=%d" % self.lives)
            if self.lives <= 0:
                self.game_over()
                return
            self._reset_ball(now)
            self._draw()
            return

        if self.remaining == 0:
            self._next_level(now)
        self._draw()


juego = Breakout()

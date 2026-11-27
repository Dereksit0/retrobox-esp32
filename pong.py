# pong.py - Pong vertical contra la CPU (el jugador abajo, la CPU arriba)
# Reglas: cada gol a la CPU suma 10 puntos; cada gol de la CPU quita una vida.
import time
import math
import random
import config
import gfx
import inputs
import sound
from game import Game

PW = 44          # ancho de paleta
PH = 6           # alto de paleta
BS = 6           # tamano de la pelota
CPU_Y = config.HUD_H + 8
PLY_Y = config.SCR_H - 16
MID_Y = (config.HUD_H + config.SCR_H) // 2
DEG = math.pi / 180


class Pong(Game):
    def __init__(self):
        super().__init__("pong", "PONG")
        self.bx = self.by = self.vx = self.vy = 0.0
        self.pl_x = self.cpu_x = self.cpu_err = 0.0
        self.old_bx = self.old_by = self.old_pl = self.old_cpu = 0
        self.points = 0
        self.last = 0
        self.serve_until = 0

    def _speed(self):
        return min(150.0 + 14.0 * self.level, 300.0)

    def _serve(self, now):
        self.bx = config.SCR_W / 2 - BS / 2
        self.by = float(MID_Y)
        ang = random.randrange(-30, 31) * DEG
        sp = self._speed()
        self.vx = sp * math.sin(ang)
        self.vy = sp * math.cos(ang) * (1 if random.getrandbits(1) else -1)
        self.serve_until = time.ticks_add(now, 700)
        self.last = now
        self.cpu_err = 0.0

    def _bounce(self, pad_x, dir_y):
        """Angulo de rebote segun donde pega en la paleta."""
        rel = ((self.bx + BS / 2) - (pad_x + PW / 2)) / (PW / 2)
        rel = max(-1.0, min(1.0, rel))
        sp = min(self._speed() * 1.03, 340.0)
        self.vx = sp * rel * 0.8
        self.vy = dir_y * math.sqrt(max(sp * sp - self.vx * self.vx, 1600.0))
        sound.play("bounce")

    def _draw_mid(self):
        t = gfx.tft
        for x in range(0, config.SCR_W, 16):
            t.fill_rect(x + 4, MID_Y + 2, 8, 2, config.C_DKGRAY)

    def _erase_ball(self):
        gfx.tft.fill_rect(self.old_bx, self.old_by, BS, BS, config.C_BG)

    def _draw(self):
        """Dibujo incremental: borra solo lo que se movio."""
        t = gfx.tft
        nbx = int(self.bx)
        nby = int(self.by)
        npl = int(self.pl_x)
        ncpu = int(self.cpu_x)
        # 1) paletas: solo si se movieron (se borra unicamente la tira descubierta)
        if npl != self.old_pl:
            ex = self.old_pl if npl > self.old_pl else npl + PW
            t.fill_rect(ex, PLY_Y, abs(npl - self.old_pl), PH, config.C_BG)
            t.fill_rect(npl, PLY_Y, PW, PH, config.C_CYAN)
            self.old_pl = npl
        if ncpu != self.old_cpu:
            ex = self.old_cpu if ncpu > self.old_cpu else ncpu + PW
            t.fill_rect(ex, CPU_Y, abs(ncpu - self.old_cpu), PH, config.C_BG)
            t.fill_rect(ncpu, CPU_Y, PW, PH, config.C_ORANGE)
            self.old_cpu = ncpu
        # 2) pelota: borrar y dibujar seguidos para que no parpadee
        if nbx != self.old_bx or nby != self.old_by:
            oby = self.old_by
            t.fill_rect(self.old_bx, oby, BS, BS, config.C_BG)
            if config.HUD_H <= nby < config.SCR_H:
                t.fill_rect(nbx, nby, BS, BS, config.C_WHITE)
            if abs(oby - MID_Y) < BS + 4:
                self._draw_mid()                        # restaurar linea central
            # 3) si la pelota toco una paleta, se repinta la paleta
            if oby + BS >= PLY_Y - 1 or nby + BS >= PLY_Y - 1:
                t.fill_rect(npl, PLY_Y, PW, PH, config.C_CYAN)
            if oby <= CPU_Y + PH + 1 or nby <= CPU_Y + PH + 1:
                t.fill_rect(ncpu, CPU_Y, PW, PH, config.C_ORANGE)
            self.old_bx = nbx
            self.old_by = nby

    # ---------- interfaz Game ----------
    def on_start(self):
        self.set_lives(3)
        self.pl_x = (config.SCR_W - PW) / 2
        self.cpu_x = self.pl_x
        self.points = 0
        self._serve(time.ticks_ms())
        self.on_redraw()

    def on_redraw(self):
        t = gfx.tft
        self._draw_mid()
        t.fill_rect(int(self.pl_x), PLY_Y, PW, PH, config.C_CYAN)
        t.fill_rect(int(self.cpu_x), CPU_Y, PW, PH, config.C_ORANGE)
        t.fill_rect(int(self.bx), int(self.by), BS, BS, config.C_WHITE)
        self.old_bx = int(self.bx)
        self.old_by = int(self.by)
        self.old_pl = int(self.pl_x)
        self.old_cpu = int(self.cpu_x)

    def on_resume(self, now):
        self.last = now

    def on_update(self, now):
        dt = time.ticks_diff(now, self.last) / 1000
        if dt < 0.012:
            return
        if dt > 0.05:
            dt = 0.05
        self.last = now

        # --- jugador: velocidad proporcional a la inclinacion del joystick ---
        self.pl_x += inputs.axis_x() * 3.2 * dt
        self.pl_x = max(2.0, min(float(config.SCR_W - PW - 2), self.pl_x))

        # --- CPU: sigue la pelota con velocidad y error segun el nivel ---
        target = self.bx + BS / 2 - PW / 2 + self.cpu_err
        if self.vy > 0:                  # si la pelota se aleja, vuelve al centro
            target = (config.SCR_W - PW) / 2
        diff = target - self.cpu_x
        step = (70.0 + 14.0 * self.level) * dt
        if abs(diff) > 3:
            self.cpu_x += (1 if diff > 0 else -1) * min(step, abs(diff))
        self.cpu_x = max(2.0, min(float(config.SCR_W - PW - 2), self.cpu_x))

        if time.ticks_diff(now, self.serve_until) < 0:    # pausa breve antes del saque
            self._draw()
            return

        self.bx += self.vx * dt
        self.by += self.vy * dt
        if self.bx < 0:
            self.bx = 0.0
            self.vx = -self.vx
            sound.play("bounce")
        if self.bx > config.SCR_W - BS:
            self.bx = float(config.SCR_W - BS)
            self.vx = -self.vx
            sound.play("bounce")

        # Rebote con la paleta del jugador
        if (self.vy > 0 and self.by + BS >= PLY_Y and self.by + BS <= PLY_Y + PH + 6
                and self.bx + BS >= self.pl_x and self.bx <= self.pl_x + PW):
            self.by = float(PLY_Y - BS)
            self._bounce(self.pl_x, -1)
        # Rebote con la paleta de la CPU
        if (self.vy < 0 and self.by <= CPU_Y + PH and self.by >= CPU_Y - 6
                and self.bx + BS >= self.cpu_x and self.bx <= self.cpu_x + PW):
            self.by = float(CPU_Y + PH)
            self._bounce(self.cpu_x, 1)
            self.cpu_err = float(random.randrange(-14, 15))   # error de punteria

        if self.by > config.SCR_H:                        # gol de la CPU
            sound.play("lose")
            self.set_lives(self.lives - 1)
            print("[PONG] punto para la CPU, vidas=%d" % self.lives)
            self._erase_ball()
            if self.lives <= 0:
                self.game_over()
                return
            self._serve(now)
        elif self.by + BS < config.HUD_H:                 # gol del jugador
            sound.play("level")
            self.add_score(10)
            self.points += 1
            if self.points % 3 == 0:                      # dificultad progresiva
                self.set_level(self.level + 1)
                print("[PONG] nivel %d" % self.level)
            self._erase_ball()
            self._serve(now)
        self._draw()


juego = Pong()

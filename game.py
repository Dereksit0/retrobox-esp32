# game.py - Interfaz comun de todos los juegos
#
# La clase base implementa la maquina de estados comun
# (JUGANDO -> PAUSA -> GAME OVER), el HUD de puntaje/record/nivel,
# los recuadros de pausa y game over y el guardado de records.
# Cada juego solo implementa on_start / on_update / on_redraw / on_resume.
import config
import gfx
import inputs
import sound
import records

PLAYING = 0
PAUSED = 1
OVER = 2


class Game:
    def __init__(self, key, title):
        self._key = key
        self.title = title
        self.score = 0
        self.level = 1
        self.lives = -1          # -1 oculta las vidas
        self.hi = 0
        self._state = PLAYING
        self._exit = False
        self._new_record = False
        self._d_score = -1
        self._d_level = -1
        self._d_lives = -2
        self._d_hi = -1

    # ---------- a implementar por cada juego ----------
    def on_start(self):
        """Reinicia variables y dibuja el campo completo."""

    def on_update(self, now):
        """Logica + dibujo incremental."""

    def on_redraw(self):
        """Redibuja todo el campo (tras una pausa)."""

    def on_resume(self, now):
        """Reajusta temporizadores tras una pausa."""

    # ---------- ciclo de vida ----------
    def exit_requested(self):
        return self._exit

    def start(self):
        """Nueva partida (tambien sirve como reinicio)."""
        self._exit = False
        self._state = PLAYING
        self._new_record = False
        self.score = 0
        self.level = 1
        self.lives = -1
        self.hi = records.get(self._key)
        gfx.tft.fill_screen(config.C_BG)
        self._d_score = -1
        self._d_level = -1
        self._d_lives = -2
        self._d_hi = -1
        self.on_start()
        self._draw_hud(True)
        print("[%s] partida iniciada (record=%d)" % (self.title, self.hi))

    def tick(self, now):
        st = self._state
        if st == PLAYING:
            if inputs.pressed_b():                      # B = pausa
                self._state = PAUSED
                sound.play("pause")
                self._draw_box("PAUSA", config.C_YELLOW, "A: seguir", "B: menu")
                print("[%s] pausa" % self.title)
                return
            self.on_update(now)
        elif st == PAUSED:
            if inputs.pressed_a():                      # A = continuar
                self._state = PLAYING
                sound.play("select")
                gfx.tft.fill_screen(config.C_BG)
                self._draw_hud(True)
                self.on_redraw()
                self.on_resume(now)
                print("[%s] reanudar" % self.title)
            elif inputs.pressed_b():                    # B = salir al menu
                sound.play("back")
                self._exit = True
        else:
            if inputs.pressed_a():                      # A = reiniciar
                sound.play("select")
                self.start()
            elif inputs.pressed_b():                    # B = menu
                sound.play("back")
                self._exit = True

    # ---------- utilidades para los juegos ----------
    def add_score(self, n):
        self.score += n
        if self.score > self.hi:                        # el record sube en vivo
            self.hi = self.score
        self._draw_hud(False)

    def set_level(self, lv):
        self.level = lv
        self._draw_hud(False)

    def set_lives(self, lv):
        self.lives = lv
        self._draw_hud(False)

    def game_over(self):
        self._state = OVER
        saved = records.get(self._key)
        self._new_record = self.score > saved
        if self._new_record:
            records.set(self._key, self.score)
            sound.play("record")
        else:
            sound.play("over")
        self._draw_box("GAME OVER", config.C_RED, "Puntos: %d" % self.score,
                       "NUEVO RECORD!" if self._new_record else "A:reiniciar  B:menu")
        print("[%s] game over puntos=%d record=%d nuevo=%d" % (
            self.title, self.score, self.score if self._new_record else saved,
            1 if self._new_record else 0))

    # ---------- dibujo ----------
    def _draw_hud(self, force):
        """Barra superior: solo se redibuja el campo que cambio."""
        t = gfx.tft
        if force:
            t.hline(0, config.HUD_H - 1, config.SCR_W, config.C_DKGRAY)
        if force or self.score != self._d_score:
            s = str(self.score)
            t.text(s + " " * (6 - len(s)), 2, 5, config.C_YELLOW, config.C_BG, 2)
            self._d_score = self.score
        if force or self.hi != self._d_hi:
            s = "REC %d" % self.hi
            t.text(s + " " * (11 - len(s)), 152, 2, config.C_CYAN, config.C_BG)
            self._d_hi = self.hi
        if force or self.level != self._d_level:
            s = "NIVEL %d" % self.level
            t.text(s + " " * (11 - len(s)), 152, 14, config.C_GREEN, config.C_BG)
            self._d_level = self.level
        if force or self.lives != self._d_lives:
            t.fill_rect(102, 0, 46, config.HUD_H - 2, config.C_BG)
            for i in range(max(0, self.lives)):
                t.fill_rect(104 + i * 14, 8, 10, 10, config.C_RED)
            self._d_lives = self.lives

    def _draw_box(self, l1, c1, l2, l3):
        t = gfx.tft
        x, y, w, h = 20, 100, 200, 110
        t.fill_rect(x, y, w, h, config.C_PANEL)
        t.rect(x, y, w, h, config.C_WHITE)
        t.rect(x + 2, y + 2, w - 4, h - 4, c1)
        esc = 3 if len(l1) * 24 <= w - 8 else 2       # la fuente de 8 px: ajustar al ancho
        t.text_centered(l1, y + (14 if esc == 3 else 18), c1, config.C_PANEL, esc)
        t.text_centered(l2, y + 52, config.C_WHITE, config.C_PANEL, 2)
        t.text_centered(l3, y + 82, config.C_GRAY, config.C_PANEL, 1)

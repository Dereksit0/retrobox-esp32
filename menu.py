# menu.py - Menu con iconos, arranque animado y creditos
# Todo funciona con ticks_ms (sin sleep) y dibuja solo lo que cambia.
import math
import random
import time
import config
import gfx
import inputs
import sound
import records

# =====================================================================
#  MENU
# =====================================================================
SNAKE, PONG, BREAKOUT, SOUND, CREDITS = 0, 1, 2, 3, 4
NONE = -1

_N = 5
_ROW_X, _ROW_W, _ROW_H, _ROW_Y0, _ROW_STEP = 12, 216, 46, 58, 52
_NAMES = ("SNAKE", "PONG", "BREAKOUT", "SONIDO", "CREDITOS")
_KEYS = ("snake", "pong", "brk")
_COLS = (config.C_GREEN, config.C_CYAN, config.C_ORANGE, config.C_YELLOW, config.C_MAGENTA)
_sel = 0


def _row_y(i):
    return _ROW_Y0 + i * _ROW_STEP


def _icon(i, x, y):
    """Iconos de 28x28 dibujados con primitivas."""
    t = gfx.tft
    if i == 0:      # Snake: serpiente en S con ojo y comida
        t.fill_rect(x, y + 4, 20, 6, config.C_GREEN)
        t.fill_rect(x + 14, y + 4, 6, 14, config.C_GREEN)
        t.fill_rect(x + 4, y + 12, 16, 6, config.C_GREEN)
        t.fill_rect(x + 4, y + 12, 6, 14, config.C_DKGREEN)
        t.fill_rect(x + 1, y + 5, 2, 2, config.C_BG)
        t.fill_rect(x + 22, y + 22, 5, 5, config.C_RED)
    elif i == 1:    # Pong: dos paletas y pelota
        t.fill_rect(x + 1, y + 4, 4, 16, config.C_CYAN)
        t.fill_rect(x + 23, y + 8, 4, 16, config.C_ORANGE)
        t.fill_rect(x + 12, y + 12, 5, 5, config.C_WHITE)
        for k in range(0, 28, 6):
            t.vline(x + 14, y + k, 3, config.C_DKGRAY)
    elif i == 2:    # Breakout: ladrillos, pelota y paleta
        for r in range(3):
            col = (config.C_RED, config.C_YELLOW, config.C_GREEN)[r]
            for c in range(3):
                t.fill_rect(x + c * 10, y + 1 + r * 6, 9, 5, col)
        t.fill_rect(x + 12, y + 18, 4, 4, config.C_WHITE)
        t.fill_rect(x + 6, y + 25, 16, 3, config.C_WHITE)
    elif i == 3:    # Sonido: bocina + ondas (o X si esta silenciado)
        m = sound.is_muted()
        c = config.C_GRAY if m else config.C_YELLOW
        t.fill_rect(x + 2, y + 10, 6, 8, c)
        t.fill_triangle(x + 8, y + 10, x + 8, y + 18, x + 16, y + 24, c)
        t.fill_triangle(x + 8, y + 10, x + 16, y + 4, x + 16, y + 24, c)
        if m:
            for k in range(9):
                t.pixel(x + 19 + k, y + 9 + k, config.C_RED)
                t.pixel(x + 19 + k, y + 10 + k, config.C_RED)
                t.pixel(x + 27 - k, y + 9 + k, config.C_RED)
                t.pixel(x + 27 - k, y + 10 + k, config.C_RED)
        else:
            t.vline(x + 19, y + 9, 10, c)
            t.vline(x + 20, y + 9, 10, c)
            t.vline(x + 24, y + 5, 18, c)
            t.vline(x + 25, y + 5, 18, c)
    else:           # Creditos: estrella
        t.fill_triangle(x + 14, y + 1, x + 4, y + 22, x + 24, y + 22, config.C_MAGENTA)
        t.fill_triangle(x + 14, y + 27, x + 4, y + 8, x + 24, y + 8, config.C_PURPLE)


def _draw_row(i):
    """Dibuja una fila completa (solo se llama para las filas que cambian)."""
    t = gfx.tft
    y = _row_y(i)
    on = (i == _sel)
    bgc = config.C_PANEL if on else config.C_BG
    t.fill_rect(_ROW_X - 2, y - 2, _ROW_W + 4, _ROW_H + 4, config.C_BG)
    t.fill_round_rect(_ROW_X, y, _ROW_W, _ROW_H, bgc)
    t.round_rect(_ROW_X, y, _ROW_W, _ROW_H, _COLS[i] if on else config.C_DKGRAY)
    if on:
        t.round_rect(_ROW_X + 1, y + 1, _ROW_W - 2, _ROW_H - 2, _COLS[i])
    _icon(i, _ROW_X + 10, y + 9)
    fg = config.C_WHITE if on else config.C_GRAY
    if i == 3:
        t.text("SONIDO: %s" % ("NO" if sound.is_muted() else "SI"), _ROW_X + 52, y + 15, fg, bgc, 2)
    else:
        t.text(_NAMES[i], _ROW_X + 52, y + (8 if i < 3 else 15), fg, bgc, 2)
    if i < 3:       # record debajo del nombre
        t.text("RECORD %d" % records.get(_KEYS[i]), _ROW_X + 52, y + 29,
               _COLS[i] if on else config.C_DKGRAY, bgc)


def menu_begin():
    t = gfx.tft
    t.fill_screen(config.C_BG)
    # Titulo con sombra
    t.text("RETROBOX", 37, 13, config.C_PURPLE, config.C_BG, 3)
    t.text("RETROBOX", 35, 11, config.C_YELLOW, config.C_BG, 3)
    t.hline(10, 42, 220, config.C_DKGRAY)
    t.text("Joystick: mover   A: aceptar", 10, 47, config.C_GRAY, config.C_BG)
    for i in range(_N):
        _draw_row(i)


def menu_update(now):
    """Navega con el joystick; A selecciona. Devuelve NONE o la opcion elegida."""
    global _sel
    s = inputs.step_y()
    if s != 0:
        old = _sel
        _sel = (_sel + s) % _N
        _draw_row(old)               # solo se redibujan 2 filas
        _draw_row(_sel)
        sound.play("move")
    if inputs.pressed_a():
        sound.play("select")
        if _sel == SOUND:
            sound.set_muted(not sound.is_muted())
            if not sound.is_muted():
                sound.play("select")
            _draw_row(SOUND)
            print("[MENU] sonido %s" % ("silenciado" if sound.is_muted() else "activo"))
            return NONE
        return _sel
    return NONE


# =====================================================================
#  ARRANQUE ANIMADO
# =====================================================================
_t0 = 0
_last_star = 0
_shown = 0
_bar_w = 0
_LETTERS = "RETRO"
_BOX = "BOX"
_LC = (config.C_RED, config.C_ORANGE, config.C_YELLOW, config.C_GREEN, config.C_CYAN)


def _draw_pad(x, y):
    """Logo propio: mando de consola pixelado."""
    t = gfx.tft
    t.fill_round_rect(x, y, 80, 36, config.C_PURPLE)
    t.round_rect(x, y, 80, 36, config.C_MAGENTA)
    t.fill_rect(x + 12, y + 16, 20, 6, config.C_WHITE)       # cruceta
    t.fill_rect(x + 19, y + 9, 6, 20, config.C_WHITE)
    t.fill_circle(x + 56, y + 20, 5, config.C_GREEN)         # boton A
    t.fill_circle(x + 67, y + 13, 5, config.C_RED)           # boton B
    t.fill_rect(x + 34, y + 24, 12, 3, config.C_GRAY)


def intro_begin(now):
    global _t0, _last_star, _shown, _bar_w
    _t0 = now
    _last_star = now
    _shown = 0
    _bar_w = 0
    gfx.tft.fill_screen(config.C_BG)
    sound.play("intro")


def intro_update(now):
    """Devuelve True cuando termino (o se omitio con A)."""
    global _shown, _bar_w, _last_star
    t = gfx.tft
    el = time.ticks_diff(now, _t0)
    if inputs.pressed_a() or el > 6200:
        sound.stop()
        return True
    if el > 300 and _shown < 1:
        _draw_pad(80, 40)
        _shown = 1
    # Letras de RETRO una por una (tamano 5 = 40 px de ancho cada una)
    for i in range(5):
        if el > 900 + i * 250 and _shown < 2 + i:
            t.text(_LETTERS[i], 20 + i * 40, 100, _LC[i], config.C_BG, 5)
            _shown = 2 + i
    for i in range(3):
        if el > 2300 + i * 250 and _shown < 7 + i:
            t.text(_BOX[i], 60 + i * 40, 145, config.C_WHITE, config.C_BG, 5)
            _shown = 7 + i
    # Barra arcoiris que crece
    if el > 3200 and _bar_w < 200:
        w = min(200, (el - 3200) // 6)
        for x in range(_bar_w, w, 2):
            col = config.rgb565(int(128 + 127 * math.sin(x * 0.05)),
                                int(128 + 127 * math.sin(x * 0.05 + 2.1)),
                                int(128 + 127 * math.sin(x * 0.05 + 4.2)))
            t.fill_rect(20 + x, 192, 2, 5, col)
        _bar_w = w
    if el > 3900 and _shown < 10:
        t.text_centered("ESP32 EDITION", 208, config.C_CYAN, config.C_BG, 2)
        _shown = 10
    if el > 4500 and _shown < 11:
        t.text_centered("Derek Ramirez Enriquez", 250, config.C_WHITE, config.C_BG)
        t.text_centered("Santiago Santos", 264, config.C_WHITE, config.C_BG)
        t.text_centered("UMAD - Proyecto final", 284, config.C_GRAY, config.C_BG)
        _shown = 11
    # Estrellas parpadeantes en las zonas libres
    if time.ticks_diff(now, _last_star) > 70:
        _last_star = now
        y = random.randrange(0, 36) if random.getrandbits(1) else random.randrange(300, 320)
        t.pixel(random.randrange(config.SCR_W), y,
                config.C_WHITE if random.getrandbits(1) else config.C_DKGRAY)
    return False


# =====================================================================
#  CREDITOS
# =====================================================================
def credits_begin():
    t = gfx.tft
    t.fill_screen(config.C_BG)
    t.text_centered("CREDITOS", 14, config.C_MAGENTA, config.C_BG, 3)
    t.hline(10, 46, 220, config.C_DKGRAY)
    t.text_centered("RetroBox ESP32", 60, config.C_YELLOW, config.C_BG, 2)
    t.text_centered("Proyecto final UMAD", 86, config.C_GRAY, config.C_BG)
    t.text_centered("DESARROLLADO POR", 120, config.C_CYAN, config.C_BG)
    t.text_centered("Derek Ramirez", 138, config.C_WHITE, config.C_BG, 2)
    t.text_centered("Enriquez", 158, config.C_WHITE, config.C_BG, 2)
    t.text_centered("Santiago Santos", 188, config.C_WHITE, config.C_BG, 2)
    t.text_centered("TECNOLOGIA", 228, config.C_CYAN, config.C_BG)
    t.text_centered("ESP32 + ILI9341 + MicroPython", 244, config.C_GRAY, config.C_BG)
    t.text_centered("Simulado en Wokwi", 258, config.C_GRAY, config.C_BG)
    t.text_centered("B / A: volver", 296, config.C_GREEN, config.C_BG)
    sound.play("record")


def credits_update():
    """True cuando se pide salir (B o A)."""
    if inputs.pressed_b() or inputs.pressed_a():
        sound.play("back")
        return True
    return False

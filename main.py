# main.py - RetroBox ESP32: maquina de estados principal (MicroPython)
# Equipo: Derek Ramirez Enriquez y Santiago Santos (UMAD)
import time
import gfx
import config
import inputs
import sound
import records
import menu
from ili9341 import ILI9341

APP_INTRO, APP_MENU, APP_GAME, APP_CREDITS = 0, 1, 2, 3


def cargar_juego(opcion):
    """Importa el juego solo cuando se elige (ahorra RAM al arrancar)."""
    gfx.tft.fill_rect(0, 140, config.SCR_W, 30, config.C_BG)
    gfx.tft.text_centered("CARGANDO...", 148, config.C_WHITE, config.C_BG, 2)
    if opcion == menu.SNAKE:
        import snake
        return snake.juego
    if opcion == menu.PONG:
        import pong
        return pong.juego
    import breakout
    return breakout.juego


def main():
    print("\n=== RetroBox ESP32 ===")
    gfx.tft = ILI9341()
    records.begin()
    sound.begin()
    inputs.begin()
    app = APP_INTRO
    juego = None
    menu.intro_begin(time.ticks_ms())
    print("[APP] arranque animado")

    while True:
        now = time.ticks_ms()
        inputs.update(now)
        sound.update(now)

        if app == APP_INTRO:
            if menu.intro_update(now):
                app = APP_MENU
                menu.menu_begin()
                print("[APP] menu principal")

        elif app == APP_MENU:
            a = menu.menu_update(now)
            if a in (menu.SNAKE, menu.PONG, menu.BREAKOUT):
                juego = cargar_juego(a)
                app = APP_GAME
                juego.start()
            elif a == menu.CREDITS:
                app = APP_CREDITS
                menu.credits_begin()
                print("[APP] creditos")

        elif app == APP_GAME:
            juego.tick(now)
            if juego.exit_requested():
                juego = None
                app = APP_MENU
                menu.menu_begin()
                print("[APP] menu principal")

        else:
            if menu.credits_update():
                app = APP_MENU
                menu.menu_begin()
                print("[APP] menu principal")


main()

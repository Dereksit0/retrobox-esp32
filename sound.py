# sound.py - Sonido no bloqueante: secuencias de notas avanzadas con ticks_ms
import time
from machine import Pin, PWM
import config
import records

# Notas (Hz)
C4, E4, G4, A4 = 262, 330, 392, 440
C5, E5, G5, C6, E6 = 523, 659, 784, 1047, 1319

# Cada efecto es una lista de (frecuencia, duracion_ms); frecuencia 0 = silencio
SFX = {
    "move": ((880, 25),),
    "select": ((C5, 50), (G5, 70)),
    "back": ((G4, 50), (C4, 70)),
    "eat": ((E5, 40), (880, 60)),
    "bounce": ((660, 30),),
    "brick": ((1200, 30), (900, 20)),
    "lose": ((G4, 120), (E4, 120), (C4, 220)),
    "over": ((G4, 180), (E4, 180), (C4, 180), (196, 450)),
    "level": ((C5, 70), (E5, 70), (G5, 70), (C6, 140)),
    "pause": ((E5, 60), (0, 30), (C5, 80)),
    "record": ((C5, 90), (E5, 90), (G5, 90), (C6, 90), (E6, 220)),
    # Melodia original de arranque de RetroBox
    "intro": ((C5, 110), (E5, 110), (G5, 110), (C6, 200), (0, 60), (G5, 100), (C6, 100),
              (E6, 120), (0, 40), (E6, 90), (C6, 90), (G5, 90), (C6, 350)),
}

_pwm = None
_seq = None
_idx = 0
_fin = 0
_muted = False


def _tono(f):
    if f and not _muted:
        _pwm.freq(f)
        _pwm.duty_u16(32768)
    else:
        _pwm.duty_u16(0)


def begin():
    global _pwm, _muted
    _pwm = PWM(Pin(config.PIN_BUZZER), freq=1000, duty_u16=0)
    _muted = records.get_mute()


def stop():
    global _seq
    _seq = None
    _tono(0)


def _nota(now):
    global _fin
    f, ms = _seq[_idx]
    _tono(f)
    _fin = time.ticks_add(now, ms)


def play(name):
    """Inicia un efecto (reemplaza el que estuviera sonando)."""
    global _seq, _idx
    if _muted:
        return
    _seq = SFX[name]
    _idx = 0
    _nota(time.ticks_ms())


def update(now):
    """Avanza la melodia; llamar en cada vuelta del bucle."""
    global _idx
    if _seq is None:
        return
    if time.ticks_diff(now, _fin) < 0:
        return
    _idx += 1
    if _idx >= len(_seq):
        stop()
        return
    _nota(now)


def set_muted(m):
    global _muted
    _muted = m
    records.set_mute(m)
    if m:
        stop()


def is_muted():
    return _muted

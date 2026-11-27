# inputs.py - Entradas: joystick con zona muerta y botones con antirrebote
import time
from machine import Pin, ADC
import config

_adc_x = None
_adc_y = None
_ax = 0          # ejes normalizados -100..100 (derecha y abajo positivos)
_ay = 0
_dx = 0          # direcciones digitales -1, 0, 1
_dy = 0
_sx = 0          # eventos de paso (con auto-repeticion)
_sy = 0
_last_dx = 0
_last_dy = 0
_next_rep_x = 0
_next_rep_y = 0


class _Boton:
    """Boton con antirrebote: el estado solo cambia si se mantiene DEBOUNCE_MS."""

    def __init__(self, pin):
        self.pin = Pin(pin, Pin.IN, Pin.PULL_UP)
        self.estable = False     # True = presionado
        self.ultimo = False
        self.desde = 0
        self.evento = False      # True durante un ciclo al presionar

    def update(self, now):
        raw = (self.pin.value() == 0)
        self.evento = False
        if raw != self.ultimo:
            self.ultimo = raw
            self.desde = now
        if raw != self.estable and time.ticks_diff(now, self.desde) >= config.DEBOUNCE_MS:
            self.estable = raw
            if raw:
                self.evento = True


_btn_a = None
_btn_b = None


def begin():
    global _adc_x, _adc_y, _btn_a, _btn_b
    _adc_x = ADC(Pin(config.PIN_JOY_X))
    _adc_y = ADC(Pin(config.PIN_JOY_Y))
    for a in (_adc_x, _adc_y):
        try:
            a.atten(ADC.ATTN_11DB)       # rango completo 0..3.3 V
        except Exception:
            pass
    _btn_a = _Boton(config.PIN_BTN_A)
    _btn_b = _Boton(config.PIN_BTN_B)


def _leer(adc):
    """Lectura de 12 bits (0..4095), promedio de 2 muestras."""
    return ((adc.read_u16() >> 4) + (adc.read_u16() >> 4)) // 2


def _norm(raw):
    """ADC -> -100..100 con zona muerta. El joystick de Wokwi entrega
    HORZ: 0=derecha y VERT: maximo=arriba, por eso se invierte el signo."""
    v = -(raw - config.ADC_CENTER)
    dz = config.JOY_DEADZONE
    if -dz < v < dz:
        return 0
    span = 2047 - dz
    s = (v - dz) if v > 0 else (v + dz)
    s = s * 100 // span
    return max(-100, min(100, s))


def _paso(d, last, next_rep, now):
    """Evento de paso con auto-repeticion (400 ms la primera, luego 160 ms)."""
    if d == 0:
        return 0, 0, next_rep
    if d != last:
        return d, d, now + 400
    if time.ticks_diff(now, next_rep) >= 0:
        return d, last, now + 160
    return 0, last, next_rep


def update(now):
    """Llamar una vez por vuelta del bucle principal."""
    global _ax, _ay, _dx, _dy, _sx, _sy, _last_dx, _last_dy, _next_rep_x, _next_rep_y
    _ax = _norm(_leer(_adc_x))
    _ay = _norm(_leer(_adc_y))
    j = config.JOY_DIGITAL
    _dx = 1 if _ax >= j else (-1 if _ax <= -j else 0)
    _dy = 1 if _ay >= j else (-1 if _ay <= -j else 0)
    _sx, _last_dx, _next_rep_x = _paso(_dx, _last_dx, _next_rep_x, now)
    _sy, _last_dy, _next_rep_y = _paso(_dy, _last_dy, _next_rep_y, now)
    _btn_a.update(now)
    _btn_b.update(now)


def axis_x():
    return _ax


def axis_y():
    return _ay


def dir_x():
    return _dx


def dir_y():
    return _dy


def step_x():
    return _sx


def step_y():
    return _sy


def pressed_a():
    return _btn_a.evento


def pressed_b():
    return _btn_b.evento

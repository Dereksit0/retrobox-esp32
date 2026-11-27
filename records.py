# records.py - Records y ajustes persistentes (equivalente a Preferences)
# Usa la memoria NVS del ESP32. Si no estuviera disponible, guarda en RAM.
try:
    from esp32 import NVS
except ImportError:
    NVS = None

_nvs = None
_ram = {}


def begin():
    global _nvs
    if NVS is not None:
        try:
            _nvs = NVS("retrobox")
        except Exception:
            _nvs = None


def get(key):
    if _nvs is not None:
        try:
            return _nvs.get_i32(key)
        except OSError:        # la clave aun no existe
            return 0
    return _ram.get(key, 0)


def set(key, value):
    if _nvs is not None:
        try:
            _nvs.set_i32(key, int(value))
            _nvs.commit()
            return
        except OSError:
            pass
    _ram[key] = int(value)


def get_mute():
    return get("mute") == 1


def set_mute(m):
    set("mute", 1 if m else 0)

# config.py - Pines, colores y constantes globales de RetroBox (MicroPython)

# ---------- Pines (ESP32 DevKit) ----------
# Pantalla TFT ILI9341 por SPI (VSPI: SCK=18, MOSI=23, MISO=19)
PIN_TFT_CS = 5
PIN_TFT_DC = 27
PIN_TFT_RST = 26
PIN_TFT_SCK = 18
PIN_TFT_MOSI = 23
PIN_TFT_MISO = 19
# Joystick analogico: ambos ejes en ADC1 (ADC2 choca con el WiFi)
PIN_JOY_X = 35   # HORZ
PIN_JOY_Y = 34   # VERT
# Botones (a GND, con pull-up interno)
PIN_BTN_A = 32   # Aceptar
PIN_BTN_B = 33   # Pausa / regresar
# Buzzer pasivo
PIN_BUZZER = 25

# ---------- Pantalla (vertical) ----------
SCR_W = 240
SCR_H = 320
HUD_H = 26       # alto de la barra superior de puntaje

# ---------- Joystick ----------
ADC_CENTER = 2048
JOY_DEADZONE = 300   # zona muerta (cuentas ADC de 0..4095)
JOY_DIGITAL = 55     # |eje| (-100..100) para contar como direccion

# ---------- Botones ----------
DEBOUNCE_MS = 25

# ---------- Colores RGB565 ----------
C_BG = 0x0000
C_PANEL = 0x1082
C_WHITE = 0xFFFF
C_GRAY = 0x8410
C_DKGRAY = 0x39E7
C_RED = 0xF800
C_ORANGE = 0xFD20
C_YELLOW = 0xFFE0
C_GREEN = 0x07E0
C_DKGREEN = 0x0320
C_CYAN = 0x07FF
C_BLUE = 0x041F
C_MAGENTA = 0xF81F
C_PURPLE = 0x8010


def rgb565(r, g, b):
    """Convierte RGB de 8 bits por canal a RGB565."""
    return ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)

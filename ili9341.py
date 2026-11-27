# ili9341.py - Controlador minimo de la pantalla TFT ILI9341 (SPI) para MicroPython
# Incluye rectangulos rellenos, texto escalable y figuras sencillas.
# Todo el dibujo es "inmediato" (sin framebuffer completo): la RAM del ESP32
# no alcanza para 240x320x2 bytes, por eso los juegos redibujan solo lo que cambia.
import framebuf
import time
from machine import Pin, SPI
import config

# Secuencia de inicializacion estandar del ILI9341 (la misma que usa Adafruit)
_INIT = (
    (0xCF, b'\x00\xC1\x30'), (0xED, b'\x64\x03\x12\x81'), (0xE8, b'\x85\x00\x78'),
    (0xCB, b'\x39\x2C\x00\x34\x02'), (0xF7, b'\x20'), (0xEA, b'\x00\x00'),
    (0xC0, b'\x23'), (0xC1, b'\x10'), (0xC5, b'\x3E\x28'), (0xC7, b'\x86'),
    (0x36, b'\x48'),            # orientacion vertical
    (0x3A, b'\x55'),            # 16 bits por pixel
    (0xB1, b'\x00\x18'), (0xB6, b'\x08\x82\x27'), (0xF2, b'\x00'), (0x26, b'\x01'),
    (0xE0, b'\x0F\x31\x2B\x0C\x0E\x08\x4E\xF1\x37\x07\x10\x03\x0E\x09\x00'),
    (0xE1, b'\x00\x0E\x14\x03\x11\x07\x31\xC1\x48\x08\x0F\x0C\x31\x36\x0F'),
)


class ILI9341:
    def __init__(self):
        self.spi = SPI(2, baudrate=40000000, polarity=0, phase=0,
                       sck=Pin(config.PIN_TFT_SCK), mosi=Pin(config.PIN_TFT_MOSI),
                       miso=Pin(config.PIN_TFT_MISO))
        self.cs = Pin(config.PIN_TFT_CS, Pin.OUT, value=1)
        self.dc = Pin(config.PIN_TFT_DC, Pin.OUT, value=0)
        self.rst = Pin(config.PIN_TFT_RST, Pin.OUT, value=1)
        self._bufs = {}                       # color -> bloque de 1024 pixeles
        self._rows = {}                       # cache de filas de texto ya armadas
        self._glyph = bytearray(8)            # un caracter 8x8 (1 bit por pixel)
        self._gfb = framebuf.FrameBuffer(self._glyph, 8, 8, framebuf.MONO_HLSB)
        self._init()

    # ---------- comunicacion ----------
    def _cmd(self, c, data=None):
        self.cs(0)
        self.dc(0)
        self.spi.write(bytes((c,)))
        if data:
            self.dc(1)
            self.spi.write(data)
        self.cs(1)

    def _init(self):
        self.rst(0)
        time.sleep_ms(20)
        self.rst(1)
        time.sleep_ms(120)
        self._cmd(0x01)                       # reset por software
        time.sleep_ms(150)
        for c, d in _INIT:
            self._cmd(c, d)
        self._cmd(0x11)                       # salir de reposo
        time.sleep_ms(120)
        self._cmd(0x29)                       # encender pantalla
        self.fill_rect(0, 0, config.SCR_W, config.SCR_H, 0)

    def _window(self, x0, y0, x1, y1):
        """Define el area de escritura y deja CS en bajo listo para enviar pixeles."""
        w = self.spi.write
        dc = self.dc
        self.cs(0)
        dc(0); w(b'\x2a'); dc(1); w(bytes((x0 >> 8, x0 & 255, x1 >> 8, x1 & 255)))
        dc(0); w(b'\x2b'); dc(1); w(bytes((y0 >> 8, y0 & 255, y1 >> 8, y1 & 255)))
        dc(0); w(b'\x2c'); dc(1)

    def _block(self, color):
        b = self._bufs.get(color)
        if b is None:
            if len(self._bufs) > 24:
                self._bufs.clear()
            b = bytes((color >> 8, color & 255)) * 1024
            self._bufs[color] = b
        return b

    # ---------- primitivas ----------
    def fill_rect(self, x, y, w, h, color):
        if x < 0:
            w += x
            x = 0
        if y < 0:
            h += y
            y = 0
        if x + w > config.SCR_W:
            w = config.SCR_W - x
        if y + h > config.SCR_H:
            h = config.SCR_H - y
        if w <= 0 or h <= 0:
            return
        self._window(x, y, x + w - 1, y + h - 1)
        n = w * h * 2
        buf = self._block(color)
        write = self.spi.write
        while n >= 2048:
            write(buf)
            n -= 2048
        if n:
            write(memoryview(buf)[:n])
        self.cs(1)

    def fill_screen(self, color):
        self.fill_rect(0, 0, config.SCR_W, config.SCR_H, color)

    def pixel(self, x, y, color):
        self.fill_rect(x, y, 1, 1, color)

    def hline(self, x, y, w, color):
        self.fill_rect(x, y, w, 1, color)

    def vline(self, x, y, h, color):
        self.fill_rect(x, y, 1, h, color)

    def rect(self, x, y, w, h, color):
        """Contorno de rectangulo."""
        self.fill_rect(x, y, w, 1, color)
        self.fill_rect(x, y + h - 1, w, 1, color)
        self.fill_rect(x, y, 1, h, color)
        self.fill_rect(x + w - 1, y, 1, h, color)

    def fill_round_rect(self, x, y, w, h, color):
        """Rectangulo con esquinas recortadas (radio ~3 px)."""
        self.fill_rect(x + 2, y, w - 4, h, color)
        self.fill_rect(x + 1, y + 1, w - 2, h - 2, color)
        self.fill_rect(x, y + 2, w, h - 4, color)

    def round_rect(self, x, y, w, h, color):
        self.fill_rect(x + 2, y, w - 4, 1, color)
        self.fill_rect(x + 2, y + h - 1, w - 4, 1, color)
        self.fill_rect(x, y + 2, 1, h - 4, color)
        self.fill_rect(x + w - 1, y + 2, 1, h - 4, color)
        self.pixel(x + 1, y + 1, color)
        self.pixel(x + w - 2, y + 1, color)
        self.pixel(x + 1, y + h - 2, color)
        self.pixel(x + w - 2, y + h - 2, color)

    def fill_circle(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)

    def fill_triangle(self, x0, y0, x1, y1, x2, y2, color):
        (ya, xa), (yb, xb), (yc, xc) = sorted(((y0, x0), (y1, x1), (y2, x2)))
        for y in range(ya, yc + 1):
            xl = xa + (xc - xa) * (y - ya) // (yc - ya) if yc != ya else xa
            if y < yb:
                xr = xa + (xb - xa) * (y - ya) // (yb - ya) if yb != ya else xa
            else:
                xr = xb + (xc - xb) * (y - yb) // (yc - yb) if yc != yb else xb
            if xl > xr:
                xl, xr = xr, xl
            self.fill_rect(xl, y, xr - xl + 1, 1, color)

    # ---------- texto ----------
    def _char(self, ch, x, y, fg, bg, scale):
        g = self._glyph
        self._gfb.fill(0)
        self._gfb.text(ch, 0, 0, 1)           # fuente 8x8 incluida en MicroPython
        size = 8 * scale
        self._window(x, y, x + size - 1, y + size - 1)
        rows = self._rows
        parts = []
        for bits in g:
            # Cada fila de 8 pixeles se arma una sola vez y se reutiliza (cache)
            k = (bits, fg, bg, scale)
            r = rows.get(k)
            if r is None:
                if len(rows) > 300:
                    rows.clear()
                fgb = bytes((fg >> 8, fg & 255)) * scale
                bgb = bytes((bg >> 8, bg & 255)) * scale
                r = b''.join([fgb if bits & (0x80 >> i) else bgb for i in range(8)]) * scale
                rows[k] = r
            parts.append(r)
        # El caracter completo se envia en una sola escritura SPI
        self.spi.write(b''.join(parts))
        self.cs(1)

    def text(self, s, x, y, fg, bg=0, scale=1):
        """Dibuja texto opaco (con color de fondo). Cada caracter mide 8*scale px."""
        for ch in s:
            if x + 8 * scale > config.SCR_W:
                break
            self._char(ch, x, y, fg, bg, scale)
            x += 8 * scale

    def text_centered(self, s, y, fg, bg=0, scale=1):
        x = (config.SCR_W - len(s) * 8 * scale) // 2
        self.text(s, x, y, fg, bg, scale)

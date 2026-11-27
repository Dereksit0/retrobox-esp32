// ============================================================
//  config.h - Pines, colores y constantes globales de RetroBox
// ============================================================
#pragma once
#include <Arduino.h>

// ---------- Pines (ESP32 DevKit) ----------
// Pantalla TFT ILI9341 por SPI (VSPI: SCK=18, MOSI=23, MISO=19)
#define PIN_TFT_CS    5
#define PIN_TFT_DC    27
#define PIN_TFT_RST   26
// Joystick analógico: ambos ejes en ADC1 (ADC2 choca con el WiFi)
#define PIN_JOY_X     35   // HORZ
#define PIN_JOY_Y     34   // VERT
// Botones (a GND, con pull-up interno)
#define PIN_BTN_A     32   // Aceptar
#define PIN_BTN_B     33   // Pausa / regresar
// Buzzer pasivo
#define PIN_BUZZER    25

// ---------- Pantalla (vertical) ----------
#define SCR_W 240
#define SCR_H 320
#define HUD_H 26           // alto de la barra superior de puntaje

// ---------- Joystick ----------
#define ADC_CENTER    2048
#define JOY_DEADZONE  300  // zona muerta (cuentas ADC de 0..4095)
#define JOY_DIGITAL   55   // |eje| (-100..100) para contar como dirección

// ---------- Botones ----------
#define DEBOUNCE_MS   25

// ---------- Colores RGB565 ----------
#define C_BG       0x0000
#define C_PANEL    0x1082
#define C_WHITE    0xFFFF
#define C_GRAY     0x8410
#define C_DKGRAY   0x39E7
#define C_RED      0xF800
#define C_ORANGE   0xFD20
#define C_YELLOW   0xFFE0
#define C_GREEN    0x07E0
#define C_DKGREEN  0x0320
#define C_CYAN     0x07FF
#define C_BLUE     0x041F
#define C_MAGENTA  0xF81F
#define C_PURPLE   0x8010

// display.h - Acceso global a la pantalla y utilidades de texto
#pragma once
#include <Adafruit_GFX.h>
#include <Adafruit_ILI9341.h>
#include "config.h"

extern Adafruit_ILI9341 tft;   // definida en main.cpp

// Dibuja texto centrado horizontalmente en y (tamaño y color dados)
void drawCentered(const char* txt, int y, uint8_t size, uint16_t color);

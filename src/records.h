// records.h - Récords y ajustes persistentes con Preferences (NVS)
#pragma once
#include <Arduino.h>

namespace Records {
void begin();
uint32_t get(const char* key);
void set(const char* key, uint32_t value);
bool getMute();
void setMute(bool m);
}  // namespace Records

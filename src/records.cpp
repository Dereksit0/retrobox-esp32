// records.cpp - Persistencia con Preferences
#include "records.h"
#include <Preferences.h>

namespace Records {
static Preferences prefs;

void begin() { prefs.begin("retrobox", false); }
uint32_t get(const char* key) { return prefs.getUInt(key, 0); }
void set(const char* key, uint32_t v) { prefs.putUInt(key, v); }
bool getMute() { return prefs.getBool("mute", false); }
void setMute(bool m) { prefs.putBool("mute", m); }
}  // namespace Records

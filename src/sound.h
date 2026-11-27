// sound.h - Módulo de sonido no bloqueante (cola de notas con millis())
#pragma once
#include <Arduino.h>

enum Sfx : uint8_t {
  SFX_MOVE, SFX_SELECT, SFX_BACK, SFX_EAT, SFX_BOUNCE, SFX_BRICK,
  SFX_LOSE, SFX_OVER, SFX_LEVEL, SFX_PAUSE, SFX_RECORD, SFX_INTRO
};

namespace Sound {
void begin();
void update(uint32_t now);   // avanza la melodía actual
void play(Sfx s);            // inicia un efecto (reemplaza el anterior)
void stop();
void setMuted(bool m);
bool isMuted();
}  // namespace Sound

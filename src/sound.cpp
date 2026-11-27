// sound.cpp - Reproductor de notas con LEDC (sin delay)
#include "sound.h"
#include "config.h"
#include "records.h"

namespace Sound {
namespace {
struct Note { uint16_t freq; uint16_t ms; };   // freq 0 = silencio

// Notas (Hz)
enum { C4 = 262, E4 = 330, G4 = 392, A4 = 440, C5 = 523, E5 = 659, G5 = 784, C6 = 1047, E6 = 1319 };

const Note nMove[]   = {{880, 25}};
const Note nSelect[] = {{C5, 50}, {G5, 70}};
const Note nBack[]   = {{G4, 50}, {C4, 70}};
const Note nEat[]    = {{E5, 40}, {880, 60}};
const Note nBounce[] = {{660, 30}};
const Note nBrick[]  = {{1200, 30}, {900, 20}};
const Note nLose[]   = {{G4, 120}, {E4, 120}, {C4, 220}};
const Note nOver[]   = {{G4, 180}, {E4, 180}, {C4, 180}, {196, 450}};
const Note nLevel[]  = {{C5, 70}, {E5, 70}, {G5, 70}, {C6, 140}};
const Note nPause[]  = {{E5, 60}, {0, 30}, {C5, 80}};
const Note nRecord[] = {{C5, 90}, {E5, 90}, {G5, 90}, {C6, 90}, {E6, 220}};
// Melodía original de arranque de RetroBox
const Note nIntro[]  = {{C5, 110}, {E5, 110}, {G5, 110}, {C6, 200}, {0, 60}, {G5, 100}, {C6, 100},
                        {E6, 120}, {0, 40}, {E6, 90}, {C6, 90}, {G5, 90}, {C6, 350}};

const Note* seq = nullptr;
uint8_t seqLen = 0, idx = 0;
uint32_t noteEnd = 0;
bool muted = false;
const uint8_t CH = 0;

// Compatibilidad con arduino-esp32 2.x (PlatformIO) y 3.x (Wokwi online)
#if ESP_ARDUINO_VERSION_MAJOR >= 3
  #define TONE(f) ledcWriteTone(PIN_BUZZER, f)
#else
  #define TONE(f) ledcWriteTone(CH, f)
#endif

void startNote(uint32_t now) {
  const Note& n = seq[idx];
  if (n.freq && !muted) TONE(n.freq); else TONE(0);
  noteEnd = now + n.ms;
}

#define SEQ(a) seq = a; seqLen = sizeof(a) / sizeof(Note)
}  // namespace

void begin() {
#if ESP_ARDUINO_VERSION_MAJOR >= 3
  ledcAttach(PIN_BUZZER, 2000, 8);
#else
  ledcSetup(CH, 2000, 8);
  ledcAttachPin(PIN_BUZZER, CH);
#endif
  TONE(0);
  muted = Records::getMute();
}

void stop() { seq = nullptr; TONE(0); }

void play(Sfx s) {
  if (muted) return;
  switch (s) {
    case SFX_MOVE:   SEQ(nMove);   break;
    case SFX_SELECT: SEQ(nSelect); break;
    case SFX_BACK:   SEQ(nBack);   break;
    case SFX_EAT:    SEQ(nEat);    break;
    case SFX_BOUNCE: SEQ(nBounce); break;
    case SFX_BRICK:  SEQ(nBrick);  break;
    case SFX_LOSE:   SEQ(nLose);   break;
    case SFX_OVER:   SEQ(nOver);   break;
    case SFX_LEVEL:  SEQ(nLevel);  break;
    case SFX_PAUSE:  SEQ(nPause);  break;
    case SFX_RECORD: SEQ(nRecord); break;
    case SFX_INTRO:  SEQ(nIntro);  break;
  }
  idx = 0;
  startNote(millis());
}

void update(uint32_t now) {
  if (!seq) return;
  if ((int32_t)(now - noteEnd) < 0) return;
  if (++idx >= seqLen) { stop(); return; }
  startNote(now);
}

void setMuted(bool m) {
  muted = m;
  Records::setMute(m);
  if (m) stop();
}
bool isMuted() { return muted; }
}  // namespace Sound

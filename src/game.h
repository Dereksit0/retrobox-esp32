// game.h - Interfaz común de todos los juegos
//
// La clase base implementa la máquina de estados común
// (JUGANDO -> PAUSA -> GAME OVER), el HUD de puntaje/récord/nivel,
// los recuadros de pausa y game over y el guardado de récords.
// Cada juego solo implementa onStart / onUpdate / onRedraw / onResume.
#pragma once
#include <Arduino.h>

class Game {
 public:
  enum State { PLAYING, PAUSED, OVER };

  Game(const char* recordKey, const char* title)
      : _key(recordKey), _title(title) {}
  virtual ~Game() {}

  void start();              // nueva partida (también sirve como reinicio)
  void tick(uint32_t now);   // se llama en cada vuelta de loop()
  bool exitRequested() const { return _exit; }
  const char* title() const { return _title; }

 protected:
  // --- a implementar por cada juego ---
  virtual void onStart() = 0;               // reiniciar variables y dibujar campo
  virtual void onUpdate(uint32_t now) = 0;  // lógica + dibujo incremental
  virtual void onRedraw() = 0;              // redibujar todo el campo (tras pausa)
  virtual void onResume(uint32_t now) {}    // reajustar temporizadores tras pausa

  // --- utilidades para los juegos ---
  void addScore(int n);      // suma puntos y actualiza el HUD
  void setLevel(int l);      // cambia nivel y actualiza el HUD
  void setLives(int l);      // -1 oculta las vidas
  void gameOver();           // termina la partida (guarda récord)

  int _score = 0, _level = 1, _lives = -1;
  uint32_t _hi = 0;

 private:
  void drawHud(bool force);
  void drawBox(const char* l1, uint16_t c1, const char* l2, const char* l3);
  const char* _key;
  const char* _title;
  State _state = PLAYING;
  bool _exit = false;
  bool _newRecord = false;
  // Último valor dibujado en el HUD (para redibujar solo lo que cambia)
  int _dScore = -1, _dLevel = -1, _dLives = -2;
  uint32_t _dHi = 0xFFFFFFFF;
};

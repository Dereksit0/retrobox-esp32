// main.cpp - RetroBox ESP32: máquina de estados principal
// Equipo: Derek Ramirez Enriquez y Santiago Santos (UMAD)
#include <Arduino.h>
#include <SPI.h>
#include "config.h"
#include "display.h"
#include "input.h"
#include "sound.h"
#include "records.h"
#include "menu.h"
#include "games.h"

Adafruit_ILI9341 tft(PIN_TFT_CS, PIN_TFT_DC, PIN_TFT_RST);

enum AppState { APP_INTRO, APP_MENU, APP_GAME, APP_CREDITS };
static AppState app = APP_INTRO;
static Game* current = nullptr;

static void goMenu() {
  current = nullptr;
  app = APP_MENU;
  Menu::begin();
  Serial.println("[APP] menu principal");
}

void setup() {
  Serial.begin(115200);
  Serial.println("\n=== RetroBox ESP32 ===");
  randomSeed(esp_random());
  Records::begin();
  Sound::begin();
  Input::begin();
  tft.begin(40000000);        // SPI a 40 MHz
  tft.setRotation(0);         // vertical 240x320
  tft.fillScreen(C_BG);
  Intro::begin(millis());
  Serial.println("[APP] arranque animado");
}

void loop() {
  uint32_t now = millis();
  Input::update(now);
  Sound::update(now);

  switch (app) {
    case APP_INTRO:
      if (Intro::update(now)) goMenu();
      break;

    case APP_MENU: {
      Menu::Action a = Menu::update(now);
      if (a == Menu::SNAKE)    current = getSnake();
      if (a == Menu::PONG)     current = getPong();
      if (a == Menu::BREAKOUT) current = getBreakout();
      if (current) {
        app = APP_GAME;
        current->start();
      } else if (a == Menu::CREDITS) {
        app = APP_CREDITS;
        Credits::begin();
        Serial.println("[APP] creditos");
      }
      break;
    }

    case APP_GAME:
      current->tick(now);
      if (current->exitRequested()) goMenu();
      break;

    case APP_CREDITS:
      if (Credits::update()) goMenu();
      break;
  }
}

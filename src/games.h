// games.h - Fábricas de los juegos (cada juego vive en su propio archivo)
#pragma once
#include "game.h"

Game* getSnake();
Game* getPong();
Game* getBreakout();

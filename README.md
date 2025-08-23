# python_SE

## Info

Piero Mariotto, Department of Information Engineering

## Tasks

1. Load pokemons, moves and type effectiveness dabases from JSON files
2. Handle *Type effectiveness* in the `useMove()` method
3. Develop a random game mode
4. Plot the results (cumulative victories, number of turns distribution, resudual hps distribution, barplots of starter pokemons winrates and residual hps against each unique wild pokemon)

## Description

The script can be executed by running the `main.py` file, a venv environment `pykemon` is provided for conveniance. The `main.py` script will run a series of random games (500 games, 200 random battles each) with each of the three starter pokemons (Bulbasaur, Charmander and Squirtle) and plot the results in a series of graphs. At the start of each random game the starter pokemon learns two moves, randomly selected from the moves from the moves of its own type (plus normal type moves). Then a series of random battles against wild pokemons is fought until the number of battles is reached. Each move is selected randomly during the battle. The game engine is implemented in the `game_engine.py` file, while the `basics.py` file contains the implementation of the `Pokemon` and `Move` classes. The `utils.py` file contains utility functions to load the databases from JSON files.
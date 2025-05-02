# python_SE

## Info

Piero Mariotto, Department of Information Engineering

## Asignment 3

### Tasks

1. Create the character (similar to the Assignment 1)
2. Manage the Story (explore, go to Pokemon Center, etc.)
3. Manage a full Battle with a wild Pokemon
4. Implement a Main() for testing

### Description

The scipt can be executed by running the `main.py` file, a venv environment `pykemon` is provided for conveniance (the scripts uses the `yaml` modeule to load some stats form files, the `ascii_magic` module to print the logo, and the `networkx` library). The scripts implements a FSM (Finite State Machine) to manage the story and the battle. In addition it is implemented a save and load system to save the game state. When launching the `main.py` file the player can choose to start a new game (initialize the Pokemon Trainer, etc...) or to load a saved game (the saves are stored in the `saves` folder as `pickle` files). The game is divided in two main parts: the story and the battle. In the story the player can explore the world, go to the Pokemon Center, etc... In the battle the player can choose the action (attack, use an item, etc...) and the moves. The FSM uses some `yaml` files to load the databases about the pokemons, moves and items available.
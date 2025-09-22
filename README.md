# python_SE

## Info

Piero Mariotto, Department of Information Engineering

## Tasks

1. Add a recommender system (prof. Oak)
2. Add optional features

## Description

The program can be executed by running the `main.py` file, a venv environment `pykemon` is provided for conveniance. The `main.py` script will start the game, when starting the palyer can load a previous game or start a new one. A recommender system is implemented in the `playability.py` file, based on a random forest classifier trained on data generated with the random game engine developend in assignment 4.  
As additional features:  

- Opponent trainers: added the possibility to encounter opponent trainers when exploring, that can be battled to earn money and gain experience.
- Added experience gain mechanism for pokemons, that can level up.
- Added gyms, that can be challenged to earn money and badges.
- Locations: locations are implemented as a graph, the player can move between locations following the routes defined in the graph. The locations are stored in the `locations.json` file and each locations has a level range (for the wild pokemons that can be found there) and a money range (after winning a match against another Trainer) and if it has a gym (with the gym characteristics).
- Added the possibilty for player to save and load the game.

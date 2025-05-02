# python_SE

## Asignment 1

## Info

Piero Mariotto, Department of Information Engineering

## Tasks

1. Create the main classes (Pokemon Trainer, Pokemon Character)
2. Manage the combat (implement the useMove() method)
3. Implement a Main() to:

  - Ask the user to create his Pokemon Trainer;
  - Instantiate some Pokemon Characters;
  - Collaudate the combat functionality.

## Description

The scipt can be executed by running the `main.py` file, a venv environment `pykemon` is provided for conveniance (the scripts uses the `yaml` modeule to load some stats form files and the `ascii_magic` module to print the logo). The script implements the creation of a Pokemon Trainer (asks the name) and then allows to add the starter pookemon (chosing between: Turtwig, Chimchar and Piplup). After the starter pokemon is chosen the plyer enters a battle with a wild pokemon. The combat will be managed by the useMove() method, which will calculate the damage done by the move and update the health of the Pokemon Characters involved in the combat.  
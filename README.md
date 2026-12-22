# Pykemon

**Author:** Piero Mariotto, Department of Information Engineering

A terminal-based Pokémon RPG built in Python as a state machine (`GameEngine`), featuring graph-based travel, turn-based battles, gyms, save/load support, and an ML-powered battle advisor (Prof. Oak).

## How to Play

1. **Install dependencies** (if needed):
   ```bash
   pip install networkx ascii_magic numpy scikit-learn pyyaml
   ```
2. **Start the game** from the project root:
   ```bash
   python main.py
   ```
3. **New or Saved Game**: Choose whether to load a previous save from `saves/` or start a new adventure by entering your name and picking a starter (**Bulbasaur**, **Charmander**, or **Squirtle**). You begin in **Pallet Town** with `$1000`, `10` Pokéballs, and `3` Potions.
4. **Controls**: Follow the terminal prompts by typing the corresponding option number (or `y`/`n`).
5. **Save & Exit**: Select **Exit the game** from the city menu to save your progress to `saves/<name>.pkl`.

## How the Game Works

- **World & Exploration**: Cities are connected as a graph (defined in `locations.json`), each with its own wild Pokémon level range, trainer money rewards, and optional Gym. Traveling to a neighboring city triggers exploration encounters—either wild Pokémon or rival trainers—until you arrive.
- **Turn-Based Battles**: On each turn you can **Use a move**, **Use an item** (catch wild Pokémon or heal), **Change Pokémon**, or **Run**. Damage accounts for stats, move power, STAB, type effectiveness, and critical hits. Defeating opponents awards EXP (level-up at 100 EXP) and money (against trainers). If all your Pokémon faint, you are returned to the Pokémon Centre.
- **Prof. Oak Recommender**: Before exploration battles, a Random Forest classifier (`playability.py`) compares your party's types and stats against the opponent and recommends which Pokémon to use—or whether to run.
- **City Actions**:
  - **Pokémon Centre**: Fully restore HP/PP, inspect stats/moves, and swap Pokémon between your party (max 6) and storage.
  - **Pokémon Store**: Spend money on Pokéballs and healing items.
  - **Pokémon Gym**: Challenge the gym's trainers and Gym Leader to win prize money and collect all 8 badges.
  - **Show Profile**: View your money, badges, party status, and inventory.

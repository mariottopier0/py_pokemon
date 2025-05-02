import os
import time
import random
import networkx as nx
from utils import load_dbs
from plots import plot_random_mode
from game_engine import GameEngineRandom

pokemons_db, moves_db, items_db, effects_db = load_dbs()

def main() :
    N_games = 500
    N_battles = 200
    results = {1 : {"wild_pokemons": [], "victory" : [], "losses": [], "n_turns" : [], "hps": []},
               4 : {"wild_pokemons": [], "victory" : [], "losses": [], "n_turns" : [], "hps": []},
               7 : {"wild_pokemons": [], "victory" : [], "losses": [], "n_turns" : [], "hps": []}}
    for starter_id in [1, 4, 7] :
        print(f"Starting game with starter id: {starter_id}")
        for i in range(N_games) :
            game_engine = GameEngineRandom(N_battles=N_battles)
            while game_engine.state not in game_engine.get_final_states() :
                if game_engine.state.name == "start" :
                    game_engine.eval_current(starter_id=starter_id)
                else : 
                    game_engine.eval_current()
                game_engine.state = game_engine.update()
            results[starter_id]["wild_pokemons"].append(game_engine.wild_pokemons)
            results[starter_id]["victory"] += game_engine.victories
            results[starter_id]["losses"] += game_engine.losses
            results[starter_id]["n_turns"].append(game_engine.n_turns)
            results[starter_id]["hps"].append(game_engine.hps)
    
    plot_random_mode(results, N_games=N_games, N_battles=N_battles)
    print("Random game mode finished!")

if __name__ == "__main__" :
    main()
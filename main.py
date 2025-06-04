import os
import time
import random
import networkx as nx
import numpy as np
from utils import load_dbs
from plots import plot_cum_victories, plot_turns_and_hps, plot_wild_pokemons_stats
from game_engine import GameEngineRandom

pokemons_db, moves_db, items_db, effects_db = load_dbs()

def main() :
    N_games = 500       # number of games for each starter pokemon
    N_battles = 200     # number of battles in each game
    starter_pokemons = {1: "Bulbasaur", 4: "Charmander", 7: "Squirtle"}
    results = {starter_id : {"wild_pokemons": np.zeros(shape=(N_games, N_battles)), "victories" : np.zeros(shape=(N_games, N_battles)),
                             "losses": np.zeros(shape=(N_games, N_battles)), "n_turns" : np.zeros(shape=(N_games, N_battles)),
                             "hps": np.zeros(shape=(N_games, N_battles))} for starter_id in starter_pokemons}
    
    for starter_id, starter_name in starter_pokemons.items() :
        print(f"Starting random games with starter pokemon: {starter_name}")
        for i in range(N_games) :
            game_engine = GameEngineRandom(N_battles=N_battles)
            while game_engine.state not in game_engine.get_final_states() :
                if game_engine.state.name == "start" :
                    game_engine.eval_current(starter_id=starter_id)
                else : 
                    game_engine.eval_current()
                game_engine.state = game_engine.update()
            results[starter_id]["wild_pokemons"][i, :] = game_engine.wild_pokemons
            results[starter_id]["victories"][i, :] = game_engine.victories
            results[starter_id]["losses"][i, :] = game_engine.losses
            results[starter_id]["n_turns"][i, :] = game_engine.n_turns
            results[starter_id]["hps"][i, :] = game_engine.hps

    print("Random game mode finished collecting results, now plotting...")
    plot_cum_victories(results, N_games=N_games, N_battles=N_battles)
    plot_turns_and_hps(results, N_games=N_games, N_battles=N_battles)
    plot_wild_pokemons_stats(results, N_games=N_games, N_battles=N_battles)
    print("Plotting finished, results saved in ./plots directory.")

if __name__ == "__main__" :
    main()
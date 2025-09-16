import os
import time
import random
import networkx as nx
import numpy as np
from utils import load_dbs
from plots import plot_avg_hp_reduction, plot_pie_moves, plot_pie_pokemon_types, plot_damage, plot_victories_by_level_type
from game_engine import GameEngineRandom

pokemons_db, moves_db, items_db, effects_db = load_dbs()

def main() :
    N_games = 2000      # number of games for each starter pokemon
    N_battles = 700     # number of battles in each game
    results = {'starter' : np.zeros(shape=(N_games, )),
               'starter_act_stats' : [None for i in range(N_games)],
               'starter_type' : [None for i in range(N_games)],
               'wild_pokemons' : np.zeros(shape=(N_games, N_battles)),
               'wild_act_stats' : [None for i in range(N_games)],
               'wild_types' : [None for i in range(N_games)],
               'outcome' : np.zeros(shape=(N_games, N_battles))}
    data_fit = np.zeros(shape=(N_games*N_battles, 12), dtype=object)
    target = np.zeros(shape=(N_games*N_battles, ))
    
    for i in range(N_games) :
        game_engine = GameEngineRandom(N_battles=N_battles)
        while game_engine.state not in game_engine.get_final_states() :
            game_engine.eval_current()
            game_engine.state = game_engine.update()
        
        # Store starter features
        data_fit[i*N_battles:(i+1)*N_battles, 0] = [game_engine.trainer.pokemon_party[0].types] * N_battles
        data_fit[i*N_battles:(i+1)*N_battles, 1] = game_engine.trainer.pokemon_party[0].acting_stats['hp']
        data_fit[i*N_battles:(i+1)*N_battles, 2] = game_engine.trainer.pokemon_party[0].acting_stats['attack']
        data_fit[i*N_battles:(i+1)*N_battles, 3] = game_engine.trainer.pokemon_party[0].acting_stats['defense']
        data_fit[i*N_battles:(i+1)*N_battles, 4] = game_engine.trainer.pokemon_party[0].acting_stats['special']
        data_fit[i*N_battles:(i+1)*N_battles, 5] = game_engine.trainer.pokemon_party[0].acting_stats['speed']
        # Store wild pokemon features
        data_fit[i*N_battles:(i+1)*N_battles, 6] = game_engine.wild_types
        for j in range(N_battles) :
            wild_act_stats = game_engine.wild_act_stats[j]
            data_fit[i*N_battles:i*N_battles + j, 7] = wild_act_stats['hp']
            data_fit[i*N_battles:i*N_battles + j, 8] = wild_act_stats['attack']
            data_fit[i*N_battles:i*N_battles + j, 9] = wild_act_stats['defense']
            data_fit[i*N_battles:i*N_battles + j, 10] = wild_act_stats['special']
            data_fit[i*N_battles:i*N_battles + j, 11] = wild_act_stats['speed']
        # Store target
        target[i*N_battles:(i+1)*N_battles] = game_engine.outcome
        
    np.save("data_fit.npy", data_fit)
    np.save("target.npy", target)

if __name__ == "__main__" :
    main()
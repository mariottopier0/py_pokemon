import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
import pandas as pd
import os
import warnings

from utils import load_dbs

warnings.filterwarnings("ignore", category=UserWarning)
pokemons_db, moves_db, items_db, effects_db = load_dbs()
starter_pokemons = {1: "Bulbasaur", 4: "Charmander", 7: "Squirtle"}

def plot_avg_hp_reduction(results:dict, N_games:int, N_battles:int) :
    colors = {1: "green", 4: "orange", 7: "blue"}
    if not os.path.exists("plots") :
        os.makedirs("plots")

    fig, axs = plt.subplots(nrows=len(starter_pokemons), ncols=1, figsize=(15, 15))
    for s, starter_id in enumerate(results) :
        df = {"hps": [], "turn": []}
        for i in range(N_games) :
            for j in range(N_battles) :
                for t in range(len(results[starter_id]["turns_hps"][i][j])) :
                    hp_reduction = results[starter_id]["turns_hps"][i][j][0] - results[starter_id]["turns_hps"][i][j][t]
                    df["hps"].append(1 - hp_reduction)
                    df["turn"].append(t + 1)
        df = pd.DataFrame(df)
        sns.lineplot(data=df, x="turn", y="hps", estimator="mean", errorbar="sd", color=colors[starter_id], ax=axs[s])
        axs[s].set_title(f"{starter_pokemons[starter_id]}")
        axs[s].set_xlabel("Turn")
        axs[s].set_ylabel("Average HPs (%)")
    fig.suptitle(f"Average HP over {N_games} games")
    plt.tight_layout()
    plt.savefig(os.path.join("plots", "avg_hp_reduction.png"))
    plt.close()


def plot_pie_moves(results:dict, N_games:int, N_battles:int) :
    if not os.path.exists("plots") :
        os.makedirs("plots")

    for i, starter_id in enumerate(results) :
        fig, axs = plt.subplots(nrows=1, ncols=2, figsize=(20, 10))
        flat_moves = [move for game_moves in results[starter_id]["turns_move"] for battle_moves in game_moves for move in battle_moves]
        flat_damage = [dmg for game_dmg in results[starter_id]["turns_damage"] for battle_dmg in game_dmg for dmg in battle_dmg]
        df = pd.DataFrame({"moves": flat_moves, "damage": flat_damage})

        move_counts = df['moves'].value_counts()
        move_damage = df.groupby("moves")["damage"].sum()
        # Sort both series by move_counts index order
        move_order = move_counts.index
        move_damage = move_damage.loc[move_order]
        move_damage = move_damage / move_damage.sum()

        axs[0].pie(move_counts.values, labels=move_counts.index, autopct='%1.0f%%', pctdistance=0.85)
        axs[0].set_title('Move usage frequency')
        axs[1].pie(move_damage.values, labels=move_damage.index, autopct='%1.0f%%', pctdistance=0.85)
        axs[1].set_title('Total damage by move')

        fig.suptitle(f"{starter_pokemons[starter_id]}", fontsize=16, fontweight='bold')
        plt.tight_layout()
        plt.savefig(os.path.join("plots", f"pie_moves_distribution_{starter_pokemons[starter_id]}.png"))
        plt.close()

def plot_pie_pokemon_types(results:dict, N_games:int, N_battles:int) :
    if not os.path.exists("plots") :
        os.makedirs("plots")
    
    fig, axs = plt.subplots(nrows=1, ncols=len(starter_pokemons)+1, figsize=(40, 11))
    for s, starter_id in enumerate(results) :
        flat_types = []
        for i in range(N_games) :
            for j in range(N_battles) :
                flat_types.extend(pokemons_db[results[starter_id]["wild_pokemons"][i, j]]["types"])
        type_count = pd.Series(flat_types).value_counts()
        axs[s].pie(type_count.values, labels=type_count.index, autopct='%1.1f%%', pctdistance=0.85)
        axs[s].set_xlabel(f"{starter_pokemons[starter_id]}")

    flat_types_db = []
    for pokemon in pokemons_db.values() :
        flat_types_db.extend(pokemon["types"])
    db_type_count = pd.Series(flat_types_db).value_counts()
    axs[3].pie(db_type_count.values, labels=db_type_count.index, autopct='%1.1f%%', pctdistance=0.85)
    axs[3].set_xlabel("Pokemon DB")

    fig.suptitle(f"Pokemon types distribution over {N_games} games")
    plt.tight_layout()
    plt.savefig(os.path.join("plots", "pie_pokemon_types_distribution.png"))
    plt.close()

def plot_damage(results:dict, N_games:int, N_battles:int) :
    colors = {1: "green", 4: "orange", 7: "blue"}
    if not os.path.exists("plots") :
        os.makedirs("plots")
    
    fig, axs = plt.subplots(nrows=1, ncols=len(starter_pokemons), figsize=(30, 10))
    for s, starter_id in enumerate(results) :
        df = {"damage": [], "level" : []}
        for i in range(N_games) :
            for j in range(N_battles) :
                df["damage"].extend(results[starter_id]["turns_damage"][i][j])
                df["level"].extend([int(results[starter_id]["level"][i])] * len(results[starter_id]["turns_damage"][i][j]))
        df = pd.DataFrame(df)
        sns.barplot(data=df, x="level", y="damage", estimator="mean", errorbar="sd", color=colors[starter_id], ax=axs[s])
        axs[s].set_title(f"{starter_pokemons[starter_id]}")
        axs[s].set_xlabel("Level")
        axs[s].set_ylabel("Average damage")

    fig.suptitle(f"Average damage over {N_games} games")
    plt.tight_layout()
    plt.savefig(os.path.join("plots", "avg_damage.png"))
    plt.close()

def plot_victories_by_level_type(results:dict, N_games:int, N_battles:int) :
    if not os.path.exists("plots") :
        os.makedirs("plots")
    
    fig, axs = plt.subplots(nrows=len(starter_pokemons), ncols=2, figsize=(20, 30))
    for s, starter_id in enumerate(results) :
        df_level = {"level": [], "victories": []} 
        df_type = {"type": [], "victories": []}
        for i in range(N_games) :
            for j in range(N_battles) :
                df_level["level"].append(int(results[starter_id]["wild_levels"][i, j]))
                df_level["victories"].append(results[starter_id]["victories"][i, j])
                types = pokemons_db[results[starter_id]["wild_pokemons"][i, j]]["types"]
                df_type["type"].extend(types)
                df_type["victories"].extend([results[starter_id]["victories"][i, j]] * len(types))
        df_level = pd.DataFrame(df_level)
        df_type = pd.DataFrame(df_type)
        sns.barplot(data=df_level, x="level", y="victories", hue="level", estimator="mean", errorbar="sd", legend=False, ax=axs[s, 0])
        sns.barplot(data=df_type, x="type", y="victories", hue="type", estimator="mean", errorbar="sd", legend=False, ax=axs[s, 1])
        axs[s, 0].set_title(f"{starter_pokemons[starter_id]} - Victories by level")
        axs[s, 0].set_xlabel("Wild pokemon level")
        axs[s, 0].set_ylabel("# Victories")
        axs[s, 1].set_title(f"{starter_pokemons[starter_id]} - Victories by type")
        axs[s, 1].set_xlabel("Wild pokemon type")

    fig.suptitle(f"Average victories by level and type over {N_games} games", y=1, fontsize=16, fontweight='bold')
    plt.tight_layout()
    plt.savefig(os.path.join("plots", "victories_by_level_type.png"))
    plt.close()
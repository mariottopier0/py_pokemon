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

def plot_avg_hp_reduction_old(results:dict, N_games:int, N_battles:int) :
    if not os.path.exists("plots") :
        os.makedirs("plots")

    df = {"avg_hp_reduction": [0] * (N_games * N_battles * len(starter_pokemons)), "starter": [""] * (N_games * N_battles * len(starter_pokemons))}
    for s, starter_id in enumerate(results) :
        for i in range(N_games) :
            for j in range(N_battles) :
                if len(results[starter_id]["turns_hps"][i][j]) == 1 :
                    df["avg_hp_reduction"][s*N_games*N_battles+i*N_battles+j] = 0
                else :
                    df["avg_hp_reduction"][s*N_games*N_battles+i*N_battles+j] = (results[starter_id]["turns_hps"][i][j][0] - results[starter_id]["turns_hps"][i][j][-1])
                df["starter"][s*N_games*N_battles+i*N_battles+j] = starter_pokemons[starter_id]

    df = pd.DataFrame(df)
    sns.barplot(data=df, x="starter", y="avg_hp_reduction", hue="starter", estimator="mean", errorbar="sd")
    plt.title(f"Average HP reduction over {N_games} games")
    plt.xlabel("Starter Pokemon")
    plt.ylabel("Average HP reduction (%)")
    plt.savefig(os.path.join("plots", "avg_hp_reduction_bar.png"))
    plt.close()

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

    fig, axs = plt.subplots(nrows=1, ncols=len(starter_pokemons), figsize=(30, 10))
    for i, starter_id in enumerate(results) :
        flat_moves = [move for game_moves in results[starter_id]["turns_move"] for battle_moves in game_moves for move in battle_moves]
        move_counts = pd.Series(flat_moves).value_counts()
        
        axs[i].pie(move_counts.values, labels=move_counts.index, autopct='%1.0f%%', pctdistance=0.85)
        axs[i].set_xlabel(f"{starter_pokemons[starter_id]}")

    fig.suptitle(f"Moves distribution over {N_games} games")
    plt.tight_layout()
    plt.savefig(os.path.join("plots", "pie_moves_distribution.png"))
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
        axs[s, 0].set_xlabel("Level")
        axs[s, 0].set_ylabel("# Victories")
        axs[s, 1].set_title(f"{starter_pokemons[starter_id]} - Victories by type")
        axs[s, 1].set_xlabel("Type")

    fig.suptitle(f"Average victories by level and type over {N_games} games", y=1)
    plt.tight_layout()
    plt.savefig(os.path.join("plots", "victories_by_level_type.png"))
    plt.close()

def plot_cum_victories(results:dict, N_games:int, N_battles:int) :
    if not os.path.exists("plots") :
        os.makedirs("plots")
    
    df = {"cumulative_victories": [], "starter": [], "n_battles": []}
    for starter_id in results :
        cum_victories = np.mean(np.cumsum(results[starter_id]["victories"], axis=1), axis=0)
        df["cumulative_victories"].extend(cum_victories)
        df["starter"].extend([starter_pokemons[starter_id]] * N_battles)
        df["n_battles"].extend(np.arange(1, N_battles + 1))

    sns.lineplot(data=df, x="n_battles", y="cumulative_victories", hue="starter")
    plt.ylim((0, N_battles))
    plt.title(f"Number of average victories over {N_games} games")
    plt.xlabel("Number of battles")
    plt.ylabel("Cumulative victories")
    plt.legend(title="Starter Pokemon")
    plt.savefig(os.path.join("plots", "cumulative_victories.png"))
    plt.close()

def plot_turns_and_hps(results:dict, N_games:int, N_battles:int) :
    if not os.path.exists("plots") :
        os.makedirs("plots")

    df = {"starter" : [], "n_turns" : [], "final_hps" : []}
    for starter_id in results :
        df["starter"].extend([starter_pokemons[starter_id]] * N_games * N_battles)
        df["n_turns"].extend(results[starter_id]["n_turns"].flatten())
        df["final_hps"].extend(results[starter_id]["final_hps"].flatten())

    sns.boxplot(data=df, x="starter", y="n_turns", hue="starter")
    plt.title(f"Battle turns distribution over {N_games} games")
    plt.xlabel("Starter Pokemon")
    plt.ylabel("Number of turns")
    plt.savefig(os.path.join("plots", "n_turns_distribution.png"))
    plt.close()

    sns.boxplot(data=df, x="starter", y="final_hps", hue="starter")
    plt.title(f"Residual HP distribution over {N_games} games")
    plt.xlabel("Starter Pokemon")
    plt.ylabel("Residual HP (%)")
    plt.savefig(os.path.join("plots", "hps_distribution.png"))
    plt.close()

def plot_wild_pokemons_stats(results:dict, N_games:int, N_battles:int) :
    if not os.path.exists("plots") :
        os.makedirs("plots")
    
    for starter_id in results :
        fig, axs = plt.subplots(nrows=2, ncols=1, figsize=(22, 14))
        df = {"wild_pokemon" : [], "percent_victories" : [], "mean_hps" : [], "sd_hps" : [], "label" : []}
        unique_wild_pokemons = np.unique(results[starter_id]["wild_pokemons"])
        total_median_turns = np.median(results[starter_id]["n_turns"], axis=None)
        for wild_pokemon in unique_wild_pokemons :
            wild_pokemon_mask = results[starter_id]["wild_pokemons"] == wild_pokemon
            win_rate = np.mean(results[starter_id]["victories"][wild_pokemon_mask]) * 100
            mean_hps = np.mean(results[starter_id]["final_hps"][wild_pokemon_mask])
            sd_hps = np.std(results[starter_id]["final_hps"][wild_pokemon_mask])
            mean_turns = np.mean(results[starter_id]["n_turns"][wild_pokemon_mask])
            if win_rate > 70 and mean_hps > .7 :
                label = "Novice user"
            elif win_rate > 50 and mean_turns > total_median_turns :
                label = "Skilled user"
            else :
                label = "None"
            df["wild_pokemon"].append(pokemons_db[wild_pokemon]["name"])
            df["label"].append(label)
            df["percent_victories"].append(win_rate)
            df["mean_hps"].append(mean_hps)
            df["sd_hps"].append(sd_hps)
        df = pd.DataFrame(df)
        df.sort_values(by="percent_victories", ascending=False, inplace=True)
        sns.barplot(data=df, x="wild_pokemon", y="percent_victories", hue="label", ax=axs[0])
        axs[0].set_title(f"{starter_pokemons[starter_id]} win rate against wild pokemons over {N_games} games")
        axs[0].set_xlabel(None)
        axs[0].set_ylabel("Win rate (%)")
        axs[0].set_xticklabels(df["wild_pokemon"], rotation=60, fontsize=8, ha='right')

        axs[1].bar(x=df['wild_pokemon'], height=df['mean_hps'], yerr=df['sd_hps'], color='skyblue', edgecolor='black')
        axs[1].set_title(f"{starter_pokemons[starter_id]} mean residual HP against wild pokemons over {N_games} games")
        axs[1].set_xlabel(None)
        axs[1].set_ylabel("Mean residual HP")
        axs[1].set_xlim((-.5, len(df) - .5))
        axs[1].set_xticklabels(df["wild_pokemon"], rotation=60, fontsize=8, ha='right')

        plt.tight_layout()
        plt.savefig(os.path.join("plots", f"wild_pokemons_stats_{starter_pokemons[starter_id]}.png"))
        plt.close()

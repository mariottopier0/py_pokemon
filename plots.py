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

    df = {"starter" : [], "n_turns" : [], "hps" : []}
    for starter_id in results :
        df["starter"].extend([starter_pokemons[starter_id]] * N_games * N_battles)
        df["n_turns"].extend(results[starter_id]["n_turns"].flatten())
        df["hps"].extend(results[starter_id]["hps"].flatten())

    sns.boxplot(data=df, x="starter", y="n_turns", hue="starter")
    plt.title(f"Battle turns distribution over {N_games} games")
    plt.xlabel("Starter Pokemon")
    plt.ylabel("Number of turns")
    plt.savefig(os.path.join("plots", "n_turns_distribution.png"))
    plt.close()

    sns.boxplot(data=df, x="starter", y="hps", hue="starter")
    plt.title(f"Residual HP distribution over {N_games} games")
    plt.xlabel("Starter Pokemon")
    plt.ylabel("Residual HP")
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
            mean_hps = np.mean(results[starter_id]["hps"][wild_pokemon_mask])
            sd_hps = np.std(results[starter_id]["hps"][wild_pokemon_mask])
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

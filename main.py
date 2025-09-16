import os
import time
import random
from ascii_magic import AsciiArt
from utils import load_dbs
from game_engine import GameEngine
import networkx as nx

pokemons_db, moves_db, effects_db, locations_db, items_db = load_dbs()

def main() :
    pokeom_logo = AsciiArt.from_image("pykemon_logo.jpg")
    pokeom_logo.to_terminal()

    if os.path.exists("saves") == False :
        saved_games = []
    else :
        saved_games = os.listdir("saves")
    if len(saved_games) > 0 :
        print("\nThere are saved games available. Do you want to load saved game? [y/n]")
        load_game = input("")
        while load_game.lower() not in ["y", "n"] :
            load_game = input("Please type 'y' or 'n': ")
        if load_game.lower() == "y" :
            print("\nWhich game do you want to load?")
            for i, game in enumerate(saved_games) :
                print(f"{i+1} - {game}")
            game_choice = input("Type the number of the game you want to load: ")
            while not game_choice.isdigit() or int(game_choice) < 1 or int(game_choice) > len(saved_games) :
                game_choice = input("Please type a valid number: ")
            game_engine = GameEngine(from_file=True, filename=saved_games[int(game_choice)-1])
        else :
            game_engine = GameEngine()
    else :
        game_engine = GameEngine()

    while game_engine.state != game_engine.get_final_states() :
        game_engine.eval_current()
        game_engine.state = game_engine.update()

if __name__ == "__main__" :
    main()
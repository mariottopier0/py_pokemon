import os
import sys
import time
import yaml
import pickle
import random
import networkx as nx
from utils import COLORS, load_dbs
from ascii_magic import AsciiArt
from basics import PokemonTrainer, DomesticPokemon,  WildPokemon, Move

pokemons_db, moves_db, items_db, effects_db = load_dbs()
colors = COLORS()

class State:
    def __init__(self, name=None) :
        self.name = name
    
    def __eq__(self, other) :
        if isinstance(other, State) :
            return self.name == other.name
        if isinstance(other, str) :
            return self.name == other
        return False

    def __str__(self) :
        return self.name

    def __repr__(self) :
        return f"State({repr(self.name)})"  

    def __hash__(self) :
        return hash(self.name) if self.name is not None else 0

    def run(self, *args, **kargs) :
        pass

    def update(self, *args, **kargs) :
        pass

    def check_input_type(self, type:str, prompt:str) :
        response = None
        if type == "int" :
            while isinstance(response, int) == False :
                try :
                    response = int(input(prompt))
                except ValueError :
                    response = int(input(f"[Invalid input] - {prompt}"))
        elif type == "str" :
            while isinstance(response, str) == False :
                try :
                    response = input(prompt)
                except ValueError :
                    response = input(f"[Invalid input] - {prompt}")
        elif type == "float" :
            while isinstance(response, float) == False :
                try :
                    response = float(input(prompt))
                except ValueError :
                    response = float(input(f"[Invalid input] - {prompt}"))
        elif type == "bool" :
            while isinstance(response, bool) == False :
                try :
                    response = bool(input(prompt))
                except ValueError :
                    response = bool(input(f"[Invalid input] - {prompt}"))
        else :
            pass

        return response

    def user_input(self, type:str, prompt:str, response_range:list=None) :
        response = self.check_input_type(type, prompt)
        if response_range :
            while response not in response_range :
                print(f"[Invalid input] - Not a valid option")
                response = self.check_input_type(type, prompt)
        else :
            pass

        return response

class Start(State) :
    def run(self, *args, **kargs) :
        GameEngine.trainer = PokemonTrainer()

    def update(self, *args, **kargs) :
        return story

class Story(State) :
    def __init__(self, name=None) :
        super().__init__(name)
    
    def run(self, *args, **kargs) :
        pass
                
    def update(self, *args, **kargs) :
        if GameEngine.n_battles == 100 :
            return exit_game
        else :
            return explore
    
class Explore(State) :
    def run(self, *args, **kargs) :
        pass

    def update(self, *args, **kargs) :
        return battle
        
class Battle(State) :
    def __init__(self, name=None) :
        super().__init__(name)

    def run(self, *args, **kargs) :
        GameEngine.n_battles += 1
        random_pokemon_id = random.choice(list(pokemons_db.keys()))
        wild_pokemon = WildPokemon(random_pokemon_id)
        print(f"\n{colors.YELLOW}A wild Pokemon Appeared!{colors.RESET}", wild_pokemon.get_stats_short())

        pokemon_battle = GameEngine.trainer.pokemon_party[0]
        battle = True
        while battle:
            selected_move = random.choice(pokemon_battle.moves)
            pokemon_battle.use_move(selected_move, wild_pokemon)
            wild_pokemon.use_move(random.choice(wild_pokemon.moves), pokemon_battle)
            if wild_pokemon.hp < 0  or pokemon_battle.hp < 0 :
                battle = False

    def update(self, *args, **kargs) :
        return pokemon_centre
    
class PokemonStore(State) :
    def run(self, *args, **kargs) :
        options = ["Buy items", "Exit"]
        print("\nWelcome to the Pokemon Store!")
        print("What would you like to do?")
        for i, option in enumerate(options) :
            print(i+1, ":", option)
        choice_option = super().user_input("int", "What would you like to do? [type the number] ", range(1, len(options)+1))
        if choice_option == 1 :
            print(f"Available items: [you have {GameEngine.trainer.money}$]")
            for i, (item, price) in enumerate(items_db.items()) :
                print(i+1, ":", item, "[cost", price, "$]")
            choice_item = super().user_input("int", "Which item would you like to buy? [type the number] ", range(1, len(items_db)+1))
            for i, item in enumerate(items_db) :
                if i+1 == choice_item :
                    choice_item = item
                    break
            quantity = super().user_input("int", "How many would you like to buy? ")
            cost = items_db[choice_item] * quantity
            if GameEngine.trainer.money < cost :
                print(f"\t{colors.RED}You don't have enough money!{colors.RESET}")
            else :
                GameEngine.trainer.money -= cost
                if choice_item not in GameEngine.trainer.inventory :
                    GameEngine.trainer.inventory[choice_item] = 0
                GameEngine.trainer.inventory[choice_item] += quantity
                print("You bought", quantity, choice_item, "for", cost, "$")
        else :
            print("Thank you for visiting the Pokemon Store!")

    def update(self, *args, **kargs) :
        return story
    
class PokemonCentre(State) :
    def run(self, *args, **kargs) :
        options = ["Heal your Pokemon", "Manage your Pokemon", "Exit"]
        print("\nWelcome to the Pokemon Centre!")
        print("What would you like to do?")
        for i, option in enumerate(options) :
            print(i+1, ":", option)
        choice_option = super().user_input("int", "What would you like to do? [type the number] ", range(1, len(options)+1))
        if choice_option == 1 :
            for pokemon in GameEngine.trainer.pokemon_party :
                pokemon.hp = pokemon.base_stats['hp']
            print(f"\t{colors.GREEN}All your Pokemons have been healed!{colors.RESET}")
        elif choice_option == 2 :
            print("\nHere are your pokemons: ")
            print("Pokemon in your party: ")
            for i, pokemon in enumerate(GameEngine.trainer.pokemon_party) :
                print(i+1, ":", pokemon)
            print("\nStored Pokemons: ")
            for i, pokemon in enumerate(GameEngine.trainer.stored_pokemon) :
                print(i+1, ":", pokemon)
            
            options = ["Retrive a Pokemon", "Store a Pokemon"]
            print("\nWhat would you like to do?")
            for i, option in enumerate(options) :
                print(i+1, ":", option)
            choice_option = super().user_input("int", "", range(1, len(options)+1))
            if choice_option == 1 :
                if len(GameEngine.trainer.stored_pokemon) == 0 :
                    print(f"\t{colors.RED}You don't have any stored Pokemon!{colors.RESET}")
                    return None
                print("\nHere are your stored Pokemons: ")
                for i, pokemon in enumerate(GameEngine.trainer.stored_pokemon) :
                    print(i+1, ":", pokemon)
                choice_pokemon_retrive = super().user_input("int", "Which Pokemon would you like to retrieve? [type the number] ", range(1, len(GameEngine.trainer.stored_pokemon)+1))
                if len(GameEngine.trainer.pokemon_party) == 6 :
                    print("\nYour party is full! You need to store a Pokemon before retrieving a new one.")
                    print("Here are the Pokemons in your party: ")
                    for i, pokemon in enumerate(GameEngine.trainer.pokemon_party) :
                        print(i+1, ":", pokemon)
                    choice_pokemon_store = super().user_input("int", "Which Pokemon would you like to store? [type the number] ", range(1, len(GameEngine.trainer.pokemon_party)+1))
                    GameEngine.trainer.stored_pokemon.append(GameEngine.trainer.pokemon_party.pop(choice_pokemon_store-1))
                GameEngine.trainer.pokemon_party.append(GameEngine.trainer.stored_pokemon.pop(choice_pokemon_retrive-1))
                print(f"\t{colors.GREEN}Pokemon retrieved!{colors.RESET}")
            else :
                print("\nHere are your Pokemons: ")
                for i, pokemon in enumerate(GameEngine.trainer.pokemon_party) :
                    print(i+1, ":", pokemon)
                choice_pokemon_store = super().user_input("int", "Which Pokemon would you like to store? [type the number] ", range(1, len(GameEngine.trainer.pokemon_party)+1))
                GameEngine.trainer.stored_pokemon.append(GameEngine.trainer.pokemon_party.pop(choice_pokemon_store-1))
                print(f"\t{colors.GREEN}Pokemon stored!{colors.RESET}")
        else :
            print("Thank you for visiting the Pokemon Centre!")

    def update(self, *args, **kargs) :
        return story

class Exit(State) :
    def run(self, *args, **kargs) :
        print("\nWould you like to save your game? [y/n]")
        choice = super().user_input("str", "", ["y", "n"])
        if choice == "y" :
            filename = super().user_input("str", "Please enter the name of the file: ")
            print("Saving the game...")
            filename = filename + ".pkl"
            with open(os.path.join("saves", filename), "wb") as f:
                pickle.dump({
                    "trainer": GameEngine.trainer,
                    "story_location": getattr(story, "location", None)
                }, f)
            print(f"{colors.GREEN}Game saved!{colors.RESET}")
            
        print("Exiting the game...")
        time.sleep(2)
    
    def update(self, *args, **kargs) :
        sys.exit(0)

start = Start("start")
story = Story("story")
explore = Explore("explore")
battle = Battle("battle")
pokemon_store = PokemonStore("pokemon_store")
pokemon_centre = PokemonCentre("pokemon_centre")
exit_game = Exit("exit")

class GameEngine :
    trainer = None

    def __init__(self, from_file:bool = False, *args, **kargs) :
        self.G = nx.MultiDiGraph()
        self.G.add_nodes_from([start, story, explore, battle, pokemon_store, pokemon_centre, exit_game])
        self.G.add_edge(start, story, fun=lambda t: time.sleep(t), dur=2)
        self.G.add_edge(story, explore, fun=lambda t: time.sleep(t), dur=2)
        self.G.add_edge(explore, story, fun=lambda t: time.sleep(t), dur=2)
        self.G.add_edge(explore, battle, fun=lambda t: time.sleep(t), dur=2)
        self.G.add_edge(battle, story, fun=lambda t: time.sleep(t), dur=2)
        self.G.add_edge(battle, pokemon_centre, fun=lambda t: time.sleep(t), dur=2)
        self.G.add_edge(story, pokemon_centre, fun=lambda t: time.sleep(t), dur=2)
        self.G.add_edge(pokemon_centre, story, fun=lambda t: time.sleep(t), dur=2)
        self.G.add_edge(story, pokemon_store, fun=lambda t: time.sleep(t), dur=2)
        self.G.add_edge(pokemon_store, story, fun=lambda t: time.sleep(t), dur=2)
        self.G.add_edge(story, exit_game, fun=lambda t: time.sleep(t), dur=2)
        self.final_states = {exit_game}

        if from_file :
            print("\tLoading saved game...")
            assert kargs.get("filename") is not None, "Please provide a filename to load the game from."
            with open(os.path.join("saves", kargs["filename"]), "rb") as f:
                data = pickle.load(f)
            GameEngine.trainer = data["trainer"]
            story.location = data["story_location"]
            self.start_state = self.set_start_state(story)
            self.state = self.start_state
            print(f"\t{colors.GREEN}Game loaded!{colors.RESET}")
        else :
            self.start_state = self.set_start_state(start)
            self.state = self.start_state

    def set_start_state(self, state):
        if state not in list(self.G.nodes):
            print("State", state, "is not present!")
            return False
        else:
            return state

    def get_final_states(self) :
        return self.final_states

    def get_transition_attributes(self, target, attr=None):
        if not attr:
            return self.G[self.state][target][0]
        else:
            return self.G[self.state][target][0][attr]

    def eval_current(self, *args, run='run', **kargs):
        method = getattr(self.state, run, None)
        if callable(method):
            method(*args, **kargs)

    def do_transition(self, target, *args, attr='fun', **kargs):
        if attr in self.G[self.state][target][0]:
            self.G[self.state][target][0][attr](*args, **kargs)
        self.state = target

    def update(self, *args, update='update', **kargs):
        if callable(getattr(self.state, update, None)):
            method = getattr(self.state, update, None)
            return method(*args, **kargs)
        else:
            print(self.state)
            print("Update rule is undefined, machine halting.")
            sys.exit(1)

if __name__ == "__main__" :
    game = GameEngine()
    print(game.G.nodes)
    game.G.add_edge("story", "explore")
    print(game.G)
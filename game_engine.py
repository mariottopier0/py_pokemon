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

pokemon_db, move_db, items_db = load_dbs()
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
        self.location = "Twinleaf Town"
        self.actions = ["Go to another city", "Go to the pokemon store",
                        "Go the the pokemon centre", "Exit the game"]
        self.choice = None
        self.locations = ["Twinleaf Town", "Sandgem Town", "Jubilife City", "Oreburgh City",
                         "Floaroma Town", "Eterna City", "Hearthome City", "Solaceon Town",
                         "Veilstone City","Pastoria City", "Celestic Town","Canalave City",
                         "Snowpoint City", "Sunyshore City", "Resort Area", "Pokémon League"]
    
    def run(self, *args, **kargs) :
        print(f"\nYou are in {self.location}\n")
        print("These are your options: ")
        for i, action in enumerate(self.actions) :
            print(i+1, ":", action)
        choice_action = super().user_input("int", "What would you like to do? [type the number] ", range(1, len(self.actions)+1))
        if choice_action == 1 :
            possible_locations = [location for location in self.locations if location != self.location]
            print("\nWhere would you like to go?")
            for i, location in enumerate(possible_locations) :
                print(i+1, ":", location)
            choice_location = super().user_input("int", "What location would you like to go to? [type the number] ", range(1, len(possible_locations)+1))
            self.location = possible_locations[choice_location-1]
            self.choice = explore
        elif choice_action == 2 :
            self.choice = pokemon_store
        elif choice_action == 3 :
            self.choice = pokemon_centre
        else :
            self.choice = exit_game
                
    def update(self, *args, **kargs) :
        return self.choice
    
class Explore(State) :
    def run(self, *args, **kargs) :
        print(f"\tExploring the area...")
        time.sleep(1.5)

    def update(self, *args, **kargs) :
        prob = random.random()
        if prob < 0.75 :
            return battle
        else :
            print(f"\tYou arrived in {story.location}")
            return story
        
class Battle(State) :
    def __init__(self, name=None) :
        super().__init__(name)
        self.outcome = None

    def run(self, *args, **kargs) :
        random_pokemon_id = random.choice([10, 13, 20])
        wild_pokemon = WildPokemon(random_pokemon_id)
        print(f"\n{colors.YELLOW}A wild Pokemon Appeared!{colors.RESET}", wild_pokemon.get_stats_short())

        # Choose the pokemon
        if len(GameEngine.trainer.pokemon_party) == 1:
            pokemon_battle = GameEngine.trainer.pokemon_party[0]
        else :
            print("Available Pokemons: ")
            for i, pokemon in enumerate(GameEngine.trainer.pokemon_party) :
                print(i+1, ":", pokemon)
            choice_pokemon = super().user_input("int", "Which Pokemon would you like to use? [type the number] ", range(1, len(GameEngine.trainer.pokemon_party)+1))
            pokemon_battle = GameEngine.trainer.pokemon_party[choice_pokemon-1]
        print("\n====== BATTLE STARTS ====== ")

        battle = True
        while battle:
            print(f"{pokemon_battle.get_name_battle()} HPs: {colors.YELLOW}{pokemon_battle.hp}{colors.RESET}")
            print(f"{wild_pokemon.get_name_battle()} HP: {colors.YELLOW}{wild_pokemon.hp}{colors.RESET}")
            
            # Choose what to do
            options = ["Use a move", "Use an item", "Change pokemon", "Run"]
            print("\nWhat would you like to do?")
            for i, option in enumerate(options) :
                print(i+1, ":", option)
            choice_option =  super().user_input("int", "Choose an option [type the number] ", range(1, len(options)+1))

            # Use move
            if choice_option == 1 : 
                print("\nWhich move would you like to use? [type the number]")
                for i, move in enumerate(pokemon_battle.moves) :
                    print(i+1, ":", move)
                selected_move = super().user_input("int", "", range(1, len(pokemon_battle.moves)+1))
                selected_move = [move for i, move in enumerate(pokemon_battle.moves) if i+1 == int(selected_move)][0]
                pokemon_battle.use_move(selected_move, wild_pokemon)
                wild_pokemon.use_move(random.choice(wild_pokemon.moves), pokemon_battle)
            
            # Use item
            elif choice_option == 2 :
                print("\nAvailable items: ")
                for i, (item, quantity) in enumerate(GameEngine.trainer.inventory.items()) :
                    print(i+1, ":", item, "x", quantity)
                choice_item = super().user_input("int", "Which item would you like to use? [type the number] ", range(1, len(GameEngine.trainer.inventory)+1))
                for i, item in enumerate(GameEngine.trainer.inventory) :
                    if i+1 == choice_item :
                        choice_item = item
                        GameEngine.trainer.inventory[item] -= 1
                        if GameEngine.trainer.inventory[item] == 0 :
                            del GameEngine.trainer.inventory[item]
                        break
                if choice_item == "pokeball" :
                    catch_threshold = 1 - wild_pokemon.hp / wild_pokemon.base_stats['hp']
                    catch_prob = random.random()
                    if catch_prob < catch_threshold :
                        time.sleep(0.4)
                        print("\t...")
                        time.sleep(0.4)
                        print("\t...")
                        time.sleep(0.4)
                        print("\t...")
                        print(f"\t{colors.GREEN}You caught the wild Pokemon!{colors.RESET}")
                        new_pokemon = DomesticPokemon(wild_pokemon.pokedex_number, level=wild_pokemon.level, hp=wild_pokemon.hp)
                        GameEngine.trainer.add_pokemon(new_pokemon)
                        self.outcome = story
                        battle = False
                    else :
                        time.sleep(0.4)
                        print("\t...")
                        time.sleep(0.4)
                        print(f"\t{colors.RED}The {wild_pokemon} escaped!{colors.RESET}")
                        GameEngine.trainer.inventory["pokeball"] -= 1
                        wild_pokemon.use_move(random.choice(wild_pokemon.moves), pokemon_battle)
                elif choice_item == "potion" :
                    print("\nWhich pokemon would you like to heal? [type the number]: ")
                    for i, pokemon in enumerate(GameEngine.trainer.pokemon_party) :
                        print(i+1, ":", pokemon)
                    choice_pokemon = super().user_input("int", "", range(1, len(GameEngine.trainer.pokemon_party)+1))
                    GameEngine.trainer.pokemon_party[choice_pokemon-1].hp = min(GameEngine.trainer.pokemon_party[choice_pokemon-1].hp + 20, GameEngine.trainer.pokemon_party[choice_pokemon-1].base_stats['hp'])
                    print(f"\t{colors.GREEN}{GameEngine.trainer.pokemon_party[choice_pokemon-1]} has been healed!{colors.RESET}")
                    wild_pokemon.use_move(random.choice(wild_pokemon.moves), pokemon_battle)
            
            # Change pokemon
            elif choice_option == 3 :
                available_pokemons = [pokemon for pokemon in GameEngine.trainer.pokemon_party if pokemon.hp > 0 and pokemon != pokemon_battle]
                if len(available_pokemons) == 0 :
                    print(f"\t{colors.RED}You don't have any available Pokemon!{colors.RESET}")
                    continue
                else :
                    print("\nChoose a new Pokemon to battle.")
                    for i, pokemon in enumerate(available_pokemons) :
                        print(i+1, ":", pokemon)
                    choice_pokemon = super().user_input("int", "Which Pokemon would you like to use? [type the number] ", range(1, len(GameEngine.trainer.pokemon_party)+1))
                    pokemon_battle = available_pokemons[choice_pokemon-1]
                    print(f"\t{pokemon_battle} has been selected!")
                    wild_pokemon.use_move(random.choice(wild_pokemon.moves), pokemon_battle)
                    
            # Try to run
            else :
                prob_run_away = random.random()
                if prob_run_away < 0.6 :
                    print(f"\t{colors.GREEN}You ran away!{colors.RESET}")
                    self.outcome = story
                    battle = False
                else :
                    print(f"\t{colors.YELLOW}Your escape failed!{colors.RESET}")
                    wild_pokemon.use_move(random.choice(wild_pokemon.moves), pokemon_battle)
            
            # Your pokemon exhausted
            if pokemon_battle.hp < 0 :
                print("Your Pokemon fainted!")
                healthy_pokemons = [pokemon for pokemon in GameEngine.trainer.pokemon_party if pokemon.base_stats['hp'] > 0]
                if len(healthy_pokemons) == 0 :
                    print("All your Pokemons are exausted! Returning to the Pokemon Center.")
                    battle = False
                    print(f"\t{colors.RED}You lost the battle!{colors.RESET}")
                    print(f"\t{colors.YELLOW}You have been returned to the Pokemon Center!{colors.RESET}")
                    self.outcome = pokemon_centre
                else :
                    print("\nChoose a new Pokemon to battle.")
                    for i, pokemon in enumerate(healthy_pokemons) :
                        print(i+1, ":", pokemon)
                    choice_pokemon = super().user_input("int", "Which Pokemon would you like to use? [type the number] ", range(1, len(healthy_pokemons)+1))
                    print(f"\t{colors.GREEN}{healthy_pokemons[choice_pokemon-1]} has been selected!{colors.RESET}")
                    pokemon_battle = healthy_pokemons[choice_pokemon-1]
            
            # Wild pokemon exhausted
            if wild_pokemon.hp < 0 :
                print(f"\n{colors.GREEN}You defeated the wild Pokemon!{colors.RESET}")
                self.outcome = story
                battle = False
            print("")
        print("====== BATTLE ENDS ======== ")

    def update(self, *args, **kargs) :
        return self.outcome
    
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
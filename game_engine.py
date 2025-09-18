import os
import sys
import time
import yaml
import pickle
import random
import networkx as nx
from utils import COLORS, load_dbs
from ascii_magic import AsciiArt

from basics import Opponent, Player, DomesticPokemon,  WildPokemon, Move, Gym, BattleManager
from playability import ProfOak

pokemons_db, moves_db, effects_db, locations_db, items_db = load_dbs()
colors = COLORS()

class State :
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

    def run(self, engine, *args, **kargs) :
        pass

    def update(self, engine, *args, **kargs) :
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
        GameEngine.trainer = Player()

    def update(self, *args, **kargs) :
        return story

class Story(State) :
    def __init__(self, name=None) :
        super().__init__(name)
        self.actions = ["Go to another city", "Go to the pokemon store",
                        "Go the the pokemon centre", "Go to the pokemon gym",
                        "Exit the game"]
        self.current_location = "Pallet Town"
        self.game_map = nx.Graph()
        locations = [ "Pallet Town", "Viridian City", "Pewter City",
                      "Cerulean City", "Vermilion City", "Lavender Town",
                      "Celadon City", "Fuchsia City", "Saffron City",
                      "Cinnabar Island", "Indigo Plateau"]
        self.game_map.add_nodes_from(locations)
        routes = [
            ("Pallet Town", "Viridian City"),
            ("Viridian City", "Pewter City"),
            ("Viridian City", "Indigo Plateau"),
            ("Pewter City", "Cerulean City"),
            ("Cerulean City", "Vermilion City"),
            ("Cerulean City", "Lavender Town"),
            ("Cerulean City", "Saffron City"),
            ("Vermilion City", "Saffron City"),
            ("Lavender Town", "Saffron City"),
            ("Lavender Town", "Fuchsia City"),
            ("Celadon City", "Saffron City"),
            ("Celadon City", "Fuchsia City"),
            ("Fuchsia City", "Cinnabar Island"),
            ("Pallet Town", "Cinnabar Island")
        ]
        self.game_map.add_edges_from(routes)

    def run(self, *args, **kargs) :
        print(f"\nYou are in {self.current_location}\n")
        print("These are your options: ")
        for i, action in enumerate(self.actions) :
            print(i+1, ":", action)
        choice_action = super().user_input("int", "What would you like to do? [type the number] ", range(1, len(self.actions)+1))

        if choice_action == 1 :
            possible_locations = list(self.game_map.neighbors(self.current_location))
            print("\nWhere would you like to go?")
            for i, location in enumerate(possible_locations) :
                print(i+1, ":", location)
            choice_location = super().user_input("int", "What location would you like to go to? [type the number] ", range(1, len(possible_locations)+1))
            self.passed_location = self.current_location
            self.current_location = possible_locations[choice_location-1]
            self.choice = explore
        elif choice_action == 2 :
            self.choice = pokemon_store
        elif choice_action == 3 :
            self.choice = pokemon_centre
        elif choice_action == 4 :
            if "gym" in locations_db[self.current_location] :
                self.choice = gym_battle
            else :
                print(f"\n{colors.RED}There is no gym in this location!{colors.RESET}")
                self.choice = self
        else :
            self.choice = exit_game
                
    def update(self, *args, **kargs) :
        return self.choice
    
class Explore(State) :
    def __init__(self, name=None) :
        super().__init__(name)
        self.idx = 0
        self.max_battles = 5
        self.probs = [.8, .75, .65, .4, .1]
        self.no_explore = False

    def run(self, *args, **kargs) :
        print(f"\nExploring the area...")
        time.sleep(1.2)

    def update(self, *args, **kargs) :
        # Let the user choose to continue exploring or go back to the story
        if self.idx > 0 :
            if self.no_explore == False :
                choice = super().user_input("str", "Do you want to keep exploring? [y/n] ", ["y", "n"])
                if choice == "n" :
                    self.no_explore = True
                    prob = random.random()
                    if self.idx < self.max_battles and prob < self.probs[self.idx] :
                        self.idx += 1
                        return battle
                    else :
                        print(f"\nYou arrived in {story.current_location}")
                        self.idx = 0
                        return story
                elif choice == "y" :
                    return battle
            else :
                prob = random.random()
                if self.idx < self.max_battles and prob < self.probs[self.idx] :
                    self.idx += 1
                    return battle
                else :
                    print(f"\tYou arrived in {story.current_location}")
                    self.idx = 0
                    return story
        else :
            self.idx += 1
            return battle
        
class Battle(State) :
    def __init__(self, name=None) :
        super().__init__(name)
        self.outcome = None

    def run(self, *args, **kargs) :
        prob = random.random()
        if prob < .65 :              # wild pokemon encounter
            available_pokemons = [pokedex_number for pokedex_number, info in pokemons_db.items() if story.passed_location in info["locations"]]
            random_pokemon_id = random.choice(available_pokemons)
            opponent_pokemon = WildPokemon(random_pokemon_id, location=story.passed_location)
            print(f"\n{colors.YELLOW}A wild Pokemon Appeared!{colors.RESET}", opponent_pokemon.get_stats_short())
            opponent_trainer = None
        else :                       # trainer battle
            opponent_trainer = Opponent(location=story.passed_location)   # create a trainer with pokemons
            print(f"\n{colors.YELLOW}A Trainer Challenged You!{colors.RESET}", opponent_trainer.name)
            opponent_pokemon = random.choice(opponent_trainer.pokemon_party)
            print(f"{opponent_trainer.name} sent out {opponent_pokemon}!", opponent_pokemon.get_stats_short())

        # Prof Oak suggestions
        run = True
        for pkm in GameEngine.trainer.pokemon_party :
            outcome = prof_oak.suggestion(pkm, opponent_pokemon)
            if outcome == 1 :
                print(f"{colors.GRAY}[Prof. Oak] You should use {pkm.name}!{colors.RESET}")
                run = False
                break
        if run :
            print(f"{colors.GRAY}[Prof. Oak] You should try to run!{colors.RESET}")

        battle_manager = BattleManager()
        outcome = battle_manager.run(GameEngine.trainer, opponent_pokemon, opponent_trainer)
        if outcome == "explore" :
            self.outcome = explore
        elif outcome == "pokemon_centre" :
            self.outcome = pokemon_centre
            explore.idx = 0
        else :
            self.outcome = story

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
            for i, (item, stats) in enumerate(items_db.items()) :
                print(f"{i+1} : {item} - {stats['description']} - [cost {stats['cost']}$]")
            choice_item = super().user_input("int", "Which item would you like to buy? [type the number] ", range(1, len(items_db)+1))
            for i, item in enumerate(items_db) :
                if i+1 == choice_item :
                    choice_item = item
                    break
            quantity = super().user_input("int", "How many would you like to buy? ")
            cost = items_db[choice_item]["cost"] * quantity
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
                pokemon.hp = pokemon.acting_stats['hp']
                for move in pokemon.moves :
                    move.pp = moves_db[move.name]["pp"]
            print(f"\t{colors.GREEN}All your Pokemons have been healed!{colors.RESET}")
        
        elif choice_option == 2 :
            print("\nHere are your pokemons: ")
            print("Pokemon in your party: ")
            for i, pokemon in enumerate(GameEngine.trainer.pokemon_party) :
                print(f"\t{i+1} : {pokemon}")
            print("\nStored Pokemons: ")
            for i, pokemon in enumerate(GameEngine.trainer.stored_pokemon) :
                print(f"\t{i+1} : {pokemon}")
            
            options = ["Look at a pokemon", "Retrive a Pokemon", "Store a Pokemon", "Exit"]
            print("\nWhat would you like to do?")
            for i, option in enumerate(options) :
                print(i+1, ":", option)
            choice_option = super().user_input("int", "Choose an option [type the number]", range(1, len(options)+1))
            if choice_option == 1 :
                print("\nHere are your Pokemons: ")
                for i, pokemon in enumerate(GameEngine.trainer.pokemon_party) :
                    print(i+1, ":", pokemon)
                choice_pokemon = super().user_input("int", "Which Pokemon would you like to look at? [type the number] ", range(1, len(GameEngine.trainer.pokemon_party)+1))
                selected_pokemon = GameEngine.trainer.pokemon_party[choice_pokemon-1]
                print(f"\n{selected_pokemon.get_stats_short()}")
                print("Types:", ", ".join(selected_pokemon.types))
                print("Stats:", selected_pokemon.acting_stats)
                print("HPs:", selected_pokemon.hp)
                print("Moves:")
                for move in selected_pokemon.moves :
                    print(f"\t- {move} (Power: {move.power}, Accuracy: {move.accuracy}, PP: {move.pp})")
            elif choice_option == 2 :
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
            elif choice_option == 3 :
                print("\nHere are your Pokemons: ")
                for i, pokemon in enumerate(GameEngine.trainer.pokemon_party) :
                    print(i+1, ":", pokemon)
                choice_pokemon_store = super().user_input("int", "Which Pokemon would you like to store? [type the number] ", range(1, len(GameEngine.trainer.pokemon_party)+1))
                GameEngine.trainer.stored_pokemon.append(GameEngine.trainer.pokemon_party.pop(choice_pokemon_store-1))
                print(f"\t{colors.GREEN}Pokemon stored!{colors.RESET}")
            else :
                print("Thank you for visiting the Pokemon Centre!")
        else :
            print("Thank you for visiting the Pokemon Centre!")

    def update(self, *args, **kargs) :
        return story

class GymBattle(State) :
    def __init__(self, name=None) :
        super().__init__(name)
        self.gym = None
        self.outcome = None

    def run(self, *args, **kargs) :
        # Create the gym
        self.gym = Gym(location=story.current_location)

        print(f"\n === Welcome to the {self.gym.name}! ===")

        # first challenge the trainers
        for trainer in self.gym.trainers :
            print(f"\n{colors.YELLOW}{trainer.name} challenged you!{colors.RESET}", trainer.name)
            opponent_pokemon = random.choice(trainer.pokemon_party)
            print(f"{trainer.name} sent out {opponent_pokemon}!", opponent_pokemon.get_stats_short())
            battle_manager = BattleManager()
            outcome = battle_manager.run(GameEngine.trainer, opponent_pokemon, trainer)
            if outcome == "pokemon_centre" :
                self.outcome = pokemon_centre
                break

        # TODO ther ewas a bug were I had only one alive pokemon (and it shoed correclty only one possible choice) but when I tyoed 1 it used another pokemon that had 0 hps
        # If all trainers are defeated, challenge the gym leader
        print(f"\n{colors.YELLOW}You are now challenging the Gym Leader {self.gym.leader.name}!{colors.RESET}", self.gym.leader.name)
        print(f"{self.gym.leader.name} sent out {self.gym.leader.pokemon_party[0]}!", self.gym.leader.pokemon_party[0].get_stats_short())
        battle_manager = BattleManager()
        battle_manager.run(GameEngine.trainer, self.gym.leader.pokemon_party[0], self.gym.leader)
        if outcome == "pokemon_centre" :
            self.outcome = pokemon_centre
        else :
            print(f"\n{colors.GREEN}You defeated the Gym Leader {self.gym.leader.name}! You won the badge {self.gym.badge}!{colors.RESET}")
            if self.gym.badge not in GameEngine.trainer.badges :
                GameEngine.trainer.badges.append(self.gym.badge)
            GameEngine.trainer.money += self.gym.reward
            self.outcome = story

    def update(self, *args, **kargs) :
        return self.outcome

class Exit(State) :
    def run(self, *args, **kargs) :
        choice = super().user_input("str", "\nWould you like to save your game? [y/n] ", ["y", "n"])
        if choice == "y" :
            filename = super().user_input("str", "Please enter the name of the file: ")
            print("\n\tSaving the game...")
            filename = filename + ".pkl"
            if not os.path.exists("saves") :
                os.makedirs("saves")
            with open(os.path.join("saves", filename), "wb") as f:
                pickle.dump({
                    "trainer": GameEngine.trainer,
                    "location": story.current_location
                }, f)
            print(f"\t{colors.GREEN}Game saved!{colors.RESET}")
            
        print("\tExiting the game...")
        time.sleep(2)
    
    def update(self, *args, **kargs) :
        sys.exit(0)

start = Start("start")
story = Story("story")
explore = Explore("explore")
battle = Battle("battle")
pokemon_store = PokemonStore("pokemon_store")
pokemon_centre = PokemonCentre("pokemon_centre")
gym_battle = GymBattle("gym_battle")
exit_game = Exit("exit")
prof_oak = ProfOak()
class GameEngine :
    trainer = None

    def __init__(self, from_file:bool=False, *args, **kargs) :
        self.G = nx.MultiDiGraph()
        self.G.add_nodes_from([start, story, explore, battle, pokemon_store, pokemon_centre, gym_battle, exit_game])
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
        self.G.add_edge(story, gym_battle, fun=lambda t: time.sleep(t), dur=2)
        self.G.add_edge(gym_battle, story, fun=lambda t: time.sleep(t), dur=2)
        self.G.add_edge(gym_battle, pokemon_centre, fun=lambda t: time.sleep(t), dur=2)
        self.G.add_edge(story, exit_game, fun=lambda t: time.sleep(t), dur=2)
        self.final_states = {exit_game}

        if from_file :
            print("\n\tLoading saved game...")
            assert kargs.get("filename") is not None, "Please provide a filename to load the game from."
            with open(os.path.join("saves", kargs["filename"]), "rb") as f:
                data = pickle.load(f)
            GameEngine.trainer = data["trainer"]
            story.current_location = data["location"]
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

    def update(self, *args, update='update', **kargs) :
        if callable(getattr(self.state, update, None)) :
            method = getattr(self.state, update, None)
            return method(*args, **kargs)
        else :
            print(self.state)
            print("Update rule is undefined, machine halting.")
            sys.exit(1)

if __name__ == "__main__" :
    game = GameEngine()
    print(game.G.nodes)
    game.G.add_edge("story", "explore")
    print(game.G)


"""
# Choose the pokemon
        if len(GameEngine.trainer.pokemon_party) == 1 :
            pokemon_battle = GameEngine.trainer.pokemon_party[0]
        else :
            available_pokemons = [pokemon for pokemon in GameEngine.trainer.pokemon_party if pokemon.hp > 0]
            print("\nAvailable Pokemons: ")
            for i, pokemon in enumerate(available_pokemons) :
                print(i+1, ":", pokemon)
            choice_pokemon = super().user_input("int", "Which Pokemon would you like to use? [type the number] ", range(1, len(GameEngine.trainer.pokemon_party)+1))
            pokemon_battle = GameEngine.trainer.pokemon_party[choice_pokemon-1]
        print("\n====== BATTLE STARTS ====== ")

        battle = True
        while battle :
            print(f"{pokemon_battle.get_name_battle()} HPs: {colors.YELLOW}{pokemon_battle.hp}{colors.RESET}")
            print(f"{opponent_pokemon.get_name_battle()} HP: {colors.YELLOW}{opponent_pokemon.hp}{colors.RESET}")
            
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
                    print(f"{i+1} : {move} [{move.pp} PP]")
                selected_move = super().user_input("int", "", range(1, len(pokemon_battle.moves)+1))
                selected_move = [move for i, move in enumerate(pokemon_battle.moves) if i+1 == int(selected_move)][0]
                damage = pokemon_battle.use_move(selected_move, opponent_pokemon)
            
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
                if items_db[choice_item]["type"] == "catching" :
                    if isinstance(opponent_trainer, Opponent) :
                        print(f"\t{colors.RED}You can't catch a trainer's Pokemon!{colors.RESET}")
                        continue

                    catch_threshold = (1 - opponent_pokemon.hp / opponent_pokemon.acting_stats['hp']) / items_db[choice_item]["effect"]
                    catch_prob = random.random()
                    if catch_prob < catch_threshold :
                        time.sleep(0.4)
                        print("\t...")
                        time.sleep(0.4)
                        print("\t...")
                        time.sleep(0.4)
                        print("\t...")
                        print(f"\t{colors.GREEN}You caught the wild Pokemon!{colors.RESET}")
                        new_pokemon = DomesticPokemon(pkm=opponent_pokemon)
                        GameEngine.trainer.add_pokemon(new_pokemon)
                        self.outcome = explore
                        battle = False
                    else :
                        time.sleep(0.4)
                        print("\t...")
                        time.sleep(0.4)
                        print(f"\t{colors.RED}The {opponent_pokemon} escaped!{colors.RESET}")
                        GameEngine.trainer.inventory["pokeball"] -= 1

                elif items_db[choice_item]["type"] == "healing" :
                    print("\nWhich pokemon would you like to heal? [type the number]: ")
                    for i, pokemon in enumerate(GameEngine.trainer.pokemon_party) :
                        print(i+1, ":", pokemon)
                    choice_pokemon = super().user_input("int", "", range(1, len(GameEngine.trainer.pokemon_party)+1))
                    GameEngine.trainer.pokemon_party[choice_pokemon-1].hp = min(GameEngine.trainer.pokemon_party[choice_pokemon-1].hp + items_db[choice_item]["effect"],
                                                                                GameEngine.trainer.pokemon_party[choice_pokemon-1].acting_stats['hp'])
                    print(f"\t{colors.GREEN}{GameEngine.trainer.pokemon_party[choice_pokemon-1]} has been healed!{colors.RESET}")
            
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
                    
            # Try to run
            else :
                prob_run_away = random.random()
                if prob_run_away < 0.6 :
                    print(f"\t{colors.GREEN}You ran away!{colors.RESET}")
                    self.outcome = explore
                    battle = False
                else :
                    print(f"\t{colors.YELLOW}Your escape failed!{colors.RESET}")
            
            # Opponent turn
            if battle and opponent_pokemon.hp > 0 :
                random_move = random.choice(list(opponent_pokemon.moves))
                damage = opponent_pokemon.use_move(random_move, pokemon_battle)
            
            # Your pokemon exhausted
            if pokemon_battle.hp <= 0 :
                print(f"\n{colors.YELLOW}Your Pokemon fainted!{colors.RESET} ")
                healthy_pokemons = [pokemon for pokemon in GameEngine.trainer.pokemon_party if pokemon.hp > 0]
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
            
            # Opponent pokemon exhausted
            elif opponent_pokemon.hp <= 0 :
                # Get experience
                bonus = 1.5 if isinstance(opponent_trainer, Opponent) else 1
                exp_gain = bonus * 5 * abs(pokemon_battle.level - opponent_pokemon.level + 1) * (1 - pokemon_battle.level / 100) ** 2
                pokemon_battle.gain_exp(exp_gain)
                print(f"\nYou defeated {opponent_pokemon}! {pokemon_battle.nickname} gained {exp_gain:.2f} exp!")
                if isinstance(opponent_trainer, Opponent) :
                    available_pokemons = [pkmn for pkmn in opponent_trainer.pokemon_party if pkmn.hp > 0]
                    if len(available_pokemons) == 0 :
                        print(f"\n{colors.GREEN}You defeated the trainer {opponent_trainer.name}! You won {opponent_trainer.money}$!{colors.RESET}")
                        GameEngine.trainer.money += opponent_trainer.money
                        self.outcome = explore
                        story.idx = 0
                        battle = False
                    else :
                        opponent_pokemon = random.choice(available_pokemons)
                        print(f"\n{colors.YELLOW}The trainer {opponent_trainer.name} sent out {opponent_pokemon}!{colors.RESET}", opponent_pokemon.get_stats_short())
                else :
                    print(f"\n{colors.GREEN}You defeated the wild Pokemon!{colors.RESET}")
                    self.outcome = explore
                    battle = False
            print("")
        print("====== BATTLE ENDS ======== ")
"""
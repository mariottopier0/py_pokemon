import yaml
import random
import networkx as nx
from basics import PokemonTrainer, DomesticPokemon,  WildPokemon, Move


with open("pokedex_db.yaml", "r") as file :
    pokedex_db = yaml.safe_load(file)

with open("moves_db.yaml", "r") as file :
    move_db = yaml.safe_load(file)

class State:
    def __init__(self, name=None) :
        self.name = name

    def run(self, *args, **kargs) :
        pass

    def update(self, choices, *args, **kargs) :
        pass

class Start(State) :
    def run(self, *args, **kargs) :
        GameEngine.trainer_character = PokemonTrainer()

    def update(self, choices, *args, **kargs) :
        return "story"

class Story(State) :
    locations = ["Twinleaf Town", "Sandgem Town", "Jubilife City", "Oreburgh City",
                 "Floaroma Town", "Eterna City", "Hearthome City", "Solaceon Town",
                 "Veilstone City","Pastoria City", "Celestic Town","Canalave City",
                 "Snowpoint City", "Sunyshore City", "Resort Area", "Pokémon League"]
    actions = ["Go to another location", "Go to the store", "Heal your pokemon", "Exit the game"]
    
    def __init__(self, location=None) :
        self.location = location
    
    def run(self, *args, **kargs) :
        print(f"You are in {self.location}")
        print("These are your options: ")
        for i, action in enumerate(self.actions) :
            print(i+1, ":", action)
        choice_action = int(input("What would you like to do? [type the number] "))
        while choice_action not in range(1, 5) :
            print("Invalid choice. Please try again.")
            choice_action = int(input("What would you like to do? [type the number] "))
        if choice_action == 1 :
            print("Where would you like to go?")
            for i, location in enumerate(self.locations) :
                print(i+1, ":", location)
            choice_location = int(input("What location would you like to go to? [type the number] "))
            self.location = self.locations[choice_location-1]
            self.choice = "explore"
        elif choice_action == 2 :
            self.choice = "store"
        elif choice_action == 3 :
            self.choice = "pokemon_centre"
        else :
            self.choice = "exit"
                
    def update(self, choices, *args, **kargs) :
        pass
    
class Explore(State) :
    def run(self, *args, **kargs) :
        pass

    def update(self, choices, *args, **kargs) :
        prob = random.random()
        if prob < 0.5 :
            return "battle"
        else :
            return "store"

class Battle(State) :
    def run(self, *args, **kargs) :
        trainer = GameEngine.trainer_character
        opponent_pokemon = WildPokemon()  # Assuming you have a way to initialize a wild Pokemon
        if len(trainer.pokemon_party) == 1:
            pokemon_battle = trainer.pokemon_party[0]
        print("\n====== BATTLE STARTS ====== ")
        while pokemon_battle.base_stats['hp'] > 0 and opponent_pokemon.base_stats['hp'] > 0 :
            print("Your Pokemon's HP: ", pokemon_battle.base_stats['hp'])
            print("Wild Pokemon's HP: ", opponent_pokemon.base_stats['hp'])
            print("Which move would you like to use? [type the move name or the number]")
            for i, move in enumerate(pokemon_battle.moves) :
                print(i+1, ":", move)
            selected_move = input("")
            if selected_move.isdigit() :
                selected_move = [move for i, move in enumerate(pokemon_battle.moves) if i+1 == int(selected_move)][0]
            else:
                selected_move = [move for move in pokemon_battle.moves if move == selected_move][0]
            pokemon_battle.use_move(selected_move, opponent_pokemon)
            opponent_pokemon.use_move(random.choice(opponent_pokemon.moves), pokemon_battle)
            print("")
        print("====== BATTLE ENDS ======== ")

    def update(self, choices, *args, **kargs) :
        pass

class PokemonStore(State) :
    def run(self, *args, **kargs) :
        pass

    def update(self, choices, *args, **kargs) :
        pass

class PokemonCentre(State) :
    def run(self, *args, **kargs) :
        pass

    def update(self, choices, *args, **kargs) :
        pass

class GameEngine :
    trainer_character = None

    def __init__(self, state = None, start_state = None) :
        self.G = nx.MultiDiGraph()
        self.G.add_nodes_from([Story("story"), Explore("explore"), Battle("battle"), PokemonStore("pokemon_store"), PokemonCentre("pokemon_centre"), State("exit")])
        self.state = state
        self.start_state = self.set_start_state(start_state)
        self.final_states = {"exit"}

    def add_state(self, state, **kargs):
        self.G.add_node(state, **kargs)

    def add_transition(self, state1, state2, **kargs):
        self.G.add_edge(state1, state2, **kargs)

    def remove_state(self, state):
        if state not in list(self.G):
            print("State", state, "is not present!")
            return False
        self.G.remove_node(state)

    def remove_transition(self, state1, state2):
        if state1 not in list(self.G):
            print("State", state1, "is not present!")
            return False
        if state2 not in list(self.G):
            print("State", state2, "is not present!")
            return False
        if (state1, state2) not in [e for e in self.G.edges]:
            print("Transition", (state1, state2), "is not present!")
            return False
        self.G.remove_edge(state1, state2)

    def set_start_state(self, state):
        if state not in list(self.G):
            print("State", state, "is not present!")
            return False
        self.start_state = state

    def set_final_states(self, states):
        for s in states:
            if s not in list(self.G):
                print("State", s, "is not present!")
                return False
        self.final_states = set(states)

    def add_final_state(self, state):
        if state not in list(self.G):
            print("State", state, "is not present!")
            return False
        self.final_states.add(state)

    def remove_final_state(self, state):
        if state not in self.final_states:
            print("State", state, "is not present!")
            return False
        self.final_states.remove(state)

    def get_state_attributes(self, attr=None):
        if not attr:
            return self.G.nodes[self.state]
        else:
            return self.G.nodes[self.state][attr]

    def get_transition_attributes(self, target, attr=None):
        if not attr:
            return self.G[self.state][target][0]
        else:
            return self.G[self.state][target][0][attr]

    # Method to run the current state of the FSM
    def eval_current(self, *args, run='run', **kargs):
        method = getattr(self.state, run, None)
        if callable(method):
            method(*args, **kargs)

    # Method to perform the transition between the current state and the target state
    def do_transition(self, target, *args, attr='fun', **kargs):
        if attr in self.G[self.state][target][0]:
            self.G[self.state][target][0][attr](*args, **kargs)
        self.state = target

    # Method that returns the list of possible transitions from the current state
    def possible_transitions(self):
        return [n for n in self.G.neighbors(self.state)]

    # Method to identify the next transition of the FSM using the state update method
    def update(self, *args, update='update', **kargs):
        choices = self.possible_transitions()
        if not choices:
            print("No transition possible, machine halting.")
            return None
        elif len(choices) == 1:
            return choices[0]
        elif callable(getattr(self.state, update, None)):
            method = getattr(self.state, update, None)
            return method(choices, *args, **kargs)
        else:
            print("Update rule is undefined, machine halting.")
            return None

if __name__ == "__main__" :
    game = GameEngine()
    #print(game.G.nodes)
    game.G.add_edge("story", "explore")
    print(game.G)
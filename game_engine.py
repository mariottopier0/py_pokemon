import os
import sys
import time
import yaml
import pickle
import random
import networkx as nx
from utils import COLORS, load_dbs
from ascii_magic import AsciiArt
from basics import PokemonTrainer, Pokemon, Move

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
    def run(self, engine, *args, **kargs) :
        engine.trainer = PokemonTrainer(starter_id=kargs["starter_id"])

    def update(self, engine, *args, **kargs) :
        return story

class Story(State) :
    def __init__(self, name=None) :
        super().__init__(name)
    
    def run(self, engine, *args, **kargs) :
        pass
                
    def update(self, engine, *args, **kargs) :
        if engine.n_battles == engine.N_battles :
            return exit_game
        else :
            return explore
    
class Explore(State) :
    def run(self, engine, *args, **kargs) :
        pass

    def update(self, engine, *args, **kargs) :
        return battle
        
class Battle(State) :
    def __init__(self, name=None) :
        super().__init__(name)

    def run(self, engine, *args, **kargs) :
        turns_hps = []
        turns_move = []
        turns_damage = []
        random_pokemon_id = random.choice(list(pokemons_db.keys()))
        wild_pokemon = Pokemon(random_pokemon_id)
        pokemon_battle = engine.trainer.pokemon_party[0]
        battle = True
        n_turns = 0
        while battle :
            turns_hps.append(pokemon_battle.hp / pokemon_battle.acting_stats['hp'])
            pokemon_move = random.choice(list(pokemon_battle.moves))
            damage = pokemon_battle.use_move(pokemon_move, wild_pokemon)
            if wild_pokemon.hp <= 0 :
                turns_hps.append(pokemon_battle.hp / pokemon_battle.acting_stats['hp'])
                battle = False
                victory = True
                loss = False
            wild_pokemon.use_move(random.choice(list(wild_pokemon.moves)), pokemon_battle)
            if pokemon_battle.hp <= 0 :
                turns_hps.append(0)
                pokemon_battle.hp = 0
                battle = False
                loss = True
                victory = False
            turns_move.append(pokemon_move.name)
            turns_damage.append(damage)
            n_turns += 1
        
        # update stats
        engine.n_battles += 1
        engine.wild_pokemons.append(wild_pokemon.pokedex_number)
        engine.wild_pokemons_level.append(wild_pokemon.level)
        engine.n_turns.append(n_turns)
        engine.final_hps.append(pokemon_battle.hp / pokemon_battle.acting_stats['hp'])
        engine.victories.append(victory)
        engine.losses.append(loss)
        engine.turns_hps.append(turns_hps)
        engine.turns_move.append(turns_move)
        engine.turns_damage.append(turns_damage)

    def update(self, *args, **kargs) :
        return pokemon_centre
    
class PokemonStore(State) :
    def run(self, engine, *args, **kargs) :
        pass

    def update(self, engine, *args, **kargs) :
        return story
    
class PokemonCentre(State) :
    def run(self, engine, *args, **kargs) :
        for pokemon in engine.trainer.pokemon_party :
            pokemon.hp = pokemon.acting_stats['hp']

    def update(self, engine, *args, **kargs) :
        return story

class Exit(State) :
    def run(self, engine, *args, **kargs) :
        pass
    
    def update(self, engine, *args, **kargs) :
        pass

start = Start("start")
story = Story("story")
explore = Explore("explore")
battle = Battle("battle")
pokemon_store = PokemonStore("pokemon_store")
pokemon_centre = PokemonCentre("pokemon_centre")
exit_game = Exit("exit")

class GameEngineRandom() :
    def __init__(self, N_battles:int=200,  *args, **kargs) :
        # Stats
        self.wild_pokemons = []
        self.victories = []
        self.losses = []
        self.n_turns = []
        self.final_hps = []
        # new stats
        self.turns_hps = []
        self.turns_move = []
        self.turns_damage = []
        self.wild_pokemons_level = []

        self.trainer = None
        self.n_battles = 0
        self.N_battles = N_battles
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
        if callable(method) :
            method(self, *args, **kargs)

    def do_transition(self, target, *args, attr='fun', **kargs):
        if attr in self.G[self.state][target][0]:
            self.G[self.state][target][0][attr](*args, **kargs)
        self.state = target

    def update(self, *args, update='update', **kargs):
        if callable(getattr(self.state, update, None)):
            method = getattr(self.state, update, None)
            return method(self, *args, **kargs)
        else:
            print(self.state)
            print("Update rule is undefined, machine halting.")
            sys.exit(1)

if __name__ == "__main__" :
    game = GameEngineRandom()
    print(game.G.nodes)
    game.G.add_edge("story", "explore")
    print(game.G)
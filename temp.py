import time
import random
import networkx as nx
from utils import load_dbs
from basics import PokemonTrainer, Pokemon, DomesticPokemon, WildPokemon

pokemon_db, move_db, items_db = load_dbs()
trainer = PokemonTrainer()
print(items_db)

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

    def update(self, choices, *args, **kargs) :
        pass

class PokemonCentre(State) :
    def run(self, *args, **kargs) :
        options = ["Heal your Pokemon", "Manaage your Pokemon", "Exit"]
        print("Welcome to the Pokemon Centre!")
        print("What would you like to do?")
        for i, option in enumerate(options) :
            print(i+1, ":", option)
        choice_option = int(input("What would you like to do? [type the number] "))
        if choice_option == 1 :
            for pokemon in trainer.pokemon_party :
                pokemon.base_stats['hp'] = pokemon.base_stats['hp']
            print("All your Pokemons have been healed!")
        elif choice_option == 2 :
            # @TODO: Manage the pokemons
            pass
        else :
            print("Thank you for visiting the Pokemon Centre!")

    def update(self, choices, *args, **kargs) :
        return "story"

class PokemonStore(State) :
    def run(self, *args, **kargs) :
        options = ["Buy items", "Exit"]
        print("Welcome to the Pokemon Store!")
        print("What would you like to do?")
        for i, option in enumerate(options) :
            print(i+1, ":", option)
        choice_option = int(input("What would you like to do? [type the number] "))
        if choice_option == 1 :
            print("Available items: ")
            for i, (item, price) in enumerate(items_db.items()) :
                print(i+1, ":", item, "[cost", price, "$]")
            choice_item = int(input("Which item would you like to buy? [type the number] "))
            for i, item in enumerate(items_db) :
                if i+1 == choice_item :
                    choice_item = item
                    break
            quantity = int(input("How many would you like to buy? "))
            trainer.inventory[choice_item] += quantity
            trainer.money -= items_db[choice_item] * quantity
            print("You bought", quantity, choice_item, "for", items_db[choice_item] * quantity, "$")
        else :
            print("Thank you for visiting the Pokemon Store!")

    def update(self, choices, *args, **kargs) :
        return "story"
    
class Explore(State) :
    def run(self, *args, **kargs) :
        print("Exploring the area...")
        time.sleep(2)

    def update(self, choices, *args, **kargs) :
        prob = random.random()
        if prob < 0.5 :
            return "battle"
        else :
            return "store"

explore = Explore("explore")
store = PokemonStore("store")
centre = PokemonCentre("centre")

G = nx.MultiDiGraph()

G.add_nodes_from([Explore("explore"), PokemonStore("store"), PokemonCentre("centre")])
print(list(G))
G.add_edge(explore, store, fun=lambda t: time.sleep(t), dur=2)
print(G[explore][store])
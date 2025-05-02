import math
import random
from utils import COLORS, load_dbs

pokemon_db, move_db, items_db = load_dbs()
colors = COLORS()
class PokemonTrainer :
    def __init__(self, name:str = None) :
        self.inventory = {"pokeball": 10, "potion": 10}
        self.money = 1000
        self.stored_pokemon = []
        self.pokemon_party = []

        if not name :
            self.name = input("\nWelcome to a new adventure! What is your name?\n\t")
            print(f"\nNice to meet you {self.name}, now it's time to choose your first pokemon!")
            options = {1 : 'Turtwig', 4 : 'Chimchar', 7 : 'Piplup'}
            print("Here are your options: ")
            for opt in options.values() :
                print(" - ", opt)
            starter = input("Which Pokemon would you like to choose? [type the name] ")
            while starter not in [value.lower() for value in options.values()] :
                starter = input("Maybe there was a typo. Please try again. [type the name] ")
            starter_id = [key for key, value in options.items() if value.lower() == starter][0]
            self.add_pokemon(DomesticPokemon(starter_id, level=5))
    
    def __str__(self) :
        return f"Trainer: {self.name}"

    def __repr__(self) :
        return f"Pokemon_Trainer({self.name})"

    def add_pokemon(self, pokemon) :
        if (len(self.pokemon_party) < 6) :
            self.pokemon_party.append(pokemon)
            print(f"\t{pokemon} has been added to your party!")
        else:
            self.stored_pokemon.append(pokemon)
            print(f"\t{pokemon} has been stored in your PC!")

class Pokemon :
    __id_counter = 0

    def __init__(self, pokedex_number:int, hp=None) :
        Pokemon.__id_counter += 1
        self.id = Pokemon.__id_counter
        self.pokedex_number = pokedex_number
        self.pokemon_name = pokemon_db[pokedex_number]["name"]
        self.level = 1
        self.types = pokemon_db[pokedex_number]["types"]
        if hp :
            self.hp = hp
        else :
            self.hp = pokemon_db[pokedex_number]["hp"]
        self.base_stats = {"hp": pokemon_db[pokedex_number]["hp"], "attack": pokemon_db[pokedex_number]["attack"],
                           "defense": pokemon_db[pokedex_number]["defense"], "speed": pokemon_db[pokedex_number]["speed"],
                           "special_attack": pokemon_db[pokedex_number]["special_attack"], "special_defense": pokemon_db[pokedex_number]["special_defense"]}
        self.moves = set()
    
    def __eq__(self, other) :
        if isinstance(other, str) :
            return self.pokemon_name.lower() == other.lower()
        if isinstance(other, Pokemon) :
            return self.id == other.id

        return False
    
    def __hash__(self) :
        return hash(self.name)
    
    def __str__(self) :
        return f"[{self.pokedex_number}] {self.pokemon_name} level {self.level}"

    def __repr__(self) :
        return f"Pokemon({self.pokedex_number})"
    
    def stats(self) :
        print(f"{self.pokemon_name}\n\tLevel: {self.level}\n\tHP: {self.base_stats['hp']}\n\tAttack: {self.base_stats['attack']}\n\tDefense: {self.base_stats['defense']}\n\tSpeed: {self.base_stats['speed']}\n\tSpecial: {self.base_stats['special']}")
    
    def learn_move(self, move) :
        if (len(self.moves) < 4) :
            self.moves.add(Move(move))
        else :
            print("Your pokemon already knows 4 moves.")
            print(f"\t1. {self.moves[0].move_name}\t 2. {self.moves[1].move_name}\n\t 3. {self.moves[2].move_name}\t 4. {self.moves[3].move_name}")
            move_out = input("Which move would you like to forget?\n\t")
            self.moves.remove(move_out)
            self.moves.add(Move(move))

    def use_move(self, move, other) :
        if move.pp == 0 :
            print(f"{self.pokemon_name} has no PP left for {move.name}!")
        move.pp -= 1
        if move.category.lower() == "status" :
            print(f"\t{self.pokemon_name} used {move.name}!")
        else :
            prob = random.random()
            if (prob < move.accuracy) :
                stability = 1.5 if move.type in self.types else 1
                prob = random.random()
                critical = 2 if prob < (self.base_stats["speed"] / 512) else 1
                mod = stability * critical * random.uniform(0.85, 1)
                damage = math.floor((((2 * self.level + 10) / 250) * (self.base_stats["attack"] / other.base_stats["defense"]) * move.power + 2) * mod)
                other.hp -= damage
                print(f"\t{self.pokemon_name} used {move.name}! It dealt {colors.RED}{damage}{colors.RESET} damage!")
            else :
                print(f"\t{self.pokemon_name} missed!")

class DomesticPokemon(Pokemon) :
    def __init__(self, pokedex_number:int, level:int=1, moves:list=None, hp:int=None) :
        super().__init__(pokedex_number, hp)
        self.nickname = self.give_nickname()
        self.level = level
        if moves :
            self.moves = {Move(move) for move in moves}
        else :
            self.moves = {Move(inital_move) for inital_move in pokemon_db[pokedex_number]["initial_moves"]}

    def give_nickname(self) :
        if (input("Do you want to give your pokemon a nickname? [yes, no] ").upper() == "YES") :
            return input("What is your pokemon's nickname? ")
        else :
            return self.pokemon_name
    
    def __str__(self) :
        return f"{self.pokemon_name} ({self.nickname})"

    def __repr__(self):
        return f"Domestic_Pokemon({self.pokedex_number}, {self.level}, {[move.name for move in self.moves]})"
    
    def get_stats_short(self) :
        return f"[{self.pokedex_number}] {self.pokemon_name} ({self.nickname}) level {self.level}"
    
    def get_name_battle(self) :
        return f"{self.pokemon_name} ({self.nickname}) L.{self.level}"

class WildPokemon(Pokemon) :
    def __init__(self, pokedex_number:int, hp:int=None) :
        super().__init__(pokedex_number, hp)
        self.moves = [Move(inital_move) for inital_move in pokemon_db[pokedex_number]["initial_moves"]]

    def __str__(self) :
        return f"wild {self.pokemon_name}"

    def get_stats_short(self) :
        return f"[{self.pokedex_number}] Wild {self.pokemon_name} level {self.level}"
    
    def get_name_battle(self) :
        return f"Wild {self.pokemon_name} L.{self.level}"
class Move :
    def __init__(self, move_name:str) :
        self.name = move_name
        self.type = move_db[move_name]["type"]
        self.category = move_db[move_name]["category"]
        self.power = move_db[move_name]["power"]
        self.accuracy = move_db[move_name]["accuracy"]
        self.pp = move_db[move_name]["pp"]
    
    def __eq__(self, other) :
        if isinstance(other, str) :
            return self.name.lower() == other.lower()
        if isinstance(other, Move) :
            return self.name.lower() == other.name.lower()
        return False

    def __hash__(self) :
        return hash(self.name)
    
    def __str__(self) :
        return f"{self.name} [{self.type} - {self.category}]"

    def __repr__(self) :
        return f"Move({self.name})"

if __name__ == "__main__" :
    pokemon_1 = Pokemon(1)
    print(pokemon_1)

    trainer = PokemonTrainer()
    print(trainer)
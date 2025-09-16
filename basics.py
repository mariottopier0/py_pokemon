import math
import random

from utils import COLORS, load_dbs

pokemons_db, moves_db, effects_db, locations_db, items_db = load_dbs()
colors = COLORS()

class Pokemon :
    _id_counter = 0

    def __init__(self, pokedex_number:int, level:int, hp:int=None) :
        Pokemon._id_counter += 1
        self.id = Pokemon._id_counter
        self.pokedex_number = pokedex_number
        self.name = pokemons_db[pokedex_number]["name"]
        self.level = level
        self.exp = 0
        self.types = pokemons_db[pokedex_number]["types"]
        self.base_stats = pokemons_db[pokedex_number]["baseStats"]
        self.compute_acting_stats()
        
        if hp :
            self.hp = hp
        else :
            self.hp = self.acting_stats["hp"]

    def __eq__(self, other) :
        if isinstance(other, str) :
            return self.name.lower() == other.lower()
        if isinstance(other, Pokemon) :
            return self.name.lower() == other.name.lower()
        return False
    
    def __hash__(self) :
        return hash(self.name)
    
    def __str__(self) :
        return f"[{self.pokedex_number}] {self.name} ({', '.join(self.types)}) level {self.level}"

    def __repr__(self) :
        return f"Pokemon({self.pokedex_number})"
    
    def stats(self) :
        print(f"{self.name}\n\tLevel: {self.level}\n\tHP: {self.acting_stats['hp']}\n\tAttack: {self.acting_stats['attack']}\n\tDefense: {self.acting_stats['defense']}\n\tSpeed: {self.acting_stats['speed']}\n\tSpecial: {self.acting_stats['special']}")
    
    def compute_acting_stats(self) :
        self.acting_stats = {stat : (math.floor(self.base_stats[stat] * 2 * (self.level / 100)) + 5) for stat in ["attack", "defense", "speed", "special"]}
        self.acting_stats.update({"hp" : math.floor(self.base_stats["hp"] * 2 * (self.level / 100)) + self.level + 10})
    
    def learn_move(self, move) :
        self.moves.add(Move(move))

    def use_move(self, move, other) :
        if move.pp == 0 :
            print(f"{self.pokemon_name} has no PP left for {move.name}!")
        move.pp -= 1
        if move.category.lower() == "status" :
            print(f"\t{self.pokemon_name} used {move.name}!")
        prob = random.random()
        if (prob < move.accuracy) :
            stability = 1.5 if move.type in self.types else 1
            prob = random.random()
            critical = 2 if prob < (self.acting_stats["speed"] / 512) else 1
            eff = math.prod(effects_db[move.type][t] for t in other.types)      
            mod = stability * eff * critical * random.uniform(0.85, 1)
            damage = math.floor((((2 * self.level + 10) / 250) * (self.acting_stats["attack"] / other.acting_stats["defense"]) * move.power + 2) * mod)
            other.hp -= min(damage, other.hp)
            print(f"\t{self.name} used {move.name}! It dealt {colors.RED}{damage}{colors.RESET} damage!")
        else :
            print(f"\t{self.name} missed!")
            damage = 0

        return damage

class WildPokemon(Pokemon) :
    def __init__(self, pokedex_number:int, location:str, hp:int=None) :
        level = random.randint(locations_db[location]["level_range"]["min"],
                               locations_db[location]["level_range"]["max"])
        super().__init__(pokedex_number, level=level, hp=hp)
        learnable_moves = {name : stats for name, stats in moves_db.items() if stats['type'] == 'normal' or stats['type'] in self.types}
        selected_moves = random.sample(list(learnable_moves.keys()), 2)
        self.moves = {Move(inital_move) for inital_move in selected_moves}

    def __str__(self) :
        return f"{self.name}"
    
    def get_name_battle(self) :
        return f"{self.name} L.{self.level}"

    def get_stats_short(self) :
        return f"[{self.pokedex_number}] {self.name} level {self.level}"

class DomesticPokemon(Pokemon) :
    def __init__(self, pkm:WildPokemon=None, pokedex_number:int=None) :
        if pkm is not None :
            super().__init__(pokedex_number=pkm.pokedex_number, level=pkm.level, hp=pkm.hp)
            self.moves = pkm.moves
        else :
            super().__init__(pokedex_number=pokedex_number, level=5)
            # Starter moves
            if pokedex_number == 1 :       # Bulbasaur
                self.moves = {Move("tackle"), Move("vine whip")}
            elif pokedex_number == 4 :     # Charmander
                self.moves = {Move("scratch"), Move("ember")}
            elif pokedex_number == 7 :     # Squirtle
                self.moves = {Move("tackle"), Move("water gun")}
            else :
                self.moves = set()
        self.nickname = self.give_nickname()

    def give_nickname(self) :
        if (input("Do you want to give your pokemon a nickname? [yes, no] ").upper() == "YES") :
            return input("What is your pokemon's nickname? ")
        else :
            return self.name
        
    def gain_exp(self, exp:int) :
        self.exp += exp
        if self.exp > 100 :
            self.level += 1
            self.exp = self.exp - 100
            self.compute_acting_stats()
            print(f"{colors.GREEN}{self.nickname} leveled up to level {self.level}!{colors.RESET}")
    
    def get_name_battle(self) :
        return f"{self.name} ({self.nickname}) L.{self.level}"
    
    def __str__(self) :
        return f"{self.name} ({self.nickname})"

    def __repr__(self):
        return f"Domestic_Pokemon({self.pokedex_number}, {self.level}, {[move.name for move in self.moves]})"
    
    def get_stats_short(self) :
        return f"[{self.pokedex_number}] {self.name} ({self.nickname}) level {self.level}"

class Move :
    def __init__(self, move_name:str) :
        self.name = move_name
        self.type = moves_db[move_name]["type"]
        self.category = moves_db[move_name]["category"]
        self.power = moves_db[move_name]["power"]
        self.accuracy = moves_db[move_name]["accuracy"]
        self.pp = moves_db[move_name]["pp"]
    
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

class PokemonTrainer :
    def __init__(self) :
        self.inventory = {}
        self.pokemon_party = []
        self.name = None
    
    def __str__(self) :
        return f"Trainer: {self.name}"

    def __repr__(self) :
        return f"Pokemon_Trainer({self.name})"

class Player(PokemonTrainer) :
    def __init__(self, name:str=None) :
        super().__init__()
        if not name :
            self.name = input("\nWelcome to a new adventure! What is your name?\n\t")
            print(f"\nNice to meet you {self.name}, now it's time to choose your first pokemon!")
            options = {1 : 'bulbasaur', 4 : 'charmander', 7 : 'squirtle'}
            print("Here are your options: ")
            for opt in options.values() :
                print(" - ", opt.capitalize())
            starter = input("Which Pokemon would you like to choose? [type the name] ")
            while starter not in [value.lower() for value in options.values()] :
                starter = input("Maybe there was a typo. Please try again. [type the name] ")
            starter_id = [key for key, value in options.items() if value.lower() == starter][0]
            self.pokemon_party.append(DomesticPokemon(pokedex_number=starter_id))
        
        self.stored_pokemon = []
        self.money = 1000
        self.inventory = {"pokeball" : 10, "potion" : 3}
    
    def add_pokemon(self, pokemon:Pokemon) :
        if (len(self.pokemon_party) < 6) :
            self.pokemon_party.append(pokemon)
        else:
            self.stored_pokemon.append(pokemon)

class Opponent(PokemonTrainer) :
    def __init__(self, location:str) :
        super().__init__()
        names = ["Brock", "Misty", "Lt. Surge", "Erika", "Koga", "Sabrina", "Blaine", "Giovanni", "Team Rocket Grunt", "Youngster", "Bug Catcher", "Lass", "Swimmer", "Hiker", "Fisherman"]
        self.name = random.choice(names)
        available_pokemons = [pokedex_number for pokedex_number, stats in pokemons_db.items() if location in stats["locations"]]
        selected_pokemons = random.sample(available_pokemons, random.randint(1, 3))
        for pkm in selected_pokemons :
            self.pokemon_party.append(WildPokemon(pkm, location=location))

if __name__ == "__main__" :
    print(locations_db)
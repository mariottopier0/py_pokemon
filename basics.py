import math
import random

from utils import COLORS, load_dbs

pokemons_db, moves_db, items_db, effects_db = load_dbs()
colors = COLORS()
class PokemonTrainer :
    def __init__(self, starter_id:int=None) :
        self.inventory = {"pokeball": 10, "potion": 10}
        self.money = 1000
        self.stored_pokemon = []
        self.pokemon_party = []
        self.name = "Ash"
        self.add_pokemon(starter_id)
    
    def __str__(self) :
        return f"Trainer: {self.name}"

    def __repr__(self) :
        return f"Pokemon_Trainer({self.name})"

    def add_pokemon(self, pokemon_id:int) :
        pokemon = Pokemon(pokemon_id)
        if (len(self.pokemon_party) < 6) :
            self.pokemon_party.append(pokemon)
        else:
            self.stored_pokemon.append(pokemon)
class Pokemon :
    __id_counter = 0

    def __init__(self, pokedex_number:int, hp:int=None) :
        Pokemon.__id_counter += 1
        self.id = Pokemon.__id_counter
        self.pokedex_number = pokedex_number
        self.name = pokemons_db[pokedex_number]["name"]
        self.types = pokemons_db[pokedex_number]["types"]
        self.level = random.randint(1, 20)
        self.base_stats = pokemons_db[pokedex_number]["baseStats"]
        self.acting_stats = {stat : (math.floor(self.base_stats[stat] * 2 * (self.level / 100)) + 5) for stat in ["attack", "defense", "speed", "special"]}
        self.acting_stats.update({"hp" : math.floor(self.base_stats["hp"] * 2 * (self.level / 100)) + self.level + 10})
        learnable_moves = {name : stats for name, stats in moves_db.items() if stats['type'] == 'normal' or stats['type'] in self.types}
        selected_moves = random.sample(list(learnable_moves.keys()), 2)
        self.moves = {Move(inital_move) for inital_move in selected_moves}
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
    
    def learn_move(self, move) :
        self.moves.add(Move(move))

    def use_move(self, move, other) :
        prob = random.random()
        if (prob < move.accuracy) :
            stability = 1.5 if move.type in self.types else 1
            prob = random.random()
            critical = 2 if prob < (self.acting_stats["speed"] / 512) else 1
            eff = math.prod(effects_db[move.type][t] for t in other.types)      
            mod = stability * eff * critical * random.uniform(0.85, 1)
            damage = math.floor((((2 * self.level + 10) / 250) * (self.acting_stats["attack"] / other.acting_stats["defense"]) * move.power + 2) * mod)
            other.hp -= min(damage, other.hp)
        else :
            damage = 0

        return None

class DomesticPokemon(Pokemon) :
    def __init__(self, pokedex_number:int, level:int=1, hp:int=None) :
        super().__init__(pokedex_number, hp)
        self.nickname = self.give_nickname()
        self.level = level

    def give_nickname(self) :
        if (input("Do you want to give your pokemon a nickname? [yes, no] ").upper() == "YES") :
            return input("What is your pokemon's nickname? ")
        else :
            return self.name
    
    def __str__(self) :
        return f"{self.name} ({self.nickname})"

    def __repr__(self):
        return f"Domestic_Pokemon({self.pokedex_number}, {self.level}, {[move.name for move in self.moves]})"
    
    def get_stats_short(self) :
        return f"[{self.pokedex_number}] {self.name} ({self.nickname}) level {self.level}"

class WildPokemon(Pokemon) :
    def __init__(self, pokedex_number:int, hp:int=None) :
        super().__init__(pokedex_number, hp)

    def __str__(self) :
        return f"wild {self.name}"

    def get_stats_short(self) :
        return f"[{self.pokedex_number}] Wild {self.name} level {self.level}"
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

if __name__ == "__main__" :
    pokemon_1 = Pokemon(1)
    print(pokemon_1)

    for move in pokemon_1.moves :
        print(move)
        print(move.accuracy)

import math
import yaml
import random

with open("pokedex_db.yaml", "r") as file :
    pokedex_db = yaml.safe_load(file)

with open("moves_db.yaml", "r") as file :
    move_db = yaml.safe_load(file)

class Pokemon_Trainer :
    def __init__(self):
        self.name = input("Welcome to a new adventure! What is your name?\n\t")
        self.pokemon_party = []
        self.items = {}
        self.money = 3000

    def __str__(self) :
        return f"Trainer: {self.name}"

    def add_pokemon(self, pokemon) :
        if (len(self.pokemon_party) < 6) :
            self.pokemon_party.append(pokemon)
        else:
            pokemon_out = input("Your party is full. Which pokemon would you like to replace?\n\t")
            for i, p in enumerate(self.pokemon_party) :
                print(i, ":", p)
            self.pokemon_party.remove(pokemon_out)       # for now it is eliminated, in the future it will be sent to the PC
            self.pokemon_party.append(pokemon)

class Pokemon :
    __id_counter = 0

    def __init__(self, pokedex_number) :
        Pokemon.__id_counter += 1
        self.id = Pokemon.__id_counter
        self.pokedex_number = pokedex_number
        self.pokemon_name = pokedex_db[pokedex_number]["name"]
        self.level = 1
        self.types = pokedex_db[pokedex_number]["types"]
        self.moves = {Move(inital_move) for inital_move in pokedex_db[pokedex_number]["inital_moves"]}
        self.base_stats = {"hp": pokedex_db[pokedex_number]["hp"], "attack": pokedex_db[pokedex_number]["attack"],
                           "defense": pokedex_db[pokedex_number]["defense"], "speed": pokedex_db[pokedex_number]["speed"],
                           "special": pokedex_db[pokedex_number]["special"]}
    
    def __eq__(self, other) :
        if isinstance(other, str) :
            return self.name.lower() == other.lower()
        if isinstance(other, Pokemon) :
            return self.name.lower() == other.name.lower()
        return False
    
    def __hash__(self) :
        return hash(self.name)
    
    def __str__(self) :
        return f"{self.pokemon_name} ({self.nickname})\n\tLevel: {self.level}\n\tHP: {self.base_stats['hp']}\n\tAttack: {self.base_stats['attack']}\n\tDefense: {self.base_stats['defense']}\n\tSpeed: {self.base_stats['speed']}\n\tSpecial: {self.base_stats['special']}"
    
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
        move.pp -= 1
        prob = random.random()
        if (prob < move.accuracy) :
            stability = 1.5 if move.type in self.types else 1
            critical = 2 if prob < self.base_stats["speed"] / 512 else 1
            mod = stability * critical * random.uniform(0.85, 1)
            damage = math.floor(((2 * self.level + 10) / 250 * (self.base_stats["attack"] / other.base_stats["defense"]) * move.power + 2) * mod)
            other.base_stats["hp"] -= damage
            print(f"{self.pokemon_name} used {move.name}! It dealt {damage} damage!")
            return None
        else :
            print(f"{self.pokemon_name} missed!")
            return None

class Trainer_Pokemon(Pokemon) :
    def __init__(self, pokedex_number) :
        super().__init__(pokedex_number)
        self.nickname = self.give_nickname()
    
    def give_nickname(self) :
        if (input("Do you want to give your pokemon a nickname? ").upper() == "YES") :
            return input("What is your pokemon's nickname? ")
        else :
            return self.pokemon_name
    
    def __str__(self) :
        return f"{self.pokemon_name} ({self.nickname})\n\tLevel: {self.level}\n\tHP: {self.base_stats['hp']}\n\tAttack: {self.base_stats['attack']}\n\tDefense: {self.base_stats['defense']}\n\tSpeed: {self.base_stats['speed']}\n\tSpecial: {self.base_stats['special']}"

class Wild_Pokemon(Pokemon) :
    def __init__(self, pokedex_number) :
        super().__init__(pokedex_number)
        self.moves = [Move(inital_move) for inital_move in pokedex_db[pokedex_number]["inital_moves"]]
    
    def __str__(self) :
        return f"Wild {self.pokemon_name}\n\tLevel: {self.level}\n\tHP: {self.base_stats['hp']}\n\tAttack: {self.base_stats['attack']}\n\tDefense: {self.base_stats['defense']}\n\tSpeed: {self.base_stats['speed']}\n\tSpecial: {self.base_stats['special']}"

class Move :
    def __init__(self, move_name) :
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
        return f"{self.name} [{self.type}]"

if __name__ == "__main__" :
    pokemon_1 = Pokemon(1)
    print(pokemon_1)

    trainer = Pokemon_Trainer()
    print(trainer)
    
    
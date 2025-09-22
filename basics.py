import time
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
            if eff > 1 :
                print(f"\t{self.name} used {move.name}, it was {colors.GREEN}supereffective{colors.RESET}! It dealt {colors.YELLOW}{damage}{colors.RESET} damage!")
            elif eff == 1 :
                print(f"\t{self.name} used {move.name}. It dealt {colors.YELLOW}{damage}{colors.RESET} damage!")
            elif eff < 1 :
                print(f"\t{self.name} used {move.name}, it was {colors.YELLOW}not very effective{colors.RESET}. It dealt {colors.YELLOW}{damage}{colors.RESET} damage!")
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
        
    def gain_exp(self, opponent_pokemon:Pokemon, opponent_trainer=None) :
        bonus = 1.5 if isinstance(opponent_trainer, Opponent) else 1
        base = 5
        lev_diff = opponent_pokemon.level - self.level
        if lev_diff < 0 :
            coeff = 1 + (abs(lev_diff) / 2.5)
            exp = bonus * base / coeff * (1 - self.level / 100) ** 2
        if lev_diff == 0 :
            exp = bonus * base * (1 - self.level / 100) ** 2
        if lev_diff > 0 :
            coef = 1 + (lev_diff / 5)
            exp = bonus * base * coef * (1 - self.level / 100) ** 2
        
        self.exp += exp
        if self.exp > 100 :
            self.level += 1
            self.exp = self.exp - 100
            self.compute_acting_stats()
            print(f"\n{colors.GREEN}{self.nickname} leveled up to level {self.level}!{colors.RESET}")

        return exp
    
    def get_name_battle(self) :
        return f"{self.name} ({self.nickname}) L.{self.level}"
    
    def __str__(self) :
        return f"{self.name} ({self.nickname})"

    def __repr__(self):
        return f"Domestic_Pokemon({self.pokedex_number}, {self.level}, {[move.name for move in self.moves]})"
    
    def get_stats_short(self) :
        return f"[{self.pokedex_number}] {self.name} ({self.nickname}) level {self.level} ({self.exp:.2f} EXP)"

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
        self.badges = []
    
    def add_pokemon(self, pokemon:Pokemon) :
        if (len(self.pokemon_party) < 6) :
            self.pokemon_party.append(pokemon)
        else:
            self.stored_pokemon.append(pokemon)

    def add_badge(self, badge:str) :
        self.badges.append(badge)
        print(f"\n{colors.GREEN}You earned the {badge} badge!{colors.RESET}")
        self.show_badges()
    
    def show_badges(self) :
        all_badges = {
            "Earth Badge": "\033[38;5;94m",     # Brown
            "Boulder Badge": "\033[90m",        # Grey
            "Cascade Badge": "\033[94m",        # Blue
            "Thunder Badge": "\033[93m",        # Yellow
            "Rainbow Badge": "\033[95m",        # Magenta
            "Soul Badge": "\033[96m",           # Cyan
            "Marsh Badge": "\033[92m",          # Green
            "Volcano Badge": "\033[91m",        # Red
        }
        badge_display = "\nYours badges:\n" + "=" * (len(all_badges)*2+1) + "\n"
        for badge in all_badges.keys() :
            if badge in self.badges :
                badge_display += f" {all_badges[badge]}●{colors.RESET}"
            else :
                badge_display += " ○"
        badge_display += " \n" + "=" * (len(all_badges)*2+1)
        print(badge_display)

    def show_profile(self) :
        print(f"\nTrainer: {self.name}\nMoney: {self.money}$")
        self.show_badges()
        print("\nYour Pokemons: ")
        for pkm in self.pokemon_party :
            print(f" - {pkm.get_name_battle()} [{pkm.hp}/{pkm.acting_stats['hp']} HP] ({pkm.exp:.2f} EXP)")
        print("\nYour inventory: ")
        for item, quantity in self.inventory.items() :
            print(f" - {item} x{quantity}")

class Opponent(PokemonTrainer) :
    def __init__(self, location:str, name:str=None, pokemons:list=None) :
        super().__init__()
        if name is not None :
            self.name = name
        else :
            names = ["Brock", "Misty", "Lt. Surge", "Erika", "Koga", "Sabrina", "Blaine", "Giovanni", "Team Rocket Grunt", "Youngster", "Bug Catcher", "Lass", "Swimmer", "Hiker", "Fisherman"]
            self.name = random.choice(names)
        self.money = random.randint(locations_db[location]["money_range"]["min"], locations_db[location]["money_range"]["max"])
        if pokemons is not None :
            self.pokemon_party = [WildPokemon(pkm, location=location) for pkm in pokemons]
        else :
            available_pokemons = [pokedex_number for pokedex_number, stats in pokemons_db.items() if location in stats["locations"]]
            selected_pokemons = random.sample(available_pokemons, random.randint(1, 3))
            for pkm in selected_pokemons :
                self.pokemon_party.append(WildPokemon(pkm, location=location))

class Gym() :
    def __init__(self, location:str) :
        self.location = location
        if "gym" in locations_db[location] :
            self.pkm_type = locations_db[location]["gym"]["type"]
            self.name = locations_db[location]["gym"]["type"]
            self.leader = Opponent(location, name=locations_db[location]["gym"]["gym_leader"]["name"],
                                   pokemons=locations_db[location]["gym"]["gym_leader"]["pokemon"])
            self.trainers = [Opponent(location, name=d["name"], pokemons=d["pokemon"]) for d in locations_db[location]["gym"]["trainers"]]
            self.reward = locations_db[location]["gym"]["reward"]
            self.badge = locations_db[location]["gym"]["badge"]
        else :
            pass

class BattleManager() :
    def __init__(self) :
        self.battle = True
        self.outcome = None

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

    def run(self, player:Player, opponent_pokemon:Pokemon, opponent_trainer:Opponent=None) :
        # Choose the pokemon
        if len(player.pokemon_party) == 1 :
            pokemon_battle = player.pokemon_party[0]
        else :
            available_pokemons = [pokemon for pokemon in player.pokemon_party if pokemon.hp > 0]
            print("\nAvailable Pokemons: ")
            for i, pokemon in enumerate(available_pokemons) :
                print(i+1, ":", pokemon)
            choice_pokemon = self.user_input("int", "Which Pokemon would you like to use? [type the number] ", range(1, len(player.pokemon_party)+1))
            pokemon_battle = available_pokemons[choice_pokemon-1]

        print("\n====== BATTLE STARTS ====== ")
        while self.battle :
            print(f"{pokemon_battle.get_name_battle()} HPs: {colors.YELLOW}{pokemon_battle.hp}{colors.RESET}")
            print(f"{opponent_pokemon.get_name_battle()} HP: {colors.YELLOW}{opponent_pokemon.hp}{colors.RESET}")
            
            # Choose what to do
            options = ["Use a move", "Use an item", "Change pokemon", "Run"]
            print("\nWhat would you like to do?")
            for i, option in enumerate(options) :
                print(i+1, ":", option)
            choice_option =  self.user_input("int", "Choose an option [type the number] ", range(1, len(options)+1))

            # Use move
            if choice_option == 1 : 
                print("\nWhich move would you like to use? [type the number]")
                for i, move in enumerate(pokemon_battle.moves) :
                    print(f"{i+1} : {move} [{move.pp} PP]")
                selected_move = self.user_input("int", "", range(1, len(pokemon_battle.moves)+1))
                selected_move = [move for i, move in enumerate(pokemon_battle.moves) if i+1 == int(selected_move)][0]
                damage = pokemon_battle.use_move(selected_move, opponent_pokemon)
            
            # Use item
            elif choice_option == 2 :
                print("\nAvailable items: ")
                for i, (item, quantity) in enumerate(player.inventory.items()) :
                    print(i+1, ":", item, "x", quantity)
                choice_item = self.user_input("int", "Which item would you like to use? [type the number] ", range(1, len(player.inventory)+1))
                for i, item in enumerate(player.inventory) :
                    if i+1 == choice_item :
                        choice_item = item
                        player.inventory[item] -= 1
                        if player.inventory[item] == 0 :
                            del player.inventory[item]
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
                        player.add_pokemon(new_pokemon)
                        self.outcome = "explore"
                        self.battle = False
                    else :
                        time.sleep(0.4)
                        print("\t...")
                        time.sleep(0.4)
                        print(f"\t{colors.RED}The {opponent_pokemon} escaped!{colors.RESET}")
                        player.inventory["pokeball"] -= 1

                elif items_db[choice_item]["type"] == "healing" :
                    print("\nWhich pokemon would you like to heal? [type the number]: ")
                    for i, pokemon in enumerate(player.pokemon_party) :
                        print(i+1, ":", pokemon)
                    choice_pokemon = self.user_input("int", "", range(1, len(player.pokemon_party)+1))
                    player.pokemon_party[choice_pokemon-1].hp = min(player.pokemon_party[choice_pokemon-1].hp + items_db[choice_item]["effect"],
                                                                    player.pokemon_party[choice_pokemon-1].acting_stats['hp'])
                    print(f"\t{colors.GREEN}{player.pokemon_party[choice_pokemon-1]} has been healed!{colors.RESET}")
            
            # Change pokemon
            elif choice_option == 3 :
                available_pokemons = [pokemon for pokemon in player.pokemon_party if pokemon.hp > 0 and pokemon != pokemon_battle]
                if len(available_pokemons) == 0 :
                    print(f"\t{colors.RED}You don't have any available Pokemon!{colors.RESET}")
                    continue
                else :
                    print("\nChoose a new Pokemon to battle.")
                    for i, pokemon in enumerate(available_pokemons) :
                        print(i+1, ":", pokemon)
                    choice_pokemon = self.user_input("int", "Which Pokemon would you like to use? [type the number] ", range(1, len(player.pokemon_party)+1))
                    pokemon_battle = available_pokemons[choice_pokemon-1]
                    print(f"\n{colors.GREEN}{pokemon_battle} has been selected!{colors.RESET}")
                    
            # Try to run
            else :
                prob_run_away = random.random()
                if prob_run_away < 0.6 :
                    print(f"\t{colors.GREEN}You ran away!{colors.RESET}")
                    self.outcome = "explore"
                    self.battle = False
                else :
                    print(f"\n\t{colors.YELLOW}Your escape failed!{colors.RESET}")
            
            # Opponent turn
            if self.battle and opponent_pokemon.hp > 0 :
                random_move = random.choice(list(opponent_pokemon.moves))
                damage = opponent_pokemon.use_move(random_move, pokemon_battle)
            
            # Your pokemon exhausted
            if pokemon_battle.hp <= 0 :
                print(f"\n{colors.YELLOW}Your Pokemon fainted!{colors.RESET} ")
                healthy_pokemons = [pokemon for pokemon in player.pokemon_party if pokemon.hp > 0]
                if len(healthy_pokemons) == 0 :
                    print(f"\n\t{colors.RED}You lost the battle!{colors.RESET}")
                    print("All your Pokemons are exausted! Returning to the Pokemon Center.")
                    self.battle = False
                    self.outcome = "pokemon_centre"
                else :
                    print("\nChoose a new Pokemon to battle.")
                    for i, pokemon in enumerate(healthy_pokemons) :
                        print(i+1, ":", pokemon)
                    choice_pokemon = self.user_input("int", "Which Pokemon would you like to use? [type the number] ", range(1, len(healthy_pokemons)+1))
                    print(f"\n{colors.GREEN}{healthy_pokemons[choice_pokemon-1]} has been selected!{colors.RESET}")
                    pokemon_battle = healthy_pokemons[choice_pokemon-1]
            
            # Opponent pokemon exhausted
            elif opponent_pokemon.hp <= 0 :
                # Get experience
                exp_gain = pokemon_battle.gain_exp(opponent_pokemon, opponent_trainer)
                print(f"\nYou defeated {opponent_pokemon}! {pokemon_battle.nickname} gained {exp_gain:.2f} exp!")
                if isinstance(opponent_trainer, Opponent) :
                    available_pokemons = [pkmn for pkmn in opponent_trainer.pokemon_party if pkmn.hp > 0]
                    if len(available_pokemons) == 0 :
                        print(f"\n{colors.GREEN}You defeated the trainer {opponent_trainer.name}! You won {opponent_trainer.money}$!{colors.RESET}")
                        player.money += opponent_trainer.money
                        self.outcome = "explore"
                        self.battle = False
                    else :
                        opponent_pokemon = random.choice(available_pokemons)
                        print(f"\n{colors.YELLOW}The trainer {opponent_trainer.name} sent out {opponent_pokemon}!{colors.RESET}", opponent_pokemon.get_stats_short())
                else :
                    print(f"\n{colors.GREEN}You defeated the wild Pokemon!{colors.RESET}")
                    self.outcome = "explore"
                    self.battle = False
            print("")
        print("====== BATTLE ENDS ======== ")

        return self.outcome

if __name__ == "__main__" :
    print(locations_db)
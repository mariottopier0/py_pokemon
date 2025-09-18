import os
import json

class COLORS :
    RED = '\033[38;5;88m'
    GREEN = '\033[38;5;36m'
    YELLOW = '\033[0;38;5;11m'
    GRAY = '\033[38;5;246m'
    RESET = '\033[0m'
colors = COLORS()

def load_dbs() :
    pokemons_db = {}
    with open(os.path.join("json_dbs", "pokemons.json"), "r") as f :
        for line in f :
            p = json.loads(line)
            pokedex_number = p.pop("national_pokedex_number")
            pokemons_db[pokedex_number] = p

    moves_db = {}
    with open(os.path.join("json_dbs", "moves.json"), "r") as f :
        for line in f :
            m = json.loads(line)
            if m["power"] is not None and m["accuracy"] is not None :
                m.pop("effect", None)
                m.pop("effects", None)
                m.pop("changes", None)
                name = m.pop("name")
                moves_db[name] = m

    effects_db = {}
    with open(os.path.join("json_dbs", "type_effectiveness.json"), "r") as f :
        for line in f :
            e = json.loads(line)
            attacking_type = e.pop("attack")
            if attacking_type not in effects_db :
                effects_db[attacking_type] = {e["defend"] : e["effectiveness"]}
            else :
                effects_db[attacking_type].update( {e["defend"] : e["effectiveness"]})

    with open(os.path.join("json_dbs", "locations.json"), "r") as f :
        locations_db = json.load(f)
    
    with open(os.path.join("json_dbs", "items.json"), "r") as f :
        items_db = json.load(f)
    
    return pokemons_db, moves_db, effects_db, locations_db, items_db

if __name__ == "__main__" :
    pokemons_db, moves_db, effects_db, locations_db, items_db = load_dbs()
    print(type(locations_db["Indigo Plateau"]['gym']['trainers'][0]))
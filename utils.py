import yaml
class COLORS :
    RED = '\033[38;5;88m'
    GREEN = '\033[38;5;36m'
    YELLOW = '\033[0;38;5;11m'
    RESET = '\033[0m'
colors = COLORS()

def load_dbs() :
    with open("pokedex_db.yaml", "r") as file :
        pokedex_db = yaml.safe_load(file)

    with open("moves_db.yaml", "r") as file :
        move_db = yaml.safe_load(file)

    with open("items_db.yaml", "r") as file :
        items_db = yaml.safe_load(file)
    
    return pokedex_db, move_db, items_db

import random
from ascii_magic import AsciiArt
from basics import Pokemon_Trainer, Domestic_Pokemon,  Wild_Pokemon, Move, COLORS

colors = COLORS()

def main() :
    # check if there is a save file
    # if there is not initialize a new game and set the initial state to Start
    # if there is load the save file and set the initial state to the last state

    pass

def main() :
    pokeom_logo = AsciiArt.from_image("pokemon_logo.jpg")
    pokeom_logo.to_terminal()
    trainer = Pokemon_Trainer()
    options = {1 : 'Turtwig', 4 : 'Chimchar', 7 : 'Piplup'}
    print(f"\nNice to meet you {trainer.name}, now it's time to choose your first pokemon!")
    print("Here are your options: ")
    for opt in options.values() :
        print(" - ", opt)
    starter = input("Which Pokemon would you like to choose? [type the name] ")
    starter_id = [key for key, value in options.items() if value.lower() == starter][0]
    trainer.add_pokemon(Domestic_Pokemon(starter_id, level=5))
    print("\nYou chose: ", trainer.pokemon_party[0])

    wild_pokemon = Wild_Pokemon(13)
    print(f"\n{colors.YELLOW}A wild Pokemon Appeared!{colors.RESET} ", wild_pokemon)
    if len(trainer.pokemon_party) == 1:
        pokemon_battle = trainer.pokemon_party[0]
    print("\n====== BATTLE STARTS ====== ")
    while pokemon_battle.base_stats['hp'] > 0 and wild_pokemon.base_stats['hp'] > 0 :
        print("Your Pokemon's HP: ", pokemon_battle.base_stats['hp'])
        print("Wild Pokemon's HP: ", wild_pokemon.base_stats['hp'])
        print("Which move would you like to use? [type the move name or the number]")
        for i, move in enumerate(pokemon_battle.moves) :
            print(i+1, ":", move)
        selected_move = input("")
        if selected_move.isdigit() :
            selected_move = [move for i, move in enumerate(pokemon_battle.moves) if i+1 == int(selected_move)][0]
        else:
            selected_move = [move for move in pokemon_battle.moves if move == selected_move][0]
        pokemon_battle.use_move(selected_move, wild_pokemon)
        wild_pokemon.use_move(random.choice(wild_pokemon.moves), pokemon_battle)
        print("")
    print("====== BATTLE ENDS ======== ")
if __name__ == "__main__" :
    main()
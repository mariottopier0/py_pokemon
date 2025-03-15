import random
from utils import Pokemon_Trainer, Trainer_Pokemon,  Wild_Pokemon, Move

def main() :
    trainer = Pokemon_Trainer()
    options = ['Bulbasaur', 'Charmender', 'Squirtle']
    print(f"Nice to meet you {trainer.name}, now it's time to choose your first pokemon!")
    for i, opt in enumerate(options):
        print(i+1, ":", opt)
    choice = int(input('Choose option: [1,2,3] '))
    trainer.add_pokemon(Trainer_Pokemon(choice))
    print("You chose: ", trainer.pokemon_party[0])

    wild_pokemon = Wild_Pokemon(4)
    print("Wild Pokemon Appeared! ", wild_pokemon)
    if len(trainer.pokemon_party) == 1:
        pokemon_battle = trainer.pokemon_party[0]
    while pokemon_battle.base_stats['hp'] > 0 and wild_pokemon.base_stats['hp'] > 0 :
        print("Your Pokemon's HP: ", pokemon_battle.base_stats['hp'])
        print("Wild Pokemon's HP: ", wild_pokemon.base_stats['hp'])
        print("Which move would you like to use? ")
        for i, move in enumerate(pokemon_battle.moves) :
            print(i+1, ":", move)
        selected_move = input("")
        selected_move = [move for move in pokemon_battle.moves if move == selected_move][0]
        pokemon_battle.use_move(selected_move, wild_pokemon)
        wild_pokemon.use_move(random.choice(wild_pokemon.moves), pokemon_battle)

if __name__ == "__main__" :
    main()
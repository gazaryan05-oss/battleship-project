from src.bot_generation import generate_bot_ships
from src.gameplay import Game

def main():
    
    generate_bot_ships(save_path="data/player_ships.csv")
    print("Player ships generated to data/player_ships.csv")

    generate_bot_ships(save_path="data/bot_ships.csv")
    print("Bot ships generated to data/bot_ships.csv")

    game = Game(player_ships_file="data/player_ships.csv",
                bot_ships_file="data/bot_ships.csv",
                game_state_file="data/game_state.csv")
    game.play()

if __name__ == "__main__":
    main()
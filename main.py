from checkers import Checkers, PLAYER_1, PLAYER_2

def play_ai_vs_human():
    game = Checkers()

    print(game)

    
    print(game.legal_moves())


def main():
    play_ai_vs_human()

if __name__ == "__main__":
    main()


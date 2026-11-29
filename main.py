from checkers import Checkers, PLAYER_1, PLAYER_2

def play_ai_vs_human():

    # TODO: have a player play against AI
        # for AI, have it choose a random move from legal_moves()

    # testing output...
    game = Checkers()
    print(game)
    print(game.legal_moves())


def main():
    play_ai_vs_human()

if __name__ == "__main__":
    main()


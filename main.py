import random   # used by the random player and the simulations

from checkers import Checkers, PLAYER_1, PLAYER_2, DRAW, other
from adversarial_search import alphabeta_decision


def move_to_str(move):
    """ turns a move into text using the same 1-based (row,col) labels as the printed board """
    # move is ((row, col), (row, col), ...) with 0-based indexes, so add 1 to each for display
    return " -> ".join(f"({row + 1},{col + 1})" for row, col in move)


def random_move(game):
    """ the random player: picks any legal move """
    return random.choice(game.legal_moves())


def ask_human_move(game):
    """ shows the legal moves as a numbered list and returns the one the person picks,
        or None if they type q to quit """
    moves = game.legal_moves()
    print("Your legal moves, captures are mandatory (row, col):")
    for i, move in enumerate(moves, start=1):       # number the moves starting from 1
        print(f"  {i}: {move_to_str(move)}")
    while True:     # keep asking until we get a valid answer
        choice = input("Pick a move number (or q to quit): ").strip().lower()
        if choice == "q":
            return None
        if choice.isdigit() and 1 <= int(choice) <= len(moves):
            return moves[int(choice) - 1]           # convert the 1-based choice to a list index
        print("That's not a valid choice, try again.")


def print_result(game):
    """ prints who won (or that it was a draw) for a finished game """
    res = game.result()
    if res == DRAW:
        print("Game over: draw.")
    else:
        print(f"Game over: player {res} wins.")


def play_ai_vs_human(human=PLAYER_1, depth_limit = 4):
    # TODO: replace random_move with the Minimax / TD-learning AI
    game = Checkers()
    ai = other(human)
    symbol = {PLAYER_1: "x/X", PLAYER_2: "o/O"}
    print(f"You are player {human} ({symbol[human]}). The AI is player {ai} ({symbol[ai]}).")
    print("Player 1 (x) starts at the top and moves down. Squares are labeled (row, col).")

    while not game.is_terminal():       # keep playing until someone wins or it's a draw
        print()
        print(game)                     # show the board
        if game.player == human:
            move = ask_human_move(game)
            if move is None:            # human typed q
                print("Quitting.")
                return
        else:
            print(f"AI is thinking...")
            move, nodes_visited = alphabeta_decision(game, depth_limit) # AI finds best move after search
            # move = random_move(game)    # AI's turn (swap this line for the real AI later)
            print(f"AI plays: {move_to_str(move)}")
            print(f"Nodes visited: {nodes_visited}")
        game = game.make_move(move)     # make_move returns the NEW game state

    # game is over: show the final board and the result
    print()
    print(game)
    print_result(game)


def main():
    play_ai_vs_human()


if __name__ == "__main__":
    main()
    
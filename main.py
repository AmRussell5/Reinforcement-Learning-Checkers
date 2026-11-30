import random   # used by the random player and the simulations
import time     # used to time the simulations

from checkers import Checkers, PLAYER_1, PLAYER_2, DRAW, other


def move_to_str(move):  # McKinleys work
    """ turns a move into text using the same 1-based (row,col) labels as the printed board """
    # move is ((row, col), (row, col), ...) with 0-based indexes, so add 1 to each for display
    return " -> ".join(f"({row + 1},{col + 1})" for row, col in move)


def random_move(game):  # McKinleys work
    """ the random player: picks any legal move """
    return random.choice(game.legal_moves())


def ask_human_move(game):  # McKinleys work
    """ shows the legal moves as a numbered list and returns the one the person picks,
        or None if they type q to quit """
    moves = game.legal_moves()
    print("Your legal moves (captures are mandatory):")
    for i, move in enumerate(moves, start=1):       # number the moves starting from 1
        print(f"  {i}: {move_to_str(move)}")
    while True:     # keep asking until we get a valid answer
        choice = input("Pick a move number (or q to quit): ").strip().lower()
        if choice == "q":
            return None
        if choice.isdigit() and 1 <= int(choice) <= len(moves):
            return moves[int(choice) - 1]           # convert the 1-based choice to a list index
        print("That's not a valid choice, try again.")


def print_result(game):  # McKinleys work
    """ prints who won (or that it was a draw) for a finished game """
    res = game.result()
    if res == DRAW:
        print("Game over: draw.")
    else:
        print(f"Game over: player {res} wins.")


def play_ai_vs_human(human=PLAYER_1):  # McKinleys work (filled in the original TODO)
    # TODO: replace random_move with the Minimax / TD-learning AI
    game = Checkers()       # start a new game
    ai = other(human)       # the AI plays whichever side the human isn't
    symbol = {PLAYER_1: "x/X", PLAYER_2: "o/O"}
    print(f"You are player {human} ({symbol[human]}). The AI is player {ai} ({symbol[ai]}).")
    print("Player 1 (x) starts at the top and moves down. Squares are labelled (row,col).")

    while not game.is_terminal():       # keep playing until someone wins or it's a draw
        print()
        print(game)                     # show the board
        if game.player == human:
            move = ask_human_move(game)
            if move is None:            # human typed q
                print("Quitting.")
                return
        else:
            move = random_move(game)    # AI's turn (swap this line for the real AI later)
            print(f"AI plays: {move_to_str(move)}")
        game = game.make_move(move)     # make_move returns the NEW game state

    # game is over: show the final board and the result
    print()
    print(game)
    print_result(game)


def simulate_random_games(n=100):  # McKinleys work
    """ plays n random-vs-random games to sanity check the game logic """
    wins = {PLAYER_1: 0, PLAYER_2: 0, DRAW: 0}     # tally of results
    total_plies = 0                                # total moves made across all games
    start = time.time()
    for _ in range(n):
        game = Checkers()
        while not game.is_terminal():
            game = game.make_move(random_move(game))
            total_plies += 1
        wins[game.result()] += 1                   # result() is PLAYER_1, PLAYER_2 or DRAW
    print(f"{n} games in {time.time() - start:.2f}s, average {total_plies / n:.1f} plies per game")
    print(f"player 1 wins: {wins[PLAYER_1]}, player 2 wins: {wins[PLAYER_2]}, draws: {wins[DRAW]}")


def main():  # McKinleys work (added the menu)
    print("1) Play against the AI")
    print("2) Simulate random-vs-random games (sanity check)")
    choice = input("Choose 1 or 2: ").strip()
    if choice == "2":
        simulate_random_games(100)
    else:
        play_ai_vs_human()


if __name__ == "__main__":
    main()
    
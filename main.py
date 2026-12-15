import random   # used by the random player and the simulations
import sys      # used to read the command-line argument (human / ai / rl)
import time     # used to optionally pause between moves in automatic games

from checkers import Checkers, PLAYER_1, PLAYER_2, DRAW, other
from adversarial_search import alphabeta_decision, hand_heuristic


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


def ai_move(game, depth_limit, eval_function=hand_heuristic):
    """ returns the move the AI chooses for the current player and prints it,
        searching with eval_function (the hand heuristic by default, or the
        learned RL evaluation). This is used for both players when the game
        is controlled automatically """
    move, nodes_visited = alphabeta_decision(game, depth_limit, eval_function) # AI finds best move after search
    print(f"Player {game.player} plays: {move_to_str(move)}")
    print(f"Nodes visited: {nodes_visited}")
    return move


def print_result(game):
    """ prints who won (or that it was a draw) for a finished game """
    res = game.result()
    if res == DRAW:
        print("Game over: draw.")
    else:
        print(f"Game over: player {res} wins.")


def play_game(human=None, depth_limit=4, delay=0, rl_player=None, learned_eval=None):
    """ plays one game of checkers, printing the board and each move

        human: None (the default) means both players are controlled
               automatically by the AI. PLAYER_1 or PLAYER_2 means that
               player is controlled by a human instead, and the other
               player is controlled by the AI.
        depth_limit: how deep the AI searches (alpha-beta)
        delay: seconds to pause after each move (0 = play as fast as
               possible; mainly useful for watching automatic games)
        rl_player: if set, this player searches with learned_eval (the
               TD-learned RL evaluation) instead of the hand heuristic;
               the other player still uses the hand-heuristic AI
    """
    game = Checkers()
    if rl_player is not None:
        print(f"RL vs AI: player {rl_player} uses the learned RL evaluation, "
              f"player {other(rl_player)} uses the hand-heuristic AI.")
        print(f"Alpha-beta search depth: {depth_limit}.")
    elif human is None:
        print("AI vs AI: both players are controlled automatically.")
        print(f"Alpha-beta search depth: {depth_limit}.")
    else:
        ai = other(human)
        symbol = {PLAYER_1: "x/X", PLAYER_2: "o/O"}
        print(f"You are player {human} ({symbol[human]}). The AI is player {ai} ({symbol[ai]}).")
        print("Player 1 (x) starts at the top and moves down. Squares are labeled (row, col).")

    move_number = 1   # counts half-moves, starting with player 1's first move
    while not game.is_terminal():       # keep playing until someone wins or it's a draw
        print()
        print(f"Move {move_number}: player {game.player} to move")
        print(game)                     # show the board
        if game.player == human:    # never true when human is None, so both sides are AI
            move = ask_human_move(game)
            if move is None:            # human typed q
                print("Quitting.")
                return
        else:
            # the RL player searches with the learned evaluation, everyone
            # else (including the opponent in RL mode) uses the hand heuristic
            eval_function = learned_eval if (game.player == rl_player
                                             and learned_eval is not None) \
                else hand_heuristic
            move = ai_move(game, depth_limit, eval_function)   # AI's turn
        game = game.make_move(move)     # make_move returns the NEW game state
        move_number += 1
        if delay and not game.is_terminal():
            time.sleep(delay)

    # game is over: show the final board and the result
    print()
    print(game)
    print_result(game)


def play_ai_vs_ai(depth_limit=4, delay=0):
    """ plays a game where both players are automatically controlled by the AI """
    play_game(human=None, depth_limit=depth_limit, delay=delay)


def play_ai_vs_human(human=PLAYER_1, depth_limit=4):
    """ plays a game where one player is human and the other is the AI """
    play_game(human=human, depth_limit=depth_limit)


def play_rl_vs_ai(depth_limit=4, delay=0, weights_path=None):
    """ plays a game where player 1 uses the learned RL evaluation (loaded
        from the trained weights) and player 2 uses the hand-heuristic AI.
        If no trained weights exist yet, prints how to train them instead
        of starting a game """
    # check for the weights before importing anything torch-related, so this
    # message shows up even if PyTorch is not installed yet
    from pathlib import Path
    if weights_path is None:
        weights_path = str(Path(__file__).resolve().with_name("rl_weights.pt"))
    if not Path(weights_path).exists():
        print(f"No trained RL weights found at {weights_path}.")
        print("Train the RL agent first with: python train_rl.py")
        return
    # imported here so the human/ai modes do not need PyTorch installed
    from rl_agent import load_learned_eval
    learned_eval = load_learned_eval(weights_path)
    play_game(human=None, depth_limit=depth_limit, delay=delay,
              rl_player=PLAYER_1, learned_eval=learned_eval)


def print_directions():
    """ prints how to choose who controls player 1 """
    print("Usage: python main.py (human | ai | rl)")
    print("Directions: pass one argument to select who controls player 1:")
    print("  python main.py human   player 1 is controlled by a human (you), player 2 by the AI")
    print("  python main.py ai      player 1 is controlled by the AI (both players are AI)")
    print("  python main.py rl      player 1 is controlled by the RL agent (learned evaluation), player 2 by the AI")


def main(argv=None):
    """ entry point: python main.py (human | ai | rl)

        human: player 1 is controlled by a human, player 2 by the AI
        ai:    both players are controlled automatically by the AI
        rl:    player 1 uses the learned RL evaluation, player 2 by the AI
        With no argument (or an unrecognized one), print directions
        instead of starting a game """
    if argv is None:
        argv = sys.argv
    args = list(argv)
    # argv normally starts with the program name (sys.argv); drop it if
    # present, but allow callers to pass just ["human"] / ["ai"] instead
    if args and args[0].strip().lower() not in ("human", "ai", "rl"):
        args = args[1:]

    controller = args[0].strip().lower() if len(args) == 1 else None
    if controller in ("-h", "--help", "help"):
        print_directions()
        return
    if controller not in ("human", "ai", "rl"):
        if args:
            print(f"Unknown argument: {' '.join(args)}")
        print_directions()
        return

    if controller == "human":
        play_ai_vs_human(human=PLAYER_1)
    elif controller == "rl":
        play_rl_vs_ai()
    else:
        play_ai_vs_ai()


if __name__ == "__main__":
    main()

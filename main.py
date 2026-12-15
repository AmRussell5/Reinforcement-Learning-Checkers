import random   # used by the random player and the simulations
import sys      # used to read the command-line arguments (player 1 type, player 2 type)
import time     # used to optionally pause between moves in automatic games

from checkers import Checkers, PLAYER_1, PLAYER_2, DRAW
from adversarial_search import alphabeta_decision, hand_heuristic

# who can control a player, chosen with the two command-line arguments:
#   human     - a person picks each move
#   heuristic - alpha-beta search with the hand heuristic
#   rl        - alpha-beta search with the learned RL evaluation
#   random    - a legal move picked at random
PLAYER_TYPES = ("human", "heuristic", "rl", "random")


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


def play_game(player1="heuristic", player2="heuristic", depth_limit=4, delay=0,
              weights_path=None):
    """ plays one game of checkers, printing the board and each move

        player1, player2: who controls each player, one of PLAYER_TYPES
               ("human", "heuristic", "rl", "random"). For example
               play_game("rl", "rl") lets both players use the learned
               RL evaluation.
        depth_limit: how deep the searching players (heuristic/rl) search
        delay: seconds to pause after each move (0 = play as fast as
               possible; mainly useful for watching automatic games)
        weights_path: where the trained RL weights live (only needed when
               a player is "rl"); defaults to rl_weights.pt next to this file
    """
    controllers = {PLAYER_1: str(player1).strip().lower(),
                   PLAYER_2: str(player2).strip().lower()}
    for player, controller in controllers.items():
        if controller not in PLAYER_TYPES:
            raise ValueError(f"player {player}: unknown controller {controller!r}, "
                             f"expected one of {PLAYER_TYPES}")

    # load the learned evaluation once if any player needs it; check for the
    # weights before importing anything torch-related, so the message below
    # shows up even if PyTorch is not installed yet
    learned_eval = None
    if "rl" in controllers.values():
        from pathlib import Path
        if weights_path is None:
            weights_path = str(Path(__file__).resolve().with_name("rl_weights.pt"))
        if not Path(weights_path).exists():
            print(f"No trained RL weights found at {weights_path}.")
            print("Train the RL agent first with: python train_rl.py")
            return
        # imported here so the human/heuristic/random modes do not need PyTorch
        from rl_agent import load_learned_eval
        learned_eval = load_learned_eval(weights_path)

    game = Checkers()
    print(f"Player 1 ({controllers[PLAYER_1]}) vs Player 2 ({controllers[PLAYER_2]})")
    print(f"Alpha-beta search depth (heuristic/rl players): {depth_limit}.")
    if "human" in controllers.values():
        symbol = {PLAYER_1: "x/X", PLAYER_2: "o/O"}
        for player in (PLAYER_1, PLAYER_2):
            if controllers[player] == "human":
                print(f"Player {player} ({symbol[player]}) is controlled by a human.")
        print("Player 1 (x) starts at the top and moves down. Squares are labeled (row, col).")

    move_number = 1   # counts half-moves, starting with player 1's first move
    while not game.is_terminal():       # keep playing until someone wins or it's a draw
        print()
        print(f"Move {move_number}: player {game.player} to move")
        print(game)                     # show the board
        controller = controllers[game.player]
        if controller == "human":
            move = ask_human_move(game)
            if move is None:            # human typed q
                print("Quitting.")
                return
        elif controller == "random":
            move = random_move(game)    # any legal move, picked at random
            print(f"Player {game.player} plays: {move_to_str(move)}")
        else:
            # heuristic and rl players both search with alpha-beta; they
            # differ only in the evaluation function used at the leaves
            eval_function = learned_eval if controller == "rl" else hand_heuristic
            move = ai_move(game, depth_limit, eval_function)   # searching player's turn
        game = game.make_move(move)     # make_move returns the NEW game state
        move_number += 1
        if delay and not game.is_terminal():
            time.sleep(delay)

    # game is over: show the final board and the result
    print()
    print(game)
    print_result(game)


def play_ai_vs_ai(depth_limit=4, delay=0):
    """ plays a game where both players are automatically controlled by the
        heuristic AI (kept as a convenience wrapper for play_game) """
    play_game("heuristic", "heuristic", depth_limit=depth_limit, delay=delay)


def play_ai_vs_human(human=PLAYER_1, depth_limit=4):
    """ plays a game where one player is human and the other is the
        heuristic AI """
    if human == PLAYER_2:
        play_game("heuristic", "human", depth_limit=depth_limit)
    else:
        play_game("human", "heuristic", depth_limit=depth_limit)


def play_rl_vs_ai(depth_limit=4, delay=0, weights_path=None):
    """ plays a game where player 1 uses the learned RL evaluation and
        player 2 uses the hand-heuristic AI (the same as
        `python main.py rl heuristic`) """
    play_game("rl", "heuristic", depth_limit=depth_limit, delay=delay,
              weights_path=weights_path)


def print_directions():
    """ prints how to choose who controls each player """
    print("Usage: python main.py (human | heuristic | rl | random) "
          "(human | heuristic | rl | random)")
    print("Directions: pass two arguments: who controls player 1, then who controls player 2.")
    print("  Player types:")
    print("    human      controlled by a human (you)")
    print("    heuristic  controlled by alpha-beta search with the hand heuristic")
    print("    rl         controlled by alpha-beta search with the learned RL evaluation "
          "(needs rl_weights.pt; train with: python train_rl.py)")
    print("    random     controlled by picking a legal move at random")
    print("Examples:")
    print("  python main.py human heuristic     player 1 human, player 2 heuristic")
    print("  python main.py heuristic heuristic both players heuristic")
    print("  python main.py rl heuristic        player 1 rl, player 2 heuristic")
    print("  python main.py rl rl               both players rl")
    print("  python main.py random heuristic    player 1 random, player 2 heuristic")


def main(argv=None):
    """ entry point: python main.py <player 1 type> <player 2 type>

        Each type is one of PLAYER_TYPES: "human", "heuristic", "rl" or
        "random" (for example, `python main.py rl rl` lets both players
        use the learned RL evaluation). With the wrong number of
        arguments, an unrecognized type, or -h/--help, print directions
        instead of starting a game """
    if argv is None:
        argv = sys.argv
    args = list(argv)
    # argv normally starts with the program name (sys.argv); drop it if
    # present, but allow callers to pass just ["rl", "rl"] instead
    if args and str(args[0]).strip().lower() not in PLAYER_TYPES:
        args = args[1:]

    controllers = [str(arg).strip().lower() for arg in args]
    if len(controllers) == 1 and controllers[0] in ("-h", "--help", "help"):
        print_directions()
        return
    if len(controllers) != 2 or any(c not in PLAYER_TYPES for c in controllers):
        if any(c not in PLAYER_TYPES for c in controllers) or len(controllers) > 2:
            print(f"Unknown argument: {' '.join(args)}")
        elif len(controllers) == 1:
            print("Expected two arguments: one for player 1 and one for player 2.")
        print_directions()
        return

    play_game(controllers[0], controllers[1])


if __name__ == "__main__":
    main()

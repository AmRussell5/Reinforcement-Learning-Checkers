""" plays a number of games with player 1 using the chosen evaluation
    against a random player 2, and reports the results, e.g.:
        python evaluate.py 10 heuristic
        python evaluate.py rl 20
    Player 1 is controlled by the given type ("heuristic" or "rl") in
    every game; player 2 always picks a legal move at random. """

import argparse
import random
from pathlib import Path

from checkers import Checkers, PLAYER_1, PLAYER_2, DRAW
from adversarial_search import alphabeta_decision, hand_heuristic

PLAYER_TYPES = ("heuristic", "rl")


def play_one_game(player_type, learned_eval=None, depth_limit=4):
    """ plays one silent game and returns its result (PLAYER_1, PLAYER_2
        or DRAW): player 1 uses player_type, player 2 plays at random """
    eval_function = hand_heuristic if player_type == "heuristic" else learned_eval
    game = Checkers()
    while not game.is_terminal():
        if game.player == PLAYER_1:
            move, _nodes = alphabeta_decision(game, depth_limit, eval_function)
        else:
            move = random.choice(game.legal_moves())
        game = game.make_move(move)
    return game.result()


def evaluate(player_type, num_games, depth_limit=4, seed=None, weights_path=None):
    """ plays num_games of player_type (player 1) vs random (player 2) and
        returns {"games", "player1_wins", "player2_wins", "draws",
        "player1_win_ratio"}. Raises ValueError for an unknown player type
        or a negative game count, and FileNotFoundError if player_type is
        "rl" but no trained weights exist """
    player_type = str(player_type).strip().lower()
    if player_type not in PLAYER_TYPES:
        raise ValueError(f"unknown player type {player_type!r}, expected one of {PLAYER_TYPES}")
    if num_games < 0:
        raise ValueError(f"num_games must be >= 0, got {num_games}")

    learned_eval = None
    if player_type == "rl":
        # check for the weights before importing anything torch-related
        if weights_path is None:
            weights_path = str(Path(__file__).resolve().with_name("rl_weights.pt"))
        if not Path(weights_path).exists():
            raise FileNotFoundError(weights_path)
        from rl_agent import load_learned_eval
        learned_eval = load_learned_eval(weights_path)

    if seed is not None:
        random.seed(seed)

    player1_wins = player2_wins = draws = 0
    for _ in range(num_games):
        result = play_one_game(player_type, learned_eval, depth_limit)
        if result == PLAYER_1:
            player1_wins += 1
        elif result == PLAYER_2:
            player2_wins += 1
        else:
            draws += 1

    return {"games": num_games,
            "player1_wins": player1_wins,
            "player2_wins": player2_wins,
            "draws": draws,
            "player1_win_ratio": player1_wins / num_games if num_games else 0.0}


# alias with a more explicit name
evaluate_games = evaluate


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Play games of player 1 (heuristic or rl) vs player 2 (random) "
                    "and report wins for each player and the win ratio.")
    parser.add_argument("args", nargs="*",
                        help="a number of games and a player type (heuristic or rl), "
                             "in either order, e.g. `10 heuristic` or `rl 20`")
    parser.add_argument("--games", "--num-games", "-n", dest="games", type=int,
                        default=None, help="number of games to play")
    parser.add_argument("--player", "--type", dest="player_type", type=str.lower,
                        choices=PLAYER_TYPES, default=None,
                        help="player 1's type: heuristic or rl")
    parser.add_argument("--depth", type=int, default=4,
                        help="alpha-beta search depth for player 1 (default: 4)")
    parser.add_argument("--seed", "-s", type=int, default=None,
                        help="seed for the random player (default: unseeded)")
    parser.add_argument("--weights", dest="weights_path", default=None,
                        help="path to the trained RL weights (only needed for rl)")
    args = parser.parse_args(argv)

    num_games = args.games
    player_type = args.player_type
    for token in args.args:
        lowered = token.strip().lower()
        if lowered in PLAYER_TYPES:
            if player_type is not None:
                parser.error(f"player type given twice: {token}")
            player_type = lowered
        else:
            try:
                value = int(token)
            except ValueError:
                parser.error(f"unrecognized argument: {token} "
                             f"(expected a number of games and one of {PLAYER_TYPES})")
            if num_games is not None:
                parser.error(f"number of games given twice: {token}")
            num_games = value
    if num_games is None or player_type is None:
        parser.error("expected a number of games and a player type (heuristic or rl), "
                     "e.g. `python evaluate.py 10 heuristic`")
    if num_games < 0:
        parser.error(f"number of games must be >= 0, got {num_games}")

    try:
        summary = evaluate(player_type, num_games, depth_limit=args.depth,
                           seed=args.seed, weights_path=args.weights_path)
    except FileNotFoundError as error:
        print(f"No trained RL weights found at {error}.")
        print("Train the RL agent first with: python train_rl.py")
        return

    ratio = summary["player1_win_ratio"]
    print(f"Playing {summary['games']} games: player 1 ({player_type}) vs player 2 (random)")
    print(f"Player 1 wins: {summary['player1_wins']}")
    print(f"Player 2 wins: {summary['player2_wins']}")
    print(f"Draws: {summary['draws']}")
    print(f"Player 1 win ratio: {ratio:.3f} ({summary['player1_wins']}/{summary['games']})")
    print(f"Player 2 win ratio: {summary['player2_wins'] / summary['games']:.3f} "
          f"({summary['player2_wins']}/{summary['games']})" if summary["games"] else
          "Player 2 win ratio: 0.000 (0/0)")
    if not summary["games"]:
        print("Player 1 win/loss ratio: n/a")
    elif summary["player2_wins"]:
        win_loss = summary["player1_wins"] / summary["player2_wins"]
        print(f"Player 1 win/loss ratio: {win_loss:.3f}")
    else:
        print("Player 1 win/loss ratio: inf")


if __name__ == "__main__":
    main()

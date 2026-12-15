# Reinforcement Learning Checkers

<b>Authors</b>: Katie Park, Amber Russel, McKinley Martsolf

<b>Course</b>: CPSC 323: Machine Learning and Intelligent Systems, Fall 2026

## Overview:
This project teaches a computer program to play checkers using reinforcement learning (RL). Instead of hand-coding strategy, the agent plays many games, mostly against itself, and learns from the outcomes which positions are good and which are bad. Over time it improves its play with no human-written strategy.

### Repository
The repository contains:
1. A complete checkers game engine that enforces the rules of American checkers.
2. A text-based interface where two arguments select who controls each player: `python main.py <player 1 type> <player 2 type>`. Each type is one of `human` (a person picks each move), `heuristic` (alpha-beta search with the hand heuristic), `rl` (alpha-beta search with the learned RL evaluation), or `random` (a legal move picked at random) — for example `python main.py human heuristic`, `python main.py heuristic heuristic` (both players heuristic, so a full game plays itself move by move), `python main.py rl rl` (both players RL), or `python main.py random heuristic`. Running with no argument, one argument, or an unrecognized type prints directions.
3. The learning agent(s) and the evaluation tools used to measure how well they play (see Project Status).

### Training the RL agent
`rl_agent.py` contains a PyTorch value network that learns a checkers evaluation function with temporal-difference (TD(λ)) learning from self-play, using only the final game outcome (+1 win / −1 loss / 0 draw) as reward — no hand-written strategy. Boards are encoded canonically from the perspective of the player to move (own/opponent men and kings on a 4×8×8 input), and the trained network plugs into the existing alpha-beta search in place of the hand heuristic.

Train it (PyTorch required; CPU is sufficient) with:
```
python train_rl.py            # 1000 self-play episodes, saves rl_weights.pt
python train_rl.py --episodes 200 --lambda 0.7
```
Then play with the learned evaluation using `python main.py rl heuristic` (player 1 RL vs. player 2 heuristic), `python main.py rl rl` (both players RL), or any other combination such as `python main.py rl random`. If no trained weights are found, modes using an `rl` player print these instructions instead of starting a game. In testing, the agent trained for 1000 episodes won roughly 80% of games against a random-move player (from either side) and drew sample games against the hand-heuristic minimax.


### Goal
We want to find out how well an agent can learn checkers from experience alone. Specifically, we aim to:
1. Train an agent through self-play using temporal-difference (TD) learning.
2. Measure its improvement against a random-move baseline and, as a stronger benchmark, a Minimax opponent.
3. Compare design choices such as the state representation, reward signal, and training hyperparameters.

## Checkers Rules
Checkers is a two-player game on an 8x8 board. Only the dark squares are used. Each player starts with 12 pieces.
- Moving: On your turn you move one piece diagonally forward onto an empty dark square. Player 1 starts at the top of the board and moves down; Player 2 starts at the bottom and moves up.
- Capturing: If an opponent's piece is diagonally adjacent and the square directly behind it is empty, you can jump over it and remove it from the board.
- Captures are mandatory: If any capture is available, you must make one.
- Multi-jumps: If your piece can keep jumping after a capture, it continues in the same turn. The whole chain counts as one move.
- Kings: A piece that reaches the far row is promoted to a king. Kings can move and jump both forward and backward. In this implementation, a piece that reaches the king row by jumping ends its turn there.
- Winning: You win when your opponent has no legal move, because all their pieces were captured or are blocked.
- Draws: The game is declared a draw after 80 consecutive half-moves (40 per player) with no capture and no non-king piece moved. This guarantees every game ends.

Official game rules found [here](https://www.hasbro.com/common/instruct/Checkers.PDF)
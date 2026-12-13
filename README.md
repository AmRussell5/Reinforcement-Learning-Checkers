# Reinforcement Learning Checkers

<b>Authors</b>: Katie Park, Amber Russel, McKinley Martsolf

<b>Course</b>: CPSC 323: Machine Learning and Intelligent Systems, Fall 2026

## Overview:
This project teaches a computer program to play checkers using reinforcement learning (RL). Instead of hand-coding strategy, the agent plays many games, mostly against itself, and learns from the outcomes which positions are good and which are bad. Over time it improves its play with no human-written strategy.

### Repository
The repository contains:
1. A complete checkers game engine that enforces the rules of American checkers.
2. A text-based interface where an argument selects who controls player 1: `python main.py human` lets a human play player 1 against the AI, and `python main.py ai` lets the AI control both players (AI vs. AI), so a full game plays itself move by move. Running with no argument prints directions.
3. The learning agent(s) and the evaluation tools used to measure how well they play (see Project Status).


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
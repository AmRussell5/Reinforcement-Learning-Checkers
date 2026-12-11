Reinforcement Learning Checkers

Authors: Katie Park, Amber Russel, McKinley Martsolf
Course: CPSC 323: Machine Learning and Intelligent Systems, Fall 2026

Overview:
This project teaches a computer program to play checkers using reinforcement learning (RL). Instead of hand-coding strategy, the agent plays many games, mostly against itself, and learns from the outcomes which positions are good and which are bad. Over time it improves its play with no human-written strategy.

The repository contains:
    - A complete checkers game engine that enforces the rules of American checkers.
    - A text-based interface where a human can play against an AI opponent.
    - The learning agent(s) and the evaluation tools used to measure how well they play (see Project Status).

Goal:
We want to find out how well an agent can learn checkers from experience alone. Specifically, we aim to:
    - Train an agent through self-play using temporal-difference (TD) learning.
    - Measure its improvement against a random-move baseline and, as a stronger benchmark, a Minimax opponent.
    - Compare design choices such as the state representation, reward signal, and training hyperparameters.

Rules of Checkers:
Checkers is a two-player game on an 8x8 board. Only the dark squares are used. Each player starts with 12 pieces.
    - Moving: On your turn you move one piece diagonally forward onto an empty dark square. Player 1 starts at the top of the board and moves down; Player 2 starts at the bottom and moves up.
    - Capturing: If an opponent's piece is diagonally adjacent and the square directly behind it is empty, you can jump over it and remove it from the board.
    - Captures are mandatory: If any capture is available, you must make one.
    - Multi-jumps: If your piece can keep jumping after a capture, it continues in the same turn. The whole chain counts as one move.
    - Kings: A piece that reaches the far row is promoted to a king. Kings can move and jump both forward and backward. In this implementation, a piece that reaches the king row by jumping ends its turn there.
    - Winning: You win when your opponent has no legal move, because all their pieces were captured or are blocked.
    - Draws: The game is declared a draw after 80 consecutive half-moves (40 per player) with no capture and no non-king piece moved. This guarantees every game ends.

The official rules we followed are here:
https://www.hasbro.com/common/instruct/Checkers.PDF
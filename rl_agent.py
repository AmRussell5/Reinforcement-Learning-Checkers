"""A checkers evaluation function learned with temporal-difference (TD) learning.

The value network is trained by self-play: both players choose moves with the
current network (epsilon-greedy), and after each game the network is updated
towards TD(lambda) returns computed from the final outcome only (+1 win,
-1 loss, 0 draw for the player to move). No hand-written features or reward
shaping are used, so the evaluation is learned from experience alone.

The learned evaluation has the same contract as hand_heuristic in
adversarial_search.py: a score from player 1's perspective (positive is good
for player 1), so it can be passed straight to alphabeta_decision.
"""

import random
from pathlib import Path

import torch
import torch.nn as nn

from checkers import Checkers, ROWS, COLS, PLAYER_1, PLAYER_2, DRAW, is_king, owner

# weights are saved next to this file so `python main.py rl` finds them
# no matter which directory it is run from
DEFAULT_WEIGHTS_PATH = str(Path(__file__).resolve().with_name("rl_weights.pt"))

EVAL_SCALE = 1000  # learned values are in [-1, 1]; scale to hand_heuristic range


def encode_board(game):
    """ encodes a position as a 4x8x8 tensor from the perspective of the
        player to move: channel 0 = own men, 1 = own kings,
        2 = opponent men, 3 = opponent kings. When player 2 is to move the
        board is rotated 180 degrees and the players are swapped, so the
        player to move always looks like player 1 (at the top, moving down) """
    board = torch.zeros((4, ROWS, COLS), dtype=torch.float32)
    mover_is_p2 = game.player == PLAYER_2
    for row in range(ROWS):
        for col in range(COLS):
            piece = game.board[row][col]
            piece_owner = owner(piece)
            if piece_owner is None:
                continue
            # do not overwrite the loop variables: row must stay the original
            # row while scanning the rest of this row of the board
            enc_row, enc_col = (ROWS - 1 - row, COLS - 1 - col) if mover_is_p2 \
                else (row, col)
            channel = 0 if piece_owner == game.player else 2
            if is_king(piece):
                channel += 1
            board[channel, enc_row, enc_col] = 1.0
    return board


class CheckersValueNet(nn.Module):
    """ estimates the expected outcome (+1 win / -1 loss / 0 draw) for the
        player to move from a canonical encoded board """

    def __init__(self):
        super().__init__()
        self.network = nn.Sequential(
            nn.Flatten(),
            nn.Linear(4 * ROWS * COLS, 128),
            nn.ReLU(),
            nn.Linear(128, 64),
            nn.ReLU(),
            nn.Linear(64, 1),
            nn.Tanh(),
        )

    def forward(self, x):
        # accept a single board (4, ROWS, COLS) or a batch (B, ROWS, COLS)
        # layers; always return one value per board, shape (B,)
        if x.dim() == 3:
            x = x.unsqueeze(0)
        return self.network(x).squeeze(-1)


class TDLearner:
    """ owns the value network and trains it with TD(lambda) self-play """

    def __init__(self, lr=1e-3, td_lambda=0.8, epsilon_start=0.3,
                 epsilon_end=0.05, seed=None):
        if seed is not None:
            random.seed(seed)
            torch.manual_seed(seed)
        # single-board evaluation does not benefit from multiple threads
        torch.set_num_threads(1)
        self.model = CheckersValueNet()
        self.optimizer = torch.optim.Adam(self.model.parameters(), lr=lr)
        self.loss_function = nn.MSELoss()
        self.td_lambda = td_lambda
        self.epsilon_start = epsilon_start
        self.epsilon_end = epsilon_end
        self.epsilon = epsilon_start

    # ----- evaluation -----

    def value(self, game):
        """ network value of a position for the player to move, in [-1, 1] """
        with torch.no_grad():
            return float(self.model(encode_board(game))[0])

    def learned_eval(self, game):
        """ learned evaluation with the hand_heuristic contract: score from
            player 1's perspective, scaled by EVAL_SCALE. Suitable as the
            eval_function argument of alphabeta_decision """
        if game.is_terminal():
            winner = game.winner()
            if winner == PLAYER_1:
                return float(EVAL_SCALE)
            if winner == PLAYER_2:
                return float(-EVAL_SCALE)
            return 0.0
        value_for_mover = self.value(game)
        return EVAL_SCALE * value_for_mover if game.player == PLAYER_1 \
            else -EVAL_SCALE * value_for_mover

    # ----- move choice during training -----

    def choose_move(self, game):
        """ epsilon-greedy move w.r.t. the network: with probability
            self.epsilon pick a random legal move, otherwise pick the move
            whose successor position the opponent (player to move there)
            values lowest """
        moves = game.legal_moves()
        if self.epsilon > 0 and random.random() < self.epsilon:
            return random.choice(moves)
        moves = moves[:]
        random.shuffle(moves)   # random tie-breaking
        successors = torch.stack([encode_board(game.make_move(move)) for move in moves])
        with torch.no_grad():
            # successor values are for the opponent, so negate them
            values_for_mover = -self.model(successors)
        return moves[int(torch.argmax(values_for_mover))]

    # ----- TD(lambda) update -----

    def play_self_play_game(self):
        """ plays one epsilon-greedy self-play game, returning
            (states, result): the canonical board before every move and the
            final game.result() """
        game = Checkers()
        states = []
        while not game.is_terminal():
            states.append(encode_board(game))
            game = game.make_move(self.choose_move(game))
        return states, game.result()

    def update_from_episode(self, states, result):
        """ one TD(lambda) gradient step on a finished episode. Returns the
            loss (mean squared TD error against the lambda-return targets) """
        if not states:
            return 0.0
        batch = torch.stack(states)
        with torch.no_grad():
            values = self.model(batch)   # value for the mover at each state

        # final outcome for the player to move at each state: players
        # alternate starting with player 1, and rewards flip sign each ply
        targets = torch.empty(len(states))
        if result == DRAW:
            final_rewards = [0.0] * len(states)
        else:
            # rewarding the eventual winner (player `result`) with +1 per state
            final_rewards = [1.0 if (PLAYER_1 if t % 2 == 0 else PLAYER_2) == result
                              else -1.0 for t in range(len(states))]

        # lambda-returns, computed backwards: G_t blends the one-step target
        # -V(s_{t+1}) (next player's value, negated into this player's
        # perspective) with the negated next lambda-return, ending at the
        # final outcome for the last state
        targets[-1] = final_rewards[-1]
        for t in range(len(states) - 2, -1, -1):
            targets[t] = ((1 - self.td_lambda) * -values[t + 1]
                          + self.td_lambda * -targets[t + 1])

        predictions = self.model(batch)
        loss = self.loss_function(predictions, targets)
        self.optimizer.zero_grad()
        loss.backward()
        nn.utils.clip_grad_norm_(self.model.parameters(), max_norm=1.0)
        self.optimizer.step()
        return loss.item()

    # ----- training loop -----

    def train(self, num_episodes, log_every=25):
        """ trains by self-play for num_episodes games, decaying epsilon
            linearly from epsilon_start to epsilon_end, and prints progress """
        history = []
        window_outcomes = []   # +1 player 1 eventually won, -1 player 2, 0 draw
        window_lengths = []
        window_losses = []
        for episode in range(1, num_episodes + 1):
            if num_episodes > 1:
                progress = (episode - 1) / (num_episodes - 1)
            else:
                progress = 1.0
            self.epsilon = self.epsilon_start + progress * (
                self.epsilon_end - self.epsilon_start)

            states, result = self.play_self_play_game()
            loss = self.update_from_episode(states, result)

            outcome = 0 if result == DRAW else (1 if result == PLAYER_1 else -1)
            window_outcomes.append(outcome)
            window_lengths.append(len(states))
            window_losses.append(loss)

            if episode % log_every == 0 or episode == num_episodes:
                avg_outcome = sum(window_outcomes) / len(window_outcomes)
                avg_length = sum(window_lengths) / len(window_lengths)
                avg_loss = sum(window_losses) / len(window_losses)
                print(f"episode {episode}/{num_episodes}: "
                      f"epsilon={self.epsilon:.2f}, "
                      f"avg outcome from player 1 (last {len(window_outcomes)})={avg_outcome:+.2f}, "
                      f"avg game length={avg_length:.0f}, avg loss={avg_loss:.4f}")
                history.append({"episode": episode, "epsilon": self.epsilon,
                                "avg_outcome": avg_outcome,
                                "avg_length": avg_length, "avg_loss": avg_loss})
                window_outcomes, window_lengths, window_losses = [], [], []
        return history

    # ----- checkpoints -----

    def save(self, path=DEFAULT_WEIGHTS_PATH):
        torch.save({"model_state_dict": self.model.state_dict(),
                    "td_lambda": self.td_lambda}, path)

    @classmethod
    def from_checkpoint(cls, path=DEFAULT_WEIGHTS_PATH):
        if not Path(path).exists():
            raise FileNotFoundError(path)
        learner = cls()
        checkpoint = torch.load(path, map_location="cpu", weights_only=True)
        learner.model.load_state_dict(checkpoint["model_state_dict"])
        learner.td_lambda = checkpoint.get("td_lambda", learner.td_lambda)
        learner.model.eval()
        return learner


def load_learned_eval(path=DEFAULT_WEIGHTS_PATH):
    """ loads a trained TDLearner and returns its learned_eval function,
        ready to pass to alphabeta_decision. Raises FileNotFoundError if no
        trained weights exist at path """
    return TDLearner.from_checkpoint(path).learned_eval

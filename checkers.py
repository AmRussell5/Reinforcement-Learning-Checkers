# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
ROWS = 8                # number of rows on the board
COLS = 8                # number of columns on the board
PLAYER_1 = 1            # a regular (non-king) piece belonging to player 1 (starts at top)
PLAYER_2 = 2            # a regular (non-king) piece belonging to player 2 (starts at bottom)
KING_1 = 3              # a PLAYER_1 piece that has been promoted to a king  # McKinleys work
KING_2 = 4              # a PLAYER_2 piece that has been promoted to a king  # McKinleys work
EMPTY_BLACK = "BLACK"   # empty black square on board (the only squares pieces can use)
EMPTY_WHITE = "WHITE"   # empty white square on board (never used by pieces)
DRAW = 0                # value returned by result() when the game is a draw  # McKinleys work

# Game is a draw after this many plies (half-moves) in a row with no capture and no
# non-king piece moved (the standard "40 moves each" rule). Guarantees games end.
NO_PROGRESS_LIMIT = 80  # McKinleys work


# ---------------------------------------------------------------------------
# Small helper functions that work on pieces / players
# ---------------------------------------------------------------------------
def owner(piece):  # McKinleys work
    """ returns PLAYER_1 or PLAYER_2 depending on who owns piece (man or king),
        or None if piece is an empty square """
    if piece in (PLAYER_1, KING_1):    # player 1's man or king
        return PLAYER_1
    if piece in (PLAYER_2, KING_2):    # player 2's man or king
        return PLAYER_2
    return None                        # EMPTY_BLACK / EMPTY_WHITE belong to nobody


def is_king(piece):  # McKinleys work
    """ returns True if piece is a king (of either player) """
    return piece in (KING_1, KING_2)


def other(player):  # McKinleys work
    """ returns the opponent of player """
    return PLAYER_2 if player == PLAYER_1 else PLAYER_1


# ---------------------------------------------------------------------------
# The game
# ---------------------------------------------------------------------------
class Checkers:
    def __init__(self, board=None, player=PLAYER_1, no_progress=0):  # McKinleys work (no_progress + new board setup)
        """ board: 8x8 list of lists, or None for the starting position
            player: whose turn it is
            no_progress: plies since the last capture or non-king move (for the draw rule)
        """
        if board is None:
            # build the starting position
            self.board = []
            for row in range(ROWS):
                line = []
                for col in range(COLS):
                    # black (usable) squares are the ones where row + col is odd
                    if (row + col) % 2 == 0:
                        line.append(EMPTY_WHITE)    # white square, never used
                    elif row < 3:
                        line.append(PLAYER_1)       # top three rows: player 1's pieces
                    elif row > 4:
                        line.append(PLAYER_2)       # bottom three rows: player 2's pieces
                    else:
                        line.append(EMPTY_BLACK)    # middle two rows start empty
                self.board.append(line)
        else:
            # copy the given board row by row so the new game doesn't share lists with the old one
            self.board = [row.copy() for row in board]

        self.player = player            # whose turn it is
        self.no_progress = no_progress  # counter used by the draw rule  # McKinleys work

    # ------------------------------------------------------------------ helpers

    def in_bounds(self, row, col):
        """ returns True if (row, col) is a square on the board """
        return 0 <= row < ROWS and 0 <= col < COLS

    def direction(self, player):
        """ returns the row step a non-king piece of player moves in """
        # PLAYER_1 starts at the top and moves down the board (row increases),
        # PLAYER_2 starts at the bottom and moves up the board (row decreases)
        return 1 if player == PLAYER_1 else -1

    def king_row(self, player):  # McKinleys work
        """ returns the row where a non-king piece of player is promoted to a king """
        # player 1 moves down so promotes on the bottom row, player 2 on the top row
        return ROWS - 1 if player == PLAYER_1 else 0

    def row_steps(self, piece):  # McKinleys work
        """ returns the row steps piece may move in: both ways for kings, forward only otherwise """
        if is_king(piece):
            return (-1, 1)                          # kings go up or down
        return (self.direction(owner(piece)),)      # regular pieces only go forward

    # ------------------------------------------------------------- move making

    def jump_paths(self, board, row, col, piece):  # McKinleys work
        """ returns every complete jump sequence available to piece standing on (row, col),
            as a list of paths. Each path is a list of the squares landed on, in order,
            not including the starting square.
            board is temporarily changed while searching but is restored before returning.
            The caller must have already emptied (row, col) on board.
        """
        player = owner(piece)
        paths = []
        for row_step in self.row_steps(piece):      # directions this piece may move in
            for col_step in (-1, 1):                # left and right
                opp_row, opp_col = row + row_step, col + col_step                # square being jumped over
                jump_row, jump_col = row + 2 * row_step, col + 2 * col_step      # square landed on
                # the jump needs: landing square on the board (which means the jumped
                # square is too), an opponent piece to jump, and an empty landing square
                if not (self.in_bounds(jump_row, jump_col) and
                        owner(board[opp_row][opp_col]) == other(player) and
                        board[jump_row][jump_col] == EMPTY_BLACK):
                    continue

                # temporarily remove the jumped piece so it can't be jumped twice in one chain
                jumped = board[opp_row][opp_col]
                board[opp_row][opp_col] = EMPTY_BLACK

                if not is_king(piece) and jump_row == self.king_row(player):
                    tails = []  # a man reaching the king row is promoted and the turn ends
                else:
                    # otherwise look for further jumps from the landing square (recursion)
                    tails = self.jump_paths(board, jump_row, jump_col, piece)

                board[opp_row][opp_col] = jumped    # put the jumped piece back (restore board)

                if not tails:
                    paths.append([(jump_row, jump_col)])    # chain ends here
                for tail in tails:
                    # chain continues: this landing square followed by each possible continuation
                    paths.append([(jump_row, jump_col)] + tail)
        return paths

    def legal_moves(self):  # McKinleys work (rewritten: kings, multi-jumps, new move format)
        """ returns list of legal moves for the current player.
            A move is a tuple of squares ((row, col), (row, col), ...):
                first square: where the piece starts
                remaining squares: each square it lands on. A normal move has one landing
                square. A jump has one landing square per opponent piece captured, so a
                multi-jump is a single move (the whole chain is one turn).
            Captures are mandatory: if any jump exists, only jumps are returned.
            Non-king pieces move forward only, kings move in all four diagonals.
        """
        board = [row.copy() for row in self.board]  # scratch copy so self.board is never changed
        jumps = []   # all capturing moves found
        steps = []   # all non-capturing moves found
        for row in range(ROWS):
            for col in range(COLS):
                piece = board[row][col]
                if owner(piece) != self.player:
                    continue    # empty square or the opponent's piece, skip

                # --- jumps: empty this piece's square, search for chains, then put it back
                board[row][col] = EMPTY_BLACK
                for path in self.jump_paths(board, row, col, piece):
                    jumps.append(((row, col),) + tuple(path))   # start square + landing squares
                board[row][col] = piece

                # --- normal one-square moves onto empty squares
                for row_step in self.row_steps(piece):
                    for col_step in (-1, 1):
                        new_row, new_col = row + row_step, col + col_step
                        if self.in_bounds(new_row, new_col) and board[new_row][new_col] == EMPTY_BLACK:
                            steps.append(((row, col), (new_row, new_col)))

        # when a player has the opportunity to jump they MUST do so
        return jumps if jumps else steps

    def make_move(self, move):  # McKinleys work (rewritten: kings, promotion, draw counter)
        """ returns a new Checkers state after the current player makes move, with the turn
            switched to the other player. self is not modified.
                move: a legal move as returned by legal_moves()
            Raises ValueError if move is not a legal move for the current player.
            Jumped pieces are removed, and a non-king piece that finishes on the far row
            is promoted to a king.
        """
        # make sure the move is a tuple of tuples so it can be compared with legal_moves()
        move = tuple(tuple(square) for square in move)
        if move not in self.legal_moves():
            raise ValueError(f"{move} is not a legal move for player {self.player}")

        board = [row.copy() for row in self.board]      # work on a copy, self stays unchanged
        start_row, start_col = move[0]
        piece = board[start_row][start_col]             # the piece being moved
        board[start_row][start_col] = EMPTY_BLACK       # it leaves its starting square

        # go through each hop of the move; a hop that moves 2 rows is a jump
        captured = False
        for (from_row, from_col), (to_row, to_col) in zip(move, move[1:]):
            if abs(to_row - from_row) == 2:
                # the jumped piece is on the square halfway between start and landing
                board[(from_row + to_row) // 2][(from_col + to_col) // 2] = EMPTY_BLACK
                captured = True

        # place the piece on its final square, promoting it if it reached the far row
        end_row, end_col = move[-1]
        new_piece = piece
        if not is_king(piece) and end_row == self.king_row(self.player):
            new_piece = KING_1 if self.player == PLAYER_1 else KING_2
        board[end_row][end_col] = new_piece

        # draw-rule counter resets on any capture or non-king move, otherwise goes up by 1
        progress = captured or not is_king(piece)
        no_progress = 0 if progress else self.no_progress + 1

        # return the new state with the turn passed to the other player
        return Checkers(board=board, player=other(self.player), no_progress=no_progress)

    # ------------------------------------------------------------- game status

    def result(self):  # McKinleys work
        """ returns None if the game is still going, otherwise
                PLAYER_1 or PLAYER_2: that player won
                DRAW: the game is a draw
            A player who has no legal moves (no pieces left, or all pieces blocked) loses.
        """
        if len(self.legal_moves()) == 0:
            return other(self.player)       # player to move is stuck, so the opponent wins
        if self.no_progress >= NO_PROGRESS_LIMIT:
            return DRAW                     # too long without a capture or man move
        return None                         # game continues

    def is_terminal(self):  # McKinleys work (rewritten to use result())
        """ returns True if the game is over (win, loss or draw) """
        return self.result() is not None

    def winner(self):  # McKinleys work (rewritten to use result())
        """ returns PLAYER_1 or PLAYER_2 if that player has won, otherwise None
            (None means the game is still going OR it is a draw; use result() to tell apart)
        """
        res = self.result()
        return res if res in (PLAYER_1, PLAYER_2) else None

    def count_pieces(self, player):  # McKinleys work
        """ returns (number of men, number of kings) belonging to player """
        men = kings = 0
        for row in self.board:
            for piece in row:
                if owner(piece) == player:      # only count this player's pieces
                    if is_king(piece):
                        kings += 1
                    else:
                        men += 1
        return men, kings

    # ----------------------------------------------------------------- display

    def __str__(self):  # McKinleys work (new, easier to read board)
        # x / o are men, X / O are kings, "." is an empty square pieces can use
        symbols = {EMPTY_BLACK: ".", EMPTY_WHITE: " ", PLAYER_1: "x", PLAYER_2: "o",
                   KING_1: "X", KING_2: "O"}
        # top border with column numbers 1-8
        lines = ["    " + " ".join(str(col + 1) for col in range(COLS)),
                 "  +" + "-" * (2 * COLS + 1) + "+"]
        # one line per row, starting with the row number 1-8
        for row_num, row in enumerate(self.board):
            lines.append(f"{row_num + 1} | " + " ".join(symbols[piece] for piece in row) + " |")
        # bottom border
        lines.append("  +" + "-" * (2 * COLS + 1) + "+")
        return "\n".join(lines)
    
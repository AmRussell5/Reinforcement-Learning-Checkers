ROWS = 8
COLS = 8
PLAYER_1 = 1
PLAYER_2 = 2
EMPTY_BLACK = "BLACK" # empty black square on board
EMPTY_WHITE = "WHITE" # empty white square on board

class Checkers:
    def __init__(self, board=None, player=PLAYER_1):
        self.board = []

        # initialize initial board 
        if board is None: 
            for row in range(ROWS):
                if row < 3:
                    if(row % 2 == 0):
                        self.board.append([EMPTY_WHITE if col % 2 == 0 else PLAYER_1 for col in range(COLS)])
                    else:
                        self.board.append([EMPTY_WHITE if col % 2 == 1 else PLAYER_1 for col in range(COLS)])
                elif row > 4:
                    if(row % 2 == 0):
                        self.board.append([EMPTY_WHITE if col % 2 == 0 else PLAYER_2 for col in range(COLS)])
                    else:
                        self.board.append([EMPTY_WHITE if col % 2 == 1 else PLAYER_2 for col in range(COLS)])
                else:
                    if(row % 2 == 0):
                        self.board.append([EMPTY_WHITE if col % 2 == 0 else EMPTY_BLACK for col in range(COLS)])
                    else:
                        self.board.append([EMPTY_WHITE if col % 2 == 1 else EMPTY_BLACK for col in range(COLS)])
        else:
            self.board = []
            for row in board:
                self.board.append(row.copy())

        self.player = player

    def legal_moves(self):
        """ returns list of (row, col, (opponent row, opponent col)) of legal moves for current player
                row: row index between 0 and 7 of next move for player
                col: col index beween 0 and 7 of next move for player
                (opponent row, opponent col): if player piece is diagonal to opponent piece with empty spot in the  
                    diagonal right after, (opponent row, opponent col) gives the row and col index of opponent
                    to indicate the position of the opponent's piece to remove from board
                    Set to None if there is not applicable
        
        TODO: legal moves when dealing with king pieces 
                when piece reaches other end, can move forwards AND backwards. non-king pieces
                can only move forwards (to other side of board). Right now, function only deals
                with non-king pieces :(
        
        """
        moves = []
        jumped_moves = []
        for row in range(ROWS):
            for col in range(COLS):
                if self.player == PLAYER_1 and self.board[row][col] == PLAYER_1: # checks PLAYER 1 legal moves
                    # checks empty diagonals
                    if ((row < ROWS - 1 and col < COLS - 1) and (self.board[row + 1][col + 1] == EMPTY_BLACK)):
                        # can move down right
                        moves.append((row + 1, col + 1, None))
                    if ((row < ROWS - 1 and col > 0) and (self.board[row + 1][col - 1] == EMPTY_BLACK)):
                        # can move down left
                        moves.append((row + 1, col - 1, None))
                    
                    # checks if player can jump opponent's piece to empty spot
                    if ((row < ROWS - 2 and col < COLS - 2) and 
                        (self.board[row + 1][col + 1] == PLAYER_2) and 
                        (self.board[row + 2][col + 2] == EMPTY_BLACK)):
                        # can jump opponent piece can move down right
                        jumped_moves.append((row + 2, col + 2, (row + 1, col + 1)))

                    if ((row < ROWS - 2 and col > 1) and 
                        (self.board[row + 1][col - 1] == PLAYER_2) and
                        (self.board[row + 2][col - 2] == EMPTY_BLACK)):
                        # can jump opponent piece and move down left
                        jumped_moves.append((row + 2, col - 2, (row + 1, col - 1)))

                elif self.player == PLAYER_2 and self.board[row][col] == PLAYER_2:
                    # checks empty diagonals
                    if ((row > 0 and col < COLS - 1) and (self.board[row - 1][col + 1] == EMPTY_BLACK)):
                        # can move up right
                        moves.append((row - 1, col + 1, None))
                    if ((row > 0 and col > 0) and (self.board[row - 1][col - 1] == EMPTY_BLACK)):
                        # can move up left
                        moves.append((row - 1, col - 1, None))
                    
                    # checks if player can jump opponent's piece to empty spot
                    if ((row > 1 and col < COLS - 2) and 
                        (self.board[row - 1][col + 1] == PLAYER_1) and 
                        (self.board[row - 2][col + 2] == EMPTY_BLACK)):
                        # can jump opponent piece can move up right
                        jumped_moves.append((row - 2, col + 2, (row - 1, col + 1)))

                    if ((row > 1 and col > 1) and 
                        (self.board[row - 1][col - 1] == PLAYER_1) and
                        (self.board[row - 2][col - 2] == EMPTY_BLACK)):
                        # can jump opponent piece and move up left
                        jumped_moves.append((row - 2, col - 2, (row - 1, col - 1)))

        # when player has opportunity to jump an opponent's piece they MUST do so. If multiple jump opportunities, player given the choice over which opportunity
        if(len(jumped_moves) > 0):
            return list(set(jumped_moves))

        return list(set(moves))

    def in_bounds(self, row, col):
        """ returns True if (row, col) is a square on the board """
        return 0 <= row < ROWS and 0 <= col < COLS

    def direction(self, player):
        """ returns the row step a non-king piece of player moves in """
        # PLAYER_1 starts at the top and moves down the board (row increases),
        # PLAYER_2 starts at the bottom and moves up the board (row decreases)
        return 1 if player == PLAYER_1 else -1

    def jumps_from(self, board, row, col, player):
        """ returns list of (row, col, (opponent row, opponent col)) jumps available
            to the piece at board[row][col], in the same format as legal_moves()
        """
        opponent = PLAYER_2 if player == PLAYER_1 else PLAYER_1
        direction = self.direction(player)
        jumps = []
        for col_step in (-1, 1):
            opponent_row, opponent_col = row + direction, col + col_step
            jump_row, jump_col = row + 2 * direction, col + 2 * col_step
            # jump_row/jump_col in bounds implies opponent_row/opponent_col is too
            if (self.in_bounds(jump_row, jump_col) and
                board[opponent_row][opponent_col] == opponent and
                board[jump_row][jump_col] == EMPTY_BLACK):
                jumps.append((jump_row, jump_col, (opponent_row, opponent_col)))
        return jumps

    def find_source(self, move):
        """ returns (row, col) of the piece that makes move, or None if no such piece
            moves are stored as destinations only, so the starting square is worked
            out from the destination and, for jumps, the position of the jumped piece
        """
        to_row, to_col, opponent = move
        if opponent is not None:
            # the piece started on the square diagonally behind the jumped piece
            return 2 * opponent[0] - to_row, 2 * opponent[1] - to_col

        # a non-jumping move starts one square diagonally behind the destination
        from_row = to_row - self.direction(self.player)
        candidates = [(from_row, from_col) for from_col in (to_col - 1, to_col + 1)
                      if self.in_bounds(from_row, from_col) and
                      self.board[from_row][from_col] == self.player]
        # two pieces can reach the same square, but a move does not record which one
        # moved, so the first candidate is used
        return candidates[0] if candidates else None

    def make_move(self, move):
        """ returns a new Checkers game state after the current player makes move, with
            the turn switched to the other player. self is not modified.
                move: a legal move as returned by legal_moves(), (row, col, (opponent row, opponent col))
                    where (row, col) is the destination square and the last element is the
                    opponent piece being jumped, or None if the move does not jump
            Raises ValueError if move is not a legal move for the current player.
            If the move jumps an opponent piece, the jumped piece is removed and any further
            jumps available to the same piece are made automatically, so the returned state
            never has a half finished jump sequence.
        """
        if len(move) != 3:
            raise ValueError(f"a move is (row, col, opponent) but got {move!r}")
        move = (move[0], move[1], None if move[2] is None else tuple(move[2]))
        if move not in self.legal_moves():
            raise ValueError(f"{move} is not a legal move for player {self.player}")

        from_row, from_col = self.find_source(move)
        if from_row is None:
            raise ValueError(f"could not find the piece that makes move {move}")
        to_row, to_col, opponent = move

        board = [row.copy() for row in self.board]
        board[to_row][to_col] = board[from_row][from_col]
        board[from_row][from_col] = EMPTY_BLACK

        if opponent is not None:
            board[opponent[0]][opponent[1]] = EMPTY_BLACK

            # a piece that jumped keeps jumping while it has another jump available
            row, col = to_row, to_col
            while True:
                jumps = self.jumps_from(board, row, col, self.player)
                if not jumps:
                    break
                # multiple jumps can be available but a move does not record a choice,
                # so the first one found is taken
                jump_row, jump_col, (opponent_row, opponent_col) = jumps[0]
                board[jump_row][jump_col] = board[row][col]
                board[row][col] = EMPTY_BLACK
                board[opponent_row][opponent_col] = EMPTY_BLACK
                row, col = jump_row, jump_col

        # TODO: promote a piece to a king when it reaches the far side of the board
        next_player = PLAYER_2 if self.player == PLAYER_1 else PLAYER_1
        return Checkers(board=board, player=next_player)

    def winner(self):
        # checks if opponent has no more pieces
        for row in range(ROWS):
            for col in range(COLS):
                if self.player == PLAYER_1 and self.board[row][col] == PLAYER_2: return False
                if self.player == PLAYER_2 and self.board[row][col] == PLAYER_1: return False
        
        return True

    def is_terminal(self):
        """ game ends if someone wins or there are no legal moves 
                returns 0 if game is NOT terminal (game continues)
                returns 1 if self.player wins (game ends)
                returns 2 if there is a tie (current player and opponent have no more legal moves)
            """
        if self.winner(): return 1

        next_game = Checkers(self.board, PLAYER_1 if self.player == PLAYER_2 else PLAYER_2)
        
        if len(self.legal_moves()) == 0 and len(next_game.legal_moves()) == 0:
            return 2
        
        return 0



    def __str__(self): 
        # TODO: Change appearance of board, its hard to read/understand
        symbols = {EMPTY_BLACK: "■", EMPTY_WHITE: "□", PLAYER_1: "X", PLAYER_2: "O"}
        lines = []
        for row_num, row in enumerate(self.board):
            line = [str(row_num + 1)]
            for piece in row:
                line.append(symbols[piece])
            lines.append(" ".join(line))
        lines.append("  1 2 3 4 5 6 7 8")
        return "\n".join(lines)
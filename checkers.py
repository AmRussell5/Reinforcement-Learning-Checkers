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
                        moves.append((row + 2, col + 2, (row + 1, col + 1)))

                    if ((row < ROWS - 2 and col > 1) and 
                        (self.board[row + 1][col - 1] == PLAYER_2) and
                        (self.board[row + 2][col - 2] == EMPTY_BLACK)):
                        # can jump opponent piece and move down left
                        moves.append((row + 2, col - 2, (row + 1, col - 1)))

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
                        moves.append((row - 2, col + 2, (row - 1, col + 1)))

                    if ((row > 1 and col > 1) and 
                        (self.board[row - 1][col - 1] == PLAYER_1) and
                        (self.board[row - 2][col - 2] == EMPTY_BLACK)):
                        # can jump opponent piece and move up left
                        moves.append((row - 2, col - 2, (row - 1, col - 1)))

        # TODO: when player has opportunity to jump an opponent's piece they MUST do so. If multiple
            # jump opportunities, player given the choice over which opportunity

        return list(set(moves))

    def make_move(self, move):
        """
        TODO: check if move is legal, return new game state after current player moves, and switch player
        TODO: if move chosen by player skips over opponent's piece, opponent's piece gets discarded and 
            game needs to check if the current player's piece can keep skipping over opponent's piece until

        """
        pass

    def winner(self):
        # TODO: checks if opponent has no more pieces
        pass

    def is_terminal(self):
        # TODO: game ends if someone wins or there are no legal moves
        pass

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
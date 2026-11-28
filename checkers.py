ROWS = 8
COLS = 8
PLAYER_1 = 1
PLAYER_2 = 2
EMPTY_BLACK = "BLACK" # empty black square on board
EMPTY_WHITE = "WHITE" # empty white square on board

class Checkers:
    def __init__(self, player=PLAYER_1):
        self.board = []

        # initialize initial board 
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

        self.player = player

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
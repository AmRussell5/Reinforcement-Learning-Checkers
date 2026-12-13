from checkers import ROWS, COLS, EMPTY_BLACK, EMPTY_WHITE, PLAYER_1, PLAYER_2, is_king, owner

# code follows a lot of HW4 (implemented adversarial searches for Connect Four)

WIN_SCORE = 1000000

def utility(game, depth):
    # reward faster wins and delay unavoidable losses
    winner = game.winner()

    if winner == PLAYER_1:
        return WIN_SCORE - depth
    elif winner == PLAYER_2:
        return -WIN_SCORE + depth
    return 0

def hand_heuristic(game): # a handcrafted heuristic for evaluation against learned evaluation

    """
        1. reward players with more number of players (and those with king pieces scored higher)
            ==> 100 pts for regular player | 150 pts for king player

        2. reward players closer to the other side of the board (closer to getting kings)
            ==> 3 * number of rows away from "home" row (0 for player 1, 7 for player 2)

        3. reward players who keep their side of the row protected (protects from opponent getting king pieces)
            ==> 10 pts per piece still on home row (0 for player 1, 7 for player 2)

       4.  reward players who have central board position (if piece is in middle 
       4x4)
            ==> 5 pts per piece in central board position
    """
    score = 0
    board = game.board

    # in standard 8x8 game, center board position is the 4x4 in middle of board
    center_row_begin = ROWS / 4
    center_row_end = (ROWS / 2) + 1
    center_col_begin = COLS / 4
    center_col_end = (COLS / 2) + 1


    # Reward players with more pieces still on the board
    for row in range(ROWS):
        for col in range(COLS):
            piece = board[row][col]

            if piece == EMPTY_BLACK or piece == EMPTY_WHITE:
                continue

            # evaluates both self and opponent's positions
            sign = 1 if owner(piece) == PLAYER_1 else -1
            
            # pieces that are kings are more heavily rewarded
            if is_king(piece):
                score += sign * 150
            else:
                score += sign * 100

                if owner(piece) == PLAYER_1:
                    score += sign * (row * 3)
                else:
                    score += sign * ((7 - row) * 3)

                if (owner(piece) == PLAYER_1 and row == 0) or (owner(piece) == PLAYER_2 and row == (ROWS - 1)):
                    score += sign * (10)
        
            if (center_row_begin <= row <= center_row_end) and (center_col_begin <= col <= center_col_end):
                score += sign * (5)

    return score

def alphabeta_decision(game, depth_limit, eval_function=hand_heuristic):
    """Choose legal move using alpha-beta pruning
    
    Player 1 maximizes, Player 2 minimizes
    Return (best_action, nodes_visited)
    Root depth is 0; successor depth is 1"""
    best_action = None
    counter = [0]

    alpha = float("-inf")
    beta = float("inf")
    
    for move in game.legal_moves():
        child = game.make_move(move)
        value = alphabeta_value(child, alpha, beta, 1, depth_limit, counter, eval_function)

        if game.player == PLAYER_1 and value > alpha:
            alpha = value
            best_action = move
        elif game.player == PLAYER_2 and value < beta:
            beta = value
            best_action = move
    
    return (best_action, counter[0])


def alphabeta_value(game, alpha, beta, depth, depth_limit, counter, eval_function):
    """Return the alpha-beta value and count visited nodes.

    Check terminal states before the depth cutoff.
    """
    counter[0] += 1

    if game.is_terminal():
        return utility(game, depth)
    if depth >= depth_limit:
        return eval_function(game)
    
    if game.player == PLAYER_1:
        value = float("-inf")

        for move in game.legal_moves():
            value = max(value, alphabeta_value(game.make_move(move), alpha, beta, depth + 1, depth_limit, counter, eval_function))

            if value >= beta:
                return value
            
            alpha = max(alpha, value)

    else:
        value = float("inf")
        
        for move in game.legal_moves():
            value = min(value, alphabeta_value(game.make_move(move), alpha, beta, depth + 1, depth_limit, counter, eval_function))

            if value <= alpha:
                return value
            
            beta = min(beta, value)

    return value
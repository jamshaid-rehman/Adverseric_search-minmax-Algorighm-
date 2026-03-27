"""
============================================================
  LAB: Minimax Algorithm for Tic-Tac-Toe
  Two-player game | Depth = 9, 4, 2 comparison
============================================================
"""

import time
import math

# ─────────────────────────────────────────────
#  Minimax Class
# ─────────────────────────────────────────────
class Minimax:
    def __init__(self, game_state, max_depth=9):
        self.game_state   = game_state    # list of 9 cells: None / 'X' / 'O'
        self.max_depth    = max_depth
        self.nodes_expanded = 0           # Track number of explored nodes

    # ── 1. is_terminal ─────────────────────────────────
    def is_terminal(self, state):
        """
        Check if the game has reached a terminal state (win, lose, draw).
        Returns: 'X', 'O', 'draw', or None (game ongoing).
        """
        WIN_LINES = [
            (0,1,2), (3,4,5), (6,7,8),   # rows
            (0,3,6), (1,4,7), (2,5,8),   # columns
            (0,4,8), (2,4,6)             # diagonals
        ]
        for a, b, c in WIN_LINES:
            if state[a] and state[a] == state[b] == state[c]:
                return state[a]          # 'X' or 'O' wins

        if all(cell is not None for cell in state):
            return 'draw'                # board full, no winner

        return None                      # game still in progress

    # ── 2. utility ─────────────────────────────────────
    def utility(self, state, depth=0):
        """
        Return the utility value of a terminal state.
        Depth bonus rewards faster wins / penalises slower losses.
          +10 + depth  → AI ('O') wins  (faster win = higher score)
          -10 - depth  → Human ('X') wins
           0           → Draw
        """
        result = self.is_terminal(state)
        if result == 'O':    return  10 + depth
        if result == 'X':    return -10 - depth
        return 0

    # ── 3. heuristic ───────────────────────────────────
    def heuristic(self, state):
        """
        Heuristic function for evaluating non-terminal states at depth limit.
        Strategy: count lines open to each player and weight by pieces already placed.
          +score → good for AI ('O')
          -score → good for Human ('X')
        """
        WIN_LINES = [
            (0,1,2),(3,4,5),(6,7,8),
            (0,3,6),(1,4,7),(2,5,8),
            (0,4,8),(2,4,6)
        ]
        score = 0
        for a, b, c in WIN_LINES:
            cells = [state[a], state[b], state[c]]
            o_cnt = cells.count('O')
            x_cnt = cells.count('X')
            if x_cnt == 0:              # line open for O
                score += o_cnt ** 2
            if o_cnt == 0:              # line open for X
                score -= x_cnt ** 2
        return score

    # ── 4. minimax ─────────────────────────────────────
    def minimax(self, state, depth, maximizing_player):
        """
        Implement the Minimax algorithm with depth limiting + heuristic.

        Parameters
        ----------
        state              : current board (list of 9)
        depth              : remaining search depth
        maximizing_player  : True → AI's turn (O), False → Human's turn (X)

        Returns
        -------
        int : evaluated score for this state
        """
        self.nodes_expanded += 1

        # Base cases
        terminal = self.is_terminal(state)
        if terminal is not None:
            return self.utility(state, depth)
        if depth == 0:
            return self.heuristic(state)    # depth limit: fall back to heuristic

        # Legal moves = empty cells
        moves = [i for i, v in enumerate(state) if v is None]

        if maximizing_player:               # AI wants to MAXIMISE score
            best = -math.inf
            for move in moves:
                new_state = state[:]
                new_state[move] = 'O'
                val = self.minimax(new_state, depth - 1, False)
                best = max(best, val)
            return best

        else:                               # Human wants to MINIMISE score
            best = math.inf
            for move in moves:
                new_state = state[:]
                new_state[move] = 'X'
                val = self.minimax(new_state, depth - 1, True)
                best = min(best, val)
            return best

    # ── 5. best_move ───────────────────────────────────
    def best_move(self, state):
        """
        Determine the best move using Minimax.
        Returns dict: { 'move': int, 'score': int,
                        'nodes': int, 'time_ms': float }
        """
        self.nodes_expanded = 0
        t_start = time.perf_counter()

        moves = [i for i, v in enumerate(state) if v is None]
        if not moves:
            return None

        best_score = -math.inf
        best_mv    = moves[0]

        for move in moves:
            new_state = state[:]
            new_state[move] = 'O'
            score = self.minimax(new_state, self.max_depth - 1, False)
            if score > best_score:
                best_score = score
                best_mv    = move

        elapsed_ms = (time.perf_counter() - t_start) * 1000

        return {
            'move'    : best_mv,
            'score'   : best_score,
            'nodes'   : self.nodes_expanded,
            'time_ms' : round(elapsed_ms, 3)
        }


# ─────────────────────────────────────────────
#  Helper: pretty-print board
# ─────────────────────────────────────────────
def print_board(state):
    sym = {None: '.', 'X': 'X', 'O': 'O'}
    print()
    for row in range(3):
        cells = [sym[state[row*3+col]] for col in range(3)]
        print(f"  {cells[0]} | {cells[1]} | {cells[2]}   (indices {row*3} {row*3+1} {row*3+2})")
        if row < 2:
            print("  ---------")
    print()


# ─────────────────────────────────────────────
#  LAB TASK 1 – Empty Board (start of game)
# ─────────────────────────────────────────────
def task1_empty_board():
    print("=" * 60)
    print("  TASK 1 — Empty Board (Start of Game)")
    print("=" * 60)
    state = [None] * 9
    print_board(state)

    for depth in [9, 4, 2]:
        mm     = Minimax(state, max_depth=depth)
        result = mm.best_move(state)
        print(f"  Depth={depth:2d} | Best Move=Cell {result['move']} "
              f"| Nodes={result['nodes']:>8,} | Time={result['time_ms']:>8.3f} ms")
    print()


# ─────────────────────────────────────────────
#  LAB TASK 2 – Mid-game board configurations
# ─────────────────────────────────────────────
CONFIGS = {
    "Mid-game (X must block)": [
        'O',  None, 'X',
        None, 'O',  None,
        'X',  None, None
    ],
    "AI one move from win": [
        'O',  'O',  None,
        'X',  'X',  None,
        None, None, None
    ],
    "Late-game (few moves left)": [
        'X', 'O', 'X',
        'O', 'X', None,
        'O', None, 'O'
    ],
}

def task2_board_configs():
    print("=" * 60)
    print("  TASK 2 — Different Board Configurations")
    print("=" * 60)

    for name, state in CONFIGS.items():
        print(f"\n  Config: {name}")
        print_board(state)
        for depth in [9, 4, 2]:
            mm     = Minimax(state, max_depth=depth)
            result = mm.best_move(state)
            mv     = result['move'] if result else 'N/A'
            nd     = result['nodes'] if result else 0
            tm     = result['time_ms'] if result else 0
            print(f"    Depth={depth:2d} | Best Move=Cell {mv} "
                  f"| Nodes={nd:>8,} | Time={tm:>8.3f} ms")


# ─────────────────────────────────────────────
#  LAB TASK 3 – Depth comparison + analysis
# ─────────────────────────────────────────────
def task3_comparison():
    print()
    print("=" * 60)
    print("  TASK 3 — Depth Comparison & Analysis")
    print("=" * 60)

    # Use the mid-game "X must block" config as reference
    state = CONFIGS["Mid-game (X must block)"]
    print("\n  Reference board:")
    print_board(state)

    rows = []
    ref_move = None
    for depth in [9, 4, 2]:
        mm     = Minimax(state, max_depth=depth)
        result = mm.best_move(state)
        if ref_move is None:
            ref_move = result['move']
        optimal = (result['move'] == ref_move)
        rows.append((depth, result['move'], result['nodes'], result['time_ms'], optimal))

    print(f"  {'Depth':>5}  {'Move':>5}  {'Nodes':>10}  {'Time(ms)':>10}  {'Optimality':>12}")
    print("  " + "-" * 52)
    for d, mv, nd, tm, opt in rows:
        tag = "✅ Optimal" if d == 9 else ("✅ Same"if opt else "⚠️  Different")
        print(f"  {d:>5}  Cell {mv}  {nd:>10,}  {tm:>10.3f}  {tag:>12}")

    print()
    if len(rows) == 3:
        n9, n4, n2 = rows[0][2], rows[1][2], rows[2][2]
        t9, t4, t2 = rows[0][3], rows[1][3], rows[2][3]
        print(f"  Node reduction  d9→d4: {n9/max(n4,1):.1f}x fewer   d9→d2: {n9/max(n2,1):.1f}x fewer")
        print(f"  Time reduction  d9→d4: {t9/max(t4,0.001):.1f}x faster  d9→d2: {t9/max(t2,0.001):.1f}x faster")
        print()
        print("  Analysis:")
        print("  • Depth 9: Explores the full game tree. Always finds the")
        print("    theoretically optimal move. Slowest (exponential in depth).")
        print("  • Depth 4: Sees 4 plies ahead. Uses heuristic at the horizon.")
        print("    Usually matches optimal play; may miss distant traps.")
        print("  • Depth 2: Only 2 plies. Heavy heuristic reliance. Fastest")
        print("    but can choose suboptimal moves, especially in open positions.")
        print()
        print("  Trade-off summary:")
        print("  ┌─────────┬──────────────────┬──────────────────┐")
        print("  │  Depth  │   Performance    │   Optimality     │")
        print("  ├─────────┼──────────────────┼──────────────────┤")
        print("  │    9    │  Slowest         │  Always optimal  │")
        print("  │    4    │  Moderate        │  Usually optimal │")
        print("  │    2    │  Fastest         │  Often suboptimal│")
        print("  └─────────┴──────────────────┴──────────────────┘")


# ─────────────────────────────────────────────
#  RUN ALL TASKS
# ─────────────────────────────────────────────
if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("  MINIMAX ALGORITHM — TIC-TAC-TOE LAB")
    print("  AI = O (Maximizer) | Human = X (Minimizer)")
    print("=" * 60 + "\n")

    task1_empty_board()
    task2_board_configs()
    task3_comparison()

    print("=" * 60)
    print("  Lab complete.")
    print("=" * 60 + "\n")
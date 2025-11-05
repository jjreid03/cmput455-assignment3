# CMPUT 455 Assignment 3 starter code (PoE2)
# Implement the specified commands to complete the assignment
# Full assignment specification on Canvas

import sys
import signal

class CommandInterface:
    # The following is already defined and does not need modification
    # However, you may change or add to this code as you see fit, e.g. adding class variables to init

    def __init__(self):
        # Define the string to function command mapping
    
        self.command_dict = {
            "help"     : self.help,
            "init_game": self.init_game,   # init_game w h p s [board]
            "show"     : self.show,
            "timelimit": self.timelimit,   # timelimit seconds
            "load_patterns"    : self.load_patterns,       # see assignment spec
            "policy_moves"    : self.policy_moves,       # see assignment spec
            "position_evaluation": self.position_evaluation, # see assignment spec
            "move_evaluation": self.move_evaluation, # see assignment spec
            "score"    : self.score,
            "play" : self.play
        }

        # Game state
        self.board = [[None]]
        self.player = 1           # 1 or 2
        self.handicap = 0.0       # P2’s handicap
        self.score_cutoff = float("inf")

        # This variable keeps track of the maximum allowed time to solve a position
        self.timelimit = 1
        
        self.patterns = [] # you may change this

    # Convert a raw string to a command and a list of arguments
    def process_command(self, s):
        
        class TimeoutException(Exception):
            pass
        
        def handler(signum, frame):
            raise TimeoutException("Function timed out.")
        
        s = s.lower().strip()
        if len(s) == 0:
            return True
        command = s.split(" ")[0]
        args = [x for x in s.split(" ")[1:] if len(x) > 0]
        if command not in self.command_dict:
            print("? Uknown command.\nType 'help' to list known commands.", file=sys.stderr)
            print("= -1\n")
            return False
        try:
            signal.signal(signal.SIGALRM, handler)
            signal.alarm(self.timelimit)
            
            return self.command_dict[command](args)
        except TimeoutException:
            print(f"Command '{s}' timed out after {self.timelimit} seconds.", file=sys.stderr)
            print("= -1\n")
            return False
        except Exception as e:
            print("Command '" + s + "' failed with exception:", file=sys.stderr)
            print(e, file=sys.stderr)
            print("= -1\n")
            return False
        finally: 
            signal.alarm(0)

        
    # Will continuously receive and execute commands
    # Commands should return True on success, and False on failure
    # Every command will print '= 1' or '= -1' at the end of execution to indicate success or failure respectively
    def main_loop(self):
        while True:
            s = input()
            if s.split(" ")[0] == "exit":
                print("= 1\n")
                return True
            if self.process_command(s):
                print("= 1\n")

    # List available commands
    def help(self, args):
        for command in self.command_dict:
            if command != "help":
                print(command)
        print("exit")
        return True

    # Helper function for command argument checking
    # Will make sure there are enough arguments, and that they are valid integers
    def arg_check(self, args, template):
        if len(args) < len(template.split(" ")):
            print("Not enough arguments.\nExpected arguments:", template, file=sys.stderr)
            print("Recieved arguments: ", end="", file=sys.stderr)
            for a in args:
                print(a, end=" ", file=sys.stderr)
            print(file=sys.stderr)
            return False
        for i, arg in enumerate(args):
            try:
                args[i] = int(arg)
            except ValueError:
                try:
                    args[i] = float(arg)
                except ValueError:
                    print("Argument '" + arg + "' cannot be interpreted as a number.\nExpected arguments:", template, file=sys.stderr)
                    return False
        return True


    # init_game w h p s [board_str]
    # Note that your init_game function must support initializing the game with a string (this was not necessary in A1).
    # We already have implemented this functionality in our provided init_game function.
    def init_game(self, args):
        # Check arguments
        if len(args) > 4:
            self.board_str = args.pop()
        else:
            self.board_str = ""
        if not self.arg_check(args, "w h p s"):
            return False
        w, h, p, s = args
        if not (1 <= w <= 10000 and 1 <= h <= 10000):
            print("Invalid board size:", w, h, file=sys.stderr)
            return False
        
        #Initialize game state

        self.width = w
        self.height = h
        self.handicap = p
        if s == 0:
            self.score_cutoff = float("inf")
        else:
            self.score_cutoff = s
        
        self.board = []
        for r in range(self.height):
            self.board.append([0]*self.width)
        self.player = 1

        # optional board string to initialize the game state
        if len(self.board_str) > 0:
            board_rows = self.board_str.split("/")
            if len(board_rows) != self.height:
                print("Board string has wrong height.", file=sys.stderr)
                return False
            
            p1_count = 0
            p2_count = 0
            for y, row_str in enumerate(board_rows):
                if len(row_str) != self.width:
                    print("Board string has wrong width.", file=sys.stderr)
                    return False
                for x, c in enumerate(row_str):
                    if c == "1":
                        self.board[y][x] = 1
                        p1_count += 1
                    elif c == "2":
                        self.board[y][x] = 2
                        p2_count += 1
            
            if p1_count > p2_count:
                self.player = 2
            else:
                self.player = 1

        self.timelimit = 1

        return True

    def show(self, args):
        for row in self.board:
            print(" ".join(["_" if v == 0 else str(v) for v in row]))
        return True

    def timelimit(self, args):
        """
        >> timelimit <seconds>
        Sets the wall-clock time limit used by 'solve'.
        - Accepts a single non-negative integer.
        """
        if not self.arg_check(args, "s"):
            return False

        self.timelimit = int(args[0])
        return True
    
    # The following functions do not need to be callable as commands in assignment 2, but implement the PoE2 game environment for you.
    # Feel free to change or modify or replace as needed, your implementation of A1 may provide better optimized methods.
    # These functions work, but are not necessarily computationally efficient.
    # There are different approaches to exploring state spaces, this starter code provides one approach, but you are not required to use these functions.

    def get_moves(self):
        moves = []
        for y in range(self.height):
            for x in range(self.width):
                if self.board[y][x] == 0:
                    moves.append((x, y))
        return moves

    def make_move(self, x, y):
        self.board[y][x] = self.player
        if self.player == 1:
            self.player = 2
        else:
            self.player = 1

    def undo_move(self, x, y):
        self.board[y][x] = 0
        if self.player == 1:
            self.player = 2
        else:
            self.player = 1

    # Returns p1_score, p2_score
    def calculate_score(self):
        p1_score = 0
        p2_score = self.handicap

        # Progress from left-to-right, top-to-bottom
        # We define lines to start at the topmost (and for horizontal lines leftmost) point of that line
        # At each point, score the lines which start at that point
        # By only scoring the starting points of lines, we never score line subsets
        for y in range(self.height):
            for x in range(self.width):
                c = self.board[y][x]
                if c != 0:
                    lone_piece = True # Keep track of the special case of a lone piece
                    # Horizontal
                    hl = 1
                    if x == 0 or self.board[y][x-1] != c: #Check if this is the start of a horizontal line
                        x1 = x+1
                        while x1 < self.width and self.board[y][x1] == c: #Count to the end
                            hl += 1
                            x1 += 1
                    else:
                        lone_piece = False
                    # Vertical
                    vl = 1
                    if y == 0 or self.board[y-1][x] != c: #Check if this is the start of a vertical line
                        y1 = y+1
                        while y1 < self.height and self.board[y1][x] == c: #Count to the end
                            vl += 1
                            y1 += 1
                    else:
                        lone_piece = False
                    # Diagonal
                    dl = 1
                    if y == 0 or x == 0 or self.board[y-1][x-1] != c: #Check if this is the start of a diagonal line
                        x1 = x+1
                        y1 = y+1
                        while x1 < self.width and y1 < self.height and self.board[y1][x1] == c: #Count to the end
                            dl += 1
                            x1 += 1
                            y1 += 1
                    else:
                        lone_piece = False
                    # Anit-diagonal
                    al = 1
                    if y == 0 or x == self.width-1 or self.board[y-1][x+1] != c: #Check if this is the start of an anti-diagonal line
                        x1 = x-1
                        y1 = y+1
                        while x1 >= 0 and y1 < self.height and self.board[y1][x1] == c: #Count to the end
                            al += 1
                            x1 -= 1
                            y1 += 1
                    else:
                        lone_piece = False
                    # Add scores for found lines
                    for line_length in [hl, vl, dl, al]:
                        if line_length > 1:
                            if c == 1:
                                p1_score += 2 ** (line_length-1)
                            else:
                                p2_score += 2 ** (line_length-1)
                    # If all found lines are length 1, check if it is the special case of a lone piece
                    if hl == vl == dl == al == 1 and lone_piece:
                        if c == 1:
                            p1_score += 1
                        else:
                            p2_score += 1

        return p1_score, p2_score
    
    def score(self, args):
        print(self.calculate_score())
    
    # Returns is_terminal, winner
    # Assumes no draws
    def is_terminal(self):
        p1_score, p2_score = self.calculate_score()
        if p1_score >= self.score_cutoff:
            return True, 1
        elif p2_score >= self.score_cutoff:
            return True, 2
        else:
            # Check if the board is full
            for y in range(self.height):
                for x in range(self.width):
                    if self.board[y][x] == 0:
                        return False, 0
            # The board is full, assign the win to the greater scoring player
            if p1_score > p2_score:
                return True, 1
            else:
                return True, 2
    
    
    def show(self, args):
        for row in self.board:
            print(" ".join(["_" if v == 0 else str(v) for v in row]))
        return True
            
    
    def is_pos_avail(self, c, r):
        return self.board[r][c] == 0        
    
    # this function may be modified as needed, but should behave as expected
    def play(self, args):
        '''
            >> play <col> <row>
            Places current player's piece at position (<col>, <row>).
        '''
        if not self.arg_check(args, "x y"):
            return False
        
        try:
            col = int(args[0])
            row = int(args[1])
        except ValueError:
            #print("Illegal move: " + " ".join(args), file=sys.stderr)
            return False
        
        if col < 0 or col >= len(self.board[0]) or row < 0 or row >= len(self.board) or not self.is_pos_avail(col, row):
            raise Exception("Illegal Move")
            
        
        scores = self.calculate_score()
        if scores[0] >= self.score_cutoff or scores[1] >= self.score_cutoff:
            #print("Illegal move: " + " ".join(args), "game ended.", file=sys.stderr)
            return False

        # put the piece onto the board
        self.board[row][col] = self.player

        # compute the score for both players after each round
        self.calculate_score()

        # record the move
        # self.move_history.append((col, row, self.player))

        # switch player
        if self.player == 1:
            self.player = 2
        else:
            self.player = 1

        
        return True
    
        
    
    # new function to be implemented for assignment 3
    def load_patterns(self, args):
        # load_patterns <path>
        if len(args) < 1:
            print("Not enough arguments.\nExpected arguments: path", file=sys.stderr)
            return False
        path = args[0]
        patterns = []
        try:
            with open(path, "r") as f:
                for line in f:
                    line = line.strip()
                    if len(line) == 0 or line.startswith("#"):
                        continue
                    parts = line.split()
                    if len(parts) < 2:
                        continue
                    pat = parts[0]
                    try:
                        w = float(parts[-1])
                    except Exception:
                        # skip malformed weight
                        continue
                    patterns.append((pat, w))
        except Exception as e:
            print(f"Failed to load patterns from '{path}': {e}", file=sys.stderr)
            return False

        # store patterns (pattern string and float weight)
        # also store length for convenience
        self.patterns = [(p, float(w), len(p)) for (p, w) in patterns]
        return True
    
    # new function to be implemented for assignment 3
    def policy_moves(self, args):
        # produce normalized policy probabilities for all legal moves
        # no args expected
        # gather move evaluations
        vals = []
        moves = []
        for y in range(self.height):
            for x in range(self.width):
                if self.board[y][x] == 0:
                    moves.append((x, y))
        if len(moves) == 0:
            print()
            return True

        # compute move evaluations (negated positional evaluation of child)
        for (x, y) in moves:
            self.make_move(x, y)
            v = self._compute_pos_eval()
            self.undo_move(x, y)
            vals.append(-v)

        # normalize into probabilities per formula: (v - min_v + 1) / sum(...)
        min_v = min(vals)
        weights = [v - min_v + 1.0 for v in vals]
        total = sum(weights)
        if total == 0:
            probs = [1.0 / len(weights)] * len(weights)
        else:
            probs = [w / total for w in weights]

        # round to 3 decimals
        probs_rounded = [round(p, 3) for p in probs]
        # print with 3 decimal places
        out = " ".join([f"{p:.3f}" for p in probs_rounded])
        print(out)
        return True
    
    # new function to be implemented for assignment 3
    def move_evaluation(self, args):
        # compute negated positional evaluation for each legal move
        vals = []
        for y in range(self.height):
            for x in range(self.width):
                if self.board[y][x] == 0:
                    # simulate move
                    self.make_move(x, y)
                    v = self._compute_pos_eval()
                    self.undo_move(x, y)
                    vals.append(-v)

        # print values row-wise in order of scanning (we collected in that order)
        parts = []
        for v in vals:
            if float(v).is_integer():
                parts.append(str(int(v)))
            else:
                parts.append(f"{v:.1f}")
        out = " ".join(parts)
        print(out)
        return True
    
    # new function to be implemented for assignment 3
    def position_evaluation(self, args):
        # Compute and print positional evaluation for current position (one decimal)
        v = self._compute_pos_eval()
        print(f"{v:.1f}")
        return True

    # Helper: compute positional evaluation numeric value (float)
    def _compute_pos_eval(self):
        # If no patterns loaded -> 0.0
        if not hasattr(self, 'patterns') or len(self.patterns) == 0:
            return 0.0

        cur_player = self.player
        opp_player = 1 if cur_player == 2 else 2

        # Map board values -> chars 'P','O','_' for on-board
        h = self.height
        w = self.width
        char_grid = [[None]*w for _ in range(h)]
        for yy in range(h):
            for xx in range(w):
                v = self.board[yy][xx]
                if v == 0:
                    char_grid[yy][xx] = '_'
                elif v == cur_player:
                    char_grid[yy][xx] = 'P'
                else:
                    char_grid[yy][xx] = 'O'

        matches = []  # list of (frozenset(coords), weight)

        # generator helper for lines in 4 principal directions
        def generate_lines(dx, dy):
            lines = []  # each item: list of coords (x,y)
            if dx == 1 and dy == 0:
                # rows
                for y in range(h):
                    coords = [(x, y) for x in range(w)]
                    lines.append(coords)
            elif dx == 0 and dy == 1:
                # columns
                for x in range(w):
                    coords = [(x, y) for y in range(h)]
                    lines.append(coords)
            elif dx == 1 and dy == 1:
                # down-right diagonals: starts at top row and left column
                for sx in range(w):
                    coords = []
                    x, y = sx, 0
                    while 0 <= x < w and 0 <= y < h:
                        coords.append((x, y))
                        x += 1; y += 1
                    if len(coords) > 0:
                        lines.append(coords)
                for sy in range(1, h):
                    coords = []
                    x, y = 0, sy
                    while 0 <= x < w and 0 <= y < h:
                        coords.append((x, y))
                        x += 1; y += 1
                    if len(coords) > 0:
                        lines.append(coords)
            elif dx == -1 and dy == 1:
                # down-left diagonals: starts at top row and right column
                for sx in range(w):
                    coords = []
                    x, y = sx, 0
                    while 0 <= x < w and 0 <= y < h:
                        coords.append((x, y))
                        x -= 1; y += 1
                    if len(coords) > 0:
                        lines.append(coords)
                for sy in range(1, h):
                    coords = []
                    x, y = w-1, sy
                    while 0 <= x < w and 0 <= y < h:
                        coords.append((x, y))
                        x -= 1; y += 1
                    if len(coords) > 0:
                        lines.append(coords)
            return lines

        # directions to handle: rows, columns, diag down-right, diag down-left
        directions = [(1,0), (0,1), (1,1), (-1,1)]

        # For each pattern and each direction we will scan all lines
        for pat, weight, plen in self.patterns:
            pad = plen - 1
            pat_chars = list(pat)
            for (dx, dy) in directions:
                lines = generate_lines(dx, dy)
                for coords in lines:
                    m = len(coords)
                    # build sequence of chars for coords
                    seq = [char_grid[y][x] for (x, y) in coords]

                    # build padded coords list: left pads then seq coords then right pads
                    padded_coords = []
                    padded_chars = []

                    # left padding: positions before coords[0]
                    sx, sy = coords[0]
                    for i in range(pad, 0, -1):
                        px = sx - i*dx
                        py = sy - i*dy
                        padded_coords.append((px, py))
                        padded_chars.append('X')

                    # body
                    padded_coords.extend(coords)
                    padded_chars.extend(seq)

                    # right padding: positions after coords[-1]
                    ex, ey = coords[-1]
                    for i in range(1, pad+1):
                        px = ex + i*dx
                        py = ey + i*dy
                        padded_coords.append((px, py))
                        padded_chars.append('X')

                    total_len = len(padded_chars)
                    # scan forward
                    for i in range(0, total_len - plen + 1):
                        ok = True
                        match_coords = []
                        for k in range(plen):
                            pch = pat_chars[k]
                            cch = padded_chars[i+k]
                            coord = padded_coords[i+k]
                            # determine if coord is on-board
                            xk, yk = coord
                            onboard = (0 <= xk < w and 0 <= yk < h)
                            if pch == 'P':
                                if not onboard or cch != 'P':
                                    ok = False; break
                            elif pch == 'O':
                                if not onboard or cch != 'O':
                                    ok = False; break
                            elif pch == '_':
                                if not onboard or cch != '_':
                                    ok = False; break
                            elif pch == '*':
                                if not onboard or cch not in ('P','O','_'):
                                    ok = False; break
                            elif pch == 'X':
                                if onboard:
                                    ok = False; break
                            else:
                                ok = False; break
                            match_coords.append(coord)
                        if ok:
                            matches.append((frozenset(match_coords), weight))

                    # scan reversed (to capture opposite direction)
                    # reversed coords/chars
                    padded_coords_rev = list(reversed(padded_coords))
                    padded_chars_rev = list(reversed(padded_chars))
                    for i in range(0, total_len - plen + 1):
                        ok = True
                        match_coords = []
                        for k in range(plen):
                            pch = pat_chars[k]
                            cch = padded_chars_rev[i+k]
                            coord = padded_coords_rev[i+k]
                            xk, yk = coord
                            onboard = (0 <= xk < w and 0 <= yk < h)
                            if pch == 'P':
                                if not onboard or cch != 'P':
                                    ok = False; break
                            elif pch == 'O':
                                if not onboard or cch != 'O':
                                    ok = False; break
                            elif pch == '_':
                                if not onboard or cch != '_':
                                    ok = False; break
                            elif pch == '*':
                                if not onboard or cch not in ('P','O','_'):
                                    ok = False; break
                            elif pch == 'X':
                                if onboard:
                                    ok = False; break
                            else:
                                ok = False; break
                            match_coords.append(coord)
                        if ok:
                            matches.append((frozenset(match_coords), weight))

        # Now apply subset and identical-set filtering rules
        # For identical coord sets keep max weight
        coords_to_weight = {}
        for s, w in matches:
            if s in coords_to_weight:
                if w > coords_to_weight[s]:
                    coords_to_weight[s] = w
            else:
                coords_to_weight[s] = w

        coord_sets = list(coords_to_weight.items())  # list of (set, weight)

        # Discard any set that is a strict subset of another set
        final_weights = []
        n = len(coord_sets)
        for i in range(n):
            si, wi = coord_sets[i]
            is_subset = False
            for j in range(n):
                if i == j:
                    continue
                sj, wj = coord_sets[j]
                if si != sj and si.issubset(sj):
                    is_subset = True
                    break
            if not is_subset:
                final_weights.append(wi)

        return sum(final_weights)
    
   
if __name__ == "__main__":
    interface = CommandInterface()
    interface.main_loop()
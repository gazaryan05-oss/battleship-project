import csv
from pathlib import Path
import random
from colorama import init, Fore, Style
from .utils import neighbors8, neighbors4, index_to_coord, coord_to_index, ROWS, COLS

init(autoreset=True)

UNKNOWN = '~'
MISS = 'O'
HIT = 'X'
SHIP = 'S'  

def read_ships_csv(path):
    ships = []
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            coords = row["coords"].split(";")
            ship = []
            for c in coords:
                r,c = coord_to_index(c)
                ship.append((r,c))
            ships.append(ship)
    return ships

def set_of_cells(ships):
    s = set()
    for ship in ships:
        for cell in ship:
            s.add(cell)
    return s

class View:
    def __init__(self):
        self.grid = [[UNKNOWN for _ in range(COLS)] for _ in range(ROWS)]
    def mark_miss(self, r,c):
        if self.grid[r][c] == UNKNOWN:
            self.grid[r][c] = MISS
    def mark_hit(self, r,c):
        self.grid[r][c] = HIT
    def tried(self, r,c):
        return self.grid[r][c] != UNKNOWN
    def serialize(self):
        return "|".join("".join(self.grid[r]) for r in range(ROWS))
    def print_for_player(self):
        header = "   " + " ".join(f"{i+1:2}" for i in range(COLS))
        print(header)
        for r in range(ROWS):
            rowlabel = chr(ord('A') + r)
            print(f"{rowlabel}  " + " ".join(self.grid[r]))

class BotAI:
    def __init__(self):
        self.untested = [(r,c) for r in range(ROWS) for c in range(COLS)]
        random.shuffle(self.untested)
        self.targets = []
        self.hits = []

    def pick(self):
        while self.targets:
            t = self.targets.pop(0)
            if t in self.untested:
                self.untested.remove(t)
                return t
        return self.untested.pop()

    def on_hit(self, cell):
        self.hits.append(cell)
        r,c = cell
        cand = [nb for nb in neighbors4(r,c)]
        random.shuffle(cand)
        for p in cand:
            if p not in self.targets:
                self.targets.append(p)

    def on_sink(self):
        self.targets = []
        self.hits = []

class Game:
    def __init__(self, player_ships_file, bot_ships_file, game_state_file="data/game_state.csv"):
        self.player_ships = read_ships_csv(player_ships_file)
        self.bot_ships = read_ships_csv(bot_ships_file)
        self.player_cells = set_of_cells(self.player_ships)
        self.bot_cells = set_of_cells(self.bot_ships)
        self.player_remaining = [set(s) for s in self.player_ships]
        self.bot_remaining = [set(s) for s in self.bot_ships]
        self.player_view = View()
        self.bot_view = View()
        self.bot_ai = BotAI()
        self.turn = 0
        self.game_state_file = game_state_file
        Path(game_state_file).parent.mkdir(parents=True, exist_ok=True)
        with open(game_state_file, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["turn","player_move","player_result","bot_move","bot_result","player_view","bot_view"])

    def save_state(self, p_move, p_res, b_move, b_res):
        with open(self.game_state_file, "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([self.turn, p_move or "", p_res or "", b_move or "", b_res or "", self.player_view.serialize(), self.bot_view.serialize()])

    def print_boards(self):
        CELL_WIDTH = 3

        def print_numbers():
            print("   ", end="")
            for number in range(1, 11):
                print(f"{number:^{CELL_WIDTH}}", end="")
            print()

        print("\nYour board:")
        print_numbers()
        for row in range(ROWS):
            letter = chr(ord('A') + row)
            print(f"{letter}  ", end="")
            for col in range(COLS):
                if (row, col) in self.player_cells:
                    symbol = Fore.RED + "X" + Style.RESET_ALL if self.bot_view.grid[row][col] == HIT else "S"
                else:
                    symbol = self.bot_view.grid[row][col]
                print(f"{symbol:^{CELL_WIDTH}}", end="")
            print()

        print("\nOpponent board:")
        print_numbers()
        for row in range(ROWS):
            letter = chr(ord('A') + row)
            print(f"{letter}  ", end="")
            for col in range(COLS):
                symbol = self.player_view.grid[row][col]
                print(f"{symbol:^{CELL_WIDTH}}", end="")
            print()

    def player_turn(self):
        while True:
            s = input("Your move (like A5): ").strip()
            try:
                r,c = coord_to_index(s)
            except:
                print("Bad coordinate")
                continue
            if self.player_view.tried(r,c):
                print("Already tried")
                continue
            break

        if (r,c) in self.bot_cells:
            self.player_view.mark_hit(r,c)
            for ship in self.bot_remaining:
                if (r,c) in ship:
                    ship.remove((r,c))
                    if len(ship) == 0:
                        for orig in self.bot_ships:
                            if (r,c) in orig:
                                for sc in orig:
                                    for nb in neighbors8(sc[0], sc[1]):
                                        self.player_view.mark_miss(nb[0], nb[1])
                                break
                        res = "sank"
                    else:
                        res = "hit"
                    break
        else:
            self.player_view.mark_miss(r,c)
            res = "miss"
        return index_to_coord(r,c), res

    def bot_turn(self):
        r,c = self.bot_ai.pick()
        while self.bot_view.tried(r,c):
            r,c = self.bot_ai.pick()

        if (r,c) in self.player_cells:
            self.bot_view.mark_hit(r,c)
            for ship in self.player_remaining:
                if (r,c) in ship:
                    ship.remove((r,c))
                    if len(ship) == 0:
                        for orig in self.player_ships:
                            if (r,c) in orig:
                                for sc in orig:
                                    for nb in neighbors8(sc[0], sc[1]):
                                        self.bot_view.mark_miss(nb[0], nb[1])
                                break
                        self.bot_ai.on_sink()
                        res = "sank"
                    else:
                        self.bot_ai.on_hit((r,c))
                        res = "hit"
                    break
        else:
            self.bot_view.mark_miss(r,c)
            res = "miss"
        return index_to_coord(r,c), res

    def check_winner(self):
        player_alive = any(len(s) > 0 for s in self.player_remaining)
        bot_alive = any(len(s) > 0 for s in self.bot_remaining)
        if not player_alive:
            return "bot"
        if not bot_alive:
            return "player"
        return None

    def play(self):
        print("Game start! Moves like A1..J10. Ctrl+C to quit.")
        while True:
            self.turn += 1
            print("\n" + "="*8 + f" TURN {self.turn} " + "="*8)
            p_move, p_res = self.player_turn()
            print("You fired", p_move, "->", p_res)
            winner = self.check_winner()
            b_move = b_res = None
            if not winner:
                b_move, b_res = self.bot_turn()
                print("Bot fired", b_move, "->", b_res)
            self.save_state(p_move, p_res, b_move, b_res)
            self.print_boards()
            winner = self.check_winner()
            if winner:
                print(Fore.GREEN + "You win! 🎉" if winner=="player" else Fore.RED + "Bot wins! 😢")
                break
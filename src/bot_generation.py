import random, csv
from pathlib import Path
from .utils import neighbors8, make_ship, ROWS, COLS, index_to_coord


SHIP_SIZES = [4,3,3,2,2,2,1,1,1,1]

def can_place(cells, occupied, forbidden):
    
    for c in cells:
        if c in occupied or c in forbidden:
            return False
    return True

def generate_layout():
    
    while True:
        occupied = set()
        forbidden = set()
        ships = []
        ok = True
        for size in SHIP_SIZES:
            placed = False
            for attempt in range(300):
                if size == 1:
                    r = random.randrange(0, ROWS)
                    c = random.randrange(0, COLS)
                    cells = [(r,c)]
                else:
                    orient = random.choice(['H','V'])
                    if orient == 'H':
                        r = random.randrange(0, ROWS)
                        c = random.randrange(0, COLS - size + 1)
                    else:
                        r = random.randrange(0, ROWS - size + 1)
                        c = random.randrange(0, COLS)
                    try:
                        cells = make_ship(r, c, size, orient)
                    except:
                        continue
                if can_place(cells, occupied, forbidden):
                    ships.append(cells)
                    for cell in cells:
                        occupied.add(cell)
                        for nb in neighbors8(cell[0], cell[1]):
                            forbidden.add(nb)
                    placed = True
                    break
            if not placed:
                ok = False
                break
        if ok:
            return ships

def save_ships_csv(ships, path="data/bot_ships.csv"):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["ship_id","size","coords"])
        for i, ship in enumerate(ships, start=1):
            coords = ";".join(index_to_coord(r,c) for r,c in ship)
            writer.writerow([i, len(ship), coords])

def generate_bot_ships(save_path="data/bot_ships.csv"):
    ships = generate_layout()
    save_ships_csv(ships, save_path)
    return ships


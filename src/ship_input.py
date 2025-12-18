import csv
from pathlib import Path
from .utils import coord_to_index, index_to_coord, neighbors8, make_ship_cells

SHIP_SIZES = [4,3,3,2,2,2,1,1,1,1]

def interactive_player_ships_from_user(save_path="data/player_ships.csv"):
    print("You will place ships in order:", SHIP_SIZES)
    placed_cells = set()   
    forbidden = set()      
    ships = []             

    for i, size in enumerate(SHIP_SIZES, start=1):
        while True:
            try:
                if size == 1:
                    text = input(f"Ship #{i} size 1 - enter coordinate (example A1): ").strip()
                    r, c = coord_to_index(text)
                    cells = [(r, c)]
                else:
                    text = input(f"Ship #{i} size {size} - enter START and orientation (e.g. B2 H): ").strip()
                    parts = text.split()
                    if len(parts) != 2:
                        raise ValueError("Give START and H/V")
                    start = parts[0]
                    orient = parts[1].upper()
                    r, c = coord_to_index(start)
                    cells = make_ship_cells(r, c, size, orient)

               
                for cell in cells:
                    if cell in placed_cells:
                        raise ValueError("This overlaps another ship.")
                    if cell in forbidden:
                        raise ValueError("This touches another ship (not allowed).")

                
                ships.append(cells)
                for cell in cells:
                    placed_cells.add(cell)
                    
                    for nb in neighbors8(cell[0], cell[1]):
                        forbidden.add(nb)
                break
            except Exception as e:
                print("Invalid input:", e)
                print("Try again.")

    
    Path(save_path).parent.mkdir(parents=True, exist_ok=True)
    with open(save_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["ship_id","size","coords"])
        for idx, cells in enumerate(ships, start=1):
            coords = ";".join(index_to_coord(r, c) for r, c in cells)
            writer.writerow([idx, len(cells), coords])
    print("Saved player ships to:", save_path)
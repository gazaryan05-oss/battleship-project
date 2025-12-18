ROWS = 10
COLS = 10
LETTERS = "ABCDEFGHIJ"  

def coord_to_index(s):

    s = s.strip().upper()
    if len(s) < 2:
        raise ValueError("Bad coordinate")
    row = s[0]
    col_str = s[1:]
    if row not in LETTERS:
        raise ValueError("Row must be A-J")
    try:
        col = int(col_str)
    except:
        raise ValueError("Column must be number 1-10")
    if not (1 <= col <= COLS):
        raise ValueError("Column must be 1-10")
    return LETTERS.index(row), col - 1

def index_to_coord(r, c):
   
    return f"{LETTERS[r]}{c+1}"

def in_bounds(r, c):
    return 0 <= r < ROWS and 0 <= c < COLS

def neighbors8(r, c):
    
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if dr == 0 and dc == 0:
                continue
            rr, cc = r + dr, c + dc
            if in_bounds(rr, cc):
                yield rr, cc

def neighbors4(r, c):
   
    for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
        rr, cc = r + dr, c + dc
        if in_bounds(rr, cc):
            yield rr, cc

def make_ship(start_r, start_c, length, orient):
    
    cells = []
    if orient == 'H':
        for i in range(length):
            r, c = start_r, start_c + i
            if not in_bounds(r, c):
                raise ValueError("Ship is outside board")
            cells.append((r, c))
    elif orient == 'V':
        for i in range(length):
            r, c = start_r + i, start_c
            if not in_bounds(r, c):
                raise ValueError("Ship is outside board")
            cells.append((r, c))
    else:
        raise ValueError("Orientation must be 'H' or 'V'")
    return cells
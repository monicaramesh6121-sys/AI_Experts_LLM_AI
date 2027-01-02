# did you mean?

"""
"Did You Mean?" - NLP Activity 7 (full solution)
Grades 8-12 | Python 3, standard library only

Food apps get "biriyani", "panner tika" and "cske" all day long and still
find the right dish. The trick is EDIT DISTANCE: the smallest number of
single-letter fixes (insert, delete, change) that turn one word into another.
We compute it with dynamic programming: a table where every cell reuses
the answers already worked out in the cells next to it.

⚠️ WARNINGS - read before running:
⚠️ 1. Save this file as did_you_mean.py: the web page (did_you_mean_app.py) imports it by this exact name.
⚠️    Module names can't have dots, spaces or "(1)" in them.
⚠️ 2. USE_KEYBOARD and USE_SWAPS are the two upgrades. The A/B/C test switches them on and off itself.
⚠️ 3. Run with:  python did_you_mean.py   (type 'quit' to stop the live search)
"""

# Orders this month in our (made-up) food app. Used to break ties.
MENU = {
    "pizza": 950, "pasta": 420, "burger": 880, "fries": 760, "tacos": 310,
    "sushi": 280, "ramen": 260, "biryani": 990, "paneer tikka": 540,
    "butter chicken": 610, "masala dosa": 470, "idli": 350, "samosa": 640,
    "pav bhaji": 380, "momos": 720, "noodles": 590, "fried rice": 500,
    "sandwich": 450, "salad": 230, "pancakes": 210, "waffles": 190,
    "brownie": 330, "cake": 300, "coke": 800, "coffee": 670, "tea": 560,
    "mango lassi": 400, "ice cream": 690, "milkshake": 360, "nachos": 270,
}

# Upgrade 1: typing a NEIGHBOURING key costs only 0.5
USE_KEYBOARD = True
# Upgrade 2: swapped letters (noodels) cost 1, not 2
USE_SWAPS = True

# The three rows of letters on a keyboard
KEY_ROWS = ["qwertyuiop", "asdfghjkl", "zxcvbnm"]
# Each key's (row, column) position, e.g. "a" -> (1, 0)
KEY_POS = {key: (row, col) for row, keys in enumerate(KEY_ROWS) for col, key in enumerate(keys)}


# ---------------------------------------------------------------
# Step 1: How much does it cost to change letter x into letter y?
# ---------------------------------------------------------------
def are_neighbours(x, y):
    # Not neighbours if they're the same key, or either isn't a letter key (such as a space)
    if x == y or x not in KEY_POS or y not in KEY_POS: return False
    # Look up both keys' positions
    (r1, c1), (r2, c2) = KEY_POS[x], KEY_POS[y]
    # Neighbours if they're at most one row and one column apart
    return abs(r1 - r2) <= 1 and abs(c1 - c2) <= 1


def change_cost(x, y):
    # Same letter: no change needed (0); a neighbouring key: likely fat-finger typo (0.5); otherwise 1
    return 0 if x == y else 0.5 if USE_KEYBOARD and are_neighbours(x, y) else 1


# ---------------------------------------------------------------
# Step 2: The edit-distance table
#   table[i][j] = cost to turn the first i letters of a
#                 into the first j letters of b
# ---------------------------------------------------------------
def build_table(a, b):
    # Start the grid: the first column is "delete all i letters" (i), the first row is "insert all j letters" (j)
    table = [[i if j == 0 else j if i == 0 else 0 for j in range(len(b) + 1)] for i in range(len(a) + 1)]
    # Fill every other cell, row by row
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            # Cheapest of: delete (cell above + 1), insert (cell to the left + 1), change (diagonal + letter cost)
            table[i][j] = min(table[i - 1][j] + 1, table[i][j - 1] + 1, table[i - 1][j - 1] + change_cost(a[i - 1], b[j - 1]))
            # Upgrade 2: "el" typed as "le" is ONE mistake, taken from two cells back diagonally, plus 1
            if USE_SWAPS and i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                table[i][j] = min(table[i][j], table[i - 2][j - 2] + 1)
    # Send back the whole grid
    return table


def edit_distance(a, b):
    # The answer is the bottom-right cell of the grid
    return build_table(a, b)[-1][-1]


def print_table(a, b):
    # Print the grid so you can check the one you filled in on paper
    table = build_table(a, b)
    # Top row: the letters of b, 5 characters wide each
    print("        " + "".join(f"{ch:>5}" for ch in b))
    # Each row: its letter of a (blank for the first row), then its numbers (":g" drops extra zeros)
    for i, row in enumerate(table): print(f"   {a[i - 1] if i else ' ':>2}" + "".join(f"{v:>5g}" for v in row))


# ---------------------------------------------------------------
# Step 3: Rank every dish. Closest first; ties go to the more popular dish.
# ---------------------------------------------------------------
def suggest(query, k=5):
    # Clean the search: lowercase, no spaces at the ends
    query = query.lower().strip()
    # Sort dishes by distance, then by MORE orders first (minus sign), and keep the top k
    ranked = sorted(MENU, key=lambda dish: (edit_distance(query, dish), -MENU[dish], dish))[:k]
    # Send back (dish, distance, orders) for each
    return [(dish, edit_distance(query, dish), MENU[dish]) for dish in ranked]


def max_typos(query):
    # Longer searches are allowed more mistakes: 1 per 4 letters, at least 1
    return max(1, len(query) // 4)


def did_you_mean(query):
    # Clean the search
    query = query.lower().strip()
    # Spelled exactly right: just show it
    if query in MENU: return query, f"Showing results for {query}"
    # The single closest dish (empty only if suggest() isn't finished yet)
    best = suggest(query, k=1)
    if not best: return None, "Search isn't working yet - finish suggest()!"
    # Unpack the closest dish and its distance
    dish, dist, _ = best[0]
    # Close enough: suggest it; too far: no match
    return (dish, f"Did you mean: {dish}?") if dist <= max_typos(query) else (None, f"No dishes found for '{query}'")


# ---------------------------------------------------------------
# Step 4: A/B/C test. Which version of the search box is best?
# ---------------------------------------------------------------
# Each pair is (what was typed, the dish the person wanted)
TYPOS = [
    ("piza", "pizza"), ("biriyani", "biryani"), ("panner tika", "paneer tikka"),
    ("buger", "burger"), ("samosaa", "samosa"), ("coffe", "coffee"),
    ("sushii", "sushi"), ("momo", "momos"), ("cske", "cake"),
    ("tacso", "tacos"), ("noodels", "noodles"), ("lasi", "mango lassi"),
]


def restore(keyboard, swaps):
    # Switch the two upgrades on or off
    global USE_KEYBOARD, USE_SWAPS
    USE_KEYBOARD, USE_SWAPS = keyboard, swaps


def score_version(keyboard, swaps):
    # Set the upgrades for this version, then run every typo through the search
    restore(keyboard, swaps)
    return [did_you_mean(typo)[0] for typo, _ in TYPOS]


def ab_test():
    # Remember the current settings, so we can put them back afterwards
    saved = USE_KEYBOARD, USE_SWAPS
    # Run the three versions: no upgrades, keyboard only, keyboard + swaps
    versions = {"A: plain": score_version(False, False), "B: +keyboard": score_version(True, False),
                "C: +keyboard +swaps": score_version(True, True)}
    # Header row
    print(f"{'typed':<13}{'wanted':<14}" + "".join(f"{name:<22}" for name in versions))
    # One row per typo: OK or XX for each version, plus what it found
    for row, (typo, wanted) in enumerate(TYPOS):
        print(f"{typo:<13}{wanted:<14}" + "".join(f"{('OK ' if r[row] == wanted else 'XX ') + (r[row] or '(nothing)'):<22}" for r in versions.values()))
    # Score row: how many each version got right out of 12
    print(f"{'SCORE':<27}" + "".join(f"{f'{sum(g == w for g, (_, w) in zip(r, TYPOS))}/{len(TYPOS)}':<22}" for r in versions.values()))
    # Put the settings back
    restore(*saved)


# This part runs only when you run this file directly (not when the web page imports it)
if __name__ == "__main__":
    # Warm-up: the small table to check against paper
    print("Warm-up: fill in the table for 'cat' -> 'cut' on paper, then check it:\n")
    print_table("cat", "cut")
    print()
    # Compare the three versions
    ab_test()
    print("\nSearch the menu ('quit' to stop)")
    # Keep asking until the user types quit
    while (query := input("\n> ")).strip().lower() != "quit":
        # Show the message, then the 3 closest dishes
        print("  ", did_you_mean(query)[1])
        for dish, dist, orders in suggest(query, k=3): print(f"     {dish:<15} distance {dist:<4g} ({orders} orders)")

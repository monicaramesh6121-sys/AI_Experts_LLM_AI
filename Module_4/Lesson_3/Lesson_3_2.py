# Pet Shop Search

"""
Pet Shop "Did You Mean?" - NLP Activity (full solution)
Grades 8-12 | about 20 minutes | Python 3, standard library only

Customers type "labradore", "hamstr" and "parot" into the pet shop's search box.
EDIT DISTANCE counts the fewest single-letter fixes (insert, delete, change) that
turn one word into another, so the shop can still suggest the right pet.

⚠️ WARNINGS - read before running:
⚠️ 1. Save this file as pet_search.py: the web page (pet_search_app.py) imports it by this exact name.
⚠️    Module names can't have dots, spaces or "(1)" in them.
⚠️ 2. The test includes deliberate mistakes for class discussion. Don't "fix" them before the lesson.
⚠️ 3. Upgrade step: set USE_SWAPS = True so swapped letters ("beagel") count as 1 fix, not 2.
⚠️ 4. Run with:  python pet_search.py   (type 'quit' to stop the live search)
"""

# Pets in the shop, with how many sold this month (used to break ties)
PETS = {
    "labrador": 150, "golden retriever": 120, "beagle": 90, "pug": 110, "poodle": 70,
    "husky": 85, "dalmatian": 40, "puppy": 160, "kitten": 140, "persian cat": 60,
    "parrot": 80, "budgie": 95, "cockatiel": 35, "goldfish": 200, "hamster": 130,
    "rabbit": 100, "guinea pig": 75, "tortoise": 30, "turtle": 50, "iguana": 20,
}
# Upgrade: swapped letters ("el" typed as "le") cost 1 fix instead of 2
USE_SWAPS = False


# ---------------------------------------------------------------
# Step 1: Count the fixes with an edit-distance table
#   table[i][j] = fixes needed to turn the first i letters of a
#                 into the first j letters of b
# ---------------------------------------------------------------
def build_table(a, b):
    # First column = "delete all i letters" (i); first row = "insert all j letters" (j)
    table = [[i if j == 0 else j if i == 0 else 0 for j in range(len(b) + 1)] for i in range(len(a) + 1)]
    # Fill every other cell, row by row
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            # Cheapest of: delete (above + 1), insert (left + 1), change (diagonal + 0 if same letter, else 1)
            table[i][j] = min(table[i - 1][j] + 1, table[i][j - 1] + 1, table[i - 1][j - 1] + (a[i - 1] != b[j - 1]))
            # Upgrade: two letters swapped is ONE fix, taken from two cells back diagonally, plus 1
            if USE_SWAPS and i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                table[i][j] = min(table[i][j], table[i - 2][j - 2] + 1)
    # Send back the whole grid
    return table


def edit_distance(a, b):
    # The answer is the bottom-right cell
    return build_table(a, b)[-1][-1]


# ---------------------------------------------------------------
# Step 2: Suggest the closest pet
# ---------------------------------------------------------------
def suggest(query, k=3):
    # Clean the search: lowercase, no spaces at the ends
    query = query.lower().strip()
    # Sort pets by fewest fixes, then by MORE sold (minus sign), and keep the top k
    ranked = sorted(PETS, key=lambda pet: (edit_distance(query, pet), -PETS[pet]))[:k]
    # Send back (pet, fixes, sold) for each
    return [(pet, edit_distance(query, pet), PETS[pet]) for pet in ranked]


def max_typos(query):
    # Longer searches are allowed more mistakes: 1 per 4 letters, at least 1
    return max(1, len(query) // 4)


def did_you_mean(query):
    # Clean the search
    query = query.lower().strip()
    # Spelled exactly right: just show it
    if query in PETS: return query, f"Showing results for {query}"
    # The closest pet and how many fixes it needs
    pet, fixes, _ = suggest(query, k=1)[0]
    # Close enough: suggest it; too far: no suggestion
    return (pet, f"Did you mean: {pet}?") if fixes <= max_typos(query) else (None, f"No pets found for '{query}'")


# ---------------------------------------------------------------
# Step 3: Count the mistakes the search makes
# ---------------------------------------------------------------
# Each pair is (what the customer typed, the pet they wanted)
TESTS = [
    ("labradore", "labrador"), ("hamstr", "hamster"), ("parot", "parrot"),
    ("rabit", "rabbit"), ("goldfsh", "goldfish"), ("gunea pig", "guinea pig"),
    ("dalmation", "dalmatian"), ("tortise", "tortoise"), ("husky", "husky"),
    ("beagel", "beagle"), ("budgy", "budgie"), ("pup", "puppy"),
]


def run_tests():
    # Count right answers, wrong pets, and searches that found nothing
    count = {"OK": 0, "WRONG PET": 0, "NOTHING": 0}
    # Check every test search
    for typed, wanted in TESTS:
        # Ask the search for its answer
        got, _ = did_you_mean(typed)
        # OK = right pet; WRONG PET = suggested a different pet; NOTHING = no suggestion at all
        mark = "OK" if got == wanted else "NOTHING" if got is None else "WRONG PET"
        # Add one to that count
        count[mark] += 1
        # Print one line per test, with the fixes needed to reach the wanted pet
        print(f"{mark:<10} typed {typed!r:<13} wanted {wanted!r:<14} got {got or '(nothing)':<14} fixes to wanted: {edit_distance(typed, wanted)}")
    # Print the summary of mistakes
    print(f"\nCorrect: {count['OK']}/{len(TESTS)}")
    print(f"Wrong pet suggested: {count['WRONG PET']}")
    print(f"Nothing suggested: {count['NOTHING']}")


# This part runs only when you run this file directly (not when the web page imports it)
if __name__ == "__main__":
    # Count the mistakes first
    run_tests()
    print("\nSearch the pet shop ('quit' to stop)")
    # Keep asking until the user types quit
    while (query := input("\n> ")).strip().lower() != "quit":
        # Show the message, then the 3 closest pets
        print("  ", did_you_mean(query)[1])
        for pet, fixes, sold in suggest(query): print(f"     {pet:<17} {fixes} fixes  ({sold} sold)")

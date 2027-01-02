# Canteen Comment Box

"""
Canteen Mood Meter - NLP Activity 3 (full solution)
Grades 8-12 | about 20 minutes | Python 3, standard library only

Real world: food apps, shops and schools read thousands of reviews and
sort them into happy and unhappy so problems get fixed quickly.
We build a simple version for the school canteen: HAPPY, UNHAPPY or OK.

⚠️ WARNINGS - read before running:
⚠️ 1. Save this file as canteen_mood.py (the web app imports it by this exact name).
⚠️ 2. Words are matched EXACTLY after cleaning: "love" and "loving" are different words.
⚠️ 3. The "not" flip only changes the VERY NEXT word: "not very good" is NOT flipped.
⚠️ 4. The test results include 2 deliberate mistakes for class discussion.
⚠️    Do not "fix" them before the lesson.
⚠️ 5. Run with:  python canteen_mood.py   (type 'quit' to stop the live checker)
"""

# ---------------------------------------------------------------
# Step 1: Word points - positive words add, negative words subtract
# ---------------------------------------------------------------
# Bigger numbers mean stronger feelings (+3 = loves it, -3 = hates it)
WORD_POINTS = {
    "delicious": 3, "love": 3, "loved": 3, "yummy": 3,
    "tasty": 2, "good": 2, "great": 2, "fresh": 2, "friendly": 2, "clean": 2, "enjoyed": 2,
    "like": 1,
    "salty": -1, "oily": -1, "slow": -1, "bland": -1,
    "cold": -2, "bad": -2, "stale": -2, "burnt": -2,
    "awful": -3, "terrible": -3, "dirty": -3, "rude": -3, "hate": -3, "raw": -3,
}

# Words that flip the NEXT word's points (+2 becomes -2, -2 becomes +2)
NOT_WORDS = {"not", "never", "no", "isn't", "wasn't", "don't", "didn't"}

# A score at or above this is HAPPY
HAPPY_AT = 2
# A score at or below this is UNHAPPY (anything in between is OK)
UNHAPPY_AT = -2

# Punctuation to remove from the start and end of each word
PUNCTUATION = ".,!?:;\"'()"


# ---------------------------------------------------------------
# Step 2: Split a comment into clean, lowercase words
# ---------------------------------------------------------------
def tokenize(comment):
    # Lowercase each word, strip punctuation, and skip anything left empty
    return [w.lower().strip(PUNCTUATION) for w in comment.split() if w.strip(PUNCTUATION)]


# ---------------------------------------------------------------
# Step 3: Add up the word points, flipping the word after "not"
# ---------------------------------------------------------------
def analyse(comment):
    # Running total, list of words that counted, and the flip switch
    score, counted, flip = 0, [], False
    # Look at every word in order
    for word in tokenize(comment):
        # A "not" word: switch the flip on for the next word, then move on
        if word in NOT_WORDS:
            flip = True
            continue
        # Get this word's points (0 if it is not in the list)
        points = WORD_POINTS.get(word, 0)
        # If the flip is on, reverse the points
        if flip:
            points = -points
        # Remember words that changed the score, e.g. "not good(-2)"
        if points:
            counted.append(f"{'not ' if flip else ''}{word}({points:+d})")
        # Add the points and switch the flip off (it only lasts one word)
        score += points
        flip = False
    # Send back both the score and the explanation
    return score, counted


def mood_score(comment):
    # Just the number from analyse()
    return analyse(comment)[0]


def explain(comment):
    # Just the list of words that counted
    return analyse(comment)[1]


# ---------------------------------------------------------------
# Step 4: Decide HAPPY, UNHAPPY or OK
# ---------------------------------------------------------------
def classify(comment):
    # Work out the score once
    score = mood_score(comment)
    # High score: HAPPY
    if score >= HAPPY_AT:
        return "HAPPY"
    # Low score: UNHAPPY
    if score <= UNHAPPY_AT:
        return "UNHAPPY"
    # Anything in the middle: OK
    return "OK"


# ---------------------------------------------------------------
# Step 5: Test on comments where we already know the right answer
# ---------------------------------------------------------------
# Each pair is (canteen comment, the label a human would give)
TEST_COMMENTS = [
    ("The paneer roll was delicious and fresh!", "HAPPY"),
    ("Loved the pasta today, very tasty", "HAPPY"),
    ("Thank you to the friendly canteen aunty, the food is great", "HAPPY"),
    ("The burger wasn't burnt this time, I enjoyed it", "HAPPY"),
    ("The rice was cold and the dal was too salty", "UNHAPPY"),
    ("Staff were rude and the tables were dirty", "UNHAPPY"),
    ("The samosa was not good", "UNHAPPY"),
    ("The noodles were not very good", "UNHAPPY"),
    ("The food was not bad at all", "OK"),
    ("Lunch was okay, nothing special", "OK"),
    ("The canteen opens at 12:30", "OK"),
    ("The juice was fresh but the sandwich was stale", "OK"),
]


def run_tests():
    # Count right answers and keep a list of mistakes
    correct, mistakes = 0, []
    # Check every test comment
    for comment, expected in TEST_COMMENTS:
        # Ask the program for its answer
        result = classify(comment)
        # Right answer: count it
        if result == expected:
            correct += 1
            mark = "OK  "
        # Wrong answer: remember what it should have been
        else:
            mistakes.append(f"expected {expected}, got {result}")
            mark = "MISS"
        # Print one line per comment: mark, verdict, score, comment
        print(f"{mark}  {result:<7}  score={mood_score(comment):>3}  {comment}")
    # Print the summary
    print(f"\nAccuracy: {correct}/{len(TEST_COMMENTS)}")
    print(f"Mistakes: {len(mistakes)}")
    # List each kind of mistake
    for kind in sorted(set(mistakes)):
        print(f"  {kind}: {mistakes.count(kind)}")


# ---------------------------------------------------------------
# Step 6: Check any comment live
# ---------------------------------------------------------------
# This part runs only when you run this file directly (not when the app imports it)
if __name__ == "__main__":
    # Run the tests first
    run_tests()
    print("\nType a canteen comment to check it, or 'quit' to stop.")
    # Keep asking until the user types quit
    while True:
        comment = input("\n> ")
        if comment.strip().lower() == "quit":
            break
        # Show the mood, the score and the words that counted
        print(f"{classify(comment)} | score: {mood_score(comment)} | counted: {explain(comment)}")

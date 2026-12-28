"""
Bakery Help Desk Sorter - NLP Activity 2 (full solution)
Grades 8-12 | about 20 minutes | Python 3, standard library only

Real world: help desks for shops, banks and apps give every customer
message a score and push the risky ones to the top of the queue.
We build a simple version for a bakery: URGENT or NORMAL.

⚠️ WARNINGS - read before running:
⚠️ 1. Save this file as bakery_desk.py (the web app imports it by this exact name).
⚠️ 2. Words are matched EXACTLY after cleaning: "allergy" and "allergies" are different words.
⚠️ 3. The test results include 2 deliberate mistakes (1 false alarm, 1 missed message).
⚠️    They are there on purpose for discussion - do not "fix" them before class.
⚠️ 4. Run with:  python bakery_desk.py   (type 'quit' to stop the live checker)
"""

# ---------------------------------------------------------------
# Step 1: Urgent words and how urgent each one is (its weight)
# ---------------------------------------------------------------
# Each word adds its weight to the score: 3 = very urgent, 2 = urgent, 1 = a small hint
URGENT_WORDS = {
    "allergy": 3, "allergic": 3, "sick": 3, "mould": 3, "emergency": 3,
    "nuts": 2, "missing": 2, "wrong": 2, "late": 2, "damaged": 2,
    "broken": 2, "refund": 2, "urgent": 2, "asap": 2,
    "today": 1, "now": 1, "help": 1,
}

# A score at or above this number means URGENT
THRESHOLD = 4

# Punctuation to remove from the start and end of each word
PUNCTUATION = ".,!?:;\"'()"


# ---------------------------------------------------------------
# Step 2: Split a message into clean, lowercase words
# ---------------------------------------------------------------
def tokenize(message):
    # Lowercase each word, strip punctuation, and skip anything left empty
    return [w.lower().strip(PUNCTUATION) for w in message.split() if w.strip(PUNCTUATION)]


# ---------------------------------------------------------------
# Step 3: Add up the weights of every urgent word in the message
# ---------------------------------------------------------------
def urgency_score(message):
    # Look up each word's weight (0 if it is not an urgent word) and add them all
    return sum(URGENT_WORDS.get(word, 0) for word in tokenize(message))


# ---------------------------------------------------------------
# Step 4: Decide URGENT or NORMAL, and explain which words counted
# ---------------------------------------------------------------
def classify(message):
    # URGENT if the score reaches the threshold, otherwise NORMAL
    return "URGENT" if urgency_score(message) >= THRESHOLD else "NORMAL"


def explain(message):
    # List the words that raised the score
    return [word for word in tokenize(message) if word in URGENT_WORDS]


# ---------------------------------------------------------------
# Step 5: Test on messages where we already know the right answer
# ---------------------------------------------------------------
# Each pair is (customer message, the correct label a human would give)
TEST_MESSAGES = [
    ("My son had an allergic reaction to your cookies, they had nuts!", "URGENT"),
    ("Our wedding cake order is missing and the party starts today", "URGENT"),
    ("URGENT: the bread I bought yesterday has mould on it", "URGENT"),
    ("Wrong cake delivered, it says Happy Birthday Tom, we need help now", "URGENT"),
    ("The box arrived damaged and the cake is broken, I want a refund", "URGENT"),
    ("My order is late, please help asap", "URGENT"),
    ("What time do you open on Sunday?", "NORMAL"),
    ("Do you have gluten free bread?", "NORMAL"),
    ("Can I order a birthday cake for next week?", "NORMAL"),
    ("Do your cookies contain nuts? Asking for my allergy list", "NORMAL"),
    ("Loved the croissants today, thank you so much!", "NORMAL"),
    ("Can you help me choose a cake for Saturday?", "NORMAL"),
]


def run_tests():
    # Start all three counters at zero
    correct = false_alarms = missed = 0
    # Check every test message
    for message, expected in TEST_MESSAGES:
        # Ask the sorter for its answer
        result = classify(message)
        # Right answer
        if result == expected:
            correct += 1
            mark = "OK"
        # Marked URGENT but it was NORMAL: a false alarm (false positive)
        elif result == "URGENT":
            false_alarms += 1
            mark = "FP"
        # Marked NORMAL but it was URGENT: a missed message (false negative)
        else:
            missed += 1
            mark = "FN"
        # Print one line per message: mark, verdict, score, message
        print(f"{mark}  {result:<6}  score={urgency_score(message):>2}  {message}")
    # Print the summary of mistakes
    print(f"\nAccuracy: {correct}/{len(TEST_MESSAGES)}")
    print(f"False alarms (normal messages marked URGENT): {false_alarms}")
    print(f"Missed (urgent messages marked NORMAL): {missed}")


# ---------------------------------------------------------------
# Step 6: Check any message live
# ---------------------------------------------------------------
# This part runs only when you run this file directly (not when the app imports it)
if __name__ == "__main__":
    # Run the tests first
    run_tests()
    print("\nType a customer message to sort it, or 'quit' to stop.")
    # Keep asking until the user types quit
    while True:
        message = input("\n> ")
        if message.strip().lower() == "quit":
            break
        # Show the verdict, the score and the words that counted
        print(f"{classify(message)} | score: {urgency_score(message)} | flagged: {explain(message)}")

# Mini Search Engine

"""
Mini Search Engine - NLP Activity 8 (full solution)
Grades 8-12 | Python 3, standard library only

Search engines don't read every page when you search. They build an INDEX
in advance (like the index at the back of a book), then use maths to rank
the pages. Three rankers battle it out here:
  1. COUNT   - how many times do the query words appear?
  2. TF      - what FRACTION of the article is query words?
  3. TF-IDF  - like TF, but rare words matter more than common ones

⚠️ WARNINGS - read before running:
⚠️ 1. Keep this file in the SAME folder as articles.py, with these exact names (no dots, spaces or "(1)").
⚠️ 2. The web page (search_engine_app.py) imports this file as search_engine.
⚠️ 3. Run with:  python search_engine.py   (type 'quit' to stop searching)
"""
# Import math (for log), Counter (adds up scores) and defaultdict (builds the index)
import math
from collections import Counter, defaultdict
# Import the articles to search from articles.py
from articles_1 import ARTICLES


# ---------------------------------------------------------------
# Step 1 (given): text -> lowercase words
# ---------------------------------------------------------------
def tokenize(text):
    # Lowercase, turn anything that isn't a letter or digit into a space, then split into words
    return "".join(ch if ch.isalnum() else " " for ch in text.lower()).split()


# ---------------------------------------------------------------
# Step 2: Build the inverted index
#   index["honey"] = {6: 4}   ->  article 6 contains "honey" 4 times
#   lengths[6] = 74           ->  article 6 has 74 words
# ---------------------------------------------------------------
def build_index(articles):
    # index[word] = {article number: times it appears}; lengths[article number] = number of words
    index, lengths = defaultdict(dict), {}
    # Go through every article with its number
    for doc_id, (title, text) in enumerate(articles):
        # All the words of the title and text
        words = tokenize(title + " " + text)
        # Remember how long the article is
        lengths[doc_id] = len(words)
        # Count each word in this article
        for word in words: index[word][doc_id] = index[word].get(doc_id, 0) + 1
    # Send back both
    return index, lengths


# Build the index once, when the program starts, and count the articles
INDEX, LENGTHS = build_index(ARTICLES)
N = len(ARTICLES)


# ---------------------------------------------------------------
# Step 3: Three ways to score. Each only visits articles that contain
#         the word, thanks to the index (that's why search is fast!)
# ---------------------------------------------------------------
def idf(term):
    # Rare words get a big number; a word in EVERY article gets log(1) = 0; an unknown word gets 0
    docs_with_term = len(INDEX.get(term, {}))
    return math.log(N / docs_with_term) if docs_with_term else 0


def score(query, ranker):
    # Each article's total score
    scores = Counter()
    # For every word in the search, visit only the articles that contain it
    for term in tokenize(query):
        for doc_id, count in INDEX.get(term, {}).items():
            # TF = the fraction of the article that is this word
            tf = count / LENGTHS[doc_id]
            # The ONLY difference between the rankers: COUNT adds the count, TF adds tf, TF-IDF adds tf x idf
            scores[doc_id] += count if ranker == "COUNT" else tf if ranker == "TF" else tf * idf(term)
    # Send back the scores
    return scores


# The three rankers by name (each one just calls score() with its own name)
def score_count(query): return score(query, "COUNT")
def score_tf(query): return score(query, "TF")
def score_tfidf(query): return score(query, "TF-IDF")
RANKERS = {"COUNT": score_count, "TF": score_tf, "TF-IDF": score_tfidf}


def search(query, ranker="TF-IDF", k=3):
    # Score with the chosen ranker, then sort from highest to lowest score
    ranked = sorted(RANKERS[ranker](query).items(), key=lambda pair: pair[1], reverse=True)
    # The top k as (title, score), leaving out any with a score of 0
    return [(ARTICLES[doc_id][0], s) for doc_id, s in ranked[:k] if s > 0]


# ---------------------------------------------------------------
# Step 4 (given): show the best sentence with the query words in CAPS
# ---------------------------------------------------------------
def snippet(title, query, bold=False):
    # The article's text, and the search words as a set
    text, terms = dict(ARTICLES)[title], set(tokenize(query))
    # Split the text into sentences
    sentences = text.replace("; ", ". ").split(". ")
    # The best sentence: the one whose search words are rarest (highest total IDF)
    best = max(sentences, key=lambda s: sum(idf(w) for w in set(tokenize(s)) & terms))
    # Mark each search word: **bold** for the web page, CAPITALS for the terminal
    return " ".join((f"**{w}**" if bold else w.upper()) if w.lower().strip(".,;:") in terms else w for w in best.split())


# ---------------------------------------------------------------
# Step 5: Search Engine Wars! You decided the right answer for each query.
# ---------------------------------------------------------------
# Each pair is (search, the article a person would want)
JUDGED_QUERIES = [
    ("the history of pizza", "The History of Pizza"),
    ("red planet rover", "Mars Rovers"),
    ("how do bees make honey", "Honey Bees"),
    ("the moon and the earth", "The Moon"),
    ("chess world champion", "Chess"),
    ("cricket bat and ball", "Cricket"),
    ("where does chocolate come from", "Chocolate"),
    ("the colours of the rainbow", "How Rainbows Form"),
    ("lava from a volcano", "Volcanoes"),
    ("dinosaur fossils", "Dinosaurs"),
]


def wars():
    # Header row, and a win counter for each ranker
    print(f"{'query':<32}" + "".join(f"{name:<24}" for name in RANKERS)); wins = Counter()
    # One row per judged search
    for query, right in JUDGED_QUERIES:
        # Start the row with the search
        row = f"{query:<32}"
        # Each ranker's top result, marked OK or XX
        for name in RANKERS:
            # The top title, or "(nothing)" if nothing matched
            top = (search(query, name, k=1) or [("(nothing)", 0)])[0][0]
            # Count a win if it's the right article, and add it to the row
            wins[name] += top == right; row += f"{('OK ' if top == right else 'XX ') + top[:20]:<24}"
        print(row)
    # Final score for each ranker
    print(f"{'WINS':<32}" + "".join(f"{f'{wins[n]}/{len(JUDGED_QUERIES)}':<24}" for n in RANKERS))


def index_report():
    # How big the index is
    print(f"Index: {len(INDEX)} different words across {N} articles\n")
    print("Words found in the MOST articles (lowest IDF):")
    # The 5 words found in the most articles, with their IDF
    for word, posting in sorted(INDEX.items(), key=lambda kv: -len(kv[1]))[:5]:
        print(f"   {word:<8} in {len(posting):>2}/{N} articles   idf = {idf(word):.2f}")


# Searches that beat EVERY ranker. What would a real search engine do?
BREAK_IT = ["dinosaur", "game", "sweet food", "the"]


# This part runs only when you run this file directly (not when the web page imports it)
if __name__ == "__main__":
    # Show the index, then run the wars
    index_report(); print(); wars()
    # Try the searches that break it
    print("\nBreak it:")
    for query in BREAK_IT: print(f"   {query!r:<13} -> {[t for t, _ in search(query, k=3)] or 'nothing found'}")
    print("\nYour turn ('quit' to stop)")
    # Keep asking until the user types quit
    while (query := input("\n> ")).strip().lower() != "quit":
        # Show each result with its score and its best sentence
        for rank, (title, s) in enumerate(search(query), 1):
            print(f"  {rank}. {title}  (score {s:.3f})")
            print(f"     ...{snippet(title, query)}...")

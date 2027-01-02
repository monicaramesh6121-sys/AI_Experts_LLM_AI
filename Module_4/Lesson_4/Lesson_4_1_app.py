# Mini Search Engine

"""
Mini Search Engine web page (Gradio). Step 9 of the activity.

⚠️ WARNINGS - read before running:
⚠️ 1. Keep this file in the SAME folder as search_engine.py and articles.py (exact names: no dots, spaces or "(1)").
⚠️ 2. Install once in the VS Code terminal:  pip install gradio pandas
⚠️ 3. Run:  python search_engine_app.py   then open http://127.0.0.1:7860 in your browser.
⚠️ 4. Do NOT use launch(share=True): it makes a public link to your computer.
⚠️ 5. Press Enter in the search box to search. Press Ctrl + C in the terminal to stop the page.
"""
# Import Gradio (the web page), pandas (tables) and the search engine from search_engine.py
import gradio as gr
import pandas as pd
import Lesson_4_1 as se


def run_search(query, ranker):
    # Gradio calls this when you press Enter or pick another ranker; it returns one value per output
    # Nothing typed yet: show a hint and no table
    if not query.strip(): return "Type something to search.", None
    # The top 5 results with the chosen ranker
    results = se.search(query, ranker, k=5)
    # No results: say so, and ask why
    if not results: page = f"### No results for '{query}'\nTry a different word. Why do you think nothing matched?"
    # Otherwise: a heading per result, its best sentence with the search words in bold, and its score
    else: page = f"_{len(results)} results, ranked by **{ranker}**_\n\n" + "".join(
        f"### {title}\n...{se.snippet(title, query, bold=True)}...  \n`score {score:.3f}`\n\n" for title, score in results)
    # Under the hood: for each different search word, how many articles have it, its IDF, and which articles
    rows = [[term, f"{len(se.INDEX.get(term, {}))}/{se.N}", round(se.idf(term), 2),
             ", ".join(se.ARTICLES[d][0] for d in se.INDEX.get(term, {})) or "-"] for term in dict.fromkeys(se.tokenize(query))]
    # Send back the results page and the table
    return page, pd.DataFrame(rows, columns=["word", "in articles", "IDF", "found in"])


# Build the page
with gr.Blocks(title="Mini Search Engine") as demo:
    # Page heading
    gr.Markdown("# Mini Search Engine\nSwitch rankers and watch the results change.")
    # The search box and the ranker choice, side by side
    with gr.Row():
        query = gr.Textbox(label="Search", value="the colours of the rainbow", scale=3)
        ranker = gr.Radio(list(se.RANKERS), value="TF-IDF", label="Ranker", scale=2)
    # Results on the left (wider), the word table on the right
    with gr.Row():
        with gr.Column(scale=3): page = gr.Markdown()
        with gr.Column(scale=2): gr.Markdown("**Under the hood:** how rare is each word?"); explain = gr.Dataframe()
    # Clickable example searches, including two that break it
    gr.Examples([["the history of pizza"], ["lava from a volcano"], ["dinosaur"], ["the"]], inputs=query)
    # Search when Enter is pressed, when the ranker changes, and once when the page opens
    for trigger in (query.submit, ranker.change, demo.load):
        trigger(run_search, [query, ranker], [page, explain])

# Start the web page only when this file is run directly
if __name__ == "__main__":
    demo.launch()

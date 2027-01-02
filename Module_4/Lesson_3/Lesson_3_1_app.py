#Did You Mean?

"""
Did You Mean? web page (Gradio). Step 9 of the activity.

⚠️ WARNINGS - read before running:
⚠️ 1. Keep this file in the SAME folder as did_you_mean.py (that exact name: no dots, spaces or "(1)").
⚠️ 2. Install once in the VS Code terminal:  pip install gradio pandas
⚠️ 3. Run:  python did_you_mean_app.py   then open http://127.0.0.1:7860 in your browser.
⚠️ 4. Do NOT use launch(share=True): it makes a public link to your computer.
⚠️ 5. Press Ctrl + C in the terminal to stop the web page.
"""
# Import Gradio (the web page), pandas (tables) and the spelling checker from did_you_mean.py
import gradio as gr
import pandas as pd
import Lesson_3_1 as dym


def table_frame(a, b):
    # Build the edit-distance grid for word a (rows) against word b (columns)
    table = dym.build_table(a, b)
    # Column names must be unique, so a repeated letter gets extra spaces ("a", "a ", "a  ")
    headers = ["", "."] + [ch + " " * b[:i].count(ch) for i, ch in enumerate(b)]
    # Each row: its letter ("." for the empty start), then the numbers without extra zeros (1.0 -> 1)
    rows = [["." if i == 0 else a[i - 1]] + [f"{v:g}" for v in row] for i, row in enumerate(table)]
    # Turn it into a table Gradio can show
    return pd.DataFrame(rows, columns=headers)


def search(query, keyboard, swaps):
    # Gradio calls this whenever the text or a checkbox changes; it returns one value per output box
    # Switch the two upgrades on or off to match the checkboxes
    dym.USE_KEYBOARD, dym.USE_SWAPS = keyboard, swaps
    # Clean the search: lowercase, no spaces at the ends
    query = query.lower().strip()
    # Nothing typed yet: show a hint and empty tables
    if not query: return "Type a dish name above.", None, None
    # Ask the checker for its best guess and its message
    dish, message = dym.did_you_mean(query)
    # The 5 closest dishes as a table
    top = pd.DataFrame(dym.suggest(query, k=5), columns=["dish", "edit distance", "orders"])
    # Show the grid for the guessed dish, or for the closest one if there was no guess
    target = dish or top.iloc[0]["dish"]
    # The message (as a heading), how many typos are allowed, the top-5 table and the grid
    return (f"## {message}\n_Allowed typos for a {len(query)}-letter search: {dym.max_typos(query)}_",
            top, table_frame(query, target))


# Build the page
with gr.Blocks(title="Did You Mean?") as demo:
    # Page heading
    gr.Markdown("# Food search with \"Did you mean?\"")
    # The search box, starting with a misspelled example
    query = gr.Textbox(label="Search the menu", value="biriyani")
    # Two checkboxes side by side, one for each upgrade
    with gr.Row():
        keyboard = gr.Checkbox(value=True, label="Upgrade 1: neighbouring keys cost 0.5")
        swaps = gr.Checkbox(value=True, label="Upgrade 2: swapped letters cost 1")
    # Where the "Did you mean ...?" message appears
    answer = gr.Markdown()
    # Two tables side by side: the closest dishes, and the edit-distance grid
    with gr.Row():
        top = gr.Dataframe(label="Closest dishes")
        grid = gr.Dataframe(label="Edit-distance table (bottom-right cell = the answer)")
    # Clickable example searches, each with a typo
    gr.Examples([["piza"], ["cske"], ["noodels"], ["panner tika"], ["lasi"]], inputs=query)
    # Re-run the search when the text or either checkbox changes, and once when the page opens
    for trigger in (query.change, keyboard.change, swaps.change, demo.load):
        trigger(search, [query, keyboard, swaps], [answer, top, grid])

# Start the web page only when this file is run directly
if __name__ == "__main__":
    demo.launch()

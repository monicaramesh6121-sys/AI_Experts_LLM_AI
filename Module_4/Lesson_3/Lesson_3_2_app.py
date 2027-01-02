# Pet Shop Search

"""
Pet Shop "Did You Mean?" web page (Gradio). Final step of the activity.

⚠️ WARNINGS - read before running:
⚠️ 1. Keep this file in the SAME folder as pet_search.py (that exact name: no dots, spaces or "(1)").
⚠️ 2. Install once in the VS Code terminal:  pip install gradio pandas
⚠️ 3. Run:  python pet_search_app.py   then open http://127.0.0.1:7860 in your browser.
⚠️ 4. Do NOT use launch(share=True): it makes a public link to your computer.
⚠️ 5. Press Ctrl + C in the terminal to stop the web page.
"""
# Import Gradio (the web page), pandas (tables) and the pet search from pet_search.py
import gradio as gr
import pandas as pd
import Lesson_3_2 as ps


def table_frame(a, b):
    # Build the edit-distance grid for the search a (rows) against the pet b (columns)
    table = ps.build_table(a, b)
    # Column names must be unique, so a repeated letter gets extra spaces ("o", "o ")
    headers = ["", "."] + [ch + " " * b[:i].count(ch) for i, ch in enumerate(b)]
    # Each row: its letter ("." for the empty start), then its numbers
    rows = [["." if i == 0 else a[i - 1]] + row for i, row in enumerate(table)]
    # Turn it into a table Gradio can show
    return pd.DataFrame(rows, columns=headers)


def search(query, swaps):
    # Gradio calls this whenever the text or the checkbox changes; it returns one value per output box
    # Switch the swaps upgrade on or off to match the checkbox
    ps.USE_SWAPS = swaps
    # Clean the search
    query = query.lower().strip()
    # Nothing typed yet: show a hint and empty tables
    if not query: return "Type a pet name above.", None, None
    # Ask for the best guess and its message
    pet, message = ps.did_you_mean(query)
    # The 3 closest pets as a table
    top = pd.DataFrame(ps.suggest(query), columns=["pet", "fixes", "sold this month"])
    # The message (as a heading), how many fixes are allowed, the top-3 table and the grid
    return (f"## {message}\n_Allowed fixes for a {len(query)}-letter search: {ps.max_typos(query)}_",
            top, table_frame(query, pet or top.iloc[0]["pet"]))


# Build the page
with gr.Blocks(title="Pet Shop Search") as demo:
    # Page heading
    gr.Markdown("# Pet shop search with \"Did you mean?\"")
    # The search box, starting with a misspelled example
    query = gr.Textbox(label="Search for a pet", value="labradore")
    # The upgrade checkbox
    swaps = gr.Checkbox(value=False, label="Upgrade: swapped letters count as 1 fix")
    # Where the "Did you mean ...?" message appears
    answer = gr.Markdown()
    # Two tables side by side: the closest pets, and the edit-distance grid
    with gr.Row():
        top = gr.Dataframe(label="Closest pets")
        grid = gr.Dataframe(label="Edit-distance table (bottom-right cell = fixes needed)")
    # Clickable example searches, including the three that go wrong
    gr.Examples([["hamstr"], ["parot"], ["beagel"], ["budgy"], ["pup"]], inputs=query)
    # Re-run the search when the text or checkbox changes, and once when the page opens
    for trigger in (query.change, swaps.change, demo.load):
        trigger(search, [query, swaps], [answer, top, grid])

# Start the web page only when this file is run directly
if __name__ == "__main__":
    demo.launch()

# Canteen Comment Box

"""
Canteen Mood Meter web page (Gradio). Final step of the activity.

⚠️ WARNINGS - read before running:
⚠️ 1. Keep this file in the SAME folder as canteen_mood.py, or the import will fail.
⚠️ 2. Install Gradio first in the VS Code terminal:  pip install gradio
⚠️ 3. Run:  python canteen_mood_app.py   then open http://127.0.0.1:7860
⚠️ 4. Do NOT use launch(share=True): it makes a public link to your computer.
⚠️ 5. Press Ctrl + C in the terminal to stop the web page.
"""
# Import Gradio to build the web page
import gradio as gr
# Import the mood pieces from canteen_mood.py
from Lesson_2_2 import HAPPY_AT, UNHAPPY_AT, classify, explain, mood_score


def check(comment):
    # Gradio calls this every time someone presses Submit.
    # It returns one value for each output box below, in the same order.
    return classify(comment), mood_score(comment), ", ".join(explain(comment))


# Build the page: one input box, three output boxes
demo = gr.Interface(
    # The function to run on Submit
    fn=check,
    # Where the canteen comment is typed
    inputs=gr.Textbox(lines=3, label="Canteen comment"),
    # What the page shows back
    outputs=[
        gr.Textbox(label="Mood"),
        gr.Number(label="Mood score"),
        gr.Textbox(label="Words that counted"),
    ],
    # Page heading
    title="Canteen Mood Meter",
    # Short explanation under the heading
    description=(f"Good words add points, bad words take points away, and 'not' flips the next word. "
                 f"{HAPPY_AT} or more = HAPPY, {UNHAPPY_AT} or less = UNHAPPY, in between = OK."),
    # Clickable examples: HAPPY, UNHAPPY, a working flip, and a tricky mistake
    examples=[
        ["The paneer roll was delicious and fresh!"],
        ["The rice was cold and the dal was too salty"],
        ["The samosa was not good"],
        ["The noodles were not very good"],
    ],
)

# Start the web page only when this file is run directly
if __name__ == "__main__":
    demo.launch()

"""
Bakery Help Desk web page (Gradio). Final step of the activity.

⚠️ WARNINGS - read before running:
⚠️ 1. Keep this file in the SAME folder as bakery_desk.py, or the import will fail.
⚠️ 2. Install Gradio first in the VS Code terminal:  pip install gradio
⚠️ 3. Run:  python bakery_desk_app.py   then open http://127.0.0.1:7860
⚠️ 4. Do NOT use launch(share=True): it makes a public link to your computer.
⚠️ 5. Press Ctrl + C in the terminal to stop the web page.
"""
# Import Gradio to build the web page
import gradio as gr
# Import the sorter pieces from bakery_desk.py
from bakery_desk import THRESHOLD, classify, explain, urgency_score


def check(message):
    # Gradio calls this every time someone presses Submit.
    # It returns one value for each output box below, in the same order.
    return classify(message), urgency_score(message), ", ".join(explain(message))


# Build the page: one input box, three output boxes
demo = gr.Interface(
    # The function to run on Submit
    fn=check,
    # Where the customer message is typed
    inputs=gr.Textbox(lines=3, label="Customer message"),
    # What the page shows back
    outputs=[
        gr.Textbox(label="Verdict"),
        gr.Number(label="Urgency score"),
        gr.Textbox(label="Words that raised the score"),
    ],
    # Page heading
    title="Bakery Help Desk Sorter",
    # Short explanation under the heading
    description=f"Every urgent word adds points. A score of {THRESHOLD} or more means URGENT.",
    # Clickable examples: one URGENT, one NORMAL, and one tricky false alarm
    examples=[
        ["The box arrived damaged and the cake is broken, I want a refund"],
        ["What time do you open on Sunday?"],
        ["Do your cookies contain nuts? Asking for my allergy list"],
    ],
)

# Start the web page only when this file is run directly
if __name__ == "__main__":
    demo.launch()
    
    # --- Extra URGENT messages the sorter MISSES (good for discussion) ---
    # Score 0: "hospital" is not on the word list
    #("My father is in hospital after eating your cake", "URGENT"),
    # Score 0: no urgent words, even though the party is in one hour
    #("The birthday cake hasn't arrived and the party starts in one hour", "URGENT"),
    # Score 0: "glass" is not on the word list, and this is dangerous!
    #("I found a piece of glass in my bread", "URGENT"),
    # Score 0: "allergies" doesn't match "allergy" (exact-word matching)
   #("My allergies are acting up after eating your cookies", "URGENT"),
    # Score 0: being charged three times isn't detected
    #("Your shop charged my card three times", "URGENT"),
    # Score 2: "late" alone isn't enough to reach the threshold of 4
    #("Where is my order? It is very late", "URGENT"),

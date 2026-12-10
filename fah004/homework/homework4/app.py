
import gradio as gr

def analyze_text(text):
    if not text.strip():
        return 0, 0, 0

    words = len(text.split())
    characters = len(text)
    sentences = sum(text.count(mark) for mark in [".", "!", "?"])

    return words, characters, sentences


demo = gr.Interface(
    fn=analyze_text,
    inputs=gr.Textbox(
        lines=5,
        label="Enter your text"
    ),
    outputs=[
        gr.Number(label="Word Count"),
        gr.Number(label="Character Count"),
        gr.Number(label="Sentence Count")
    ],
    title="Text Analyzer",
    description="Analyze your text easily!"
)

if __name__ == "__main__":
    demo.launch()

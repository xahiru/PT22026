import gradio as gr
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

analyzer = SentimentIntensityAnalyzer()

def analyze_sentiment(text):
    if not text or not text.strip():
        return "Please enter some text.", "", None

    scores = analyzer.polarity_scores(text)
    compound = scores["compound"]

    if compound >= 0.05:
        label = "Positive 😊"
        explanation = "The text expresses an overall positive sentiment."
    elif compound <= -0.05:
        label = "Negative 😞"
        explanation = "The text expresses an overall negative sentiment."
    else:
        label = "Neutral 😐"
        explanation = "The text expresses a mostly neutral sentiment."

    details = (
        f"**Sentiment:** {label}\n\n"
        f"{explanation}\n\n"
        f"**Scores**\n"
        f"- Positive: {scores['pos']:.3f}\n"
        f"- Neutral: {scores['neu']:.3f}\n"
        f"- Negative: {scores['neg']:.3f}\n"
        f"- Compound: {scores['compound']:.3f}"
    )
    return label, details, scores["compound"]

with gr.Blocks(title="AI Sentiment Analyzer") as demo:
    gr.Markdown(
        """
        # 😊 AI Sentiment Analyzer
        Enter an English sentence or paragraph to identify whether its sentiment is
        **Positive, Negative, or Neutral**.
        """
    )
    with gr.Row():
        with gr.Column():
            text_input = gr.Textbox(
                label="Your text",
                placeholder="Example: I really enjoyed this movie. It was amazing!",
                lines=6
            )
            analyze_btn = gr.Button("Analyze Sentiment", variant="primary")
            clear_btn = gr.ClearButton()
        with gr.Column():
            sentiment_output = gr.Textbox(label="Predicted sentiment")
            details_output = gr.Markdown(label="Analysis details")
            score_output = gr.Number(label="Compound score")

    analyze_btn.click(
        fn=analyze_sentiment,
        inputs=text_input,
        outputs=[sentiment_output, details_output, score_output]
    )
    clear_btn.add(
        [text_input, sentiment_output, details_output, score_output]
    )

    gr.Examples(
        examples=[
            ["I love this product. It works perfectly!"],
            ["This is the worst experience I have ever had."],
            ["The meeting is scheduled for tomorrow at 10 AM."]
        ],
        inputs=text_input
    )

if __name__ == "__main__":
    demo.launch()

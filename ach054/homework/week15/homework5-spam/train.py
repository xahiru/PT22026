import joblib
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import make_pipeline

messages = [
    "win a free prize claim now",
    "claim your free cash reward",
    "urgent offer click here to win",
    "you won a free gift click now",
    "our class meeting is tomorrow",
    "please send your project report",
    "are we meeting at the library",
    "thank you for sending the notes",
]
labels = ["Spam"] * 4 + ["Not spam"] * 4

model = make_pipeline(CountVectorizer(), MultinomialNB())
model.fit(messages, labels)
joblib.dump(model, "model.joblib")
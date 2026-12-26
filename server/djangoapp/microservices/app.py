import os
from pathlib import Path
from tempfile import TemporaryDirectory

import nltk
from flask import Flask, jsonify, request
from nltk.sentiment import SentimentIntensityAnalyzer

app = Flask(__name__)
# NLTK disallows group-writable search directories, including some Git checkouts.
with TemporaryDirectory() as directory:
    archive = Path("sentiment/vader_lexicon.zip")
    target = Path(directory) / archive
    target.parent.mkdir(mode=0o700)
    target.write_bytes((Path(__file__).resolve().parent / archive).read_bytes())
    target.chmod(0o600)
    nltk.data.path.insert(0, directory)
    sia = SentimentIntensityAnalyzer()
    nltk.data.path.remove(directory)


@app.get("/")
def home():
    return "Welcome to the Sentiment Analyzer. Use /analyze/text"


@app.get("/analyze/<path:input_txt>")
@app.post("/analyze")
def analyze_sentiment(input_txt=None):
    if input_txt is None:
        body = request.get_json(silent=True)
        input_txt = body.get("text") if isinstance(body, dict) else None
    if not isinstance(input_txt, str) or not input_txt.strip() or len(input_txt) > 2000:
        return jsonify(error="Enter 1 to 2000 characters"), 400
    score = sia.polarity_scores(input_txt)["compound"]
    sentiment = (
        "positive" if score >= 0.05 else "negative" if score <= -0.05 else "neutral"
    )
    return jsonify(sentiment=sentiment)


if __name__ == "__main__":
    app.run(port=int(os.getenv("PORT", 5050)))

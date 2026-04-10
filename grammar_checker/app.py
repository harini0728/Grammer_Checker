"""
app.py — Flask backend for GrammarIQ
Run: python app.py
Then open: http://127.0.0.1:5000
"""

from flask import Flask, request, jsonify, render_template
from checker.grammar_checker import GrammarChecker

app = Flask(__name__)
checker = GrammarChecker()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/check", methods=["POST"])
def check():
    data = request.get_json()
    text = data.get("text", "").strip()
    if not text:
        return jsonify({
            "errors": [], "text": "",
            "score": {"score": 100, "label": "Excellent",
                      "word_count": 0, "sentence_count": 0,
                      "error_count": 0, "errors_per_sentence": 0,
                      "categories": {"grammar": 0, "style": 0,
                                     "spelling": 0, "other": 0}}
        })
    result = checker.check(text)
    return jsonify(result)


if __name__ == "__main__":
    app.run(debug=True)
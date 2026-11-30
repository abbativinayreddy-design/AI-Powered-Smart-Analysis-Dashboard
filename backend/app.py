import os
import re

from flask import Flask, jsonify, request
from flask_cors import CORS
from PIL import Image, UnidentifiedImageError
import db

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024
CORS(app, origins=[os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")])

POS = {
    "good", "great", "excellent", "love", "amazing", "happy", "easy",
    "nice", "awesome", "best", "fantastic", "wonderful", "like",
    "perfect", "fast", "helpful", "enjoy", "recommend", "brilliant",
}
NEG = {
    "bad", "terrible", "awful", "hate", "worst", "sad", "poor",
    "slow", "hard", "boring", "horrible", "broken", "angry",
    "useless", "difficult", "disappointing", "fail", "problem",
}
NEGATIONS = {"not", "no", "never", "neither", "hardly", "isn't", "wasn't", "don't", "didn't"}


def analyze(text):
    """Transparent rule-based demo; this is not a trained ML model."""
    words = re.findall(r"[a-z']+", text.lower())
    positive = 0
    negative = 0
    for index, word in enumerate(words):
        if word in POS or word in NEG:
            negated = any(w in NEGATIONS for w in words[max(0, index - 3):index])
            if word in POS:
                negative += 1 if negated else 0
                positive += 0 if negated else 1
            else:
                positive += 1 if negated else 0
                negative += 0 if negated else 1

    if positive > negative:
        label = "positive"
        score = min(0.95, 0.55 + 0.08 * (positive - negative))
    elif negative > positive:
        label = "negative"
        score = min(0.95, 0.55 + 0.08 * (negative - positive))
    else:
        label, score = "neutral", 0.50
    return label, round(score, 2)


@app.errorhandler(413)
def file_too_large(_error):
    return jsonify({"error": "File is too large. Maximum upload size is 5 MB."}), 413


@app.get("/api/health")
def health():
    return jsonify({
        "status": "ok",
        "message": "Flask API is running",
        "database": "mongodb" if db.USING_MONGO else "in-memory",
    })


@app.post("/api/sentiment")
def sentiment():
    data = request.get_json(silent=True) or {}
    text = (data.get("text") or "").strip()
    if not text:
        return jsonify({"error": "Please provide text to analyze."}), 400
    if len(text) > 5000:
        return jsonify({"error": "Text must be 5,000 characters or fewer."}), 400

    label, score = analyze(text)
    rec = db.add_prediction({
        "type": "sentiment",
        "input": text[:500],
        "label": label,
        "score": score,
    })
    rec["method"] = "rule-based demo (not a trained ML model)"
    return jsonify(rec)


@app.post("/api/classify")
def classify():
    file = request.files.get("image")
    if not file or not file.filename:
        return jsonify({"error": "Please select an image."}), 400
    if file.mimetype not in ("image/jpeg", "image/png"):
        return jsonify({"error": "Only JPEG and PNG images are allowed."}), 400

    try:
        file.stream.seek(0)
        with Image.open(file.stream) as check:
            if check.format not in ("JPEG", "PNG"):
                return jsonify({"error": "The uploaded file is not a valid JPEG or PNG image."}), 400
            check.verify()
        file.stream.seek(0)
        with Image.open(file.stream) as source:
            img = source.convert("RGB")
            img.thumbnail((64, 64))
            pixels = list(img.getdata())
    except (UnidentifiedImageError, OSError, ValueError):
        return jsonify({"error": "The image is invalid or corrupted."}), 400

    if not pixels:
        return jsonify({"error": "The image contains no readable pixels."}), 400

    red = sum(pixel[0] for pixel in pixels) / len(pixels)
    green = sum(pixel[1] for pixel in pixels) / len(pixels)
    blue = sum(pixel[2] for pixel in pixels) / len(pixels)
    label = max(
        [("red-dominant", red), ("green-dominant", green), ("blue-dominant", blue)],
        key=lambda item: item[1],
    )[0]
    total = red + green + blue or 1
    score = round(min(0.99, max(red, green, blue) / total * 1.5), 2)

    rec = db.add_prediction({
        "type": "image",
        "input": file.filename[:60],
        "label": label,
        "score": score,
    })
    rec["method"] = "dominant-colour demo (not object recognition)"
    return jsonify(rec)


@app.get("/api/predictions")
def predictions():
    return jsonify(db.list_predictions())


@app.delete("/api/predictions/<pid>")
def delete(pid):
    try:
        deleted = db.delete_prediction(pid)
    except (ValueError, TypeError):
        deleted = False
    if deleted:
        return jsonify({"deleted": pid})
    return jsonify({"error": "Prediction not found."}), 404


@app.get("/api/stats")
def stats():
    items = db.list_predictions(500)
    counts = {}
    for item in items:
        counts[item["label"]] = counts.get(item["label"], 0) + 1
    recent = [item["score"] for item in reversed(items[:10])]
    average = round(sum(item["score"] for item in items) / len(items), 2) if items else 0
    return jsonify({
        "total": len(items),
        "avg_confidence": average,
        "labels": list(counts.keys()),
        "counts": list(counts.values()),
        "runs": recent,
        "last_run": items[0]["created_at"] if items else None,
    })


if __name__ == "__main__":
    app.run(debug=True, port=5000)

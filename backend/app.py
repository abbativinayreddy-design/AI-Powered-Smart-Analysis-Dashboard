import os, re
from flask import Flask, jsonify, request
from flask_cors import CORS
from PIL import Image
import db

app = Flask(__name__)
CORS(app, origins=[os.getenv('FRONTEND_ORIGIN', 'http://localhost:5173')])

POS = {'good','great','excellent','love','amazing','happy','easy','nice','awesome','best','fantastic','wonderful','like','perfect','fast'}
NEG = {'bad','terrible','awful','hate','worst','sad','poor','slow','hard','boring','horrible','broken','angry','useless','difficult'}

def analyze(text):
    words = re.findall(r"[a-z']+", text.lower())
    pos = sum(w in POS for w in words)
    neg = sum(w in NEG for w in words)
    if pos > neg:
        label, score = 'positive', min(0.99, 0.6 + 0.1 * (pos - neg))
    elif neg > pos:
        label, score = 'negative', min(0.99, 0.6 + 0.1 * (neg - pos))
    else:
        label, score = 'neutral', 0.5
    return label, round(score, 2)

@app.get('/api/health')
def health():
    return jsonify({'status': 'ok', 'message': 'Flask API is running',
                    'database': 'mongodb' if db.USING_MONGO else 'in-memory'})

@app.post('/api/sentiment')
def sentiment():
    data = request.get_json(silent=True) or {}
    text = (data.get('text') or '').strip()
    if not text:
        return jsonify({'error': 'text is required'}), 400
    label, score = analyze(text)
    rec = db.add_prediction({'type': 'sentiment', 'input': text, 'label': label, 'score': score})
    return jsonify(rec)

@app.post('/api/classify')
def classify():
    file = request.files.get('image')
    if not file:
        return jsonify({'error': 'image is required'}), 400
    if file.mimetype not in ('image/jpeg', 'image/png'):
        return jsonify({'error': 'only JPEG/PNG allowed'}), 400
    try:
        img = Image.open(file.stream).convert('RGB')
    except Exception:
        return jsonify({'error': 'invalid or corrupt image'}), 400
    img.thumbnail((64, 64))
    px = list(img.getdata())
    r = sum(p[0] for p in px) / len(px)
    g = sum(p[1] for p in px) / len(px)
    b = sum(p[2] for p in px) / len(px)
    # Demo "model": dominant-colour classifier (replace with a real CNN later)
    label = max([('red-dominant', r), ('green-dominant', g), ('blue-dominant', b)], key=lambda x: x[1])[0]
    total = r + g + b or 1
    conf = round(max(r, g, b) / total * 1.5, 2)
    conf = min(conf, 0.99)
    rec = db.add_prediction({'type': 'image', 'input': file.filename[:60], 'label': label, 'score': conf})
    return jsonify(rec)

@app.get('/api/predictions')
def predictions():
    return jsonify(db.list_predictions())

@app.delete('/api/predictions/<pid>')
def delete(pid):
    if db.delete_prediction(pid):
        return jsonify({'deleted': pid})
    return jsonify({'error': 'not found'}), 404

@app.get('/api/stats')
def stats():
    items = db.list_predictions(500)
    counts = {}
    for i in items:
        counts[i['label']] = counts.get(i['label'], 0) + 1
    recent = [i['score'] for i in reversed(items[:10])]
    avg = round(sum(i['score'] for i in items) / len(items), 2) if items else 0
    return jsonify({'total': len(items), 'avg_confidence': avg,
                    'labels': list(counts.keys()), 'counts': list(counts.values()),
                    'runs': recent,
                    'last_run': items[0]['created_at'] if items else None})

if __name__ == '__main__':
    app.run(debug=True, port=5000)

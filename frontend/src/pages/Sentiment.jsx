import { useState } from 'react';
import api from '../services/api';

export default function Sentiment() {
  const [text, setText] = useState('');
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [listening, setListening] = useState(false);

  function startSpeech() {
    const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SR) { setError('Speech recognition not supported. Please type your text.'); return; }
    const rec = new SR();
    rec.lang = 'en-IN';
    rec.interimResults = true;
    rec.onresult = (e) => setText(Array.from(e.results).map((r) => r[0].transcript).join(''));
    rec.onend = () => setListening(false);
    setListening(true);
    rec.start();
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setError(''); setResult(null);
    if (!text.trim()) { setError('Please enter some text.'); return; }
    setLoading(true);
    try {
      const res = await api.post('/sentiment', { text });
      setResult(res.data);
    } catch {
      setError('Request failed. Is the backend running?');
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="card">
      <h2>Sentiment Analysis</h2>
      <form onSubmit={handleSubmit}>
        <textarea rows="5" value={text} onChange={(e) => setText(e.target.value)} placeholder="Type or speak your text..." />
        <div className="row">
          <button type="button" className="secondary" onClick={startSpeech}>{listening ? 'Listening...' : '🎤 Speak'}</button>
          <button type="submit" disabled={loading}>{loading ? 'Analyzing...' : 'Analyze'}</button>
        </div>
      </form>
      {error && <p className="alert error">{error}</p>}
      {result && (
        <p className={`alert result ${result.label}`}>
          Result: <b>{result.label}</b> (score {result.score})
        </p>
      )}
    </div>
  );
}

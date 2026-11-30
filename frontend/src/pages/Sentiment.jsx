import { useState } from 'react';
import api from '../services/api';

export default function Sentiment() {
  const [text, setText] = useState('');
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [listening, setListening] = useState(false);

  function startSpeech() {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      setError('Speech recognition is not supported in this browser. Please type your text.');
      return;
    }

    const recognition = new SpeechRecognition();
    recognition.lang = 'en-IN';
    recognition.interimResults = true;
    recognition.onresult = (event) => {
      setText(Array.from(event.results).map((item) => item[0].transcript).join(' '));
    };
    recognition.onerror = () => {
      setError('Microphone input failed. Check browser microphone permission or type your text.');
      setListening(false);
    };
    recognition.onend = () => setListening(false);

    setError('');
    setResult(null);
    setListening(true);
    try {
      recognition.start();
    } catch {
      setListening(false);
      setError('Could not start speech recognition. Please try again.');
    }
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setError('');
    setResult(null);

    if (!text.trim()) {
      setError('Please enter some text.');
      return;
    }
    if (text.length > 5000) {
      setError('Please keep your text within 5,000 characters.');
      return;
    }

    setLoading(true);
    try {
      const response = await api.post('/sentiment', { text });
      setResult(response.data);
    } catch (err) {
      setError(err.response?.data?.error || 'Request failed. Check that the backend is running.');
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="card">
      <h2>Text Sentiment Demo</h2>
      <p>This learning demo uses a small word-list rule system. It is not a trained machine-learning model.</p>
      <form onSubmit={handleSubmit}>
        <textarea
          rows="5"
          maxLength={5000}
          value={text}
          onChange={(event) => setText(event.target.value)}
          placeholder="Type or speak your text..."
        />
        <small>{text.length}/5000 characters</small>
        <div className="row">
          <button type="button" className="secondary" onClick={startSpeech} disabled={listening}>
            {listening ? 'Listening...' : '🎤 Speak'}
          </button>
          <button type="submit" disabled={loading}>
            {loading ? 'Analyzing...' : 'Analyze'}
          </button>
        </div>
      </form>
      {error && <p className="alert error" role="alert">{error}</p>}
      {result && (
        <div className={`alert result ${result.label}`} role="status">
          <p>Sentiment: <b>{result.label}</b></p>
          <p>Demo score: {result.score}</p>
          <small>{result.method || 'Rule-based demonstration; score is not a calibrated probability.'}</small>
        </div>
      )}
    </section>
  );
}

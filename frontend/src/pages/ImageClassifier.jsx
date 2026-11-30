import { useState } from 'react';
import api from '../services/api';

export default function ImageClassifier() {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState('');
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  function onSelect(e) {
    const f = e.target.files[0];
    setResult(null); setError('');
    if (!f) return;
    if (!['image/jpeg', 'image/png'].includes(f.type)) { setError('Only JPEG or PNG allowed.'); return; }
    if (f.size > 5 * 1024 * 1024) { setError('Max size is 5 MB.'); return; }
    setFile(f);
    setPreview(URL.createObjectURL(f));
  }

  async function upload() {
    if (!file) { setError('Select an image first.'); return; }
    setLoading(true); setError('');
    const formData = new FormData();
    formData.append('image', file);
    try {
      const res = await api.post('/classify', formData);
      setResult(res.data);
    } catch (err) {
      setError(err.response?.data?.error || 'Upload failed.');
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="card">
      <h2>Image Classification</h2>
      <input type="file" accept="image/png,image/jpeg" onChange={onSelect} />
      {preview && <img src={preview} alt="preview" className="preview" />}
      <button onClick={upload} disabled={loading}>{loading ? 'Uploading...' : 'Classify'}</button>
      {error && <p className="alert error">{error}</p>}
      {result && <p className="alert result positive">Class: <b>{result.label}</b> (confidence {result.score})</p>}
    </div>
  );
}

import { useEffect, useState } from 'react';
import api from '../services/api';

export default function ImageClassifier() {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState('');
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  useEffect(() => () => {
    if (preview) URL.revokeObjectURL(preview);
  }, [preview]);

  function onSelect(event) {
    const selected = event.target.files?.[0];
    setResult(null);
    setError('');
    if (!selected) {
      setFile(null);
      setPreview('');
      return;
    }
    if (!['image/jpeg', 'image/png'].includes(selected.type)) {
      setFile(null);
      setPreview('');
      setError('Only JPEG or PNG images are allowed.');
      return;
    }
    if (selected.size > 5 * 1024 * 1024) {
      setFile(null);
      setPreview('');
      setError('Maximum image size is 5 MB.');
      return;
    }
    setFile(selected);
    setPreview(URL.createObjectURL(selected));
  }

  async function upload() {
    if (!file) {
      setError('Please select an image first.');
      return;
    }
    setLoading(true);
    setError('');
    const formData = new FormData();
    formData.append('image', file);
    try {
      const response = await api.post('/classify', formData);
      setResult(response.data);
    } catch (err) {
      setError(err.response?.data?.error || 'Upload failed. Check that the backend is running.');
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="card">
      <h2>Image Analysis Demo</h2>
      <p>This demo checks the dominant colour in an image. It does not identify objects or use a trained image-recognition model.</p>
      <input type="file" accept="image/png,image/jpeg" onChange={onSelect} />
      {preview && <img src={preview} alt="Selected image preview" className="preview" />}
      <button onClick={upload} disabled={loading || !file}>
        {loading ? 'Analyzing...' : 'Analyze image'}
      </button>
      {error && <p className="alert error">{error}</p>}
      {result && (
        <div className="alert result">
          <p>Dominant colour: <b>{result.label}</b></p>
          <p>Demo score: {result.score}</p>
          <small>{result.method}</small>
        </div>
      )}
    </section>
  );
}

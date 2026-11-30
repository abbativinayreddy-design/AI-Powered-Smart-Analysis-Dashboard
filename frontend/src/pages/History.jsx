import { useEffect, useState } from 'react';
import api from '../services/api';

export default function History() {
  const [items, setItems] = useState([]);
  const [error, setError] = useState('');

  const load = () => api.get('/predictions').then((r) => setItems(r.data)).catch(() => setError('Backend unavailable.'));
  useEffect(() => { load(); }, []);

  async function remove(id) {
    await api.delete(`/predictions/${id}`);
    load();
  }

  if (error) return <p className="alert error">{error}</p>;
  return (
    <div className="card">
      <h2>Prediction History</h2>
      {items.length === 0 ? <p>No records yet.</p> : (
        <table>
          <thead><tr><th>Type</th><th>Input</th><th>Label</th><th>Score</th><th>Time</th><th></th></tr></thead>
          <tbody>
            {items.map((i) => (
              <tr key={i.id}>
                <td>{i.type}</td><td>{i.input}</td><td>{i.label}</td><td>{i.score}</td>
                <td>{new Date(i.created_at).toLocaleString()}</td>
                <td><button className="secondary" onClick={() => remove(i.id)}>Delete</button></td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}

import { useEffect, useState } from 'react';
import { Chart as ChartJS, CategoryScale, LinearScale, PointElement, LineElement, BarElement, Tooltip, Legend } from 'chart.js';
import { Line, Bar } from 'react-chartjs-2';
import api from '../services/api';
import StatCard from '../components/StatCard.jsx';

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, BarElement, Tooltip, Legend);

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    api.get('/stats').then((r) => setStats(r.data)).catch(() => setError('Backend unavailable. Start the Flask server.'));
  }, []);

  if (error) return <p className="alert error">{error}</p>;
  if (!stats) return <p>Loading...</p>;

  const barData = { labels: stats.labels, datasets: [{ label: 'Predictions', data: stats.counts, backgroundColor: '#4f46e5' }] };
  const lineData = { labels: stats.runs.map((_, i) => `Run ${i + 1}`), datasets: [{ label: 'Confidence', data: stats.runs, borderColor: '#059669' }] };

  return (
    <>
      <div className="grid3">
        <StatCard title="Total predictions" value={stats.total} />
        <StatCard title="Avg confidence" value={stats.avg_confidence} />
        <StatCard title="Last run" value={stats.last_run ? new Date(stats.last_run).toLocaleString() : '-'} />
      </div>
      {stats.total === 0 ? (
        <p className="alert">No data yet. Try the Sentiment or Image page first.</p>
      ) : (
        <div className="grid2">
          <div className="card"><h3>Confidence trend</h3><Line data={lineData} /></div>
          <div className="card"><h3>Class distribution</h3><Bar data={barData} /></div>
        </div>
      )}
    </>
  );
}

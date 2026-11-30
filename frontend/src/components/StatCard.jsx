export default function StatCard({ title, value }) {
  return (
    <div className="card stat">
      <span>{title}</span>
      <strong>{value}</strong>
    </div>
  );
}

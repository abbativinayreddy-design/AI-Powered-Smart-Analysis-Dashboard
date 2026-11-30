import { NavLink } from 'react-router-dom';
export default function Navbar() {
  return (
    <header className="navbar">
      <h1>AI Smart Analysis Dashboard</h1>
      <nav>
        <NavLink to="/" end>Dashboard</NavLink>
        <NavLink to="/sentiment">Sentiment</NavLink>
        <NavLink to="/image">Image</NavLink>
        <NavLink to="/history">History</NavLink>
      </nav>
    </header>
  );
}

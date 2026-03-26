import { useState, useEffect, useRef } from 'react';
import { Routes, Route, NavLink, useNavigate } from 'react-router-dom';
import Home from './pages/Home';
import ChartView from './pages/ChartView';
import Opportunities from './pages/Opportunities';
import Portfolio from './pages/Portfolio';
import KeyboardHelp from './components/KeyboardHelp';
import './App.css';

function App() {
  const [searchQuery, setSearchQuery] = useState('');
  const [showSearch, setShowSearch] = useState(false);
  const [showHelp, setShowHelp] = useState(false);
  const searchRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);
  const navigate = useNavigate();

  // Keyboard shortcuts
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      const isInputFocused = ['INPUT', 'TEXTAREA'].includes((e.target as HTMLElement).tagName);

      // Escape to close dialogs
      if (e.key === 'Escape') {
        setShowSearch(false);
        setShowHelp(false);
        setSearchQuery('');
        return;
      }

      // Skip other shortcuts when in input
      if (isInputFocused) return;

      // S to open search
      if (e.key === 's' || e.key === 'S') {
        e.preventDefault();
        setShowSearch(true);
        setTimeout(() => inputRef.current?.focus(), 50);
      }

      // ? to show help
      if (e.key === '?' || (e.shiftKey && e.key === '/')) {
        e.preventDefault();
        setShowHelp((prev) => !prev);
      }

      // Number keys for navigation
      if (e.key === '1') {
        e.preventDefault();
        navigate('/');
      }
      if (e.key === '2') {
        e.preventDefault();
        navigate('/chart');
      }
      if (e.key === '3') {
        e.preventDefault();
        navigate('/opportunities');
      }
      if (e.key === '4') {
        e.preventDefault();
        navigate('/portfolio');
      }
    };

    document.addEventListener('keydown', handleKeyDown);
    return () => document.removeEventListener('keydown', handleKeyDown);
  }, [navigate]);

  // Close search on click outside
  useEffect(() => {
    const handleClickOutside = (e: MouseEvent) => {
      if (searchRef.current && !searchRef.current.contains(e.target as Node)) {
        setShowSearch(false);
      }
    };

    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    if (searchQuery.trim()) {
      navigate(`/chart/${searchQuery.toUpperCase()}`);
      setShowSearch(false);
      setSearchQuery('');
    }
  };

  return (
    <div className="app">
      <header className="header">
        <div className="container">
          <nav className="nav">
            <div className="logo">US Stock Hub</div>

            <div className="search-container" ref={searchRef}>
              {showSearch ? (
                <form onSubmit={handleSearch} className="search-form">
                  <input
                    ref={inputRef}
                    type="text"
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value.toUpperCase())}
                    placeholder="Search symbol... (ESC to close)"
                    className="search-input"
                    autoFocus
                  />
                  <button type="submit" className="search-btn">Go</button>
                </form>
              ) : (
                <button
                  className="search-toggle"
                  onClick={() => {
                    setShowSearch(true);
                    setTimeout(() => inputRef.current?.focus(), 50);
                  }}
                  title="Search (S)"
                >
                  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <circle cx="11" cy="11" r="8"/>
                    <path d="m21 21-4.35-4.35"/>
                  </svg>
                  <span>Search</span>
                </button>
              )}
            </div>

            <div className="nav-links">
              <NavLink to="/" className={({ isActive }) => isActive ? 'active' : ''}>
                Dashboard
              </NavLink>
              <NavLink to="/chart" className={({ isActive }) => isActive ? 'active' : ''}>
                Chart & News
              </NavLink>
              <NavLink to="/opportunities" className={({ isActive }) => isActive ? 'active' : ''}>
                Opportunities
              </NavLink>
              <NavLink to="/portfolio" className={({ isActive }) => isActive ? 'active' : ''}>
                Portfolio
              </NavLink>
              <button
                className="help-toggle"
                onClick={() => setShowHelp(true)}
                title="Keyboard shortcuts (?)"
              >
                ?
              </button>
            </div>
          </nav>
        </div>
      </header>
      <main className="main">
        <div className="container">
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/chart" element={<ChartView />} />
            <Route path="/chart/:symbol" element={<ChartView />} />
            <Route path="/opportunities" element={<Opportunities />} />
            <Route path="/portfolio" element={<Portfolio />} />
          </Routes>
        </div>
      </main>

      {showHelp && <KeyboardHelp onClose={() => setShowHelp(false)} />}
    </div>
  );
}

export default App;

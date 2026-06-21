import { useTypeahead } from './hooks/useTypeahead';
import './App.css';

export default function App() {
  const {
    query,
    setQuery,
    suggestions,
    loading,
    error,
    activeIndex,
    handleSearch,
    handleKeyDown,
  } = useTypeahead({ debounceMs: 300 });

  return (
    <div className="app">
      <header className="header">
        <h1>Search Typeahead</h1>
        <p>Type to see suggestions powered by FastAPI + SQLite + Distributed Cache</p>
      </header>

      <div className="search-container">
        <div className="search-box">
          <input
            type="text"
            className="search-input"
            placeholder="Search for phones, laptops, tutorials..."
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyDown={handleKeyDown}
            aria-label="Search input"
            aria-autocomplete="list"
            aria-controls="suggestions-list"
            aria-activedescendant={activeIndex >= 0 ? `suggestion-${activeIndex}` : undefined}
          />
          <button
            className="search-button"
            onClick={() => handleSearch()}
            disabled={!query.trim()}
          >
            Search
          </button>
        </div>

        {loading && <div className="status loading" role="status">Loading suggestions...</div>}
        {error && <div className="status error" role="alert">{error}</div>}

        {suggestions.length > 0 && !loading && (
          <ul className="suggestions" id="suggestions-list" role="listbox">
            {suggestions.map((s, i) => (
              <li
                key={s.query}
                id={`suggestion-${i}`}
                role="option"
                aria-selected={i === activeIndex}
                className={`suggestion-item ${i === activeIndex ? 'active' : ''}`}
                onClick={() => handleSearch(s.query)}
                onMouseEnter={() => {}}
              >
                <span className="suggestion-query">{s.query}</span>
                <span className="suggestion-score">{s.score.toLocaleString()}</span>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}

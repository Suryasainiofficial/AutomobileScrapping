import { useState } from 'react'
import './index.css'

function App() {
  const [query, setQuery] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)

  const handleSearch = async (e) => {
    e.preventDefault()
    if (!query) return

    setLoading(true)
    setError(null)
    setResult(null)

    try {
      const apiUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000'
      const response = await fetch(`${apiUrl}/search`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ name: query }),
      })

      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.detail || 'Failed to fetch car data')
      }

      const data = await response.json()
      if (!data.success) {
         throw new Error(data.error || 'Could not find details for this car.')
      }
      setResult(data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="app-container">
      <header>
        <h1>AutoScout Pro</h1>
        <p>Comprehensive Automobile Intelligence</p>
      </header>

      <div className="search-container">
        <form onSubmit={handleSearch}>
          <input
            type="text"
            className="search-box"
            placeholder="Enter car name (e.g. BMW M3, Audi A4)..."
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
          <button type="submit" className="search-btn">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <circle cx="11" cy="11" r="8"></circle>
              <line x1="21" y1="21" x2="16.65" y2="16.65"></line>
            </svg>
          </button>
        </form>
      </div>

      {loading && (
        <div className="loading-state">
          <div className="loader"></div>
          <p>Analyzing vehicle data...</p>
        </div>
      )}

      {error && <div className="error-message">{error}</div>}

      {result && (
        <div className={`results-container visible`}>
          <div className="vehicle-header">
            <div className="vehicle-title">
              <h2>{result.vehicle}</h2>
              <div className="feature-tags">
                {result.features && result.features.map((f, i) => (
                  <span key={i} className="feature-badge">{f}</span>
                ))}
              </div>
            </div>
            <div className="price-tag">
              <span className="price-label">RRP Starting from</span>
              <span className="price-value">{result.price_range}</span>
            </div>
          </div>

          <div className="engine-section">
            <h3>Technical Configurations & Trims</h3>
            <div className="engine-grid">
              {result.engines && result.engines.map((engine, index) => (
                <div className="engine-card" key={index}>
                  <h4>{engine.name}</h4>
                  <div className="spec-list">
                    {Object.entries(engine.specs).map(([label, value]) => (
                      <div className="spec-row" key={label}>
                        <span className="spec-label">{label}</span>
                        <span className="spec-value">{value}</span>
                      </div>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          </div>
          
          {(!result.engines || result.engines.length === 0) && (
            <p className="no-data">Detailed engine data unavailable for this specific model.</p>
          )}
        </div>
      )}
    </div>
  )
}

export default App

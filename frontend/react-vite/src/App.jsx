import { useState, useEffect } from 'react'
import './App.css'

const API_URL = 'http://localhost:8000'

function App() {
    const [userId, setUserId] = useState('')
    const [numRecos, setNumRecos] = useState(10)
    const [loading, setLoading] = useState(false)
    const [error, setError] = useState('')
    const [results, setResults] = useState(null)
    const [stats, setStats] = useState(null)
    const [topMovies, setTopMovies] = useState(null)
    const [popularMovies, setPopularMovies] = useState(null)
    const [performance, setPerformance] = useState(null)
    const [streaming, setStreaming] = useState(null)

    useEffect(() => {
        fetchAllStats()
        // Rafraîchir le streaming toutes les 30s
        const interval = setInterval(fetchStreaming, 30000)
        return () => clearInterval(interval)
    }, [])

    const fetchAllStats = () => {
        fetchStats()
        fetchTopMovies()
        fetchPopularMovies()
        fetchPerformance()
        fetchStreaming()
    }

    const fetchStats = async () => {
        try {
            const response = await fetch(`${API_URL}/reco/stats`)
            if (response.ok) {
                const data = await response.json()
                setStats(data)
            }
        } catch (err) {
            console.error('Erreur stats:', err)
        }
    }

    const fetchTopMovies = async () => {
        try {
            const response = await fetch(`${API_URL}/reco/top-movies?n=5`)
            if (response.ok) {
                const data = await response.json()
                setTopMovies(data.results)
            }
        } catch (err) {
            console.error('Erreur top movies:', err)
        }
    }

    const fetchPopularMovies = async () => {
        try {
            const response = await fetch(`${API_URL}/reco/popular?n=5`)
            if (response.ok) {
                const data = await response.json()
                setPopularMovies(data)
            }
        } catch (err) { }
    }

    const fetchPerformance = async () => {
        try {
            const response = await fetch(`${API_URL}/reco/performance`)
            if (response.ok) {
                const data = await response.json()
                setPerformance(data[0]) // Dernier run
            }
        } catch (err) { }
    }

    const fetchStreaming = async () => {
        try {
            const response = await fetch(`${API_URL}/reco/streaming`)
            if (response.ok) {
                const data = await response.json()
                setStreaming(data[0]) // Dernière minute
            }
        } catch (err) { }
    }

    const handleGetRecommendations = async () => {
        if (!userId) {
            setError('Veuillez entrer un User ID')
            return
        }

        if (numRecos < 1) {
            setError('Le nombre de recommandations doit être au moins 1')
            return
        }

        setLoading(true)
        setError('')
        setResults(null)

        try {
            const response = await fetch(`${API_URL}/reco/${userId}?n=${numRecos}`)

            if (!response.ok) {
                const errorData = await response.json()
                throw new Error(errorData.detail || 'Erreur serveur')
            }

            const data = await response.json()
            setResults(data)
        } catch (err) {
            setError(err.message)
        } finally {
            setLoading(false)
        }
    }

    const handleRandomRecommendations = async () => {
        if (numRecos < 1) {
            setError('Le nombre de recommandations doit être au moins 1')
            return
        }

        setLoading(true)
        setError('')
        setResults(null)

        try {
            const response = await fetch(`${API_URL}/reco/random?n=${numRecos}`)

            if (!response.ok) {
                const errorData = await response.json()
                throw new Error(errorData.detail || 'Erreur serveur')
            }

            const data = await response.json()
            setUserId(data.user_id)
            setResults(data)
        } catch (err) {
            setError(err.message)
        } finally {
            setLoading(false)
        }
    }

    const handleKeyPress = (e) => {
        if (e.key === 'Enter') {
            handleGetRecommendations()
        }
    }

    return (
        <div className="app">
            <div className="container">
                <h1>🎬 Mini Netflix</h1>
                <p className="subtitle">Système de recommandations BigData (ALS + Spark)</p>

                {stats && (
                    <div className="stats-grid">
                        <div className="stat-card">
                            <span className="stat-icon">👥</span>
                            <div className="stat-info">
                                <span className="stat-value">{stats.total_users.toLocaleString()}</span>
                                <span className="stat-label">Utilisateurs</span>
                            </div>
                        </div>
                        <div className="stat-card">
                            <span className="stat-icon">🎥</span>
                            <div className="stat-info">
                                <span className="stat-value">{stats.total_movies}</span>
                                <span className="stat-label">Films</span>
                            </div>
                        </div>
                        <div className="stat-card">
                            <span className="stat-icon">📈</span>
                            <div className="stat-info">
                                <span className="stat-value">{stats.avg_score.toFixed(2)}</span>
                                <span className="stat-label">Score Moyen</span>
                            </div>
                        </div>
                        {performance && (
                            <div className="stat-card performance">
                                <span className="stat-icon">🎯</span>
                                <div className="stat-info">
                                    <span className="stat-value">{performance.rmse.toFixed(4)}</span>
                                    <span className="stat-label">RMSE (Précision)</span>
                                </div>
                            </div>
                        )}
                        {streaming && (
                            <div className="stat-card live">
                                <span className="stat-icon pulse">🔴</span>
                                <div className="stat-info">
                                    <span className="stat-value">{streaming.cnt}</span>
                                    <span className="stat-label">Ratings / min</span>
                                </div>
                            </div>
                        )}
                    </div>
                )}

                <div className="main-layout">
                    <div className="left-panel">
                        <div className="form-section">
                            <h3>🔍 Rechercher des Recommandations</h3>
                            <div className="input-group">
                                <div className="input-wrapper">
                                    <label htmlFor="userId">👤 User ID</label>
                                    <input
                                        type="number"
                                        id="userId"
                                        placeholder="Ex: 123"
                                        min="1"
                                        value={userId}
                                        onChange={(e) => setUserId(e.target.value)}
                                        onKeyPress={handleKeyPress}
                                    />
                                </div>
                                <div className="input-wrapper">
                                    <label htmlFor="numRecos">🎯 Nombre</label>
                                    <input
                                        type="number"
                                        id="numRecos"
                                        min="1"
                                        max="100"
                                        value={numRecos}
                                        onChange={(e) => setNumRecos(e.target.value)}
                                        onKeyPress={handleKeyPress}
                                    />
                                </div>
                            </div>

                            <div className="button-group">
                                <button
                                    className="btn-primary"
                                    onClick={handleGetRecommendations}
                                    disabled={loading}
                                >
                                    🔍 Analyser
                                </button>
                                <button
                                    className="btn-secondary"
                                    onClick={handleRandomRecommendations}
                                    disabled={loading}
                                >
                                    🎲 Aléatoire
                                </button>
                            </div>
                        </div>

                        {error && (
                            <div className="error">
                                ❌ Erreur: {error}
                            </div>
                        )}

                        {loading && (
                            <div className="loading">
                                <div className="spinner"></div>
                                <p>Chargement...</p>
                            </div>
                        )}

                        {results && !loading && (
                            <div className="results">
                                <div className="results-header">
                                    <h2>📊 Recommandations pour #{results.user_id}</h2>
                                </div>
                                <table>
                                    <thead>
                                        <tr>
                                            <th>#</th>
                                            <th>🎬 Titre</th>
                                            <th>🆔 ID</th>
                                            <th>⭐ Score</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        {results.results.map((item, index) => (
                                            <tr key={item.movie_id}>
                                                <td><span className="rank">{index + 1}</span></td>
                                                <td><strong>{item.title}</strong></td>
                                                <td><span className="movie-id">{item.movie_id}</span></td>
                                                <td><span className="score">{item.score.toFixed(3)}</span></td>
                                            </tr>
                                        ))}
                                    </tbody>
                                </table>
                            </div>
                        )}
                    </div>

                    <div className="right-panel">
                        {topMovies && (
                            <div className="top-movies-section">
                                <h3>⭐ Top Rated</h3>
                                <div className="top-movies-list">
                                    {topMovies.map((movie, index) => (
                                        <div key={movie.movie_id} className="top-movie-item">
                                            <span className="top-rank">{index + 1}</span>
                                            <div className="top-movie-info">
                                                <span className="top-movie-title">{movie.title}</span>
                                                <span className="top-movie-score">Score: {movie.avg_score.toFixed(2)}</span>
                                            </div>
                                        </div>
                                    ))}
                                </div>
                            </div>
                        )}

                        {popularMovies && (
                            <div className="top-movies-section popular">
                                <h3>🔥 Populaires</h3>
                                <div className="top-movies-list">
                                    {popularMovies.map((movie, index) => (
                                        <div key={movie.movie_id} className="top-movie-item">
                                            <span className="top-rank blue">{index + 1}</span>
                                            <div className="top-movie-info">
                                                <span className="top-movie-title">{movie.title}</span>
                                                <span className="top-movie-score">{movie.n_ratings} avis</span>
                                            </div>
                                        </div>
                                    ))}
                                </div>
                            </div>
                        )}

                        <div className="info-box">
                            <h4>ℹ️ Pipeline Big Data</h4>
                            <p>Spark ALS trite ml-32m en parallèle. Streaming via Kafka vers HDFS et PostgreSQL.</p>
                            <button className="btn-small" onClick={fetchAllStats}>🔄 Actualiser tout</button>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    )
}

export default App

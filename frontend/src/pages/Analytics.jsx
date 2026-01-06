import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { analyticsAPI } from '../services/api'
import '../styles/analytics.css'

function Analytics() {
    const [analytics, setAnalytics] = useState(null)
    const [loading, setLoading] = useState(true)
    const navigate = useNavigate()

    useEffect(() => {
        loadAnalytics()
    }, [])

    const loadAnalytics = async () => {
        try {
            const response = await analyticsAPI.getOverview()
            setAnalytics(response.data)
        } catch (error) {
            console.error('Error loading analytics:', error)
        } finally {
            setLoading(false)
        }
    }

    if (loading) {
        return (
            <div className="loading-container">
                <div className="spinner"></div>
                <p>Loading analytics...</p>
            </div>
        )
    }

    return (
        <div className="analytics-container">
            <header className="analytics-header">
                <button className="btn btn-ghost" onClick={() => navigate('/dashboard')}>
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                        <line x1="19" y1="12" x2="5" y2="12" strokeWidth="2" strokeLinecap="round" />
                        <polyline points="12 19 5 12 12 5" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
                    </svg>
                    Back to Dashboard
                </button>
                <h1>Your Learning Analytics</h1>
            </header>

            <main className="analytics-main">
                <div className="container">
                    {/* Stats Grid */}
                    <div className="stats-grid">
                        <div className="stat-card card fade-in">
                            <div className="stat-icon" style={{ background: 'hsla(250, 70%, 60%, 0.1)' }}>
                                <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="hsl(250, 70%, 60%)">
                                    <circle cx="12" cy="12" r="10" strokeWidth="2" />
                                    <polyline points="12 6 12 12 16 14" strokeWidth="2" strokeLinecap="round" />
                                </svg>
                            </div>
                            <div className="stat-content">
                                <h3>Study Time</h3>
                                <p className="stat-value">{analytics?.total_study_time_minutes || 0} min</p>
                                <p className="stat-label">Total time spent learning</p>
                            </div>
                        </div>

                        <div className="stat-card card fade-in" style={{ animationDelay: '0.1s' }}>
                            <div className="stat-icon" style={{ background: 'hsla(140, 70%, 50%, 0.1)' }}>
                                <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="hsl(140, 70%, 50%)">
                                    <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14" strokeWidth="2" strokeLinecap="round" />
                                    <polyline points="22 4 12 14.01 9 11.01" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
                                </svg>
                            </div>
                            <div className="stat-content">
                                <h3>Topics Mastered</h3>
                                <p className="stat-value">{analytics?.topics_mastered || 0}</p>
                                <p className="stat-label">Topics with 80%+ mastery</p>
                            </div>
                        </div>

                        <div className="stat-card card fade-in" style={{ animationDelay: '0.2s' }}>
                            <div className="stat-icon" style={{ background: 'hsla(40, 90%, 55%, 0.1)' }}>
                                <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="hsl(40, 90%, 55%)">
                                    <path d="M12 2v20M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6" strokeWidth="2" strokeLinecap="round" />
                                </svg>
                            </div>
                            <div className="stat-content">
                                <h3>Current Streak</h3>
                                <p className="stat-value">{analytics?.current_streak_days || 0} days</p>
                                <p className="stat-label">Keep it up!</p>
                            </div>
                        </div>

                        <div className="stat-card card fade-in" style={{ animationDelay: '0.3s' }}>
                            <div className="stat-icon" style={{ background: 'hsla(190, 80%, 50%, 0.1)' }}>
                                <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="hsl(190, 80%, 50%)">
                                    <path d="M9 11l3 3L22 4" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
                                    <path d="M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11" strokeWidth="2" strokeLinecap="round" />
                                </svg>
                            </div>
                            <div className="stat-content">
                                <h3>Quiz Score</h3>
                                <p className="stat-value">{analytics?.average_quiz_score?.toFixed(1) || 0}%</p>
                                <p className="stat-label">Average across {analytics?.total_quizzes_taken || 0} quizzes</p>
                            </div>
                        </div>
                    </div>

                    {/* Topic Mastery */}
                    {analytics?.topic_mastery && analytics.topic_mastery.length > 0 && (
                        <section className="mastery-section">
                            <h2>Topic Mastery</h2>
                            <div className="mastery-grid">
                                {analytics.topic_mastery.map(topic => (
                                    <div key={topic.topic_id} className="mastery-card card fade-in">
                                        <div className="mastery-header">
                                            <h3>{topic.topic_name}</h3>
                                            <span className={`badge ${topic.mastery_percentage >= 80 ? 'badge-success' :
                                                    topic.mastery_percentage >= 60 ? 'badge-warning' :
                                                        'badge-error'
                                                }`}>
                                                {topic.mastery_percentage.toFixed(0)}%
                                            </span>
                                        </div>

                                        <div className="progress">
                                            <div
                                                className="progress-bar"
                                                style={{ width: `${topic.mastery_percentage}%` }}
                                            ></div>
                                        </div>

                                        <div className="mastery-stats">
                                            <span>{topic.concepts_mastered} / {topic.concepts_total} concepts mastered</span>
                                            {topic.last_practiced && (
                                                <span className="text-sm">
                                                    Last practiced: {new Date(topic.last_practiced).toLocaleDateString()}
                                                </span>
                                            )}
                                        </div>
                                    </div>
                                ))}
                            </div>
                        </section>
                    )}

                    {/* Weak Areas */}
                    {analytics?.weak_areas && analytics.weak_areas.length > 0 && (
                        <section className="weak-areas-section">
                            <h2>Areas to Improve</h2>
                            <div className="weak-areas-list">
                                {analytics.weak_areas.map((area, index) => (
                                    <div key={index} className="weak-area-item card fade-in">
                                        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                                            <circle cx="12" cy="12" r="10" strokeWidth="2" />
                                            <line x1="12" y1="8" x2="12" y2="12" strokeWidth="2" strokeLinecap="round" />
                                            <line x1="12" y1="16" x2="12.01" y2="16" strokeWidth="2" strokeLinecap="round" />
                                        </svg>
                                        <span>{area}</span>
                                    </div>
                                ))}
                            </div>
                        </section>
                    )}
                </div>
            </main>
        </div>
    )
}

export default Analytics

import { useState } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import '../styles/auth.css'

function Login() {
    const [email, setEmail] = useState('')
    const [password, setPassword] = useState('')
    const [error, setError] = useState('')
    const [loading, setLoading] = useState(false)
    const navigate = useNavigate()
    const { login } = useAuth()

    const handleSubmit = async (e) => {
        e.preventDefault()
        setError('')
        setLoading(true)

        try {
            const user = await login(email, password)

            // Redirect based on onboarding status
            if (user.onboarding_completed) {
                navigate('/dashboard')
            } else {
                navigate('/onboarding')
            }
        } catch (err) {
            setError(err.response?.data?.detail || 'Login failed. Please try again.')
        } finally {
            setLoading(false)
        }
    }

    return (
        <div className="auth-container">
            <div className="auth-background">
                <div className="gradient-orb orb-1"></div>
                <div className="gradient-orb orb-2"></div>
                <div className="gradient-orb orb-3"></div>
            </div>

            <div className="auth-content">
                <div className="auth-card card-glass fade-in">
                    <div className="auth-header">
                        <div className="auth-icon">
                            <svg width="48" height="48" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                                <path d="M12 2L2 7L12 12L22 7L12 2Z" fill="url(#gradient)" />
                                <path d="M2 17L12 22L22 17" stroke="url(#gradient)" strokeWidth="2" strokeLinecap="round" />
                                <path d="M2 12L12 17L22 12" stroke="url(#gradient)" strokeWidth="2" strokeLinecap="round" />
                                <defs>
                                    <linearGradient id="gradient" x1="2" y1="2" x2="22" y2="22">
                                        <stop offset="0%" stopColor="hsl(250, 70%, 60%)" />
                                        <stop offset="100%" stopColor="hsl(190, 80%, 50%)" />
                                    </linearGradient>
                                </defs>
                            </svg>
                        </div>
                        <h1>Welcome Back</h1>
                        <p>Sign in to continue your learning journey</p>
                    </div>

                    <form onSubmit={handleSubmit} className="auth-form">
                        {error && (
                            <div className="alert alert-error fade-in">
                                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                                    <circle cx="12" cy="12" r="10" strokeWidth="2" />
                                    <line x1="12" y1="8" x2="12" y2="12" strokeWidth="2" strokeLinecap="round" />
                                    <line x1="12" y1="16" x2="12.01" y2="16" strokeWidth="2" strokeLinecap="round" />
                                </svg>
                                {error}
                            </div>
                        )}

                        <div className="form-group">
                            <label htmlFor="email">Email Address</label>
                            <input
                                id="email"
                                type="email"
                                className="input"
                                placeholder="you@example.com"
                                value={email}
                                onChange={(e) => setEmail(e.target.value)}
                                required
                                autoFocus
                            />
                        </div>

                        <div className="form-group">
                            <label htmlFor="password">Password</label>
                            <input
                                id="password"
                                type="password"
                                className="input"
                                placeholder="••••••••"
                                value={password}
                                onChange={(e) => setPassword(e.target.value)}
                                required
                                minLength={8}
                            />
                        </div>

                        <button type="submit" className="btn btn-primary btn-lg" disabled={loading}>
                            {loading ? (
                                <>
                                    <div className="spinner" style={{ width: '20px', height: '20px', borderWidth: '2px' }}></div>
                                    Signing in...
                                </>
                            ) : (
                                <>
                                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                                        <path d="M15 3h4a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-4" strokeWidth="2" strokeLinecap="round" />
                                        <polyline points="10 17 15 12 10 7" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
                                        <line x1="15" y1="12" x2="3" y2="12" strokeWidth="2" strokeLinecap="round" />
                                    </svg>
                                    Sign In
                                </>
                            )}
                        </button>
                    </form>

                    <div className="auth-footer">
                        <p>
                            Don't have an account?{' '}
                            <Link to="/register" className="auth-link">
                                Sign up for free
                            </Link>
                        </p>
                    </div>
                </div>

                <div className="auth-features">
                    <div className="feature-card fade-in" style={{ animationDelay: '0.1s' }}>
                        <div className="feature-icon">🎯</div>
                        <h3>Personalized Learning</h3>
                        <p>Adaptive explanations tailored to your learning style</p>
                    </div>
                    <div className="feature-card fade-in" style={{ animationDelay: '0.2s' }}>
                        <div className="feature-icon">📚</div>
                        <h3>Your Notes, Your Knowledge</h3>
                        <p>Upload PDFs, slides, and images to build your knowledge base</p>
                    </div>
                    <div className="feature-card fade-in" style={{ animationDelay: '0.3s' }}>
                        <div className="feature-icon">🚀</div>
                        <h3>AI-Powered Insights</h3>
                        <p>Get instant answers grounded in your study materials</p>
                    </div>
                </div>
            </div>
        </div>
    )
}

export default Login

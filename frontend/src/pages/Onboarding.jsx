import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { topicsAPI } from '../services/api'
import '../styles/onboarding.css'

function Onboarding() {
    const [step, setStep] = useState(1)
    const [formData, setFormData] = useState({
        learning_style: '',
        pace: '',
        subjects_of_interest: [],
        current_class_degree: '',
    })
    const [subjectInput, setSubjectInput] = useState('')
    const [loading, setLoading] = useState(false)
    const [error, setError] = useState('')
    const navigate = useNavigate()
    const { setUser } = useAuth()

    const learningStyles = [
        {
            value: 'summaries',
            icon: '📝',
            title: 'Short Summaries',
            description: 'Concise bullet points and quick overviews'
        },
        {
            value: 'deep',
            icon: '🔍',
            title: 'Deep Explanations',
            description: 'Detailed explanations with real-world analogies'
        },
        {
            value: 'step_by_step',
            icon: '📋',
            title: 'Step-by-Step',
            description: 'Structured, numbered steps and guided learning'
        },
        {
            value: 'visual',
            icon: '🎨',
            title: 'Visual & Interactive',
            description: 'Diagrams, videos, and interactive resources'
        }
    ]

    const paces = [
        { value: 'slow', icon: '🐢', title: 'Slow & Steady', description: 'Take your time, review often' },
        { value: 'normal', icon: '🚶', title: 'Normal Pace', description: 'Balanced learning speed' },
        { value: 'fast', icon: '🚀', title: 'Fast Track', description: 'Quick and efficient learning' }
    ]

    const handleAddSubject = () => {
        if (subjectInput.trim() && !formData.subjects_of_interest.includes(subjectInput.trim())) {
            setFormData({
                ...formData,
                subjects_of_interest: [...formData.subjects_of_interest, subjectInput.trim()]
            })
            setSubjectInput('')
        }
    }

    const handleRemoveSubject = (subject) => {
        setFormData({
            ...formData,
            subjects_of_interest: formData.subjects_of_interest.filter(s => s !== subject)
        })
    }

    const handleNext = () => {
        if (step === 1 && !formData.learning_style) {
            setError('Please select a learning style')
            return
        }
        if (step === 2 && !formData.pace) {
            setError('Please select a pace')
            return
        }
        setError('')
        setStep(step + 1)
    }

    const handleBack = () => {
        setError('')
        setStep(step - 1)
    }

    const handleSubmit = async () => {
        setLoading(true)
        setError('')

        try {
            await topicsAPI.createPreferences(formData)

            // Update user state
            setUser(prev => ({ ...prev, onboarding_completed: true }))

            navigate('/dashboard')
        } catch (err) {
            setError(err.response?.data?.detail || 'Failed to save preferences')
        } finally {
            setLoading(false)
        }
    }

    return (
        <div className="onboarding-container">
            <div className="onboarding-background">
                <div className="gradient-orb orb-1"></div>
                <div className="gradient-orb orb-2"></div>
            </div>

            <div className="onboarding-content">
                <div className="onboarding-header fade-in">
                    <h1>Let's Personalize Your Learning</h1>
                    <p>Help us understand how you learn best</p>

                    <div className="progress-steps">
                        {[1, 2, 3].map(i => (
                            <div key={i} className={`progress-step ${i <= step ? 'active' : ''}`}>
                                <div className="step-number">{i}</div>
                                <div className="step-label">
                                    {i === 1 ? 'Style' : i === 2 ? 'Pace' : 'Subjects'}
                                </div>
                            </div>
                        ))}
                    </div>
                </div>

                <div className="onboarding-card card-glass fade-in">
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

                    {/* Step 1: Learning Style */}
                    {step === 1 && (
                        <div className="onboarding-step">
                            <h2>How do you prefer to learn?</h2>
                            <p className="step-description">Choose the style that resonates with you most</p>

                            <div className="options-grid">
                                {learningStyles.map(style => (
                                    <button
                                        key={style.value}
                                        type="button"
                                        className={`option-card ${formData.learning_style === style.value ? 'selected' : ''}`}
                                        onClick={() => setFormData({ ...formData, learning_style: style.value })}
                                    >
                                        <div className="option-icon">{style.icon}</div>
                                        <h3>{style.title}</h3>
                                        <p>{style.description}</p>
                                        {formData.learning_style === style.value && (
                                            <div className="selected-badge">
                                                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                                                    <polyline points="20 6 9 17 4 12" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" />
                                                </svg>
                                            </div>
                                        )}
                                    </button>
                                ))}
                            </div>
                        </div>
                    )}

                    {/* Step 2: Pace */}
                    {step === 2 && (
                        <div className="onboarding-step">
                            <h2>What's your preferred learning pace?</h2>
                            <p className="step-description">We'll adjust the depth and speed of explanations</p>

                            <div className="options-grid">
                                {paces.map(pace => (
                                    <button
                                        key={pace.value}
                                        type="button"
                                        className={`option-card ${formData.pace === pace.value ? 'selected' : ''}`}
                                        onClick={() => setFormData({ ...formData, pace: pace.value })}
                                    >
                                        <div className="option-icon">{pace.icon}</div>
                                        <h3>{pace.title}</h3>
                                        <p>{pace.description}</p>
                                        {formData.pace === pace.value && (
                                            <div className="selected-badge">
                                                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                                                    <polyline points="20 6 9 17 4 12" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" />
                                                </svg>
                                            </div>
                                        )}
                                    </button>
                                ))}
                            </div>
                        </div>
                    )}

                    {/* Step 3: Subjects */}
                    {step === 3 && (
                        <div className="onboarding-step">
                            <h2>What subjects are you studying?</h2>
                            <p className="step-description">Add your current courses or topics of interest</p>

                            <div className="subject-input-group">
                                <input
                                    type="text"
                                    className="input"
                                    placeholder="e.g., Database Management, Neural Networks"
                                    value={subjectInput}
                                    onChange={(e) => setSubjectInput(e.target.value)}
                                    onKeyPress={(e) => e.key === 'Enter' && (e.preventDefault(), handleAddSubject())}
                                />
                                <button type="button" className="btn btn-secondary" onClick={handleAddSubject}>
                                    Add
                                </button>
                            </div>

                            {formData.subjects_of_interest.length > 0 && (
                                <div className="subjects-list">
                                    {formData.subjects_of_interest.map(subject => (
                                        <div key={subject} className="subject-tag">
                                            <span>{subject}</span>
                                            <button
                                                type="button"
                                                onClick={() => handleRemoveSubject(subject)}
                                                className="remove-btn"
                                            >
                                                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                                                    <line x1="18" y1="6" x2="6" y2="18" strokeWidth="2" strokeLinecap="round" />
                                                    <line x1="6" y1="6" x2="18" y2="18" strokeWidth="2" strokeLinecap="round" />
                                                </svg>
                                            </button>
                                        </div>
                                    ))}
                                </div>
                            )}

                            <div className="form-group mt-lg">
                                <label htmlFor="degree">Current Class/Degree (Optional)</label>
                                <input
                                    id="degree"
                                    type="text"
                                    className="input"
                                    placeholder="e.g., Computer Science - Year 3"
                                    value={formData.current_class_degree}
                                    onChange={(e) => setFormData({ ...formData, current_class_degree: e.target.value })}
                                />
                            </div>
                        </div>
                    )}

                    {/* Navigation Buttons */}
                    <div className="onboarding-actions">
                        {step > 1 && (
                            <button type="button" className="btn btn-ghost" onClick={handleBack}>
                                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                                    <line x1="19" y1="12" x2="5" y2="12" strokeWidth="2" strokeLinecap="round" />
                                    <polyline points="12 19 5 12 12 5" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
                                </svg>
                                Back
                            </button>
                        )}

                        {step < 3 ? (
                            <button type="button" className="btn btn-primary" onClick={handleNext}>
                                Next
                                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                                    <line x1="5" y1="12" x2="19" y2="12" strokeWidth="2" strokeLinecap="round" />
                                    <polyline points="12 5 19 12 12 19" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
                                </svg>
                            </button>
                        ) : (
                            <button
                                type="button"
                                className="btn btn-primary"
                                onClick={handleSubmit}
                                disabled={loading}
                            >
                                {loading ? (
                                    <>
                                        <div className="spinner" style={{ width: '20px', height: '20px', borderWidth: '2px' }}></div>
                                        Saving...
                                    </>
                                ) : (
                                    <>
                                        Complete Setup
                                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                                            <polyline points="20 6 9 17 4 12" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
                                        </svg>
                                    </>
                                )}
                            </button>
                        )}
                    </div>
                </div>
            </div>
        </div>
    )
}

export default Onboarding

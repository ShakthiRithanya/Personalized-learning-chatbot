import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { topicsAPI, documentsAPI, learningAPI } from '../services/api'
import { useDropzone } from 'react-dropzone'
import '../styles/dashboard.css'

function Dashboard() {
    const [topics, setTopics] = useState([])
    const [showCreateModal, setShowCreateModal] = useState(false)
    const [showUploadModal, setShowUploadModal] = useState(false)
    const [selectedTopic, setSelectedTopic] = useState(null)
    const [newTopicName, setNewTopicName] = useState('')
    const [newTopicDesc, setNewTopicDesc] = useState('')
    const [loading, setLoading] = useState(true)
    const [uploading, setUploading] = useState(false)
    const [nextTopic, setNextTopic] = useState(null)
    const navigate = useNavigate()
    const { user, logout } = useAuth()

    useEffect(() => {
        loadTopics()
        loadNextTopic()
    }, [])

    const loadTopics = async () => {
        try {
            const response = await topicsAPI.getAll()
            setTopics(response.data)
        } catch (error) {
            console.error('Error loading topics:', error)
        } finally {
            setLoading(false)
        }
    }

    const loadNextTopic = async () => {
        try {
            const response = await learningAPI.getNextTopic()
            setNextTopic(response.data)
        } catch (error) {
            console.error('Error loading next topic:', error)
        }
    }

    const handleCreateTopic = async (e) => {
        e.preventDefault()
        try {
            await topicsAPI.create({
                name: newTopicName,
                description: newTopicDesc
            })
            setNewTopicName('')
            setNewTopicDesc('')
            setShowCreateModal(false)
            loadTopics()
        } catch (error) {
            console.error('Error creating topic:', error)
        }
    }

    const handleDeleteTopic = async (topicId) => {
        if (window.confirm('Are you sure you want to delete this topic?')) {
            try {
                await topicsAPI.delete(topicId)
                loadTopics()
            } catch (error) {
                console.error('Error deleting topic:', error)
            }
        }
    }

    const onDrop = async (acceptedFiles) => {
        if (!selectedTopic || acceptedFiles.length === 0) return

        setUploading(true)
        try {
            for (const file of acceptedFiles) {
                await documentsAPI.upload(selectedTopic.id, file)
            }
            setShowUploadModal(false)
            setSelectedTopic(null)
            loadTopics()
        } catch (error) {
            console.error('Error uploading files:', error)
            alert('Error uploading files. Please try again.')
        } finally {
            setUploading(false)
        }
    }

    const { getRootProps, getInputProps, isDragActive } = useDropzone({
        onDrop,
        accept: {
            'application/pdf': ['.pdf'],
            'application/vnd.ms-powerpoint': ['.ppt'],
            'application/vnd.openxmlformats-officedocument.presentationml.presentation': ['.pptx'],
            'image/*': ['.png', '.jpg', '.jpeg', '.gif'],
            'text/plain': ['.txt'],
            'text/markdown': ['.md']
        },
        maxSize: 50 * 1024 * 1024 // 50MB
    })

    if (loading) {
        return (
            <div className="loading-container">
                <div className="spinner"></div>
                <p>Loading your dashboard...</p>
            </div>
        )
    }

    return (
        <div className="dashboard-container">
            {/* Header */}
            <header className="dashboard-header">
                <div className="header-content">
                    <div className="header-left">
                        <div className="logo">
                            <svg width="32" height="32" viewBox="0 0 24 24" fill="none">
                                <path d="M12 2L2 7L12 12L22 7L12 2Z" fill="url(#gradient)" />
                                <path d="M2 17L12 22L22 17" stroke="url(#gradient)" strokeWidth="2" />
                                <path d="M2 12L12 17L22 12" stroke="url(#gradient)" strokeWidth="2" />
                                <defs>
                                    <linearGradient id="gradient" x1="2" y1="2" x2="22" y2="22">
                                        <stop offset="0%" stopColor="hsl(250, 70%, 60%)" />
                                        <stop offset="100%" stopColor="hsl(190, 80%, 50%)" />
                                    </linearGradient>
                                </defs>
                            </svg>
                            <span>RAG Learning</span>
                        </div>
                    </div>

                    <div className="header-right">
                        <button className="btn btn-ghost" onClick={() => navigate('/analytics')}>
                            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                                <line x1="18" y1="20" x2="18" y2="10" strokeWidth="2" strokeLinecap="round" />
                                <line x1="12" y1="20" x2="12" y2="4" strokeWidth="2" strokeLinecap="round" />
                                <line x1="6" y1="20" x2="6" y2="14" strokeWidth="2" strokeLinecap="round" />
                            </svg>
                            Analytics
                        </button>
                        <div className="user-menu">
                            <span>{user?.email}</span>
                            <button className="btn btn-ghost btn-sm" onClick={logout}>Logout</button>
                        </div>
                    </div>
                </div>
            </header>

            {/* Main Content */}
            <main className="dashboard-main">
                <div className="container">
                    {/* Welcome Section */}
                    <section className="welcome-section fade-in">
                        <h1>Welcome back! 👋</h1>
                        <p>Ready to continue your learning journey?</p>
                    </section>

                    {/* Next Topic Suggestion */}
                    {nextTopic && nextTopic.topic_id && (
                        <div className="next-topic-card card-gradient fade-in">
                            <div className="next-topic-content">
                                <div className="next-topic-icon">💡</div>
                                <div>
                                    <h3>Suggested Next Topic</h3>
                                    <p className="topic-name">{nextTopic.topic_name}</p>
                                    <p className="topic-reason">{nextTopic.reason}</p>
                                </div>
                            </div>
                            <button
                                className="btn btn-secondary"
                                onClick={() => navigate(`/chat/${nextTopic.topic_id}`)}
                            >
                                Start Learning
                            </button>
                        </div>
                    )}

                    {/* Topics Grid */}
                    <section className="topics-section">
                        <div className="section-header">
                            <h2>Your Topics</h2>
                            <button className="btn btn-primary" onClick={() => setShowCreateModal(true)}>
                                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                                    <line x1="12" y1="5" x2="12" y2="19" strokeWidth="2" strokeLinecap="round" />
                                    <line x1="5" y1="12" x2="19" y2="12" strokeWidth="2" strokeLinecap="round" />
                                </svg>
                                New Topic
                            </button>
                        </div>

                        {topics.length === 0 ? (
                            <div className="empty-state card">
                                <div className="empty-icon">📚</div>
                                <h3>No topics yet</h3>
                                <p>Create your first topic to start organizing your study materials</p>
                                <button className="btn btn-primary" onClick={() => setShowCreateModal(true)}>
                                    Create Your First Topic
                                </button>
                            </div>
                        ) : (
                            <div className="topics-grid">
                                {topics.map(topic => (
                                    <div key={topic.id} className="topic-card card fade-in">
                                        <div className="topic-header">
                                            <h3>{topic.name}</h3>
                                            <div className="topic-actions">
                                                <button
                                                    className="icon-btn"
                                                    onClick={() => {
                                                        setSelectedTopic(topic)
                                                        setShowUploadModal(true)
                                                    }}
                                                    title="Upload documents"
                                                >
                                                    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                                                        <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" strokeWidth="2" strokeLinecap="round" />
                                                        <polyline points="17 8 12 3 7 8" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
                                                        <line x1="12" y1="3" x2="12" y2="15" strokeWidth="2" strokeLinecap="round" />
                                                    </svg>
                                                </button>
                                                <button
                                                    className="icon-btn"
                                                    onClick={() => handleDeleteTopic(topic.id)}
                                                    title="Delete topic"
                                                >
                                                    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                                                        <polyline points="3 6 5 6 21 6" strokeWidth="2" strokeLinecap="round" />
                                                        <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2" strokeWidth="2" strokeLinecap="round" />
                                                    </svg>
                                                </button>
                                            </div>
                                        </div>

                                        {topic.description && (
                                            <p className="topic-description">{topic.description}</p>
                                        )}

                                        <div className="topic-stats">
                                            <div className="stat">
                                                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                                                    <path d="M13 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z" strokeWidth="2" />
                                                    <polyline points="13 2 13 9 20 9" strokeWidth="2" />
                                                </svg>
                                                <span>{topic.document_count} documents</span>
                                            </div>
                                        </div>

                                        <button
                                            className="btn btn-primary btn-sm"
                                            onClick={() => navigate(`/chat/${topic.id}`)}
                                        >
                                            Start Chat
                                        </button>
                                    </div>
                                ))}
                            </div>
                        )}
                    </section>
                </div>
            </main>

            {/* Create Topic Modal */}
            {showCreateModal && (
                <div className="modal-overlay" onClick={() => setShowCreateModal(false)}>
                    <div className="modal card-glass" onClick={(e) => e.stopPropagation()}>
                        <div className="modal-header">
                            <h2>Create New Topic</h2>
                            <button className="close-btn" onClick={() => setShowCreateModal(false)}>
                                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                                    <line x1="18" y1="6" x2="6" y2="18" strokeWidth="2" />
                                    <line x1="6" y1="6" x2="18" y2="18" strokeWidth="2" />
                                </svg>
                            </button>
                        </div>

                        <form onSubmit={handleCreateTopic}>
                            <div className="form-group">
                                <label htmlFor="topicName">Topic Name</label>
                                <input
                                    id="topicName"
                                    type="text"
                                    className="input"
                                    placeholder="e.g., Database Management Systems"
                                    value={newTopicName}
                                    onChange={(e) => setNewTopicName(e.target.value)}
                                    required
                                    autoFocus
                                />
                            </div>

                            <div className="form-group">
                                <label htmlFor="topicDesc">Description (Optional)</label>
                                <textarea
                                    id="topicDesc"
                                    className="input"
                                    placeholder="Brief description of this topic..."
                                    value={newTopicDesc}
                                    onChange={(e) => setNewTopicDesc(e.target.value)}
                                    rows={3}
                                />
                            </div>

                            <div className="modal-actions">
                                <button type="button" className="btn btn-ghost" onClick={() => setShowCreateModal(false)}>
                                    Cancel
                                </button>
                                <button type="submit" className="btn btn-primary">
                                    Create Topic
                                </button>
                            </div>
                        </form>
                    </div>
                </div>
            )}

            {/* Upload Modal */}
            {showUploadModal && selectedTopic && (
                <div className="modal-overlay" onClick={() => setShowUploadModal(false)}>
                    <div className="modal card-glass" onClick={(e) => e.stopPropagation()}>
                        <div className="modal-header">
                            <h2>Upload Documents to {selectedTopic.name}</h2>
                            <button className="close-btn" onClick={() => setShowUploadModal(false)}>
                                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                                    <line x1="18" y1="6" x2="6" y2="18" strokeWidth="2" />
                                    <line x1="6" y1="6" x2="18" y2="18" strokeWidth="2" />
                                </svg>
                            </button>
                        </div>

                        <div {...getRootProps()} className={`dropzone ${isDragActive ? 'active' : ''}`}>
                            <input {...getInputProps()} />
                            <div className="dropzone-content">
                                <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                                    <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" strokeWidth="2" strokeLinecap="round" />
                                    <polyline points="17 8 12 3 7 8" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
                                    <line x1="12" y1="3" x2="12" y2="15" strokeWidth="2" strokeLinecap="round" />
                                </svg>
                                {uploading ? (
                                    <>
                                        <div className="spinner"></div>
                                        <p>Uploading and processing...</p>
                                    </>
                                ) : isDragActive ? (
                                    <p>Drop files here...</p>
                                ) : (
                                    <>
                                        <p><strong>Drag & drop files here</strong> or click to browse</p>
                                        <p className="text-sm">Supports: PDF, PPT, Images, Text (Max 50MB)</p>
                                    </>
                                )}
                            </div>
                        </div>
                    </div>
                </div>
            )}
        </div>
    )
}

export default Dashboard

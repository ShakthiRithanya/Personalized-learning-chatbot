import { useState, useEffect, useRef } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { chatAPI, topicsAPI } from '../services/api'
import ReactMarkdown from 'react-markdown'
import '../styles/chat.css'

function Chat() {
    const { topicId } = useParams()
    const [topic, setTopic] = useState(null)
    const [messages, setMessages] = useState([])
    const [input, setInput] = useState('')
    const [loading, setLoading] = useState(false)
    const [conversationId, setConversationId] = useState(null)
    const messagesEndRef = useRef(null)
    const navigate = useNavigate()

    useEffect(() => {
        loadTopic()
    }, [topicId])

    useEffect(() => {
        scrollToBottom()
    }, [messages])

    const loadTopic = async () => {
        try {
            const response = await topicsAPI.get(topicId)
            setTopic(response.data)
        } catch (error) {
            console.error('Error loading topic:', error)
            navigate('/dashboard')
        }
    }

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
    }

    const handleSubmit = async (e) => {
        e.preventDefault()
        if (!input.trim() || loading) return

        const userMessage = input.trim()
        setInput('')

        // Add user message to UI
        setMessages(prev => [...prev, { role: 'user', content: userMessage }])
        setLoading(true)

        try {
            const response = await chatAPI.query({
                topic_id: parseInt(topicId),
                query: userMessage,
                conversation_id: conversationId
            })

            // Set conversation ID if first message
            if (!conversationId) {
                setConversationId(response.data.conversation_id)
            }

            // Add assistant message to UI
            setMessages(prev => [...prev, {
                role: 'assistant',
                content: response.data.answer,
                sources: response.data.sources,
                follow_up_questions: response.data.follow_up_questions
            }])
        } catch (error) {
            console.error('Error sending message:', error)
            setMessages(prev => [...prev, {
                role: 'assistant',
                content: 'Sorry, I encountered an error. Please try again.',
                error: true
            }])
        } finally {
            setLoading(false)
        }
    }

    const handleFollowUpClick = (question) => {
        setInput(question)
    }

    return (
        <div className="chat-container">
            {/* Header */}
            <header className="chat-header">
                <button className="btn btn-ghost" onClick={() => navigate('/dashboard')}>
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                        <line x1="19" y1="12" x2="5" y2="12" strokeWidth="2" strokeLinecap="round" />
                        <polyline points="12 19 5 12 12 5" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
                    </svg>
                    Back to Dashboard
                </button>

                {topic && (
                    <div className="topic-info">
                        <h1>{topic.name}</h1>
                        {topic.description && <p>{topic.description}</p>}
                    </div>
                )}

                <div className="header-actions">
                    <span className="badge badge-info">{topic?.document_count || 0} documents</span>
                </div>
            </header>

            {/* Messages Area */}
            <div className="messages-container">
                <div className="messages-content">
                    {messages.length === 0 ? (
                        <div className="empty-chat">
                            <div className="empty-icon">💬</div>
                            <h2>Start a Conversation</h2>
                            <p>Ask me anything about {topic?.name}!</p>
                            <div className="starter-questions">
                                <button
                                    className="starter-btn"
                                    onClick={() => setInput(`Summarize the main concepts in ${topic?.name}`)}
                                >
                                    Summarize main concepts
                                </button>
                                <button
                                    className="starter-btn"
                                    onClick={() => setInput('Explain this topic with examples')}
                                >
                                    Explain with examples
                                </button>
                                <button
                                    className="starter-btn"
                                    onClick={() => setInput('Generate a practice quiz')}
                                >
                                    Generate quiz
                                </button>
                            </div>
                        </div>
                    ) : (
                        <>
                            {messages.map((message, index) => (
                                <div key={index} className={`message ${message.role}`}>
                                    <div className="message-avatar">
                                        {message.role === 'user' ? (
                                            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                                                <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2" strokeWidth="2" />
                                                <circle cx="12" cy="7" r="4" strokeWidth="2" />
                                            </svg>
                                        ) : (
                                            <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
                                                <path d="M12 2L2 7L12 12L22 7L12 2Z" fill="url(#gradient)" />
                                                <path d="M2 17L12 22L22 17" stroke="url(#gradient)" strokeWidth="2" />
                                                <defs>
                                                    <linearGradient id="gradient" x1="2" y1="2" x2="22" y2="22">
                                                        <stop offset="0%" stopColor="hsl(250, 70%, 60%)" />
                                                        <stop offset="100%" stopColor="hsl(190, 80%, 50%)" />
                                                    </linearGradient>
                                                </defs>
                                            </svg>
                                        )}
                                    </div>

                                    <div className="message-content">
                                        <div className="message-text">
                                            <ReactMarkdown>{message.content}</ReactMarkdown>
                                        </div>

                                        {message.sources && message.sources.length > 0 && (
                                            <div className="message-sources">
                                                <h4>Sources:</h4>
                                                {message.sources.map((source, idx) => (
                                                    <div key={idx} className="source-item">
                                                        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                                                            <path d="M13 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z" strokeWidth="2" />
                                                            <polyline points="13 2 13 9 20 9" strokeWidth="2" />
                                                        </svg>
                                                        <span>
                                                            {source.filename}
                                                            {source.page_number && ` (Page ${source.page_number})`}
                                                            <span className="similarity-score">
                                                                {Math.round(source.similarity_score * 100)}% match
                                                            </span>
                                                        </span>
                                                    </div>
                                                ))}
                                            </div>
                                        )}

                                        {message.follow_up_questions && message.follow_up_questions.length > 0 && (
                                            <div className="follow-up-questions">
                                                <h4>Follow-up questions:</h4>
                                                {message.follow_up_questions.map((question, idx) => (
                                                    <button
                                                        key={idx}
                                                        className="follow-up-btn"
                                                        onClick={() => handleFollowUpClick(question)}
                                                    >
                                                        {question}
                                                    </button>
                                                ))}
                                            </div>
                                        )}
                                    </div>
                                </div>
                            ))}

                            {loading && (
                                <div className="message assistant">
                                    <div className="message-avatar">
                                        <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
                                            <path d="M12 2L2 7L12 12L22 7L12 2Z" fill="url(#gradient)" />
                                        </svg>
                                    </div>
                                    <div className="message-content">
                                        <div className="typing-indicator">
                                            <span></span>
                                            <span></span>
                                            <span></span>
                                        </div>
                                    </div>
                                </div>
                            )}

                            <div ref={messagesEndRef} />
                        </>
                    )}
                </div>
            </div>

            {/* Input Area */}
            <div className="chat-input-container">
                <form onSubmit={handleSubmit} className="chat-input-form">
                    <input
                        type="text"
                        className="chat-input"
                        placeholder="Ask a question about your notes..."
                        value={input}
                        onChange={(e) => setInput(e.target.value)}
                        disabled={loading}
                    />
                    <button
                        type="submit"
                        className="btn btn-primary"
                        disabled={loading || !input.trim()}
                    >
                        {loading ? (
                            <div className="spinner" style={{ width: '20px', height: '20px', borderWidth: '2px' }}></div>
                        ) : (
                            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                                <line x1="22" y1="2" x2="11" y2="13" strokeWidth="2" strokeLinecap="round" />
                                <polygon points="22 2 15 22 11 13 2 9 22 2" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
                            </svg>
                        )}
                    </button>
                </form>
            </div>
        </div>
    )
}

export default Chat

import { createContext, useContext, useState, useEffect } from 'react'
import { authAPI } from '../services/api'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
    const [user, setUser] = useState(null)
    const [loading, setLoading] = useState(true)

    useEffect(() => {
        checkAuth()
    }, [])

    const checkAuth = async () => {
        const token = localStorage.getItem('token')
        if (token) {
            try {
                const response = await authAPI.getMe()
                setUser(response.data)
            } catch (error) {
                localStorage.removeItem('token')
            }
        }
        setLoading(false)
    }

    const login = async (email, password) => {
        const response = await authAPI.login(email, password)
        localStorage.setItem('token', response.data.access_token)
        const userResponse = await authAPI.getMe()
        setUser(userResponse.data)
        return userResponse.data
    }

    const register = async (email, password) => {
        const response = await authAPI.register(email, password)
        localStorage.setItem('token', response.data.access_token)
        const userResponse = await authAPI.getMe()
        setUser(userResponse.data)
        return userResponse.data
    }

    const logout = () => {
        localStorage.removeItem('token')
        setUser(null)
    }

    return (
        <AuthContext.Provider value={{ user, loading, login, register, logout, setUser }}>
            {children}
        </AuthContext.Provider>
    )
}

export function useAuth() {
    const context = useContext(AuthContext)
    if (!context) {
        throw new Error('useAuth must be used within AuthProvider')
    }
    return context
}

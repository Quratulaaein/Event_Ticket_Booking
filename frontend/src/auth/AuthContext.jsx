import { createContext, useCallback, useContext, useMemo, useState } from 'react'
import { api, tokenStore } from '../api/client'

const USER_KEY = 'ticketnest.user'
const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    const saved = localStorage.getItem(USER_KEY)
    return saved && tokenStore.get() ? JSON.parse(saved) : null
  })

  const login = useCallback(async (email, password) => {
    const { access_token, user: loggedIn } = await api.login({ email, password })
    tokenStore.set(access_token)
    localStorage.setItem(USER_KEY, JSON.stringify(loggedIn))
    setUser(loggedIn)
    return loggedIn
  }, [])

  const logout = useCallback(() => {
    tokenStore.clear()
    localStorage.removeItem(USER_KEY)
    setUser(null)
  }, [])

  const value = useMemo(() => ({ user, login, logout }), [user, login, logout])
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export const useAuth = () => useContext(AuthContext)

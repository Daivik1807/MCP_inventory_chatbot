import { createContext, useContext, useEffect, useState } from 'react'

type AuthState =
  | { status: 'loading' }
  | { status: 'guest' }
  | { status: 'authenticated'; username: string; isAdmin: boolean }

type AuthContextType = {
  auth: AuthState
  login: (username: string, password: string) => Promise<string | null>
  register: (username: string, password: string) => Promise<string | null>
  logout: () => Promise<void>
}

const AuthContext = createContext<AuthContextType | null>(null)

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [auth, setAuth] = useState<AuthState>({ status: 'loading' })

  // Check existing session on mount
  useEffect(() => {
    fetch('/api/auth/me', { credentials: 'include' })
      .then((r) => r.json())
      .then((data) => {
        if (data.ok) {
          setAuth({ status: 'authenticated', username: data.username, isAdmin: data.is_admin ?? false })
        } else {
          setAuth({ status: 'guest' })
        }
      })
      .catch(() => setAuth({ status: 'guest' }))
  }, [])

  async function login(username: string, password: string): Promise<string | null> {
    const res = await fetch('/api/auth/login', {
      method: 'POST',
      credentials: 'include',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username, password }),
    })
    const data = await res.json()
    if (data.ok) {
      setAuth({ status: 'authenticated', username: data.username, isAdmin: data.is_admin ?? false })
      return null
    }
    return data.error ?? 'Login failed'
  }

  async function register(username: string, password: string): Promise<string | null> {
    const res = await fetch('/api/auth/register', {
      method: 'POST',
      credentials: 'include',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username, password }),
    })
    const data = await res.json()
    if (data.ok) {
      setAuth({ status: 'authenticated', username: data.username, isAdmin: data.is_admin ?? false })
      return null
    }
    return data.error ?? 'Registration failed'
  }

  async function logout(): Promise<void> {
    await fetch('/api/auth/logout', { method: 'POST', credentials: 'include' })
    setAuth({ status: 'guest' })
  }

  return (
    <AuthContext.Provider value={{ auth, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be inside AuthProvider')
  return ctx
}

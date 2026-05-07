import { useState, useRef, useEffect, useCallback } from 'react'
import { marked } from 'marked'
import { ChatMessage } from './ChatMessage.tsx'
import type { Message } from './ChatMessage.tsx'
import { sendMessage, getChatHistory } from './api.ts'
import { responseToDisplayHtml } from './formatResponse.ts'
import { LeftPanel } from './LeftPanel.tsx'
import { LoginPage } from './LoginPage.tsx'
import { CrudPanel } from './CrudPanel.tsx'
import { useAuth } from './AuthContext.tsx'
import './App.css'

marked.setOptions({ async: false })

const MIN_PANEL = 220
const MAX_PANEL = 520
const DEFAULT_PANEL = 320

const WELCOME =
  "Hi! I'm your inventory assistant powered by MCP. Ask me about products, stock levels, suppliers, or orders."

type NavTab = 'dashboard' | 'manage'

export default function App() {
  const { auth, logout } = useAuth()
  const isAdmin = auth.status === 'authenticated' && auth.isAdmin
  const [navTab, setNavTab] = useState<NavTab>('dashboard')
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [panelWidth, setPanelWidth] = useState(DEFAULT_PANEL)
  const dragging = useRef(false)
  const bodyRef = useRef<HTMLDivElement>(null)
  const bottomRef = useRef<HTMLDivElement>(null)

  // Load chat history when the user logs in
  useEffect(() => {
    if (auth.status !== 'authenticated') return
    getChatHistory().then((msgs) => {
      if (msgs.length === 0) return
      const loaded: Message[] = msgs.map((m) => {
        if (m.role === 'user') {
          return { role: 'user', text: m.content }
        }
        const html = `<div class="answer">${marked.parse(m.content) as string}</div>`
        return { role: 'bot', status: 'streaming', html }
      })
      setMessages(loaded)
    })
  }, [auth.status])

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  // ── Resize handle ──
  const onMouseMove = useCallback((e: MouseEvent) => {
    if (!dragging.current || !bodyRef.current) return
    const rect = bodyRef.current.getBoundingClientRect()
    const newWidth = Math.min(MAX_PANEL, Math.max(MIN_PANEL, e.clientX - rect.left))
    setPanelWidth(newWidth)
  }, [])

  const onMouseUp = useCallback(() => {
    dragging.current = false
    document.body.style.cursor = ''
    document.body.style.userSelect = ''
  }, [])

  useEffect(() => {
    window.addEventListener('mousemove', onMouseMove)
    window.addEventListener('mouseup', onMouseUp)
    return () => {
      window.removeEventListener('mousemove', onMouseMove)
      window.removeEventListener('mouseup', onMouseUp)
    }
  }, [onMouseMove, onMouseUp])

  function startResize() {
    dragging.current = true
    document.body.style.cursor = 'col-resize'
    document.body.style.userSelect = 'none'
  }

  // ── Chat ──
  async function handleSubmit(e: { preventDefault(): void }) {
    e.preventDefault()
    const text = input.trim()
    if (!text || loading) return
    setInput('')
    setMessages((prev) => [...prev, { role: 'user', text }])
    setMessages((prev) => [...prev, { role: 'bot', status: 'typing' }])
    setLoading(true)
    try {
      const data = await sendMessage(text)
      const html = responseToDisplayHtml(data)
      setMessages((prev) => {
        const next = [...prev]
        const idx = next.findIndex((m) => m.role === 'bot' && m.status === 'typing')
        if (idx !== -1) next[idx] = { role: 'bot', status: 'streaming', html }
        return next
      })
    } catch (err) {
      const html = `<p class="error"><strong>Error:</strong> ${(err as Error).message}</p>`
      setMessages((prev) => {
        const next = [...prev]
        const idx = next.findIndex((m) => m.role === 'bot' && m.status === 'typing')
        if (idx !== -1) next[idx] = { role: 'bot', status: 'streaming', html }
        return next
      })
    } finally {
      setLoading(false)
    }
  }

  // ── Loading splash ──
  if (auth.status === 'loading') {
    return (
      <div className="splash">
        <div className="splash-logo">⚡</div>
        <div className="splash-text">MCP Inventory</div>
      </div>
    )
  }

  // ── Not logged in → show login page ──
  if (auth.status === 'guest') {
    return <LoginPage />
  }

  // ── Logged in → full dashboard ──
  return (
    <div className="dashboard">
      {/* TOP NAV */}
      <nav className="topnav">
        <div className="topnav-left">
          <span className="nav-logo">⚡ MCP Inventory</span>
          <span className="nav-tag">v1.0</span>
        </div>
        <div className="topnav-center">
          <button
            className={`nav-link ${navTab === 'dashboard' ? 'active' : ''}`}
            onClick={() => setNavTab('dashboard')}
          >
            Dashboard
          </button>
          {isAdmin && (
            <button
              className={`nav-link ${navTab === 'manage' ? 'active' : ''}`}
              onClick={() => setNavTab('manage')}
            >
              Manage
            </button>
          )}
        </div>
        <div className="topnav-right">
          <span className="nav-user">👤 {auth.username}</span>
          <button className="btn-logout" onClick={logout}>Logout</button>
        </div>
      </nav>

      {/* MANAGE TAB — admin only */}
      {navTab === 'manage' && isAdmin && (
        <div className="manage-page">
          <CrudPanel />
        </div>
      )}

      {/* DASHBOARD TAB — left panel + chat */}
      {navTab === 'dashboard' && (
        <div className="dashboard-body" ref={bodyRef}>
          <LeftPanel width={panelWidth} />

          <div className="resize-handle" onMouseDown={startResize}>
            <div className="resize-grip" />
          </div>

          <main className="chat-panel">
            <div className="chat-panel-header">
              <div className="chat-title">
                <span className="chat-title-icon">🤖</span>
                <div>
                  <div className="chat-title-text">Inventory Assistant</div>
                  <div className="chat-subtitle">Powered by Claude + MCP</div>
                </div>
              </div>
              <span className="online-dot" title="Online" />
            </div>

            <div className="messages">
              {messages.length === 0 && (
                <div className="welcome">
                  <div className="welcome-bubble">{WELCOME}</div>
                  <div className="suggestion-chips">
                    {['List products', 'Low stock under 10', 'Supplier Contoso', 'Orders between 2025-01-01 and 2025-12-31'].map(
                      (s) => (
                        <button key={s} className="chip" onClick={() => setInput(s)}>
                          {s}
                        </button>
                      )
                    )}
                  </div>
                </div>
              )}
              {messages.map((msg, i) => (
                <ChatMessage key={i} message={msg} />
              ))}
              <div ref={bottomRef} />
            </div>

            <form className="input-row" onSubmit={handleSubmit}>
              <input
                type="text"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                placeholder="Ask about products, suppliers, orders..."
                disabled={loading}
                autoFocus
              />
              <button type="submit" disabled={loading || !input.trim()}>
                {loading ? '...' : 'Send'}
              </button>
            </form>
          </main>
        </div>
      )}
    </div>
  )
}

const API_BASE = import.meta.env.VITE_API_URL ?? ''
const CHAT_URL = API_BASE ? `${API_BASE.replace(/\/$/, '')}/chat` : '/chat'

export type ChatSuccess = {
  ok: true
  answer?: string
  tool: string
  args: Record<string, unknown>
  result: unknown
}

export type ChatError = {
  ok: false
  error: string
  tool?: string
  args?: Record<string, unknown>
}

export type ChatResponse = ChatSuccess | ChatError

export type HistoryMessage = {
  role: 'user' | 'assistant'
  content: string
  timestamp: string
}

export async function sendMessage(message: string): Promise<ChatResponse> {
  const res = await fetch(CHAT_URL, {
    method: 'POST',
    credentials: 'include',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message }),
  })
  if (!res.ok) {
    const text = await res.text()
    return { ok: false, error: text || `HTTP ${res.status}` }
  }
  return res.json() as Promise<ChatResponse>
}

export async function getChatHistory(): Promise<HistoryMessage[]> {
  const res = await fetch('/api/chat/history', { credentials: 'include' })
  if (!res.ok) return []
  const data = await res.json()
  return (data.messages ?? []) as HistoryMessage[]
}

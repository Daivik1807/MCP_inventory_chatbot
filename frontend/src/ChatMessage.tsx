import { Typewriter } from './Typewriter.tsx'

export type Message =
  | { role: 'user'; text: string }
  | { role: 'bot'; status: 'typing' }
  | { role: 'bot'; status: 'streaming'; html: string }

type Props = { message: Message }

function BotBubble({ message }: { message: Message }) {
  if (message.role !== 'bot') return null
  if (message.status === 'typing') {
    return (
      <div className="bubble bot-typing">
        <span className="dot" />
        <span className="dot" />
        <span className="dot" />
      </div>
    )
  }
  return (
    <div className="bubble bot-bubble">
      <Typewriter html={message.html} speed={12} />
    </div>
  )
}

export function ChatMessage({ message }: Props) {
  if (message.role === 'user') {
    return (
      <div className="msg user">
        <div className="bubble user-bubble">{message.text}</div>
        <span className="avatar user-avatar">You</span>
      </div>
    )
  }
  return (
    <div className="msg bot">
      <span className="avatar bot-avatar">Bot</span>
      <BotBubble message={message} />
    </div>
  )
}

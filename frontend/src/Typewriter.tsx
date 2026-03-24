import { useEffect, useState } from 'react'

const CHARS_PER_MS = 25

type Props = {
  html: string
  onComplete?: () => void
  speed?: number
}

/** Reveals pre-rendered HTML in chunks so it appears to "type" (by revealing tag-safe chunks). */
export function Typewriter({ html, onComplete, speed = CHARS_PER_MS }: Props) {
  const [visibleLength, setVisibleLength] = useState(0)

  useEffect(() => {
    if (visibleLength >= html.length) {
      onComplete?.()
      return
    }
    const step = 3
    const t = setTimeout(() => setVisibleLength((n) => Math.min(n + step, html.length)), speed)
    return () => clearTimeout(t)
  }, [html, visibleLength, speed, onComplete])

  useEffect(() => {
    setVisibleLength(0)
  }, [html])

  const visible = html.slice(0, visibleLength)
  const rest = html.slice(visibleLength)
  const cursor = rest.length > 0 ? '<span class="typewriter-cursor">|</span>' : ''

  return (
    <div
      className="typewriter-content"
      dangerouslySetInnerHTML={{ __html: visible + cursor }}
    />
  )
}

import { marked } from 'marked'
import type { ChatResponse } from './api'

marked.setOptions({ async: false })

function renderMarkdown(text: string): string {
  return marked.parse(text) as string
}

function escapeHtml(s: string): string {
  return s
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
}

function formatResult(result: unknown): string {
  if (Array.isArray(result) && result.length > 0) {
    const cols = Object.keys(result[0] as object)
    const head = cols.map((c) => `<th>${escapeHtml(c)}</th>`).join('')
    const rows = (result as Record<string, unknown>[]).map(
      (row) =>
        '<tr>' +
        cols.map((c) => `<td>${escapeHtml(String(row[c] ?? ''))}</td>`).join('') +
        '</tr>'
    )
    return `<table><thead><tr>${head}</tr></thead><tbody>${rows.join('')}</tbody></table>`
  }
  if (result !== null && typeof result === 'object') {
    return `<pre>${escapeHtml(JSON.stringify(result, null, 2))}</pre>`
  }
  return escapeHtml(String(result ?? ''))
}

export function responseToDisplayHtml(data: ChatResponse): string {
  if (!data.ok) {
    return `<p class="error"><strong>Error:</strong> ${escapeHtml(data.error)}</p>`
  }
  const answer = (data.answer ?? '').trim()
  let html = answer ? `<div class="answer">${renderMarkdown(answer)}</div>` : ''

  const hasResult = data.result !== undefined && data.result !== null &&
    !(Array.isArray(data.result) && (data.result as unknown[]).length === 0)

  // Only show the raw result table if the answer didn't already contain a table
  if (hasResult && !answer.includes('|')) {
    html += '<div class="result">' + formatResult(data.result) + '</div>'
  }

  return html || '<div class="result">' + formatResult(data.result) + '</div>'
}

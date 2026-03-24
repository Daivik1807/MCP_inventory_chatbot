import { useEffect, useState } from 'react'

type Product = {
  name: string
  sku: string
  quantity: number
  price: string
  supplier__name: string
}

type Stats = {
  product_count: number
  supplier_count: number
  order_count: number
  products: Product[]
}

const TOOLS = [
  { name: 'list_products', desc: 'List all products with stock & price' },
  { name: 'show_product', desc: 'Get details for a specific product' },
  { name: 'low_stock', desc: 'Find products below a stock threshold' },
  { name: 'supplier_info', desc: 'Get supplier contact information' },
  { name: 'orders_between', desc: 'Query orders within a date range' },
]

const API_BASE = import.meta.env.VITE_API_URL ?? ''
const STATS_URL = API_BASE ? `${API_BASE.replace(/\/$/, '')}/api/stats` : '/api/stats'

export function LeftPanel({ width }: { width: number }) {
  const [stats, setStats] = useState<Stats | null>(null)
  const [error, setError] = useState(false)

  useEffect(() => {
    fetch(STATS_URL)
      .then((r) => r.json())
      .then(setStats)
      .catch(() => setError(true))
  }, [])

  return (
    <aside className="left-panel" style={{ width, minWidth: width, maxWidth: width }}>
      {/* ── MCP INTRO ── */}
      <section className="panel-section">
        <div className="section-label">
          <span className="label-icon">⚡</span> What is MCP?
        </div>
        <div className="mcp-intro">
          <p>
            <strong>Model Context Protocol (MCP)</strong> is an open standard
            by Anthropic that lets AI models securely connect to external data
            sources and tools.
          </p>
          <p>
            Instead of hard-coding logic, MCP exposes <em>tools</em> the AI can
            call — keeping data access safe, structured, and auditable.
          </p>
          <div className="mcp-flow">
            <span className="flow-step">User Query</span>
            <span className="flow-arrow">→</span>
            <span className="flow-step">Claude AI</span>
            <span className="flow-arrow">→</span>
            <span className="flow-step">MCP Tool</span>
            <span className="flow-arrow">→</span>
            <span className="flow-step">Database</span>
          </div>
        </div>
      </section>

      {/* ── STATS CARDS ── */}
      <section className="panel-section">
        <div className="section-label">
          <span className="label-icon">📊</span> Inventory Overview
        </div>
        {error ? (
          <p className="panel-error">Could not load stats — is Django running?</p>
        ) : stats ? (
          <div className="stats-grid">
            <div className="stat-card">
              <div className="stat-value">{stats.product_count}</div>
              <div className="stat-label">Products</div>
            </div>
            <div className="stat-card">
              <div className="stat-value">{stats.supplier_count}</div>
              <div className="stat-label">Suppliers</div>
            </div>
            <div className="stat-card">
              <div className="stat-value">{stats.order_count}</div>
              <div className="stat-label">Orders</div>
            </div>
          </div>
        ) : (
          <div className="stats-grid">
            {[0, 1, 2].map((i) => (
              <div className="stat-card skeleton" key={i} />
            ))}
          </div>
        )}
      </section>

      {/* ── PRODUCT TABLE ── */}
      <section className="panel-section">
        <div className="section-label">
          <span className="label-icon">📦</span> Products
        </div>
        {stats ? (
          <div className="product-list">
            {stats.products.map((p) => (
              <div className="product-row" key={p.sku}>
                <div className="product-info">
                  <span className="product-name">{p.name}</span>
                  <span className="product-sku">{p.sku}</span>
                </div>
                <div className="product-right">
                  <span className={`product-qty ${p.quantity < 10 ? 'low' : ''}`}>
                    {p.quantity} units
                  </span>
                  <span className="product-price">${Number(p.price).toFixed(2)}</span>
                </div>
              </div>
            ))}
          </div>
        ) : !error ? (
          <div className="product-list">
            {[0, 1, 2, 3].map((i) => (
              <div className="product-row skeleton-row" key={i} />
            ))}
          </div>
        ) : null}
      </section>

      {/* ── TOOLS ── */}
      <section className="panel-section">
        <div className="section-label">
          <span className="label-icon">🔧</span> Available MCP Tools
        </div>
        <div className="tools-list">
          {TOOLS.map((t) => (
            <div className="tool-item" key={t.name}>
              <code className="tool-name">{t.name}</code>
              <span className="tool-desc">{t.desc}</span>
            </div>
          ))}
        </div>
      </section>
    </aside>
  )
}

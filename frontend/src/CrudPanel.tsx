import { useEffect, useState } from 'react'

// ── Types ─────────────────────────────────────────────────────────────────────

type Product = {
  id: number; name: string; sku: string
  quantity: number; price: string
  supplier__id: number; supplier__name: string
}

type Supplier = { id: number; name: string; contact_email: string }

type Order = {
  id: number; order_number: string; order_date: string
  supplier__id: number; supplier__name: string
}

type Tab = 'products' | 'suppliers' | 'orders' | 'users'

// ── Small helpers ─────────────────────────────────────────────────────────────

async function apiFetch(url: string, opts?: RequestInit) {
  const res = await fetch(url, { credentials: 'include', ...opts })
  return res.json()
}

function apiJSON(method: string, url: string, body: unknown) {
  return apiFetch(url, {
    method,
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  })
}

// ── Modal dialog ──────────────────────────────────────────────────────────────

function Modal({ title, onClose, children }: {
  title: string; onClose: () => void; children: React.ReactNode
}) {
  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal-box" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <span className="modal-title">{title}</span>
          <button className="modal-close" onClick={onClose}>✕</button>
        </div>
        <div className="modal-body">{children}</div>
      </div>
    </div>
  )
}

// ── Products table ─────────────────────────────────────────────────────────────

function ProductsTab({ suppliers }: { suppliers: Supplier[] }) {
  const [rows, setRows] = useState<Product[]>([])
  const [loading, setLoading] = useState(true)
  const [modal, setModal] = useState<'add' | { row: Product } | null>(null)
  const [form, setForm] = useState({ name: '', sku: '', quantity: '0', price: '0', supplier_id: '' })
  const [err, setErr] = useState('')

  function refresh() {
    setLoading(true)
    apiFetch('/api/products').then((d) => { setRows(d.data ?? []); setLoading(false) })
  }

  useEffect(refresh, [])

  function openAdd() {
    setForm({ name: '', sku: '', quantity: '0', price: '0', supplier_id: String(suppliers[0]?.id ?? '') })
    setErr(''); setModal('add')
  }

  function openEdit(row: Product) {
    setForm({ name: row.name, sku: row.sku, quantity: String(row.quantity), price: row.price, supplier_id: String(row.supplier__id) })
    setErr(''); setModal({ row })
  }

  async function save() {
    const body = { ...form, quantity: parseInt(form.quantity), price: parseFloat(form.price) }
    const isEdit = modal && modal !== 'add'
    const res = isEdit
      ? await apiJSON('PUT', `/api/products/${(modal as { row: Product }).row.id}`, body)
      : await apiJSON('POST', '/api/products', body)
    if (res.ok) { setModal(null); refresh() } else setErr(res.error)
  }

  async function remove(id: number) {
    if (!confirm('Delete this product?')) return
    const res = await apiJSON('DELETE', `/api/products/${id}`, {})
    if (res.ok) refresh(); else alert(res.error)
  }

  return (
    <div className="crud-section">
      <div className="crud-toolbar">
        <span className="crud-count">{rows.length} products</span>
        <button className="btn-add" onClick={openAdd}>+ Add Product</button>
      </div>

      {loading ? <div className="crud-loading">Loading…</div> : (
        <div className="table-wrap">
          <table className="crud-table">
            <thead><tr>
              <th>Name</th><th>SKU</th><th>Qty</th><th>Price</th><th>Supplier</th><th></th>
            </tr></thead>
            <tbody>
              {rows.map((r) => (
                <tr key={r.id}>
                  <td>{r.name}</td>
                  <td><code>{r.sku}</code></td>
                  <td><span className={r.quantity < 10 ? 'qty-low' : 'qty-ok'}>{r.quantity}</span></td>
                  <td>${Number(r.price).toFixed(2)}</td>
                  <td>{r.supplier__name}</td>
                  <td className="td-actions">
                    <button className="btn-edit" onClick={() => openEdit(r)}>Edit</button>
                    <button className="btn-del" onClick={() => remove(r.id)}>Del</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {modal && (
        <Modal title={modal === 'add' ? 'Add Product' : 'Edit Product'} onClose={() => setModal(null)}>
          {[
            { label: 'Name', key: 'name', type: 'text' },
            { label: 'SKU', key: 'sku', type: 'text' },
            { label: 'Quantity', key: 'quantity', type: 'number' },
            { label: 'Price', key: 'price', type: 'number' },
          ].map(({ label, key, type }) => (
            <div className="form-field" key={key}>
              <label>{label}</label>
              <input type={type} value={form[key as keyof typeof form]}
                onChange={(e) => setForm({ ...form, [key]: e.target.value })} />
            </div>
          ))}
          <div className="form-field">
            <label>Supplier</label>
            <select value={form.supplier_id} onChange={(e) => setForm({ ...form, supplier_id: e.target.value })}>
              {suppliers.map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}
            </select>
          </div>
          {err && <div className="form-error">{err}</div>}
          <div className="modal-footer">
            <button className="btn-cancel" onClick={() => setModal(null)}>Cancel</button>
            <button className="btn-save" onClick={save}>Save</button>
          </div>
        </Modal>
      )}
    </div>
  )
}

// ── Suppliers table ────────────────────────────────────────────────────────────

function SuppliersTab({ onRefresh }: { onRefresh: () => void }) {
  const [rows, setRows] = useState<Supplier[]>([])
  const [loading, setLoading] = useState(true)
  const [modal, setModal] = useState<'add' | { row: Supplier } | null>(null)
  const [form, setForm] = useState({ name: '', contact_email: '' })
  const [err, setErr] = useState('')

  function refresh() {
    setLoading(true)
    apiFetch('/api/suppliers').then((d) => { setRows(d.data ?? []); setLoading(false); onRefresh() })
  }

  useEffect(refresh, [])

  async function save() {
    const isEdit = modal && modal !== 'add'
    const res = isEdit
      ? await apiJSON('PUT', `/api/suppliers/${(modal as { row: Supplier }).row.id}`, form)
      : await apiJSON('POST', '/api/suppliers', form)
    if (res.ok) { setModal(null); refresh() } else setErr(res.error)
  }

  async function remove(id: number) {
    if (!confirm('Delete this supplier? This may fail if products are linked.')) return
    const res = await apiJSON('DELETE', `/api/suppliers/${id}`, {})
    if (res.ok) refresh(); else alert(res.error)
  }

  return (
    <div className="crud-section">
      <div className="crud-toolbar">
        <span className="crud-count">{rows.length} suppliers</span>
        <button className="btn-add" onClick={() => { setForm({ name: '', contact_email: '' }); setErr(''); setModal('add') }}>
          + Add Supplier
        </button>
      </div>

      {loading ? <div className="crud-loading">Loading…</div> : (
        <div className="table-wrap">
          <table className="crud-table">
            <thead><tr><th>Name</th><th>Email</th><th></th></tr></thead>
            <tbody>
              {rows.map((r) => (
                <tr key={r.id}>
                  <td>{r.name}</td>
                  <td>{r.contact_email || <span className="dim">—</span>}</td>
                  <td className="td-actions">
                    <button className="btn-edit" onClick={() => { setForm({ name: r.name, contact_email: r.contact_email }); setErr(''); setModal({ row: r }) }}>Edit</button>
                    <button className="btn-del" onClick={() => remove(r.id)}>Del</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {modal && (
        <Modal title={modal === 'add' ? 'Add Supplier' : 'Edit Supplier'} onClose={() => setModal(null)}>
          <div className="form-field">
            <label>Name</label>
            <input type="text" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
          </div>
          <div className="form-field">
            <label>Contact Email</label>
            <input type="email" value={form.contact_email} onChange={(e) => setForm({ ...form, contact_email: e.target.value })} />
          </div>
          {err && <div className="form-error">{err}</div>}
          <div className="modal-footer">
            <button className="btn-cancel" onClick={() => setModal(null)}>Cancel</button>
            <button className="btn-save" onClick={save}>Save</button>
          </div>
        </Modal>
      )}
    </div>
  )
}

// ── Orders table ───────────────────────────────────────────────────────────────

function OrdersTab({ suppliers }: { suppliers: Supplier[] }) {
  const [rows, setRows] = useState<Order[]>([])
  const [loading, setLoading] = useState(true)
  const [modal, setModal] = useState<'add' | { row: Order } | null>(null)
  const [form, setForm] = useState({ order_number: '', order_date: '', supplier_id: '' })
  const [err, setErr] = useState('')

  function refresh() {
    setLoading(true)
    apiFetch('/api/orders').then((d) => { setRows(d.data ?? []); setLoading(false) })
  }

  useEffect(refresh, [])

  async function save() {
    const isEdit = modal && modal !== 'add'
    const res = isEdit
      ? await apiJSON('PUT', `/api/orders/${(modal as { row: Order }).row.id}`, form)
      : await apiJSON('POST', '/api/orders', form)
    if (res.ok) { setModal(null); refresh() } else setErr(res.error)
  }

  async function remove(id: number) {
    if (!confirm('Delete this order?')) return
    const res = await apiJSON('DELETE', `/api/orders/${id}`, {})
    if (res.ok) refresh(); else alert(res.error)
  }

  return (
    <div className="crud-section">
      <div className="crud-toolbar">
        <span className="crud-count">{rows.length} orders</span>
        <button className="btn-add" onClick={() => {
          setForm({ order_number: '', order_date: new Date().toISOString().slice(0, 10), supplier_id: String(suppliers[0]?.id ?? '') })
          setErr(''); setModal('add')
        }}>+ Add Order</button>
      </div>

      {loading ? <div className="crud-loading">Loading…</div> : (
        <div className="table-wrap">
          <table className="crud-table">
            <thead><tr><th>Order #</th><th>Date</th><th>Supplier</th><th></th></tr></thead>
            <tbody>
              {rows.map((r) => (
                <tr key={r.id}>
                  <td><code>{r.order_number}</code></td>
                  <td>{r.order_date}</td>
                  <td>{r.supplier__name}</td>
                  <td className="td-actions">
                    <button className="btn-edit" onClick={() => {
                      setForm({ order_number: r.order_number, order_date: r.order_date, supplier_id: String(r.supplier__id) })
                      setErr(''); setModal({ row: r })
                    }}>Edit</button>
                    <button className="btn-del" onClick={() => remove(r.id)}>Del</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {modal && (
        <Modal title={modal === 'add' ? 'Add Order' : 'Edit Order'} onClose={() => setModal(null)}>
          <div className="form-field">
            <label>Order Number</label>
            <input type="text" value={form.order_number} onChange={(e) => setForm({ ...form, order_number: e.target.value })} />
          </div>
          <div className="form-field">
            <label>Date</label>
            <input type="date" value={form.order_date} onChange={(e) => setForm({ ...form, order_date: e.target.value })} />
          </div>
          <div className="form-field">
            <label>Supplier</label>
            <select value={form.supplier_id} onChange={(e) => setForm({ ...form, supplier_id: e.target.value })}>
              {suppliers.map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}
            </select>
          </div>
          {err && <div className="form-error">{err}</div>}
          <div className="modal-footer">
            <button className="btn-cancel" onClick={() => setModal(null)}>Cancel</button>
            <button className="btn-save" onClick={save}>Save</button>
          </div>
        </Modal>
      )}
    </div>
  )
}

// ── Users table (admin only) ──────────────────────────────────────────────────

type UserRow = {
  id: number; username: string; is_admin: boolean
  date_joined: string | null; message_count: number; last_active: string | null
}

type ChatHistoryMessage = { role: string; content: string; timestamp: string }

function UsersTab() {
  const [rows, setRows] = useState<UserRow[]>([])
  const [loading, setLoading] = useState(true)
  const [modal, setModal] = useState<'add' | { user: UserRow } | null>(null)
  const [form, setForm] = useState({ username: '', password: '', is_admin: false })
  const [err, setErr] = useState('')
  const [chatModal, setChatModal] = useState<{ username: string; messages: ChatHistoryMessage[] } | null>(null)

  function refresh() {
    setLoading(true)
    apiFetch('/api/admin/users').then((d) => { setRows(d.data ?? []); setLoading(false) })
  }

  useEffect(refresh, [])

  async function save() {
    const res = await apiJSON('POST', '/api/admin/users', form)
    if (res.ok) { setModal(null); refresh() } else setErr(res.error)
  }

  async function remove(user: UserRow) {
    if (!confirm(`Delete user "${user.username}"? This also deletes their chat history.`)) return
    const res = await apiJSON('DELETE', `/api/admin/users/${user.id}`, {})
    if (res.ok) refresh(); else alert(res.error)
  }

  async function viewChat(user: UserRow) {
    const res = await apiFetch(`/api/admin/users/${user.id}`)
    setChatModal({ username: user.username, messages: res.messages ?? [] })
  }

  return (
    <div className="crud-section">
      <div className="crud-toolbar">
        <span className="crud-count">{rows.length} users</span>
        <button className="btn-add" onClick={() => { setForm({ username: '', password: '', is_admin: false }); setErr(''); setModal('add') }}>
          + Add User
        </button>
      </div>

      {loading ? <div className="crud-loading">Loading…</div> : (
        <div className="table-wrap">
          <table className="crud-table">
            <thead><tr>
              <th>Username</th><th>Role</th><th>Messages</th><th>Last Active</th><th>Joined</th><th></th>
            </tr></thead>
            <tbody>
              {rows.map((r) => (
                <tr key={r.id}>
                  <td>{r.username}</td>
                  <td><span className={r.is_admin ? 'role-admin' : 'role-user'}>{r.is_admin ? 'Admin' : 'User'}</span></td>
                  <td>{r.message_count}</td>
                  <td>{r.last_active ? new Date(r.last_active).toLocaleString() : <span className="dim">—</span>}</td>
                  <td>{r.date_joined ? new Date(r.date_joined).toLocaleDateString() : <span className="dim">—</span>}</td>
                  <td className="td-actions">
                    <button className="btn-edit" onClick={() => viewChat(r)}>Chat</button>
                    <button className="btn-del" onClick={() => remove(r)}>Del</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {modal === 'add' && (
        <Modal title="Add User" onClose={() => setModal(null)}>
          <div className="form-field">
            <label>Username</label>
            <input type="text" value={form.username} onChange={(e) => setForm({ ...form, username: e.target.value })} />
          </div>
          <div className="form-field">
            <label>Password</label>
            <input type="password" value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} />
          </div>
          <div className="form-field">
            <label>
              <input type="checkbox" checked={form.is_admin} onChange={(e) => setForm({ ...form, is_admin: e.target.checked })} />
              {' '}Admin
            </label>
          </div>
          {err && <div className="form-error">{err}</div>}
          <div className="modal-footer">
            <button className="btn-cancel" onClick={() => setModal(null)}>Cancel</button>
            <button className="btn-save" onClick={save}>Create</button>
          </div>
        </Modal>
      )}

      {chatModal && (
        <Modal title={`Chat history — ${chatModal.username}`} onClose={() => setChatModal(null)}>
          <div className="chat-history-modal">
            {chatModal.messages.length === 0
              ? <div className="dim">No messages yet.</div>
              : chatModal.messages.map((m, i) => (
                <div key={i} className={`history-msg history-msg-${m.role}`}>
                  <span className="history-role">{m.role === 'user' ? 'User' : 'Bot'}</span>
                  <span className="history-content">{m.content}</span>
                  <span className="history-time">{new Date(m.timestamp).toLocaleString()}</span>
                </div>
              ))
            }
          </div>
        </Modal>
      )}
    </div>
  )
}

// ── Main CrudPanel export ─────────────────────────────────────────────────────

export function CrudPanel() {
  const [tab, setTab] = useState<Tab>('products')
  const [suppliers, setSuppliers] = useState<Supplier[]>([])

  function refreshSuppliers() {
    apiFetch('/api/suppliers').then((d) => setSuppliers(d.data ?? []))
  }

  useEffect(refreshSuppliers, [])

  return (
    <div className="crud-panel">
      <div className="crud-tabs">
        {(['products', 'suppliers', 'orders', 'users'] as Tab[]).map((t) => (
          <button key={t} className={`crud-tab ${tab === t ? 'active' : ''}`} onClick={() => setTab(t)}>
            {t.charAt(0).toUpperCase() + t.slice(1)}
          </button>
        ))}
      </div>

      <div className="crud-content">
        {tab === 'products' && <ProductsTab suppliers={suppliers} />}
        {tab === 'suppliers' && <SuppliersTab onRefresh={refreshSuppliers} />}
        {tab === 'orders' && <OrdersTab suppliers={suppliers} />}
        {tab === 'users' && <UsersTab />}
      </div>
    </div>
  )
}

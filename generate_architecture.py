import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

fig, ax = plt.subplots(figsize=(18, 13))
ax.set_xlim(0, 18)
ax.set_ylim(0, 13)
ax.axis('off')
fig.patch.set_facecolor('#0f1117')
ax.set_facecolor('#0f1117')

# ── Color palette ──────────────────────────────────────────────────────────────
C = {
    'bg':       '#0f1117',
    'frontend': '#1a2a4a',
    'backend':  '#1a3a2a',
    'agent':    '#2a2a1a',
    'db':       '#2a1a2a',
    'mcp':      '#1a2a3a',
    'claude':   '#3a1a1a',
    'border_f': '#4a90d9',
    'border_b': '#4ad98a',
    'border_a': '#d9c84a',
    'border_d': '#c84ad9',
    'border_m': '#4ac8d9',
    'border_c': '#d94a4a',
    'text':     '#e8e8e8',
    'subtext':  '#a0a8b0',
    'arrow':    '#6a7a8a',
    'arrow_c':  '#d94a4a',
}

def box(ax, x, y, w, h, label, sublabel, bg, border, fontsize=10, icon=''):
    rect = FancyBboxPatch((x, y), w, h,
                          boxstyle="round,pad=0.08",
                          facecolor=bg, edgecolor=border, linewidth=2.0, zorder=3)
    ax.add_patch(rect)
    full = f"{icon}  {label}" if icon else label
    ax.text(x + w/2, y + h/2 + (0.18 if sublabel else 0),
            full, ha='center', va='center',
            color=C['text'], fontsize=fontsize, fontweight='bold', zorder=4)
    if sublabel:
        ax.text(x + w/2, y + h/2 - 0.22,
                sublabel, ha='center', va='center',
                color=C['subtext'], fontsize=7.5, style='italic', zorder=4)

def group(ax, x, y, w, h, label, border, alpha=0.18):
    rect = FancyBboxPatch((x, y), w, h,
                          boxstyle="round,pad=0.12",
                          facecolor=border, edgecolor=border,
                          linewidth=2.2, alpha=alpha, zorder=1)
    ax.add_patch(rect)
    ax.text(x + 0.18, y + h - 0.28, label,
            color=border, fontsize=8.5, fontweight='bold',
            alpha=0.95, zorder=2)

def arrow(ax, x1, y1, x2, y2, color='#6a7a8a', label='', style='->', lw=1.8):
    ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle=style, color=color,
                                lw=lw, connectionstyle='arc3,rad=0.0'),
                zorder=5)
    if label:
        mx, my = (x1+x2)/2, (y1+y2)/2
        ax.text(mx + 0.1, my, label, color=color, fontsize=7, zorder=6)

# ══════════════════════════════════════════════════════════════════════
#  TITLE
# ══════════════════════════════════════════════════════════════════════
ax.text(9, 12.55, 'MCP Inventory Chatbot — System Architecture',
        ha='center', va='center', color=C['text'],
        fontsize=15, fontweight='bold')
ax.text(9, 12.2, 'High-Level Overview',
        ha='center', va='center', color=C['subtext'], fontsize=9)

# ══════════════════════════════════════════════════════════════════════
#  1. FRONTEND GROUP  (top-left)
# ══════════════════════════════════════════════════════════════════════
group(ax, 0.3, 8.8, 7.5, 3.0, '① Frontend  —  React 19 + TypeScript + Vite', C['border_f'])

box(ax, 0.6, 10.6, 2.1, 0.9, 'Login / Auth', 'LoginPage + AuthContext', C['frontend'], C['border_f'], 8.5)
box(ax, 2.9, 10.6, 2.4, 0.9, 'Chat Panel', 'ChatMessage + Typewriter', C['frontend'], C['border_f'], 8.5)
box(ax, 5.5, 10.6, 2.0, 0.9, 'CRUD Panel', 'Admin manage tab', C['frontend'], C['border_f'], 8.5)

box(ax, 0.6, 9.1,  2.1, 0.9, 'Stats Panel', 'LeftPanel (counts)', C['frontend'], C['border_f'], 8.5)
box(ax, 2.9, 9.1,  2.4, 0.9, 'formatResponse.ts', 'JSON → HTML table', C['frontend'], C['border_f'], 8.5)
box(ax, 5.5, 9.1,  2.0, 0.9, 'api.ts', 'Fetch wrapper', C['frontend'], C['border_f'], 8.5)

# ══════════════════════════════════════════════════════════════════════
#  2. BACKEND GROUP  (middle-left)
# ══════════════════════════════════════════════════════════════════════
group(ax, 0.3, 5.1, 7.5, 3.4, '② Backend  —  Django 5  (Python 3.11)  :8000', C['border_b'])

box(ax, 0.6, 7.4, 7.0, 0.85, 'webui / views.py  —  REST API', 'POST /chat  •  GET /api/stats  •  /api/auth/*  •  /api/products|suppliers|orders', C['backend'], C['border_b'], 9)

box(ax, 0.6, 5.4, 3.3, 1.65, 'Rules-Based Agent', 'core/agent.py\nRegex intent → tool call\ncore/answer.py formatter', C['backend'], C['border_b'], 8.5)
box(ax, 4.2, 5.4, 3.3, 1.65, 'Claude Agent', 'core/claude_agent.py\nAnthropic SDK agentic loop\n(when API key is set)', C['backend'], C['border_b'], 8.5)

# ══════════════════════════════════════════════════════════════════════
#  3. TOOL REGISTRY (center, bridge)
# ══════════════════════════════════════════════════════════════════════
group(ax, 0.3, 3.1, 7.5, 1.7, '③ Tool Registry  —  core/tool_registry.py', C['border_a'])

box(ax, 0.6, 3.3, 1.3, 0.9, 'list_products', '', C['agent'], C['border_a'], 8)
box(ax, 2.1, 3.3, 1.3, 0.9, 'get_product', '', C['agent'], C['border_a'], 8)
box(ax, 3.6, 3.3, 1.3, 0.9, 'low_stock', '', C['agent'], C['border_a'], 8)
box(ax, 5.1, 3.3, 1.3, 0.9, 'supplier_info', '', C['agent'], C['border_a'], 8)
box(ax, 6.6, 3.3, 1.1, 0.9, 'orders_\nbetween', '', C['agent'], C['border_a'], 7.5)

# ══════════════════════════════════════════════════════════════════════
#  4. DATABASE
# ══════════════════════════════════════════════════════════════════════
group(ax, 0.3, 0.5, 7.5, 2.3, '④ Database  —  SQLite  (db.sqlite3  via Django ORM)', C['border_d'])

box(ax, 0.6, 0.8, 1.6, 0.9, 'Product', 'name, sku\nquantity, price', C['db'], C['border_d'], 8)
box(ax, 2.4, 0.8, 1.6, 0.9, 'Supplier', 'name\ncontact_email', C['db'], C['border_d'], 8)
box(ax, 4.2, 0.8, 1.6, 0.9, 'Order', 'order_number\norder_date', C['db'], C['border_d'], 8)
box(ax, 6.0, 0.8, 1.6, 0.9, 'OrderItem', 'quantity\nunit_price', C['db'], C['border_d'], 8)

# ══════════════════════════════════════════════════════════════════════
#  5. MCP STANDALONE SERVER (right column, top)
# ══════════════════════════════════════════════════════════════════════
group(ax, 9.8, 8.8, 7.9, 3.0, '⑤ Standalone MCP Server  —  inventory_mcp_server.py', C['border_m'])

box(ax, 10.1, 10.55, 1.5, 0.9, 'list_products', '', C['mcp'], C['border_m'], 8)
box(ax, 11.8, 10.55, 1.5, 0.9, 'get_product', '', C['mcp'], C['border_m'], 8)
box(ax, 13.5, 10.55, 1.5, 0.9, 'low_stock', '', C['mcp'], C['border_m'], 8)
box(ax, 15.2, 10.55, 1.5, 0.9, 'list_suppliers', '', C['mcp'], C['border_m'], 7.5)
box(ax, 16.9, 10.55, 0.7, 0.9, '+more', '', C['mcp'], C['border_m'], 7)

box(ax, 10.1, 9.1, 7.5, 1.1, 'stdio transport  (SQLAlchemy → inventory.db)',
    'Auto-started by VS Code / Claude Code CLI via .vscode/mcp.json', C['mcp'], C['border_m'], 9)

# ══════════════════════════════════════════════════════════════════════
#  6. CLAUDE API (right column, middle)
# ══════════════════════════════════════════════════════════════════════
group(ax, 9.8, 5.5, 7.9, 3.0, '⑥ External  —  Anthropic Claude API', C['border_c'])

box(ax, 10.1, 7.3, 7.5, 0.9, 'Claude Sonnet (claude-sonnet-4-x)',
    'HTTPS API call from core/claude_agent.py when ANTHROPIC_API_KEY is set', C['claude'], C['border_c'], 9)

box(ax, 10.1, 5.8, 2.3, 1.2, 'Tool Use\n(function calling)', '', C['claude'], C['border_c'], 8.5)
box(ax, 12.6, 5.8, 2.3, 1.2, 'Agentic Loop\n(multi-step)', '', C['claude'], C['border_c'], 8.5)
box(ax, 15.1, 5.8, 2.5, 1.2, 'Natural Language\nAnswer', '', C['claude'], C['border_c'], 8.5)

# ══════════════════════════════════════════════════════════════════════
#  7. MCP CLIENTS (right column, bottom)
# ══════════════════════════════════════════════════════════════════════
group(ax, 9.8, 0.5, 7.9, 4.7, '⑦ MCP Clients  (connect to Standalone MCP Server)', C['border_m'])

box(ax, 10.1, 3.8, 2.2, 1.0, 'VS Code\nCopilot Chat', '.vscode/mcp.json', C['mcp'], C['border_m'], 8.5)
box(ax, 12.5, 3.8, 2.2, 1.0, 'Claude Code\nCLI', 'stdio subprocess', C['mcp'], C['border_m'], 8.5)
box(ax, 14.9, 3.8, 2.5, 1.0, 'Claude Desktop\n(optional)', 'claude_desktop_config', C['mcp'], C['border_m'], 8)

box(ax, 10.1, 2.1, 7.5, 1.4,
    'Auth  •  Session Management  •  Admin Guard',
    'Django built-in session auth  •  admin-only endpoints protected\nCORS configured for localhost:5173 and localhost:3000',
    C['backend'], C['border_b'], 9)

box(ax, 10.1, 0.8, 7.5, 0.9,
    'Dev Ports:  Frontend :5173   Backend :8000',
    'npm run dev (Vite)  +  python manage.py runserver  +  MCP stdio (auto)',
    C['bg'], C['arrow'], 8.5)

# ══════════════════════════════════════════════════════════════════════
#  ARROWS — vertical flow (left stack)
# ══════════════════════════════════════════════════════════════════════
# Frontend → Backend
arrow(ax, 4.05, 8.8, 4.05, 8.28, C['border_f'], 'HTTP REST')
# Backend API → Agents
arrow(ax, 2.2, 7.4, 2.2, 7.05, C['border_b'])
arrow(ax, 5.85, 7.4, 5.85, 7.05, C['border_b'])
# Agents → Tool Registry
arrow(ax, 2.2, 5.4, 2.2, 4.8, C['border_a'])
arrow(ax, 5.85, 5.4, 5.85, 4.8, C['border_a'])
# Tool Registry → DB
arrow(ax, 4.05, 3.3, 4.05, 2.8, C['border_d'])

# ══════════════════════════════════════════════════════════════════════
#  ARROWS — Claude Agent ↔ Claude API
# ══════════════════════════════════════════════════════════════════════
arrow(ax, 7.5, 6.2, 9.8, 6.8, C['border_c'], 'tool defs + message', lw=2.0)
arrow(ax, 9.8, 6.5, 7.5, 5.9, C['border_c'], 'tool call / answer', lw=2.0)

# ══════════════════════════════════════════════════════════════════════
#  ARROWS — MCP clients ↔ MCP server
# ══════════════════════════════════════════════════════════════════════
arrow(ax, 11.2, 4.8, 11.2, 9.1, C['border_m'], 'stdio', lw=1.6)
arrow(ax, 13.6, 4.8, 13.6, 9.1, C['border_m'], '', lw=1.6)

# ══════════════════════════════════════════════════════════════════════
#  LEGEND
# ══════════════════════════════════════════════════════════════════════
legend_items = [
    (C['border_f'], 'Frontend (React)'),
    (C['border_b'], 'Backend (Django)'),
    (C['border_a'], 'Tool Registry / Agent'),
    (C['border_d'], 'Database (SQLite)'),
    (C['border_m'], 'MCP Server / Clients'),
    (C['border_c'], 'Claude API (External)'),
]
for i, (color, label) in enumerate(legend_items):
    xi = 0.5 + i * 3.0
    rect = FancyBboxPatch((xi, 0.08), 0.28, 0.28, boxstyle="round,pad=0.03",
                          facecolor=color, edgecolor=color, alpha=0.85, zorder=6)
    ax.add_patch(rect)
    ax.text(xi + 0.38, 0.22, label, color=C['subtext'], fontsize=7.5, va='center', zorder=7)

plt.tight_layout(pad=0.3)
plt.savefig('architecture_diagram.png', dpi=150, bbox_inches='tight',
            facecolor=C['bg'], edgecolor='none')
print("Saved: architecture_diagram.png")

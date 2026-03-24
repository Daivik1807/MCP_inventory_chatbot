import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch
import matplotlib.patheffects as pe
import numpy as np

fig, ax = plt.subplots(figsize=(22, 12))
ax.set_xlim(-0.2, 20.2)
ax.set_ylim(-0.1, 11.2)
ax.axis('off')
BG = '#0d1117'
fig.patch.set_facecolor(BG)
ax.set_facecolor(BG)

# ── helpers ────────────────────────────────────────────────────────────────────
def rbox(ax, x, y, w, h, fc, ec, radius=0.35, lw=2.5, alpha=1.0, zorder=3):
    r = FancyBboxPatch((x, y), w, h,
                       boxstyle=f"round,pad={radius}",
                       facecolor=fc, edgecolor=ec,
                       linewidth=lw, alpha=alpha, zorder=zorder,
                       clip_on=False)
    ax.add_patch(r)

def label(ax, x, y, txt, size=10, color='#e6edf3', bold=False, alpha=1.0, zorder=5):
    ax.text(x, y, txt, ha='center', va='center',
            color=color, fontsize=size,
            fontweight='bold' if bold else 'normal',
            alpha=alpha, zorder=zorder,
            fontfamily='DejaVu Sans')

def arrow(ax, x1, y1, x2, y2, color='#58a6ff', lw=2.5, label_txt='', dbl=False):
    style = '<->' if dbl else '->'
    ax.annotate('',
                xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle=style, color=color,
                                lw=lw, mutation_scale=18,
                                connectionstyle='arc3,rad=0.0'),
                zorder=6, clip_on=False)
    if label_txt:
        mx, my = (x1+x2)/2, (y1+y2)/2
        # tiny pill behind text
        rbox(ax, mx-0.65, my-0.18, 1.3, 0.36, '#161b22', color, 0.08, 1.0, 0.9, 7)
        label(ax, mx, my, label_txt, size=7.5, color=color, zorder=8)

# ══════════════════════════════════════════════════════════════════════════════
#  BACKGROUND LANE LABELS  (subtle, behind everything)
# ══════════════════════════════════════════════════════════════════════════════
title_y = 10.4
ax.text(10, 10.78, 'MCP Inventory Chatbot', ha='center', va='center',
        color='#e6edf3', fontsize=19, fontweight='bold', zorder=10)
ax.text(10, 10.38, 'High-Level Architecture  —  End-to-End Flow',
        ha='center', va='center', color='#8b949e', fontsize=11, zorder=10)

# ── separator line ─────────────────────────────────────────────────────────
ax.axhline(10.18, color='#21262d', lw=1.5)

# ══════════════════════════════════════════════════════════════════════════════
#  COLUMN DEFINITIONS   x-centers for 5 main columns
#  [User]  [Frontend]  [Backend]  [AI Agent]  [DB]
#  + a floating [Claude API] block and [MCP Server] block
# ══════════════════════════════════════════════════════════════════════════════

# ── Column colors ──────────────────────────────────────────────────────────
COL = {
    'user':     ('#1f2937', '#60a5fa'),   # blue
    'frontend': ('#1a2f1a', '#4ade80'),   # green
    'backend':  ('#2a1f00', '#fbbf24'),   # amber
    'agent':    ('#1e1b2e', '#a78bfa'),   # purple
    'db':       ('#2a0a1a', '#f472b6'),   # pink
    'claude':   ('#2a0e0e', '#f87171'),   # red
    'mcp':      ('#0e1f2a', '#38bdf8'),   # sky
}

MID_Y = 5.2   # vertical center of main flow

# ══════════════════════════════════════════════════════════════════════════════
#  1. USER  (x=0.4 .. 2.8)
# ══════════════════════════════════════════════════════════════════════════════
fc, ec = COL['user']
rbox(ax, 0.3, MID_Y-1.7, 2.6, 3.4, fc, ec, 0.1, 2.5, 0.9)
# person icon — drawn as circle + rect
circ = plt.Circle((1.6, MID_Y+1.15), 0.22, color='#60a5fa', zorder=5)
ax.add_patch(circ)
body = FancyBboxPatch((1.25, MID_Y+0.62), 0.7, 0.38, boxstyle="round,pad=0.05",
                      facecolor='#60a5fa', edgecolor='none', zorder=5)
ax.add_patch(body)
label(ax, 1.6, MID_Y+0.25, 'USER', 12, ec, bold=True)
label(ax, 1.6, MID_Y-0.25, 'Browser', 9, '#8b949e')
# sub-steps
for i, step in enumerate(['1. Open app', '2. Login', '3. Type question']):
    label(ax, 1.6, MID_Y-0.82 - i*0.42, step, 8.2, '#c9d1d9')

# ══════════════════════════════════════════════════════════════════════════════
#  2. FRONTEND  (x=3.4 .. 6.8)
# ══════════════════════════════════════════════════════════════════════════════
fc, ec = COL['frontend']
rbox(ax, 3.3, MID_Y-2.2, 3.6, 4.4, fc, ec, 0.1, 2.5, 0.9)
label(ax, 5.1, MID_Y+1.8, 'FRONTEND', 10, ec, bold=True)
label(ax, 5.1, MID_Y+1.35, 'React 19 + TypeScript', 8, '#8b949e')

# mini boxes inside
def mini(ax, x, y, w, h, txt, fc, ec):
    rbox(ax, x, y, w, h, fc, ec, 0.06, 1.5, 0.95, 4)
    label(ax, x+w/2, y+h/2, txt, 8, '#e6edf3', zorder=5)

mini(ax, 3.55, MID_Y+0.55, 1.5, 0.58, 'Login Page\n+ AuthContext', '#0d2818', ec)
mini(ax, 5.25, MID_Y+0.55, 1.5, 0.58, 'Chat Panel\n+ Messages', '#0d2818', ec)
mini(ax, 3.55, MID_Y-0.23, 1.5, 0.58, 'CRUD Panel\n(Admin)', '#0d2818', ec)
mini(ax, 5.25, MID_Y-0.23, 1.5, 0.58, 'Stats\nSidebar', '#0d2818', ec)
mini(ax, 3.55, MID_Y-1.01, 3.2, 0.5, 'formatResponse.ts  •  api.ts', '#0d2818', ec)
mini(ax, 3.55, MID_Y-1.71, 3.2, 0.5, 'Vite :5173', '#0d2818', ec)

# ══════════════════════════════════════════════════════════════════════════════
#  3. BACKEND  (x=7.5 .. 10.9)
# ══════════════════════════════════════════════════════════════════════════════
fc, ec = COL['backend']
rbox(ax, 7.4, MID_Y-2.2, 3.6, 4.4, fc, ec, 0.1, 2.5, 0.9)
label(ax, 9.2, MID_Y+1.8, 'BACKEND', 10, ec, bold=True)
label(ax, 9.2, MID_Y+1.35, 'Django 5  :8000', 8, '#8b949e')

mini(ax, 7.65, MID_Y+0.55, 3.1, 0.58, 'REST API  (views.py)', '#1a1200', ec)
mini(ax, 7.65, MID_Y-0.23, 1.45, 0.58, 'Auth\nSession', '#1a1200', ec)
mini(ax, 9.25, MID_Y-0.23, 1.5, 0.58, 'CRUD\nEndpoints', '#1a1200', ec)
mini(ax, 7.65, MID_Y-1.01, 3.1, 0.5, 'POST /chat   GET /api/stats', '#1a1200', ec)
mini(ax, 7.65, MID_Y-1.71, 3.1, 0.5, 'CORS  •  CSRF  •  Admin Guard', '#1a1200', ec)

# ══════════════════════════════════════════════════════════════════════════════
#  4. AI AGENT  (x=11.5 .. 14.9)
# ══════════════════════════════════════════════════════════════════════════════
fc, ec = COL['agent']
rbox(ax, 11.4, MID_Y-2.2, 3.6, 4.4, fc, ec, 0.1, 2.5, 0.9)
label(ax, 13.2, MID_Y+1.8, 'AI AGENT', 10, ec, bold=True)
label(ax, 13.2, MID_Y+1.35, 'core/  (Python)', 8, '#8b949e')

mini(ax, 11.65, MID_Y+0.55, 3.1, 0.58, 'agent.py  —  Intent Router', '#110e1f', ec)
mini(ax, 11.65, MID_Y-0.23, 1.45, 0.58, 'Rules\nRegex', '#110e1f', ec)
mini(ax, 13.25, MID_Y-0.23, 1.5, 0.58, 'Claude\nSDK', '#110e1f', ec)
mini(ax, 11.65, MID_Y-1.01, 3.1, 0.5, 'Tool Registry  (5 tools)', '#110e1f', ec)
mini(ax, 11.65, MID_Y-1.71, 3.1, 0.5, 'answer.py  —  format result', '#110e1f', ec)

# ══════════════════════════════════════════════════════════════════════════════
#  5. DATABASE  (x=15.6 .. 19.0)
# ══════════════════════════════════════════════════════════════════════════════
fc, ec = COL['db']
rbox(ax, 15.5, MID_Y-2.2, 3.9, 4.4, fc, ec, 0.1, 2.5, 0.9)
label(ax, 17.45, MID_Y+1.8, 'DATABASE', 10, ec, bold=True)
label(ax, 17.45, MID_Y+1.35, 'SQLite  (Django ORM)', 8, '#8b949e')

mini(ax, 15.75, MID_Y+0.55, 1.7, 0.58, 'Product\nsku · qty · price', '#200818', ec)
mini(ax, 17.6, MID_Y+0.55, 1.65, 0.58, 'Supplier\nname · email', '#200818', ec)
mini(ax, 15.75, MID_Y-0.23, 1.7, 0.58, 'Order\nnumber · date', '#200818', ec)
mini(ax, 17.6, MID_Y-0.23, 1.65, 0.58, 'OrderItem\nqty · price', '#200818', ec)
mini(ax, 15.75, MID_Y-1.01, 3.5, 0.5, 'db.sqlite3  (184 KB)', '#200818', ec)
mini(ax, 15.75, MID_Y-1.71, 3.5, 0.5, 'Sample: 4 Products · 2 Suppliers', '#200818', ec)

# ══════════════════════════════════════════════════════════════════════════════
#  MAIN HORIZONTAL ARROWS  (between columns)
# ══════════════════════════════════════════════════════════════════════════════
arrow(ax, 2.92, MID_Y, 3.28, MID_Y, COL['user'][1],    2.8, 'HTTP\nlocalhost', dbl=True)
arrow(ax, 6.92, MID_Y, 7.38, MID_Y, COL['frontend'][1], 2.8, 'REST\nHTTP', dbl=True)
arrow(ax, 11.0, MID_Y, 11.38, MID_Y, COL['backend'][1], 2.8, 'Agent\ncall', dbl=True)
arrow(ax, 15.02, MID_Y, 15.48, MID_Y, COL['agent'][1],  2.8, 'ORM\nquery', dbl=True)

# ══════════════════════════════════════════════════════════════════════════════
#  FLOATING BLOCK — Claude API  (above agent column)
# ══════════════════════════════════════════════════════════════════════════════
fc, ec = COL['claude']
rbox(ax, 10.6, 8.2, 5.2, 1.65, fc, ec, 0.25, 2.0, 0.92)
label(ax, 13.2, 9.32, 'Anthropic Claude API', 10, ec, bold=True)
label(ax, 13.2, 8.9,  'claude-sonnet-4-x  (HTTPS)', 8.5, '#fca5a5')
label(ax, 13.2, 8.55, 'Tool use · Agentic loop · Natural language answer', 7.8, '#8b949e')

# arrow agent ↔ claude api
arrow(ax, 13.2, MID_Y+2.2, 13.2, 8.18, ec, 2.2, dbl=True)
label(ax, 13.75, 7.65, 'tool defs\n+ answer', 7.5, ec)

# ══════════════════════════════════════════════════════════════════════════════
#  FLOATING BLOCK — MCP Standalone Server  (below)
# ══════════════════════════════════════════════════════════════════════════════
fc, ec = COL['mcp']
rbox(ax, 4.0, 0.3, 12.0, 1.8, fc, ec, 0.25, 2.0, 0.92)
label(ax, 10.0, 1.75, 'Standalone MCP Server  —  inventory_mcp_server.py', 10, ec, bold=True)
label(ax, 10.0, 1.3,  'list_products  ·  get_product  ·  low_stock  ·  list_suppliers  ·  supplier_products', 8.5, '#7dd3fc')
label(ax, 10.0, 1.0,  'stdio transport  ·  SQLAlchemy → inventory.db  ·  used by MCP Tool /', 7.8, '#8b949e')

# arrow from agent down to mcp server
arrow(ax, 13.2, MID_Y-2.22, 13.2, 2.12, ec, 1.8)
label(ax, 14.05, 3.85, 'MCP\ntools', 7.5, ec)

# small VS Code / Claude Code labels on mcp block
for i, lbl in enumerate(['MCP Tool', 'Claude API']):
    xi = 5.2 + i*3.5
    rbox(ax, xi-0.8, 0.35, 2.3, 0.42, '#0a1520', ec, 0.1, 1.2, 0.8, 5)
    label(ax, xi+0.35, 0.56, lbl, 7.5, '#7dd3fc', zorder=6)

# ══════════════════════════════════════════════════════════════════════════════
#  FLOW NUMBER BADGES
# ══════════════════════════════════════════════════════════════════════════════
badges = [
    (1.6, MID_Y+1.55, '1'),
    (5.1, MID_Y+2.12, '2'),
    (9.2, MID_Y+2.12, '3'),
    (13.2, MID_Y+2.12, '4'),
    (17.45, MID_Y+2.12, '5'),
]
for bx, by, num in badges:
    circle = plt.Circle((bx, by), 0.28, color='#21262d', zorder=7)
    ax.add_patch(circle)
    label(ax, bx, by, num, 9, '#e6edf3', bold=True, zorder=8)

# ══════════════════════════════════════════════════════════════════════════════
#  BOTTOM LEGEND
# ══════════════════════════════════════════════════════════════════════════════
legend = [
    ('#60a5fa', 'User / Browser'),
    ('#4ade80', 'Frontend (React)'),
    ('#fbbf24', 'Backend (Django)'),
    ('#a78bfa', 'AI Agent (core/)'),
    ('#f472b6', 'Database (SQLite)'),
    ('#f87171', 'Claude API (External)'),
    ('#38bdf8', 'MCP Server (stdio)'),
]
lx = 1.0
for color, txt in legend:
    rbox(ax, lx, 0.08, 0.3, 0.25, color, color, 0.05, 0, 0.85, 9)
    label(ax, lx + 1.0, 0.21, txt, 7.5, '#8b949e', zorder=10)
    lx += 2.7

plt.subplots_adjust(left=0, right=1, top=1, bottom=0)
plt.savefig('architecture_highlevel.png', dpi=200, bbox_inches='tight',
            facecolor=BG, edgecolor='none')
print("Saved: architecture_highlevel.png")

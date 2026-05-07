"""
Generates MCP_Inventory_Chatbot_Presentation.pptx
Run: python generate_presentation.py
Then upload the .pptx to Google Drive → open with Google Slides.
"""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.oxml.ns import qn
from lxml import etree
import copy

# ── Colour palette (matches the dark project UI) ──────────────────────────────
BG          = RGBColor(0x0d, 0x11, 0x17)   # #0d1117  main background
CARD        = RGBColor(0x16, 0x1b, 0x22)   # #161b22  card / accent box
BORDER      = RGBColor(0x30, 0x36, 0x3d)   # #30363d  borders
TEXT        = RGBColor(0xc9, 0xd1, 0xd9)   # #c9d1d9  body text
HEADING     = RGBColor(0xe6, 0xed, 0xf3)   # #e6edf3  headings
BLUE        = RGBColor(0x1f, 0x6f, 0xeb)   # #1f6feb  blue accent
GREEN       = RGBColor(0x3f, 0xb9, 0x50)   # #3fb950  green accent
DIM         = RGBColor(0x48, 0x4f, 0x58)   # #484f58  dim text
WHITE       = RGBColor(0xFF, 0xFF, 0xFF)

W = Inches(13.33)   # widescreen width
H = Inches(7.5)     # widescreen height

# ── Helpers ───────────────────────────────────────────────────────────────────

def new_prs():
    prs = Presentation()
    prs.slide_width  = W
    prs.slide_height = H
    return prs


def blank_slide(prs):
    layout = prs.slide_layouts[6]   # completely blank
    return prs.slides.add_slide(layout)


def set_bg(slide, color: RGBColor):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, left, top, width, height, fill_color=None, line_color=None, line_width=Pt(1)):
    shape = slide.shapes.add_shape(
        1,  # MSO_SHAPE_TYPE.RECTANGLE
        left, top, width, height
    )
    shape.line.fill.background()
    if fill_color:
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill_color
    else:
        shape.fill.background()
    if line_color:
        shape.line.color.rgb = line_color
        shape.line.width = line_width
    else:
        shape.line.fill.background()
    return shape


def add_text(slide, text, left, top, width, height,
             font_size=Pt(18), bold=False, color=TEXT,
             align=PP_ALIGN.LEFT, wrap=True, italic=False):
    txb = slide.shapes.add_textbox(left, top, width, height)
    txb.word_wrap = wrap
    tf = txb.text_frame
    tf.word_wrap = wrap
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = font_size
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    run.font.name = "Segoe UI"
    return txb


def add_multiline(slide, lines, left, top, width, height,
                  font_size=Pt(16), color=TEXT, bold=False,
                  line_spacing=Pt(6), align=PP_ALIGN.LEFT):
    txb = slide.shapes.add_textbox(left, top, width, height)
    txb.word_wrap = True
    tf = txb.text_frame
    tf.word_wrap = True
    for i, (txt, sz, clr, bd) in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = line_spacing
        run = p.add_run()
        run.text = txt
        run.font.size = sz or font_size
        run.font.bold = bd if bd is not None else bold
        run.font.color.rgb = clr or color
        run.font.name = "Segoe UI"
    return txb


def slide_header(slide, title, subtitle=None):
    """Top bar with title + optional subtitle."""
    add_rect(slide, 0, 0, W, Inches(1.1), fill_color=CARD)
    add_rect(slide, 0, Inches(1.1), W, Pt(2), fill_color=BLUE)

    add_text(slide, title,
             Inches(0.5), Inches(0.15), Inches(12), Inches(0.55),
             font_size=Pt(28), bold=True, color=HEADING)
    if subtitle:
        add_text(slide, subtitle,
                 Inches(0.5), Inches(0.72), Inches(12), Inches(0.35),
                 font_size=Pt(14), color=DIM)


def bullet_box(slide, items, left, top, width, height,
               font_size=Pt(15), dot_color=BLUE, text_color=TEXT, title=None):
    """Renders a list of bullet strings inside an optional card box."""
    add_rect(slide, left, top, width, height, fill_color=CARD, line_color=BORDER)
    y = top + Inches(0.18)
    if title:
        add_text(slide, title,
                 left + Inches(0.2), y, width - Inches(0.4), Inches(0.38),
                 font_size=Pt(14), bold=True, color=BLUE)
        y += Inches(0.4)
    for item in items:
        add_text(slide, f"  •  {item}",
                 left + Inches(0.15), y, width - Inches(0.3), Inches(0.36),
                 font_size=font_size, color=text_color)
        y += Inches(0.36)


def tag_pill(slide, label, left, top, bg=BLUE, text_color=WHITE, font_size=Pt(13)):
    w = Inches(1.9)
    h = Inches(0.38)
    add_rect(slide, left, top, w, h, fill_color=bg)
    add_text(slide, label, left, top, w, h,
             font_size=font_size, bold=True, color=text_color, align=PP_ALIGN.CENTER)


# ── Slide builders ─────────────────────────────────────────────────────────────

def slide_01_title(prs):
    s = blank_slide(prs)
    set_bg(s, BG)

    # Left accent bar
    add_rect(s, 0, 0, Inches(0.08), H, fill_color=BLUE)

    # Centre card
    add_rect(s, Inches(1.5), Inches(1.8), Inches(10.3), Inches(4.0),
             fill_color=CARD, line_color=BORDER)

    add_text(s, "⚡ MCP Inventory Chatbot",
             Inches(1.8), Inches(2.1), Inches(9.7), Inches(0.9),
             font_size=Pt(38), bold=True, color=HEADING, align=PP_ALIGN.CENTER)

    add_text(s, "AI-Powered Inventory Management System",
             Inches(1.8), Inches(3.05), Inches(9.7), Inches(0.5),
             font_size=Pt(20), color=BLUE, align=PP_ALIGN.CENTER)

    add_rect(s, Inches(5.0), Inches(3.65), Inches(3.3), Pt(2), fill_color=BORDER)

    add_text(s, "Final Project Presentation",
             Inches(1.8), Inches(3.85), Inches(9.7), Inches(0.4),
             font_size=Pt(15), color=DIM, align=PP_ALIGN.CENTER)

    add_text(s, "Course: ___________________________       April 2026",
             Inches(1.8), Inches(4.35), Inches(9.7), Inches(0.4),
             font_size=Pt(13), color=DIM, align=PP_ALIGN.CENTER)

    # Bottom tech pills
    tags = ["Django", "React", "Claude AI", "SQLite", "Python", "TypeScript"]
    total_w = len(tags) * Inches(1.95)
    start_x = (W - total_w) / 2
    for i, tag in enumerate(tags):
        tag_pill(s, tag, start_x + i * Inches(1.95), Inches(6.55))


def slide_02_overview(prs):
    s = blank_slide(prs)
    set_bg(s, BG)
    slide_header(s, "Project Overview", "What is MCP Inventory Chatbot?")

    add_text(s,
             "A full-stack, AI-powered inventory management system that lets users query live "
             "inventory data through natural language. Built with Django on the backend and "
             "React on the frontend, with Claude AI handling intelligent query understanding "
             "via a tool-use agentic loop.",
             Inches(0.5), Inches(1.4), Inches(12.3), Inches(1.1),
             font_size=Pt(16), color=TEXT)

    # Three highlight boxes
    boxes = [
        ("Natural Language Queries",
         ["Ask in plain English", "Claude picks the right tool", "Returns formatted answers"],
         BLUE),
        ("Live Inventory Data",
         ["Products, Suppliers", "Orders, Stock Levels", "Real-time ORM queries"],
         GREEN),
        ("Multi-User Platform",
         ["Secure login / register", "Admin & user roles", "Per-user chat history"],
         RGBColor(0xf7, 0x8a, 0x1f)),
    ]
    for i, (title, bullets, color) in enumerate(boxes):
        x = Inches(0.5) + i * Inches(4.28)
        add_rect(s, x, Inches(2.65), Inches(4.0), Inches(3.8),
                 fill_color=CARD, line_color=color)
        add_text(s, title, x + Inches(0.2), Inches(2.82), Inches(3.6), Inches(0.45),
                 font_size=Pt(15), bold=True, color=color)
        for j, b in enumerate(bullets):
            add_text(s, f"  •  {b}",
                     x + Inches(0.15), Inches(3.35) + j * Inches(0.42),
                     Inches(3.7), Inches(0.4), font_size=Pt(14), color=TEXT)


def slide_03_tech_stack(prs):
    s = blank_slide(prs)
    set_bg(s, BG)
    slide_header(s, "Tech Stack", "Technologies used to build the system")

    cols = [
        ("Backend", [
            "Python 3.11",
            "Django 5.x",
            "Django REST (JSON views)",
            "SQLite (db.sqlite3)",
            "Django CORS Headers",
            "Session-based Auth",
        ], BLUE),
        ("Frontend", [
            "React 19 + TypeScript",
            "Vite 7 (build tool)",
            "Marked.js (markdown)",
            "Fetch API + cookies",
            "Custom dark CSS theme",
        ], GREEN),
        ("AI / Integrations", [
            "Anthropic Claude API",
            "claude-opus-4-6 model",
            "Tool-use agentic loop",
            "MCP-style tool registry",
            "python-dateutil",
        ], RGBColor(0xf7, 0x8a, 0x1f)),
    ]

    for i, (title, items, color) in enumerate(cols):
        x = Inches(0.4) + i * Inches(4.32)
        add_rect(s, x, Inches(1.4), Inches(4.1), Inches(5.5),
                 fill_color=CARD, line_color=color)
        add_rect(s, x, Inches(1.4), Inches(4.1), Inches(0.5), fill_color=color)
        add_text(s, title, x + Inches(0.15), Inches(1.43),
                 Inches(3.8), Inches(0.44), font_size=Pt(16), bold=True,
                 color=WHITE, align=PP_ALIGN.CENTER)
        for j, item in enumerate(items):
            add_text(s, f"  •  {item}",
                     x + Inches(0.15), Inches(2.05) + j * Inches(0.46),
                     Inches(3.8), Inches(0.43), font_size=Pt(14), color=TEXT)


def slide_04_architecture(prs):
    s = blank_slide(prs)
    set_bg(s, BG)
    slide_header(s, "System Architecture", "How the components connect")

    layers = [
        ("FRONTEND  (React + TypeScript)",  BLUE,                       "Chat UI  ·  Auth  ·  Admin Dashboard  ·  CRUD Panels"),
        ("BACKEND   (Django REST API)",     GREEN,                      "Views  ·  Auth  ·  Chat Endpoint  ·  CRUD  ·  User Management"),
        ("AI LAYER  (Claude API)",          RGBColor(0xf7, 0x8a, 0x1f), "Agentic Loop  ·  Tool Selection  ·  Natural Language Answer"),
        ("TOOL REGISTRY  (Python)",         BLUE,                       "list_products  ·  show_product  ·  low_stock  ·  supplier_info  ·  orders_between"),
        ("DATABASE  (SQLite)",              GREEN,                      "User  ·  ChatMessage  ·  Product  ·  Supplier  ·  Order  ·  OrderItem"),
    ]

    # Dynamically fit all layers inside the slide (H = 7.5 in, header uses ~1.3 in)
    start_y   = Inches(1.38)
    layer_h   = Inches(0.88)
    arrow_h   = Inches(0.2)
    step      = layer_h + arrow_h          # 1.08 in per row
    label_w   = Inches(2.75)

    for i, (label, color, desc) in enumerate(layers):
        y = start_y + i * step
        add_rect(s, Inches(0.45), y, Inches(12.35), layer_h,
                 fill_color=CARD, line_color=color)
        add_rect(s, Inches(0.45), y, label_w, layer_h, fill_color=color)
        add_text(s, label,
                 Inches(0.55), y + Inches(0.06),
                 label_w - Inches(0.15), layer_h - Inches(0.12),
                 font_size=Pt(11), bold=True, color=WHITE)
        add_text(s, desc,
                 Inches(0.45) + label_w + Inches(0.18), y + Inches(0.14),
                 Inches(12.35) - label_w - Inches(0.25), layer_h - Inches(0.28),
                 font_size=Pt(13.5), color=TEXT)
        if i < len(layers) - 1:
            add_text(s, "v",
                     Inches(6.2), y + layer_h, Inches(1.0), arrow_h,
                     font_size=Pt(11), bold=True, color=DIM, align=PP_ALIGN.CENTER)


def slide_05_database(prs):
    s = blank_slide(prs)
    set_bg(s, BG)
    slide_header(s, "Database Schema", "Django ORM models — stored in SQLite")

    models = [
        ("User (Django built-in)",  ["username, password (hashed)", "is_staff, is_superuser", "date_joined"], BLUE),
        ("ChatMessage",             ["user (FK→User)", "role: user / assistant", "content, timestamp"], GREEN),
        ("Product",                 ["name, sku (unique)", "quantity, price", "supplier (FK→Supplier)"], BLUE),
        ("Supplier",                ["name (unique)", "contact_email"], RGBColor(0xf7,0x8a,0x1f)),
        ("Order",                   ["order_number (unique)", "order_date", "supplier (FK→Supplier)"], GREEN),
        ("OrderItem",               ["order (FK→Order)", "product (FK→Product)", "quantity, unit_price"], BLUE),
    ]

    positions = [
        (Inches(0.35), Inches(1.4)),  (Inches(4.45), Inches(1.4)),  (Inches(8.55), Inches(1.4)),
        (Inches(0.35), Inches(4.3)),  (Inches(4.45), Inches(4.3)),  (Inches(8.55), Inches(4.3)),
    ]

    for (x, y), (name, fields, color) in zip(positions, models):
        add_rect(s, x, y, Inches(3.8), Inches(2.65), fill_color=CARD, line_color=color)
        add_rect(s, x, y, Inches(3.8), Inches(0.46), fill_color=color)
        add_text(s, name, x + Inches(0.12), y + Inches(0.04),
                 Inches(3.56), Inches(0.4), font_size=Pt(13), bold=True, color=WHITE)
        for j, f in enumerate(fields):
            add_text(s, f"  {f}", x + Inches(0.12), y + Inches(0.55) + j * Inches(0.42),
                     Inches(3.56), Inches(0.38), font_size=Pt(12.5), color=TEXT)


def slide_06_auth(prs):
    s = blank_slide(prs)
    set_bg(s, BG)
    slide_header(s, "Authentication System", "Session-based login with role management")

    # Flow boxes
    steps = [
        ("Register", "POST /api/auth/register\nUsername + Password\n→ Creates Django User\n→ Auto login", BLUE),
        ("Login", "POST /api/auth/login\nDjango authenticate()\nSession cookie issued\nReturns username + role", GREEN),
        ("Session Check", "GET /api/auth/me\nRuns on every page load\nRestores auth state\nfrom cookie", RGBColor(0xf7,0x8a,0x1f)),
        ("Logout", "POST /api/auth/logout\nDjango logout()\nClears session\nReturns to login page", BLUE),
    ]

    for i, (title, desc, color) in enumerate(steps):
        x = Inches(0.4) + i * Inches(3.25)
        add_rect(s, x, Inches(1.55), Inches(3.0), Inches(3.2),
                 fill_color=CARD, line_color=color)
        add_rect(s, x, Inches(1.55), Inches(3.0), Inches(0.48), fill_color=color)
        add_text(s, title, x + Inches(0.12), Inches(1.58),
                 Inches(2.76), Inches(0.44), font_size=Pt(15), bold=True, color=WHITE)
        add_text(s, desc, x + Inches(0.15), Inches(2.12),
                 Inches(2.7), Inches(2.5), font_size=Pt(12.5), color=TEXT)

        if i < 3:
            add_text(s, "→", Inches(3.35) + i * Inches(3.25), Inches(2.8),
                     Inches(0.3), Inches(0.4), font_size=Pt(22), color=DIM,
                     align=PP_ALIGN.CENTER)

    # Role table
    add_rect(s, Inches(0.4), Inches(5.1), Inches(12.3), Inches(1.9),
             fill_color=CARD, line_color=BORDER)
    add_text(s, "Role Permissions", Inches(0.6), Inches(5.2),
             Inches(4.0), Inches(0.38), font_size=Pt(14), bold=True, color=BLUE)

    perms = [
        ("Regular User", "Can chat with the AI assistant  •  Views own chat history only"),
        ("Admin (is_staff)", "All user permissions  +  Manage tab  •  CRUD on Products / Suppliers / Orders  •  Create & delete users  •  View any user's chat history"),
    ]
    for j, (role, perm) in enumerate(perms):
        add_text(s, role, Inches(0.6), Inches(5.65) + j * Inches(0.52),
                 Inches(2.4), Inches(0.45), font_size=Pt(13), bold=True, color=GREEN)
        add_text(s, perm, Inches(3.1), Inches(5.65) + j * Inches(0.52),
                 Inches(9.4), Inches(0.45), font_size=Pt(13), color=TEXT)


def slide_07_chat_ui(prs):
    s = blank_slide(prs)
    set_bg(s, BG)
    slide_header(s, "Chatbot Frontend UI", "React-based interactive chat interface")

    left_items = [
        ("Message Types", [
            "User bubbles — right-aligned, blue border",
            "Bot bubbles — markdown rendered, typewriter effect",
            "Typing indicator while waiting for AI response",
        ]),
        ("Chat Features", [
            "Suggestion chips for quick queries",
            "Auto-scroll to latest message",
            "Resizable left stats panel",
        ]),
    ]

    right_items = [
        ("Left Stats Panel", [
            "Live product, supplier & order counts",
            "Full product table with low-stock highlights",
            "Drag-to-resize panel width",
        ]),
        ("Dark Theme", [
            "GitHub-style dark palette (#0d1117)",
            "Responsive widescreen layout",
            "Consistent accents: blue + green",
        ]),
    ]

    for i, (title, bullets) in enumerate(left_items):
        y = Inches(1.55) + i * Inches(2.42)
        bullet_box(s, bullets, Inches(0.4), y, Inches(6.1), Inches(2.25),
                   title=title, font_size=Pt(13.5))

    for i, (title, bullets) in enumerate(right_items):
        y = Inches(1.55) + i * Inches(2.42)
        bullet_box(s, bullets, Inches(6.8), y, Inches(6.1), Inches(2.25),
                   title=title, font_size=Pt(13.5))


def slide_08_claude_ai(prs):
    s = blank_slide(prs)
    set_bg(s, BG)
    slide_header(s, "Claude AI Integration", "Anthropic SDK with tool-use agentic loop")

    # Agentic loop flow
    steps = [
        ("1. User Message", "User types a question\ne.g. 'Show low stock items'", BLUE),
        ("2. Claude Decides", "Claude reads the message\n+ conversation history\nSelects the right tool", RGBColor(0xf7,0x8a,0x1f)),
        ("3. Tool Executed", "Python function runs\nDjango ORM queries\nSQLite database", GREEN),
        ("4. Result → Claude", "Tool result returned\nto Claude as JSON\nfor interpretation", BLUE),
        ("5. Final Answer", "Claude writes a natural\nlanguage response\nReturned to frontend", GREEN),
    ]

    for i, (title, desc, color) in enumerate(steps):
        x = Inches(0.25) + i * Inches(2.62)
        add_rect(s, x, Inches(1.55), Inches(2.45), Inches(2.8),
                 fill_color=CARD, line_color=color)
        add_rect(s, x, Inches(1.55), Inches(2.45), Inches(0.46), fill_color=color)
        add_text(s, title, x + Inches(0.1), Inches(1.58),
                 Inches(2.25), Inches(0.42), font_size=Pt(13), bold=True, color=WHITE)
        add_text(s, desc, x + Inches(0.12), Inches(2.1),
                 Inches(2.21), Inches(2.1), font_size=Pt(12.5), color=TEXT)
        if i < 4:
            add_text(s, "→", x + Inches(2.45), Inches(2.6),
                     Inches(0.2), Inches(0.4), font_size=Pt(18), color=DIM,
                     align=PP_ALIGN.CENTER)

    # Key details box
    add_rect(s, Inches(0.4), Inches(4.65), Inches(12.3), Inches(2.5),
             fill_color=CARD, line_color=BORDER)
    details = [
        ("Model Used:", "claude-opus-4-6  via Anthropic Python SDK"),
        ("History Context:", "Last 50 messages passed per request — Claude remembers prior conversation"),
        ("Fallback Mode:", "If no API key is set, rules-based regex agent is used instead"),
        ("Max Tokens:", "2048 per API response | Loop exits when stop_reason = end_turn"),
    ]
    for j, (label, val) in enumerate(details):
        add_text(s, label, Inches(0.65), Inches(4.82) + j * Inches(0.5),
                 Inches(2.1), Inches(0.44), font_size=Pt(13), bold=True, color=BLUE)
        add_text(s, val, Inches(2.8), Inches(4.82) + j * Inches(0.5),
                 Inches(9.7), Inches(0.44), font_size=Pt(13), color=TEXT)


def slide_09_tools(prs):
    s = blank_slide(prs)
    set_bg(s, BG)
    slide_header(s, "MCP-Style Inventory Tools", "Python functions registered in the tool registry")

    tools = [
        ("list_products()",       "Returns all products with name, SKU, quantity, price, and supplier.", BLUE),
        ("show_product(name_or_sku)", "Returns full details for a single product looked up by name or SKU code.", GREEN),
        ("low_stock(threshold)",  "Returns products whose quantity is at or below the given threshold. Default: 10.", RGBColor(0xf7,0x8a,0x1f)),
        ("supplier_info(name)",   "Returns contact details for a supplier looked up by name.", BLUE),
        ("orders_between(start, end)", "Returns all orders placed within a given date range (YYYY-MM-DD format).", GREEN),
    ]

    for i, (name, desc, color) in enumerate(tools):
        y = Inches(1.55) + i * Inches(1.1)
        add_rect(s, Inches(0.4), y, Inches(12.3), Inches(0.98),
                 fill_color=CARD, line_color=color)
        add_text(s, name, Inches(0.65), y + Inches(0.08),
                 Inches(3.8), Inches(0.44), font_size=Pt(14), bold=True, color=color)
        add_text(s, desc, Inches(4.6), y + Inches(0.1),
                 Inches(8.0), Inches(0.78), font_size=Pt(13.5), color=TEXT)

    add_rect(s, Inches(0.4), Inches(7.0), Inches(12.3), Inches(0.38),
             fill_color=CARD, line_color=BORDER)
    add_text(s,
             "All tools query the Django ORM directly (SQLite).  "
             "Claude selects tools automatically based on the user's question.",
             Inches(0.6), Inches(7.03), Inches(12.0), Inches(0.35),
             font_size=Pt(12.5), color=DIM)


def slide_10_chat_history(prs):
    s = blank_slide(prs)
    set_bg(s, BG)
    slide_header(s, "Chat History Persistence", "Messages saved per user — loaded on every login")

    # How it works flow
    steps = [
        ("Save Message",     "Every user message\nand AI response is\nsaved to ChatMessage\nmodel in SQLite.", BLUE),
        ("Load on Login",    "When user signs in,\nlast 50 messages\nare fetched and\nrendered in the UI.", GREEN),
        ("Context to Claude","Prior 49 messages\nare sent to Claude\nwith each new query\nfor full memory.", RGBColor(0xf7,0x8a,0x1f)),
        ("Isolated per User","Each user sees only\ntheir own history.\nAdmins can view\nany user's history.", BLUE),
    ]

    for i, (title, desc, color) in enumerate(steps):
        x = Inches(0.4) + i * Inches(3.25)
        add_rect(s, x, Inches(1.55), Inches(3.0), Inches(3.1),
                 fill_color=CARD, line_color=color)
        add_rect(s, x, Inches(1.55), Inches(3.0), Inches(0.46), fill_color=color)
        add_text(s, title, x + Inches(0.12), Inches(1.58),
                 Inches(2.76), Inches(0.44), font_size=Pt(14), bold=True, color=WHITE)
        add_text(s, desc, x + Inches(0.15), Inches(2.1),
                 Inches(2.7), Inches(2.4), font_size=Pt(13), color=TEXT)

    # ChatMessage model box
    add_rect(s, Inches(0.4), Inches(4.9), Inches(12.3), Inches(2.35),
             fill_color=CARD, line_color=BORDER)
    add_text(s, "ChatMessage Model  (webui/models.py)",
             Inches(0.6), Inches(5.0), Inches(6.0), Inches(0.38),
             font_size=Pt(14), bold=True, color=BLUE)
    fields = [
        "user  →  ForeignKey to Django User (CASCADE delete)",
        "role  →  'user' or 'assistant'",
        "content  →  Full message text",
        "timestamp  →  Auto-set on creation  |  Ordered chronologically",
    ]
    for j, f in enumerate(fields):
        add_text(s, f"  •  {f}",
                 Inches(0.6), Inches(5.45) + j * Inches(0.38),
                 Inches(12.0), Inches(0.35), font_size=Pt(13), color=TEXT)


def slide_11_user_mgmt(prs):
    s = blank_slide(prs)
    set_bg(s, BG)
    slide_header(s, "User Management", "Admin panel for creating, deleting, and monitoring users")

    left_bullets = [
        "View all registered users in a table",
        "See message count and last active date",
        "Create new users with username + password",
        "Assign Admin role on creation",
        "Delete user accounts (and their chat history)",
        "View full chat history of any user in a modal",
    ]
    bullet_box(s, left_bullets, Inches(0.4), Inches(1.5), Inches(6.2), Inches(3.85),
               title="Admin Capabilities")

    # API endpoints box
    endpoints = [
        ("GET  /api/admin/users",           "List all users with stats",                  BLUE),
        ("POST  /api/admin/users",          "Create a new user (admin flag optional)",    GREEN),
        ("GET  /api/admin/users/<id>",      "Fetch a specific user's chat history",       BLUE),
        ("DELETE  /api/admin/users/<id>",   "Delete a user and all their messages",       RGBColor(0xd7,0x3a,0x3a)),
    ]

    add_rect(s, Inches(6.8), Inches(1.5), Inches(6.1), Inches(3.85),
             fill_color=CARD, line_color=BORDER)
    add_text(s, "REST API Endpoints", Inches(7.0), Inches(1.62),
             Inches(5.6), Inches(0.38), font_size=Pt(14), bold=True, color=BLUE)

    for j, (ep, desc, color) in enumerate(endpoints):
        y = Inches(2.1) + j * Inches(0.78)
        add_rect(s, Inches(6.95), y, Inches(5.75), Inches(0.65),
                 fill_color=BG, line_color=color)
        add_text(s, ep, Inches(7.05), y + Inches(0.04),
                 Inches(3.2), Inches(0.3), font_size=Pt(11.5), bold=True, color=color)
        add_text(s, desc, Inches(7.05), y + Inches(0.34),
                 Inches(5.5), Inches(0.28), font_size=Pt(11.5), color=DIM)

    # Security note
    add_rect(s, Inches(0.4), Inches(5.55), Inches(12.3), Inches(0.7),
             fill_color=CARD, line_color=RGBColor(0xf7,0x8a,0x1f))
    add_text(s,
             "Security:  All /api/admin/* endpoints are protected by _require_admin() — "
             "returns HTTP 403 for non-admin users.  An admin cannot delete their own account.",
             Inches(0.6), Inches(5.65), Inches(12.0), Inches(0.55),
             font_size=Pt(13), color=TEXT)


def slide_12_admin_dashboard(prs):
    s = blank_slide(prs)
    set_bg(s, BG)
    slide_header(s, "Admin CRUD Dashboard", "Full management panel — visible only to admin users")

    tabs = [
        ("Products Tab", [
            "Table: Name, SKU, Qty, Price, Supplier",
            "Add / Edit / Delete products",
            "Low stock highlighted in red",
            "Supplier dropdown in form",
        ], BLUE),
        ("Suppliers Tab", [
            "Table: Name, Contact Email",
            "Add / Edit / Delete suppliers",
            "Refresh propagates to all tabs",
        ], GREEN),
        ("Orders Tab", [
            "Table: Order #, Date, Supplier",
            "Add / Edit / Delete orders",
            "Date picker for order date",
        ], RGBColor(0xf7,0x8a,0x1f)),
        ("Users Tab", [
            "Table: Username, Role, Messages, Last Active",
            "Create users with admin toggle",
            "Delete users with confirmation",
            "View any user's chat history",
        ], BLUE),
    ]

    for i, (title, bullets, color) in enumerate(tabs):
        x = Inches(0.35) + (i % 2) * Inches(6.55)
        y = Inches(1.5) + (i // 2) * Inches(2.9)
        add_rect(s, x, y, Inches(6.3), Inches(2.65), fill_color=CARD, line_color=color)
        add_rect(s, x, y, Inches(6.3), Inches(0.46), fill_color=color)
        add_text(s, title, x + Inches(0.15), y + Inches(0.04),
                 Inches(6.0), Inches(0.42), font_size=Pt(15), bold=True, color=WHITE)
        for j, b in enumerate(bullets):
            add_text(s, f"  •  {b}",
                     x + Inches(0.15), y + Inches(0.56) + j * Inches(0.47),
                     Inches(6.0), Inches(0.43), font_size=Pt(13.5), color=TEXT)


def slide_13_demo(prs):
    s = blank_slide(prs)
    set_bg(s, BG)
    slide_header(s, "Live Demo — Query Examples", "What users can ask the chatbot")

    queries = [
        ("List all products",                   "Returns full product table with prices and suppliers",          BLUE),
        ("Low stock under 5",                   "Highlights items with quantity ≤ 5 for restocking alerts",      RGBColor(0xd7,0x3a,0x3a)),
        ("Show product Widget A",               "Returns detailed info for a single product by name or SKU",     GREEN),
        ("Supplier Contoso",                    "Returns contact email and associated products for the supplier", RGBColor(0xf7,0x8a,0x1f)),
        ("Orders between 2025-01-01 and 2025-12-31", "Lists all orders placed within that date range",          BLUE),
        ("How many products do we have?",       "Claude interprets naturally and calls list_products() tool",    GREEN),
    ]

    for i, (query, result, color) in enumerate(queries):
        y = Inches(1.55) + i * Inches(0.96)
        add_rect(s, Inches(0.4), y, Inches(12.3), Inches(0.83),
                 fill_color=CARD, line_color=color)
        add_text(s, f'"{query}"',
                 Inches(0.6), y + Inches(0.08), Inches(5.8), Inches(0.38),
                 font_size=Pt(13.5), bold=True, color=color)
        add_text(s, f"→  {result}",
                 Inches(6.55), y + Inches(0.08), Inches(6.0), Inches(0.7),
                 font_size=Pt(13.5), color=TEXT)


def slide_14_challenges(prs):
    s = blank_slide(prs)
    set_bg(s, BG)
    slide_header(s, "Challenges & Solutions", "Key technical problems encountered and how they were resolved")

    challenges = [
        (
            "Claude API Message Format",
            "Claude requires strictly alternating user/assistant messages. Chat history with gaps or failed responses could cause API errors.",
            "Saved messages in strict pairs (user then assistant). Fetch history before saving current message to guarantee correct ordering.",
            BLUE,
        ),
        (
            "Chat History in Agentic Loop",
            "The agentic loop internally builds its own message list for tool calls. Injecting history required careful placement before the loop starts.",
            "History is prepended once at the start of run_claude_agent(), then the loop appends tool_use and tool_result blocks normally.",
            GREEN,
        ),
        (
            "Session-based Auth with React SPA",
            "Django sessions use cookies. Vite dev server (port 5173) and Django (port 8000) are on different ports — cookies not shared by default.",
            "Configured CORS_ALLOWED_ORIGINS and CSRF_TRUSTED_ORIGINS in Django settings, and used credentials: 'include' on all fetch calls.",
            RGBColor(0xf7,0x8a,0x1f),
        ),
    ]

    for i, (title, problem, solution, color) in enumerate(challenges):
        y = Inches(1.5) + i * Inches(1.97)
        add_rect(s, Inches(0.4), y, Inches(12.3), Inches(1.82), fill_color=CARD, line_color=color)
        add_text(s, title, Inches(0.6), y + Inches(0.08),
                 Inches(3.5), Inches(0.38), font_size=Pt(14), bold=True, color=color)
        add_text(s, "Problem:  " + problem,
                 Inches(0.6), y + Inches(0.52), Inches(11.8), Inches(0.5),
                 font_size=Pt(12.5), color=TEXT)
        add_text(s, "Solution:  " + solution,
                 Inches(0.6), y + Inches(1.07), Inches(11.8), Inches(0.6),
                 font_size=Pt(12.5), color=DIM)


def slide_15_future(prs):
    s = blank_slide(prs)
    set_bg(s, BG)
    slide_header(s, "Future Plans", "Planned enhancements beyond the current implementation")

    plans = [
        ("Deployment",            ["Host on cloud (AWS / Heroku / Railway)", "Switch SQLite → PostgreSQL for production", "Environment-based config (DEBUG=False, SECRET_KEY)"], BLUE),
        ("Real MCP Protocol",     ["Replace internal tool registry with true MCP server", "Use official MCP stdio / HTTP transport", "Support third-party MCP tool servers"], GREEN),
        ("Enhanced AI Features",  ["Streaming responses (SSE / WebSocket)", "Multi-turn tool chaining for complex queries", "Voice input support"], RGBColor(0xf7,0x8a,0x1f)),
        ("Platform Improvements", ["Mobile-responsive UI", "Export chat history as PDF / CSV", "Email notifications for low stock alerts", "Role-based dashboards"], BLUE),
    ]

    for i, (title, bullets, color) in enumerate(plans):
        x = Inches(0.35) + (i % 2) * Inches(6.55)
        y = Inches(1.5) + (i // 2) * Inches(2.9)
        add_rect(s, x, y, Inches(6.3), Inches(2.65), fill_color=CARD, line_color=color)
        add_rect(s, x, y, Inches(6.3), Inches(0.46), fill_color=color)
        add_text(s, title, x + Inches(0.15), y + Inches(0.04),
                 Inches(6.0), Inches(0.42), font_size=Pt(15), bold=True, color=WHITE)
        for j, b in enumerate(bullets):
            add_text(s, f"  •  {b}",
                     x + Inches(0.15), y + Inches(0.55) + j * Inches(0.5),
                     Inches(6.0), Inches(0.47), font_size=Pt(13.5), color=TEXT)


# ── Build & save ───────────────────────────────────────────────────────────────

def build():
    prs = new_prs()

    slide_01_title(prs)
    slide_02_overview(prs)
    slide_03_tech_stack(prs)
    slide_04_architecture(prs)
    slide_05_database(prs)
    slide_06_auth(prs)
    slide_07_chat_ui(prs)
    slide_08_claude_ai(prs)
    slide_09_tools(prs)
    slide_10_chat_history(prs)
    slide_11_user_mgmt(prs)
    slide_12_admin_dashboard(prs)
    slide_13_demo(prs)
    slide_14_challenges(prs)
    slide_15_future(prs)

    out = "MCP_Inventory_Chatbot_Presentation.pptx"
    prs.save(out)
    print(f"Saved: {out}  ({len(prs.slides)} slides)")


if __name__ == "__main__":
    build()

# System Architecture — MCP Inventory Chatbot

## Overview

A full-stack AI-powered inventory management system where users interact through a chat interface. Natural language questions are processed by an agent that queries a database using MCP-compatible tools, then returns formatted answers.

---

## High-Level Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                          USER BROWSER                               │
│                                                                     │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │               React Frontend  (Vite + TypeScript)            │   │
│  │                                                              │   │
│  │   ┌─────────────┐  ┌──────────────┐  ┌──────────────────┐   │   │
│  │   │  LoginPage  │  │  Chat Panel  │  │   CRUD Panel     │   │   │
│  │   │ (AuthContext│  │ (ChatMessage │  │ (Products /      │   │   │
│  │   │  .tsx)      │  │  .tsx)       │  │  Suppliers /     │   │   │
│  │   └─────────────┘  └──────────────┘  │  Orders)         │   │   │
│  │                                      └──────────────────┘   │   │
│  │   ┌────────────────┐  ┌──────────────────────────────────┐   │   │
│  │   │  Left Panel    │  │  formatResponse.ts / api.ts      │   │   │
│  │   │  (Stats)       │  │  (HTTP fetch wrapper + HTML      │   │   │
│  │   └────────────────┘  │   table / markdown rendering)    │   │   │
│  │                       └──────────────────────────────────┘   │   │
│  └──────────────────────────────────────────────────────────────┘   │
│                          │  HTTP (localhost:8000)                   │
└──────────────────────────┼──────────────────────────────────────────┘
                           │
┌──────────────────────────┼──────────────────────────────────────────┐
│                 BACKEND — Django 5  (Python)                        │
│                                                                     │
│  ┌─────────────────────────────────────────────────────────────┐    │
│  │                  webui / views.py  (REST API)               │    │
│  │                                                             │    │
│  │   POST /chat          GET /api/stats                        │    │
│  │   POST /api/auth/*    GET|POST|PUT|DELETE /api/products/*   │    │
│  │                       GET|POST|PUT|DELETE /api/suppliers/*  │    │
│  │                       GET|POST|PUT|DELETE /api/orders/*     │    │
│  └────────────────────────────┬────────────────────────────────┘    │
│                               │                                     │
│  ┌────────────────────────────▼────────────────────────────────┐    │
│  │                     AGENT LAYER  (core/)                    │    │
│  │                                                             │    │
│  │   agent.py                                                  │    │
│  │   ┌───────────────────────────────────────────────────┐     │    │
│  │   │  1. Parse user message                            │     │    │
│  │   │  2a. Rules-based routing (regex keyword match)    │     │    │
│  │   │  2b. OR: HuggingFace T5 intent planner (optional) │     │    │
│  │   │  3. Select tool + extract arguments               │     │    │
│  │   └───────────────────────────────────────────────────┘     │    │
│  │                   │                   │                      │    │
│  │          (no API key)          (ANTHROPIC_API_KEY set)       │    │
│  │                   │                   │                      │    │
│  │   ┌───────────────▼───┐   ┌───────────▼──────────────────┐  │    │
│  │   │  tool_registry.py │   │      claude_agent.py         │  │    │
│  │   │  (direct tool     │   │  Anthropic SDK — Claude API  │  │    │
│  │   │   execution)      │   │  • Sends tools in MCP format │  │    │
│  │   │                   │   │  • Claude decides tool+args  │  │    │
│  │   │  answer.py        │   │  • Agentic loop until done   │  │    │
│  │   │  (format result   │   │  • Returns natural language  │  │    │
│  │   │   as plain text)  │   └───────────────┬──────────────┘  │    │
│  │   └───────────┬───────┘                   │                 │    │
│  │               └──────────────┬────────────┘                 │    │
│  │                              │                              │    │
│  │   ┌───────────────────────────▼──────────────────────────┐  │    │
│  │   │                   tool_registry.py                   │  │    │
│  │   │                                                      │  │    │
│  │   │   list_products   │  show_product  │  low_stock      │  │    │
│  │   │   supplier_info   │  orders_between                  │  │    │
│  │   └───────────────────────────┬──────────────────────────┘  │    │
│  └───────────────────────────────┼─────────────────────────────┘    │
│                                  │                                  │
│  ┌───────────────────────────────▼─────────────────────────────┐    │
│  │                  Django ORM — inventory/models.py            │    │
│  │                                                             │    │
│  │     Product       Supplier       Order       OrderItem      │    │
│  └───────────────────────────────┬─────────────────────────────┘    │
│                                  │                                  │
│  ┌───────────────────────────────▼─────────────────────────────┐    │
│  │                    SQLite  (db.sqlite3)                      │    │
│  └──────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│              STANDALONE MCP SERVER  (inventory_mcp_server.py)       │
│                                                                     │
│  Runs as a separate stdio process — used by Claude Code / VS Code  │
│  MCP clients (NOT called by the Django backend)                    │
│                                                                     │
│   Tools exposed:  list_products  │  get_product  │  low_stock      │
│                   list_suppliers │  supplier_products               │
│                                                                     │
│   Database: inventory.db (SQLAlchemy — independent of Django ORM)  │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                     EXTERNAL SERVICE                                │
│                                                                     │
│              Anthropic Claude API  (claude-sonnet-4-x)             │
│              • Used by claude_agent.py when API key is set         │
│              • Tool-use / function calling over HTTPS              │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Component Breakdown

### 1. Frontend — React + TypeScript (Vite)

| File | Role |
|---|---|
| `LoginPage.tsx` | Login / Register form, session entry point |
| `AuthContext.tsx` | Global auth state (user, isAdmin, login/logout) |
| `App.tsx` | Main layout — nav, left panel, chat, manage tab |
| `LeftPanel.tsx` | Live inventory stats (product/supplier/order counts) |
| `ChatMessage.tsx` | Renders user and bot messages with role styling |
| `CrudPanel.tsx` | Admin-only table + modal forms for CRUD operations |
| `formatResponse.ts` | Converts JSON arrays → HTML tables, markdown → HTML |
| `api.ts` | Fetch wrapper for all backend calls |

**Port:** `localhost:5173` (Vite dev server)

---

### 2. Backend — Django 5

| Module | Role |
|---|---|
| `webui/views.py` | REST API — auth, chat dispatch, stats, CRUD endpoints |
| `webui/urls.py` | URL routing for all API paths |
| `core/agent.py` | Intent detection — rules-based or HuggingFace T5 |
| `core/claude_agent.py` | Claude API integration with MCP-style tool use loop |
| `core/tool_registry.py` | 5 inventory tools backed by Django ORM |
| `core/answer.py` | Formats tool results into readable text |
| `core/utils.py` | Date parsing, threshold extraction helpers |
| `inventory/models.py` | Django ORM models: Product, Supplier, Order, OrderItem |

**Port:** `localhost:8000`

---

### 3. Database — SQLite

**File:** `db.sqlite3` (Django ORM) / `inventory.db` (standalone MCP server)

```
Supplier ──< Product
Supplier ──< Order ──< OrderItem >── Product
```

| Table | Key Fields |
|---|---|
| `Product` | id, name, sku, quantity, price, supplier_id |
| `Supplier` | id, name, contact_email |
| `Order` | id, order_number, order_date, supplier_id |
| `OrderItem` | id, order_id, product_id, quantity, unit_price |

---

### 4. MCP Server — Standalone

**File:** `inventory_mcp_server.py`

Runs as a **stdio subprocess**, separate from Django. Used directly by:
- Claude Code CLI
- VS Code Copilot Chat (via `.vscode/mcp.json`)
- Any MCP-compatible client

Tools: `list_products`, `get_product`, `low_stock`, `list_suppliers`, `supplier_products`

---

### 5. External — Anthropic Claude API

- Called only when `ANTHROPIC_API_KEY` is set in `.env`
- `claude_agent.py` sends the user message + tool definitions
- Claude replies with a tool call → backend executes it → result sent back → Claude gives final answer
- Model: `claude-sonnet-4-x` (latest)

---

## Data Flow — Chat Request

```
User types: "show me products with low stock"
        │
        ▼
React (App.tsx) → POST /chat  { message: "..." }
        │
        ▼
Django view (webui/views.py)
        │
        ├─── No API key → agent.py (rules-based)
        │         │
        │         ▼
        │    Regex matches "low stock"
        │    → calls tool_registry.low_stock(threshold=10)
        │    → Django ORM query: Product.objects.filter(quantity__lt=10)
        │    → answer.py formats result as plain text
        │
        └─── API key present → claude_agent.py
                  │
                  ▼
             Sends to Claude API with tool definitions
             Claude responds: call low_stock(threshold=10)
                  │
                  ▼
             tool_registry.low_stock(threshold=10) executes
             Result returned to Claude
             Claude returns: "Here are 3 products with low stock..."
        │
        ▼
Django returns JSON: { "response": "..." }
        │
        ▼
React (formatResponse.ts) → renders as HTML table or markdown
        │
        ▼
ChatMessage.tsx displays to user
```

---

## Tech Stack Summary

| Layer | Technology |
|---|---|
| Frontend | React 19, TypeScript, Vite 7, Marked |
| Backend | Django 5, Python 3.11 |
| Database | SQLite (via Django ORM / SQLAlchemy) |
| AI Agent | Anthropic Claude API (claude-sonnet-4-x) |
| MCP Protocol | MCP SDK (stdio transport) |
| Optional NLP | HuggingFace Transformers (T5) |
| Auth | Django built-in session auth |
| Dev Tools | VS Code, Claude Code CLI |

---

## Deployment (Development)

```
Terminal 1:  cd frontend && npm run dev        → localhost:5173
Terminal 2:  python manage.py runserver        → localhost:8000
MCP Client:  inventory_mcp_server.py           → stdio (auto-started by VS Code/Claude)
```

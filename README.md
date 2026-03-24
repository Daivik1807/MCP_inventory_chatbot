
# MCP Inventory Chatbot (Django + simple agent)

A minimal, local-friendly demo of a project chat bot that answers inventory database questions via tool calls.
- **Backend:** Django
- **DB:** SQLite (auto-created)
- **"MCP-style" Tools:** Python functions registered in an internal registry per table (Products, Suppliers, Orders, OrderItems)
- **Model:** Optional Hugging Face `transformers` based helper (defaults to simple keyword/rule routing so it runs without big downloads)
- **Frontend:** Simple chat page using HTMX to send/receive messages on localhost

> This is a demo scaffold you can extend into a full MCP server integration later. For now, the agent executes tools locally after simple intent parsing.

## Features
- Inventory schema with sample data (Products, Suppliers, Orders, OrderItems).
- Chat prompt -> agent -> selected tool(s) -> DB via Django ORM -> formatted response.
- Example queries:
  - "list products"
  - "show product Widget A"
  - "low stock under 10"
  - "supplier Contoso"
  - "orders between 2025-01-01 and 2025-12-31"

## Quickstart

1) **Create venv & install deps**
```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

> Note: The app works fine **without** the transformers model. If you want LLM-assisted parsing, keep `transformers` installed. Large models aren't required; a small text2text model (e.g. flan-t5-small) is configured by default.

2) **Run migrations & load sample data**
```bash
python manage.py migrate
python manage.py loaddata inventory/fixtures/sample.json
```

(Alternatively you can run:)
```bash
python manage.py load_sample_data
```

3) **Start the server**
```bash
python manage.py runserver
```
Open http://127.0.0.1:8000/chat

## Hugging Face model (optional)
- By default, the agent routes using keyword & regex rules.
- To let the agent ask a small HF model for a structured action (tool + args), set:
```bash
export USE_NLP=1
```
The app will try to use a small `flan-t5-small` model (text2text). You can change this in `core/hf_model.py`.

## Project layout
```
mcp_inventory_chatbot/
├─ manage.py
├─ mcp_chatbot/
│  ├─ settings.py
│  ├─ urls.py
│  ├─ wsgi.py
│  ├─ asgi.py
├─ core/
│  ├─ agent.py
│  ├─ hf_model.py
│  ├─ tool_registry.py
│  ├─ utils.py
├─ inventory/
│  ├─ models.py
│  ├─ admin.py
│  ├─ fixtures/sample.json
│  ├─ management/commands/load_sample_data.py
│  ├─ migrations/ (created at migrate)
├─ webui/
│  ├─ views.py
│  ├─ urls.py
│  ├─ templates/chat.html
│  ├─ static/chat.css
│  ├─ static/chat.js
├─ requirements.txt
├─ FLOWCHART.md
└─ SCHEMA.md
```

## Security note
This demo intentionally limits queries to safe ORM calls and known tools. Avoid plugging in arbitrary SQL generation without strict safeguards.

## Extending to real MCP
- Replace `core/tool_registry.py` with a true MCP tool client that advertises tools per table.
- Change `core/agent.py` to format MCP-compliant tool calls from the model, execute them via MCP, and return results.
- Consider adding auth, pagination, streaming, and richer UI.

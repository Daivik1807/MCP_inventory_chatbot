
```mermaid
flowchart TD
    A[User enters prompt in /chat] --> B[Web view receives POST]
    B --> C[Agent decides intent via rules or HF model]
    C -->|Select tool + args| D[Tool Registry]
    D -->|Run Django ORM query| E[Inventory DB (SQLite)]
    E --> F[Results serialized]
    F --> G[Format response (table/text)]
    G --> H[Send response to chat UI]
    H -->|User follow-up| A
```

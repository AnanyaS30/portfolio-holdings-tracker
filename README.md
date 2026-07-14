# Portfolio Holdings Tracker

A small full-stack web app for tracking investment holdings: add positions,
see market value, gain/loss, and allocation by asset classvvia both a web dashboard and a REST API.

Built to demonstrate: **Python, Flask, SQL (via SQLAlchemy), REST API design.**

---

## How to run it

1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
2. Start the app:
   ```
   python app.py
   ```
3. Open your browser to: `http://127.0.0.1:5000`

The first run automatically creates `portfolio.db` (a SQLite database file)
in the project folder, no separate database setup needed.

---

## Project structure

```
portfolio_tracker/
├── app.py              # Flask app: routes, request handling, business logic
├── models.py            # SQLAlchemy model (Holding table) + calculated fields
├── templates/
│   └── index.html        # Dashboard UI (Jinja2 template)
├── static/
│   └── style.css          # Styling
├── requirements.txt
└── README.md
```

## What each file actually does

**`models.py`** — Defines the `Holding` database table (ticker, quantity,
buy price, current price, asset class) using SQLAlchemy, an ORM. It also
has calculated properties (`market_value`, `gain_loss`, `gain_loss_pct`)
that derive numbers from the raw stored data rather than storing them
redundantly — this is the same principle as not storing a computed column
in SQL when you can derive it in a query/view.

**`app.py`** — The Flask application. Two route styles on purpose:
- HTML routes (`/`, `/add`, `/delete/<id>`) render the dashboard a person uses.
- JSON routes (`/api/holdings`, `/api/summary`) return the same data as JSON,
  so another program (or a tool like Postman) could talk to this app without
  touching the HTML at all — this is the REST API layer.

**`templates/index.html`** — The dashboard: summary cards (total value,
cost, gain/loss), an allocation breakdown by asset class, a holdings table,
and a form to add new positions.

## REST API reference

| Method | Endpoint              | Description                    |
|--------|------------------------|--------------------------------|
| GET    | `/api/holdings`        | List all holdings (JSON)       |
| POST   | `/api/holdings`        | Add a holding (JSON body)      |
| DELETE | `/api/holdings/<id>`   | Delete a holding                |
| GET    | `/api/summary`         | Portfolio totals + allocation  |

Example POST body:
```json
{
  "ticker": "AAPL",
  "quantity": 10,
  "buy_price": 150,
  "current_price": 190,
  "asset_class": "Equity"
}
```


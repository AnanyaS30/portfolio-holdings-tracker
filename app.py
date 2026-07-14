"""
app.py
------
Main Flask application: Portfolio Holdings Tracker.

Two kinds of routes on purpose, to demonstrate both skills the JD asks for:
1. HTML routes (/, /add, /delete/<id>)   -> serve the web dashboard a person uses
2. JSON REST API routes (/api/...)        -> the same data, machine-readable,
                                              the way a real backend service
                                              would expose it to other systems

Run with:  python app.py
Then open: http://127.0.0.1:5000
"""

from flask import Flask, render_template, request, redirect, url_for, jsonify
from models import db, Holding
from collections import defaultdict
import os

app = Flask(__name__)

# --- Database config ---
basedir = os.path.abspath(os.path.dirname(__file__))
app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{os.path.join(basedir, 'portfolio.db')}"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

with app.app_context():
    db.create_all()  # creates portfolio.db and the Holding table if they don't exist

    # Seed sample data if the table is empty. This matters for free-tier hosting
    # (e.g. Render's free plan), where the disk is ephemeral and resets on
    # restart/redeploy — without this, a recruiter could land on an empty dashboard.
    if Holding.query.count() == 0:
        sample_holdings = [
            Holding(ticker="AAPL", quantity=15, buy_price=165.00, current_price=195.50, asset_class="Equity"),
            Holding(ticker="MSFT", quantity=8, buy_price=310.00, current_price=340.25, asset_class="Equity"),
            Holding(ticker="TCS", quantity=20, buy_price=3400.00, current_price=3250.00, asset_class="Equity"),
            Holding(ticker="GOVT-BOND", quantity=50, buy_price=100.00, current_price=101.50, asset_class="Bond"),
            Holding(ticker="GOLD-ETF", quantity=40, buy_price=55.00, current_price=62.00, asset_class="Alternative"),
            Holding(ticker="CASH-SWEEP", quantity=5000, buy_price=1.00, current_price=1.00, asset_class="Cash"),
        ]
        db.session.bulk_save_objects(sample_holdings)
        db.session.commit()


# ---------- Helper: compute portfolio-level summary ----------
def build_summary(holdings):
    total_value = sum(h.market_value for h in holdings)
    total_cost = sum(h.cost_basis for h in holdings)
    total_gain = round(total_value - total_cost, 2)
    total_gain_pct = round((total_gain / total_cost) * 100, 2) if total_cost else 0

    # Allocation by asset class, e.g. {"Equity": 65.0, "Bond": 35.0}
    by_class = defaultdict(float)
    for h in holdings:
        by_class[h.asset_class] += h.market_value
    allocation = {
        k: round((v / total_value) * 100, 2) if total_value else 0
        for k, v in by_class.items()
    }

    return {
        "total_value": round(total_value, 2),
        "total_cost": round(total_cost, 2),
        "total_gain": total_gain,
        "total_gain_pct": total_gain_pct,
        "allocation": allocation,
    }


# ---------- HTML routes (the dashboard a person sees) ----------
@app.route("/")
def index():
    holdings = Holding.query.all()
    summary = build_summary(holdings)
    return render_template("index.html", holdings=holdings, summary=summary)


@app.route("/add", methods=["POST"])
def add_holding():
    holding = Holding(
        ticker=request.form["ticker"].upper().strip(),
        quantity=float(request.form["quantity"]),
        buy_price=float(request.form["buy_price"]),
        current_price=float(request.form["current_price"]),
        asset_class=request.form["asset_class"],
    )
    db.session.add(holding)
    db.session.commit()
    return redirect(url_for("index"))


@app.route("/delete/<int:holding_id>", methods=["POST"])
def delete_holding(holding_id):
    holding = Holding.query.get_or_404(holding_id)
    db.session.delete(holding)
    db.session.commit()
    return redirect(url_for("index"))


# ---------- JSON REST API routes ----------
# These let another program (or Postman, like on your Hotel Booking project)
# talk to this app without touching the HTML at all.

@app.route("/api/holdings", methods=["GET"])
def api_get_holdings():
    holdings = Holding.query.all()
    return jsonify([h.to_dict() for h in holdings])


@app.route("/api/holdings", methods=["POST"])
def api_add_holding():
    data = request.get_json()
    required = ["ticker", "quantity", "buy_price", "current_price"]
    if not data or not all(field in data for field in required):
        return jsonify({"error": f"Missing fields, required: {required}"}), 400

    holding = Holding(
        ticker=data["ticker"].upper().strip(),
        quantity=float(data["quantity"]),
        buy_price=float(data["buy_price"]),
        current_price=float(data["current_price"]),
        asset_class=data.get("asset_class", "Equity"),
    )
    db.session.add(holding)
    db.session.commit()
    return jsonify(holding.to_dict()), 201


@app.route("/api/holdings/<int:holding_id>", methods=["DELETE"])
def api_delete_holding(holding_id):
    holding = Holding.query.get_or_404(holding_id)
    db.session.delete(holding)
    db.session.commit()
    return jsonify({"deleted": holding_id})


@app.route("/api/summary", methods=["GET"])
def api_summary():
    holdings = Holding.query.all()
    return jsonify(build_summary(holdings))


if __name__ == "__main__":
    app.run(debug=True)

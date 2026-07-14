"""
models.py
---------
Defines the database schema using SQLAlchemy (an ORM — Object Relational Mapper).
An ORM lets us work with Python classes instead of writing raw SQL for every
CRUD operation, while still ultimately reading/writing to a real SQL database
(SQLite here, but the same code works with SQL Server/Postgres with a config change).
"""

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Holding(db.Model):
    """
    Represents a single position in the portfolio.
    Example row: ticker='AAPL', quantity=10, buy_price=150.00,
                 current_price=190.00, asset_class='Equity'
    """
    id = db.Column(db.Integer, primary_key=True)
    ticker = db.Column(db.String(10), nullable=False)
    quantity = db.Column(db.Float, nullable=False)
    buy_price = db.Column(db.Float, nullable=False)
    current_price = db.Column(db.Float, nullable=False)
    asset_class = db.Column(db.String(30), nullable=False, default="Equity")

    # --- Derived values (not stored, computed on the fly) ---
    @property
    def market_value(self):
        """Current value of this holding = quantity * current price."""
        return round(self.quantity * self.current_price, 2)

    @property
    def cost_basis(self):
        """What you originally paid for this holding."""
        return round(self.quantity * self.buy_price, 2)

    @property
    def gain_loss(self):
        """Absolute profit/loss on this holding."""
        return round(self.market_value - self.cost_basis, 2)

    @property
    def gain_loss_pct(self):
        """Percentage return on this holding."""
        if self.cost_basis == 0:
            return 0
        return round((self.gain_loss / self.cost_basis) * 100, 2)

    def to_dict(self):
        """Serialize this row to a plain dict — used by the JSON API endpoints."""
        return {
            "id": self.id,
            "ticker": self.ticker,
            "quantity": self.quantity,
            "buy_price": self.buy_price,
            "current_price": self.current_price,
            "asset_class": self.asset_class,
            "market_value": self.market_value,
            "cost_basis": self.cost_basis,
            "gain_loss": self.gain_loss,
            "gain_loss_pct": self.gain_loss_pct,
        }

"""Base Transaction module for PETBMS."""

from datetime import datetime
from exceptions import InvalidTransactionError


class Transaction:
    """Base class representing a financial transaction."""

    def __init__(self, transaction_id: str, amount: float, date: str, description: str, tx_type: str = "GENERIC"):
        """Initialize common transaction attributes with validation."""
        self.transaction_id = transaction_id.strip()
        self.tx_type = tx_type.strip().upper()
        self.set_amount(amount)
        self.set_date(date)
        self.description = description.strip() if description else "No description"

    def set_amount(self, amount: float) -> None:
        """Validate and set transaction amount."""
        if isinstance(amount, bool) or not isinstance(amount, (int, float)):
            raise TypeError("Transaction amount must be a numeric value.")
        if amount <= 0:
            raise InvalidTransactionError("Transaction amount must be greater than zero.")
        self.amount = round(float(amount), 2)

    def set_date(self, date_str: str) -> None:
        """Validate YYYY-MM-DD date string and set transaction date."""
        if not isinstance(date_str, str):
            raise TypeError("Date must be provided as a YYYY-MM-DD string.")
        try:
            datetime.strptime(date_str.strip(), "%Y-%m-%d")
        except ValueError as exc:
            raise InvalidTransactionError("Invalid date format. Expected YYYY-MM-DD.") from exc
        self.date = date_str.strip()

    def get_month_year(self) -> tuple:
        """Return (year, month) integers extracted from transaction date."""
        dt = datetime.strptime(self.date, "%Y-%m-%d")
        return dt.year, dt.month

    def display(self, currency: str = "Rs.") -> str:
        """Return formatted string representation of the transaction."""
        return (
            f"[{self.transaction_id}] {self.date} | {self.tx_type:<7} | "
            f"{currency} {self.amount:>10,.2f} | {self.description}"
        )

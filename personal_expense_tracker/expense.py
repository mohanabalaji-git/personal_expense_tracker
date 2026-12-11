"""Expense management module for PETBMS."""

from transaction import Transaction
from exceptions import InvalidTransactionError


class Expense(Transaction):
    """Represents an expense transaction inheriting from Transaction."""

    # Tuple maintaining fixed default expense categories (Module 2 requirement)
    FIXED_CATEGORIES = (
        "Food",
        "Transport",
        "Utilities",
        "Rent",
        "Entertainment",
        "Healthcare",
        "Shopping",
        "Education",
        "Other",
    )

    def __init__(self, transaction_id: str, amount: float, date: str, category: str, description: str = ""):
        """Initialize an Expense record."""
        super().__init__(transaction_id, amount, date, description, tx_type="EXPENSE")
        if not category or not category.strip():
            raise InvalidTransactionError("Expense category cannot be empty.")
        self.category = category.strip().title()

    def display(self, currency: str = "Rs.") -> str:
        """Return formatted string for an expense record."""
        return (
            f"[{self.transaction_id}] {self.date} | EXPENSE | Category: {self.category:<13} | "
            f"{currency} {self.amount:>10,.2f} | {self.description}"
        )

    def to_record(self) -> str:
        """Serialize expense record to pipe-delimited string."""
        safe_desc = self.description.replace("|", "/")
        return f"{self.transaction_id}|{self.amount:.2f}|{self.date}|{self.category}|{safe_desc}"

    @classmethod
    def from_record(cls, line: str) -> "Expense":
        """Deserialize pipe-delimited string into an Expense object."""
        parts = line.strip().split("|")
        if len(parts) < 5:
            raise ValueError("Corrupted expense record.")
        return cls(
            transaction_id=parts[0],
            amount=float(parts[1]),
            date=parts[2],
            category=parts[3],
            description=parts[4],
        )

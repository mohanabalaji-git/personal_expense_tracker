"""Income management module for PETBMS."""

from transaction import Transaction
from exceptions import InvalidTransactionError


class Income(Transaction):
    """Represents an income transaction inheriting from Transaction."""

    DEFAULT_SOURCES = ("Salary", "Freelance", "Business", "Investment", "Gift", "Other")

    def __init__(self, transaction_id: str, amount: float, date: str, source: str, description: str = ""):
        """Initialize an Income record."""
        super().__init__(transaction_id, amount, date, description, tx_type="INCOME")
        if not source or not source.strip():
            raise InvalidTransactionError("Income source cannot be empty.")
        self.source = source.strip().title()

    def display(self, currency: str = "Rs.") -> str:
        """Return formatted string for an income record."""
        return (
            f"[{self.transaction_id}] {self.date} | INCOME  | Source: {self.source:<12} | "
            f"{currency} {self.amount:>10,.2f} | {self.description}"
        )

    def to_record(self) -> str:
        """Serialize income record to pipe-delimited string."""
        safe_desc = self.description.replace("|", "/")
        return f"{self.transaction_id}|{self.amount:.2f}|{self.date}|{self.source}|{safe_desc}"

    @classmethod
    def from_record(cls, line: str) -> "Income":
        """Deserialize pipe-delimited string into an Income object."""
        parts = line.strip().split("|")
        if len(parts) < 5:
            raise ValueError("Corrupted income record.")
        return cls(
            transaction_id=parts[0],
            amount=float(parts[1]),
            date=parts[2],
            source=parts[3],
            description=parts[4],
        )

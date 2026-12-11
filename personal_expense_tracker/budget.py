"""Budget management module for PETBMS."""

from datetime import datetime
from exceptions import InvalidBudgetError


class Budget:
    """Manages monthly budget limits, utilization calculations, and alerts."""

    def __init__(self, monthly_limit: float = 0.0, month: int = None, year: int = None):
        """Initialize a monthly Budget instance."""
        now = datetime.now()
        self.month = month if month is not None else now.month
        self.year = year if year is not None else now.year
        self.monthly_limit = 0.0
        if monthly_limit > 0:
            self.set_budget(monthly_limit, self.month, self.year)

    def set_budget(self, amount: float, month: int = None, year: int = None) -> None:
        """Set or update the monthly budget with validation."""
        if isinstance(amount, bool) or not isinstance(amount, (int, float)):
            raise TypeError("Budget amount must be numeric.")
        if amount <= 0:
            raise InvalidBudgetError("Monthly budget must be greater than zero.")
        if month is not None:
            if not (1 <= int(month) <= 12):
                raise InvalidBudgetError("Month must be between 1 and 12.")
            self.month = int(month)
        if year is not None:
            if int(year) < 2000 or int(year) > 2100:
                raise InvalidBudgetError("Year must be between 2000 and 2100.")
            self.year = int(year)
        self.monthly_limit = round(float(amount), 2)

    def calculate_remaining(self, total_expenses: float) -> float:
        """Calculate remaining monthly budget using subtraction."""
        return round(self.monthly_limit - total_expenses, 2)

    def calculate_utilization(self, total_expenses: float) -> float:
        """Calculate budget utilization percentage using multiplication and division."""
        if self.monthly_limit == 0:
            raise ZeroDivisionError("Monthly budget is not set (zero), cannot compute utilization.")
        return round((total_expenses / self.monthly_limit) * 100, 2)

    def get_budget_status(self, total_expenses: float, currency: str = "Rs.") -> dict:
        """Evaluate budget status, warning (>=80%), and exceeded alert (>100%)."""
        if self.monthly_limit <= 0:
            return {
                "is_set": False,
                "limit": 0.0,
                "spent": total_expenses,
                "remaining": 0.0,
                "utilization": 0.0,
                "within_budget": True,
                "status_message": "No monthly budget has been set yet.",
            }

        remaining = self.calculate_remaining(total_expenses)
        utilization = self.calculate_utilization(total_expenses)
        # Ternary operator demonstration (Module 2)
        within_budget = True if total_expenses <= self.monthly_limit else False

        if total_expenses > self.monthly_limit:
            status_msg = (
                f"ALERT – Budget exceeded by {currency} {abs(remaining):,.2f} "
                f"({utilization:.1f}% used)!"
            )
        elif utilization >= 80.0:
            status_msg = f"Warning – You have used {utilization:.1f}% of your monthly budget."
        else:
            status_msg = f"Healthy – You are within your monthly budget ({utilization:.1f}% used)."

        return {
            "is_set": True,
            "month": self.month,
            "year": self.year,
            "limit": self.monthly_limit,
            "spent": total_expenses,
            "remaining": remaining,
            "utilization": utilization,
            "within_budget": within_budget,
            "status_message": status_msg,
        }

    def to_record(self) -> str:
        """Serialize budget state to pipe-delimited string."""
        return f"{self.year}|{self.month}|{self.monthly_limit:.2f}"

    @classmethod
    def from_record(cls, line: str) -> "Budget":
        """Deserialize pipe-delimited string into a Budget object."""
        parts = line.strip().split("|")
        if len(parts) < 3:
            raise ValueError("Corrupted budget record.")
        year = int(parts[0])
        month = int(parts[1])
        limit = float(parts[2])
        budget = cls(monthly_limit=0.0, month=month, year=year)
        if limit > 0:
            budget.set_budget(limit, month, year)
        return budget

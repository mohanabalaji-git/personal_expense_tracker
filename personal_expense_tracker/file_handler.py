"""File persistence module for PETBMS using safe context managers."""

import os
from user import User
from income import Income
from expense import Expense
from budget import Budget


class FileHandler:
    """Handles reading, writing, and appending records to text files."""

    def __init__(self, data_dir: str = "data"):
        """Ensure data directory and required data files exist."""
        self.data_dir = data_dir
        os.makedirs(self.data_dir, exist_ok=True)
        self.users_file = os.path.join(self.data_dir, "users.txt")
        self.income_file = os.path.join(self.data_dir, "income.txt")
        self.expenses_file = os.path.join(self.data_dir, "expenses.txt")
        self.budget_file = os.path.join(self.data_dir, "budget.txt")
        self.reports_file = os.path.join(self.data_dir, "reports.txt")
        self._initialize_files()

    def _initialize_files(self) -> None:
        """Create empty text files if they do not exist using 'a' mode."""
        for filepath in (
            self.users_file,
            self.income_file,
            self.expenses_file,
            self.budget_file,
            self.reports_file,
        ):
            if not os.path.exists(filepath):
                with open(filepath, "a", encoding="utf-8"):
                    pass

    # --- User Persistence ---
    def save_user(self, user: User) -> None:
        """Overwrite users.txt with current user profile ('w' mode)."""
        try:
            with open(self.users_file, "w", encoding="utf-8") as f:
                f.write(user.to_record() + "\n")
        except OSError as exc:
            print(f"[File Error] Could not save user profile: {exc}")

    def load_user(self):
        """Load user profile from users.txt ('r' mode)."""
        try:
            with open(self.users_file, "r", encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        return User.from_record(line)
        except FileNotFoundError:
            return None
        except (OSError, ValueError) as exc:
            print(f"[File Warning] Could not read user profile: {exc}")
        return None

    # --- Income Persistence ---
    def append_income(self, income: Income) -> None:
        """Append a single income record without overwriting ('a' mode)."""
        try:
            with open(self.income_file, "a", encoding="utf-8") as f:
                f.write(income.to_record() + "\n")
        except OSError as exc:
            print(f"[File Error] Could not append income record: {exc}")

    def overwrite_incomes(self, incomes: list) -> None:
        """Rewrite all income records after update or deletion ('w' mode)."""
        try:
            with open(self.income_file, "w", encoding="utf-8") as f:
                for inc in incomes:
                    f.write(inc.to_record() + "\n")
        except OSError as exc:
            print(f"[File Error] Could not update income file: {exc}")

    def load_incomes(self) -> list:
        """Read all saved income records from income.txt ('r' mode)."""
        records = []
        try:
            with open(self.income_file, "r", encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        try:
                            records.append(Income.from_record(line))
                        except Exception as parse_err:
                            print(f"[Data Warning] Skipped malformed income line: {parse_err}")
        except FileNotFoundError:
            pass
        except OSError as exc:
            print(f"[File Error] Could not read income records: {exc}")
        return records

    # --- Expense Persistence ---
    def append_expense(self, expense: Expense) -> None:
        """Append a single expense record without overwriting ('a' mode)."""
        try:
            with open(self.expenses_file, "a", encoding="utf-8") as f:
                f.write(expense.to_record() + "\n")
        except OSError as exc:
            print(f"[File Error] Could not append expense record: {exc}")

    def overwrite_expenses(self, expenses: list) -> None:
        """Rewrite all expense records after update or deletion ('w' mode)."""
        try:
            with open(self.expenses_file, "w", encoding="utf-8") as f:
                for exp in expenses:
                    f.write(exp.to_record() + "\n")
        except OSError as exc:
            print(f"[File Error] Could not update expenses file: {exc}")

    def load_expenses(self) -> list:
        """Read all saved expense records from expenses.txt ('r' mode)."""
        records = []
        try:
            with open(self.expenses_file, "r", encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        try:
                            records.append(Expense.from_record(line))
                        except Exception as parse_err:
                            print(f"[Data Warning] Skipped malformed expense line: {parse_err}")
        except FileNotFoundError:
            pass
        except OSError as exc:
            print(f"[File Error] Could not read expense records: {exc}")
        return records

    # --- Budget Persistence ---
    def save_budget(self, budget: Budget) -> None:
        """Save monthly budget configuration ('r+' or 'w' mode)."""
        try:
            with open(self.budget_file, "r+", encoding="utf-8") as f:
                f.seek(0)
                f.write(budget.to_record() + "\n")
                f.truncate()
        except FileNotFoundError:
            with open(self.budget_file, "w", encoding="utf-8") as f:
                f.write(budget.to_record() + "\n")
        except OSError as exc:
            print(f"[File Error] Could not save budget: {exc}")

    def load_budget(self) -> Budget:
        """Load saved monthly budget from budget.txt."""
        try:
            with open(self.budget_file, "r", encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        return Budget.from_record(line)
        except FileNotFoundError:
            pass
        except (OSError, ValueError) as exc:
            print(f"[File Warning] Could not read budget file: {exc}")
        return Budget()

    # --- Reports Persistence ---
    def append_report(self, report_text: str) -> None:
        """Append generated financial report to reports.txt ('a' mode)."""
        try:
            with open(self.reports_file, "a", encoding="utf-8") as f:
                f.write(report_text + "\n" + "=" * 60 + "\n\n")
        except OSError as exc:
            print(f"[File Error] Could not save report: {exc}")

"""Core ExpenseTracker coordinator class for PETBMS."""

from datetime import datetime
from user import User
from income import Income
from expense import Expense
from budget import Budget
from reports import ReportGenerator
from file_handler import FileHandler
from exceptions import TransactionNotFoundError, InvalidTransactionError


class ExpenseTracker:
    """Coordinates users, transactions, budgets, reports, and file persistence."""

    def __init__(self, data_dir: str = "data"):
        """Initialize ExpenseTracker and load previously saved records from disk."""
        self.file_handler = FileHandler(data_dir=data_dir)
        self.user = self.file_handler.load_user()
        self.incomes = self.file_handler.load_incomes()
        self.expenses = self.file_handler.load_expenses()
        self.budget = self.file_handler.load_budget()
        # Maintain a set of unique expense categories in use (Module 2)
        self.active_categories = set(Expense.FIXED_CATEGORIES)
        for exp in self.expenses:
            self.active_categories.add(exp.category)

        currency = self.user.currency if self.user is not None else "Rs."
        self.report_generator = ReportGenerator(currency=currency)

    def get_currency(self) -> str:
        """Return active user currency or default 'Rs.'."""
        return self.user.currency if self.user is not None else "Rs."

    # --- User Management ---
    def create_or_update_user(self, name: str, email: str, currency: str = "Rs.") -> User:
        """Create a new user profile or update existing user details."""
        if self.user is None:
            user_id = f"USR-{datetime.now().strftime('%Y%m%d%H%M%S')}"
            self.user = User(user_id=user_id, name=name, email=email, currency=currency)
        else:
            self.user.update_profile(name=name, email=email, currency=currency)
        self.report_generator.currency = self.user.currency
        self.file_handler.save_user(self.user)
        return self.user

    # --- ID Generation ---
    def _generate_transaction_id(self, prefix: str) -> str:
        """Generate a unique sequential Transaction ID (e.g., INC-1001, EXP-1001)."""
        existing_records = self.incomes if prefix == "INC" else self.expenses
        max_num = 1000
        for rec in existing_records:
            parts = rec.transaction_id.split("-")
            if len(parts) == 2 and parts[1].isdigit():
                max_num = max(max_num, int(parts[1]))
        return f"{prefix}-{max_num + 1}"

    # --- Add Transactions ---
    def add_income(self, amount: float, date: str, source: str, description: str = "") -> Income:
        """Create, store, and persist a new Income record."""
        tx_id = self._generate_transaction_id("INC")
        income = Income(transaction_id=tx_id, amount=amount, date=date, source=source, description=description)
        self.incomes.append(income)
        self.file_handler.append_income(income)
        return income

    def add_expense(self, amount: float, date: str, category: str, description: str = "") -> Expense:
        """Create, store, and persist a new Expense record."""
        tx_id = self._generate_transaction_id("EXP")
        expense = Expense(transaction_id=tx_id, amount=amount, date=date, category=category, description=description)
        self.expenses.append(expense)
        self.active_categories.add(expense.category)
        self.file_handler.append_expense(expense)
        return expense

    # --- Search, Filter, Update, Delete ---
    def search_transaction_by_id(self, tx_id: str):
        """Search both income and expense lists by Transaction ID using break."""
        target_id = tx_id.strip().upper()
        found_record = None
        all_records = self.incomes + self.expenses
        for record in all_records:
            if record.transaction_id.upper() == target_id:
                found_record = record
                break
        if found_record is None:
            raise TransactionNotFoundError(f"Transaction ID '{tx_id}' not found.")
        return found_record

    def filter_transactions(self, tx_type: str = None, category: str = None, date: str = None) -> list:
        """Filter transactions by type, category, or date using continue."""
        results = []
        all_records = self.incomes + self.expenses
        for record in all_records:
            if tx_type and record.tx_type != tx_type.strip().upper():
                continue
            if category:
                rec_cat = getattr(record, "category", getattr(record, "source", ""))
                if rec_cat.lower() != category.strip().lower():
                    continue
            if date and record.date != date.strip():
                continue
            results.append(record)
        return results

    def update_transaction(
        self,
        tx_id: str,
        new_amount: float = None,
        new_date: str = None,
        new_label: str = None,
        new_description: str = None,
    ):
        """Update an existing Income or Expense record and save changes to disk."""
        record = self.search_transaction_by_id(tx_id)
        if new_amount is not None:
            record.set_amount(new_amount)
        if new_date is not None and new_date.strip():
            record.set_date(new_date)
        if new_label is not None and new_label.strip():
            if isinstance(record, Income):
                record.source = new_label.strip().title()
            elif isinstance(record, Expense):
                record.category = new_label.strip().title()
                self.active_categories.add(record.category)
        if new_description is not None and new_description.strip():
            record.description = new_description.strip()

        if isinstance(record, Income):
            self.file_handler.overwrite_incomes(self.incomes)
        else:
            self.file_handler.overwrite_expenses(self.expenses)
        return record

    def delete_transaction(self, tx_id: str):
        """Delete a transaction by ID and persist updated records."""
        target_id = tx_id.strip().upper()
        for idx in range(len(self.incomes)):
            if self.incomes[idx].transaction_id.upper() == target_id:
                removed = self.incomes.pop(idx)
                self.file_handler.overwrite_incomes(self.incomes)
                return removed

        for idx in range(len(self.expenses)):
            if self.expenses[idx].transaction_id.upper() == target_id:
                removed = self.expenses.pop(idx)
                self.file_handler.overwrite_expenses(self.expenses)
                return removed

        raise TransactionNotFoundError(f"Transaction ID '{tx_id}' not found.")

    # --- Calculations ---
    def calculate_total_income(self, month: int = None, year: int = None) -> float:
        """Calculate total income overall or for a specific month and year."""
        total = 0.0
        for inc in self.incomes:
            if month is not None and year is not None:
                rec_y, rec_m = inc.get_month_year()
                if rec_y != year or rec_m != month:
                    continue
            total += inc.amount
        return round(total, 2)

    def calculate_total_expenses(self, month: int = None, year: int = None) -> float:
        """Calculate total expenses overall or for a specific month and year."""
        total = 0.0
        for exp in self.expenses:
            if month is not None and year is not None:
                rec_y, rec_m = exp.get_month_year()
                if rec_y != year or rec_m != month:
                    continue
            total += exp.amount
        return round(total, 2)

    def calculate_available_balance(self, month: int = None, year: int = None) -> float:
        """Calculate available balance (Total Income - Total Expenses)."""
        income_sum = self.calculate_total_income(month=month, year=year)
        expense_sum = self.calculate_total_expenses(month=month, year=year)
        return round(income_sum - expense_sum, 2)

    # --- Budget & Reports ---
    def set_monthly_budget(self, amount: float, month: int = None, year: int = None) -> Budget:
        """Set or update the monthly budget and persist it."""
        self.budget.set_budget(amount=amount, month=month, year=year)
        self.file_handler.save_budget(self.budget)
        return self.budget

    def get_budget_status(self) -> dict:
        """Evaluate budget status for the budget's configured month and year."""
        monthly_exp = self.calculate_total_expenses(month=self.budget.month, year=self.budget.year)
        return self.budget.get_budget_status(monthly_exp, currency=self.get_currency())

    def get_category_summary(self, month: int = None, year: int = None) -> dict:
        """Return category-wise expense totals."""
        filtered = []
        for exp in self.expenses:
            if month is not None and year is not None:
                rec_y, rec_m = exp.get_month_year()
                if rec_y != year or rec_m != month:
                    continue
            filtered.append(exp)
        return self.report_generator.generate_category_summary(filtered)

    def generate_and_save_monthly_report(self, month: int, year: int) -> str:
        """Generate monthly report for selected month/year and save to reports.txt."""
        report_text = self.report_generator.generate_monthly_report(
            user=self.user,
            incomes=self.incomes,
            expenses=self.expenses,
            budget=self.budget,
            month=month,
            year=year,
        )
        self.file_handler.append_report(report_text)
        return report_text

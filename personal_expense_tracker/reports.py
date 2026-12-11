"""Financial reporting and summary generation module for PETBMS."""

from datetime import datetime


class ReportGenerator:
    """Generates category-wise summaries and monthly financial reports."""

    def __init__(self, currency: str = "Rs."):
        """Initialize ReportGenerator with currency symbol."""
        self.currency = currency

    def generate_category_summary(self, expenses: list) -> dict:
        """Calculate category-wise expense totals using a dictionary."""
        category_totals = {}
        for exp in expenses:
            cat = exp.category
            if cat in category_totals:
                category_totals[cat] += exp.amount
            else:
                category_totals[cat] = exp.amount
        return {k: round(v, 2) for k, v in category_totals.items()}

    def get_highest_and_lowest_expense(self, expenses: list) -> tuple:
        """Return (highest_expense, lowest_expense) objects or (None, None) if empty."""
        if not expenses:
            return None, None
        highest = max(expenses, key=lambda e: e.amount)
        lowest = min(expenses, key=lambda e: e.amount)
        return highest, lowest

    def get_top_spending_category(self, category_totals: dict) -> tuple:
        """Return (category_name, total_amount) for the highest spending category."""
        if not category_totals:
            return None, 0.0
        top_cat = max(category_totals, key=category_totals.get)
        return top_cat, category_totals[top_cat]

    def generate_monthly_report(
        self,
        user,
        incomes: list,
        expenses: list,
        budget,
        month: int,
        year: int,
    ) -> str:
        """Compile a detailed monthly financial report for the given month and year."""
        # Nested helper function demonstrating closure / nested function (Module 3)
        def filter_by_month_year(records: list) -> list:
            matched = []
            for rec in records:
                rec_year, rec_month = rec.get_month_year()
                if rec_year == year and rec_month == month:
                    matched.append(rec)
            return matched

        monthly_incomes = filter_by_month_year(incomes)
        monthly_expenses = filter_by_month_year(expenses)

        total_income = round(sum(i.amount for i in monthly_incomes), 2)
        total_expenses = round(sum(e.amount for e in monthly_expenses), 2)
        available_balance = round(total_income - total_expenses, 2)

        category_totals = self.generate_category_summary(monthly_expenses)
        highest_exp, lowest_exp = self.get_highest_and_lowest_expense(monthly_expenses)
        top_cat, top_cat_amt = self.get_top_spending_category(category_totals)

        user_name = user.name if user is not None else "Guest User"
        month_name = datetime(year, month, 1).strftime("%B %Y")
        generated_on = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        lines = [
            "============================================================",
            f"        MONTHLY FINANCIAL REPORT - {month_name.upper()}",
            "============================================================",
            f"User               : {user_name}",
            f"Generated On       : {generated_on}",
            "------------------------------------------------------------",
            f"Total Income       : {self.currency} {total_income:,.2f} ({len(monthly_incomes)} record(s))",
            f"Total Expenses     : {self.currency} {total_expenses:,.2f} ({len(monthly_expenses)} record(s))",
            f"Available Balance  : {self.currency} {available_balance:,.2f}",
        ]

        if budget is not None and budget.monthly_limit > 0 and budget.month == month and budget.year == year:
            status = budget.get_budget_status(total_expenses, self.currency)
            lines.extend([
                f"Monthly Budget     : {self.currency} {status['limit']:,.2f}",
                f"Remaining Budget   : {self.currency} {status['remaining']:,.2f}",
                f"Budget Utilization : {status['utilization']:.2f}%",
                f"Budget Status      : {status['status_message']}",
            ])
        elif budget is not None and budget.monthly_limit > 0:
            # Show comparison against active budget even if month differs
            status = budget.get_budget_status(total_expenses, self.currency)
            lines.extend([
                f"Active Budget Ref  : {self.currency} {status['limit']:,.2f} (Set for {budget.month:02d}/{budget.year})",
                f"Remaining Budget   : {self.currency} {status['remaining']:,.2f}",
                f"Budget Utilization : {status['utilization']:.2f}%",
                f"Budget Status      : {status['status_message']}",
            ])
        else:
            lines.append("Monthly Budget     : Not Configured")

        lines.append("------------------------------------------------------------")
        lines.append("Category-Wise Expense Breakdown:")
        if not category_totals:
            lines.append("  No expense transactions recorded for this period.")
        else:
            for cat, amt in sorted(category_totals.items(), key=lambda x: x[1], reverse=True):
                pct = (amt / total_expenses * 100) if total_expenses > 0 else 0.0
                lines.append(f"  - {cat:<15}: {self.currency} {amt:>10,.2f} ({pct:.1f}%)")

        lines.append("------------------------------------------------------------")
        if highest_exp is not None and lowest_exp is not None:
            lines.append(
                f"Highest Expense    : {self.currency} {highest_exp.amount:,.2f} "
                f"({highest_exp.category} - {highest_exp.description} on {highest_exp.date})"
            )
            lines.append(
                f"Lowest Expense     : {self.currency} {lowest_exp.amount:,.2f} "
                f"({lowest_exp.category} - {lowest_exp.description} on {lowest_exp.date})"
            )
            lines.append(f"Top Category       : {top_cat} ({self.currency} {top_cat_amt:,.2f})")
        else:
            lines.append("Highest/Lowest Exp : N/A (No expenses available)")

        lines.append("============================================================")
        return "\n".join(lines)

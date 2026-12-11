"""Main console entry point for Personal Expense Tracker & Budget Management System (PETBMS)."""

from datetime import datetime
from expense_tracker import ExpenseTracker
from expense import Expense
from income import Income
from exceptions import (
    InvalidTransactionError,
    InvalidBudgetError,
    TransactionNotFoundError,
)

# Global application constant demonstrating global variable scope (Module 3)
APP_TITLE = "PERSONAL EXPENSE TRACKER & BUDGET SYSTEM"


def display_menu() -> None:
    """Display the main interactive console menu."""
    print("\n================================================")
    print(f"       {APP_TITLE}")
    print("================================================\n")
    print("1. Create User Profile")
    print("2. View User Profile")
    print("3. Add Income")
    print("4. Add Expense")
    print("5. View All Income Records")
    print("6. View All Expense Records")
    print("7. View All Transactions")
    print("8. Search Transaction")
    print("9. Update Transaction")
    print("10. Delete Transaction")
    print("11. Set Monthly Budget")
    print("12. View Budget Status")
    print("13. View Financial Summary")
    print("14. Generate Monthly Report")
    print("15. Exit")


def prompt_date(prompt_text: str = "Enter Date (YYYY-MM-DD, press Enter for today): ") -> str:
    """Prompt user for a date string, defaulting to today's date if left blank."""
    raw = input(prompt_text).strip()
    if not raw:
        return datetime.now().strftime("%Y-%m-%d")
    return raw


def prompt_month_year() -> tuple:
    """Prompt user for valid month (1-12) and year (2000-2100)."""
    now = datetime.now()
    m_raw = input(f"Enter Month (1-12, press Enter for {now.month}): ").strip()
    y_raw = input(f"Enter Year (e.g., {now.year}, press Enter for {now.year}): ").strip()
    month = int(m_raw) if m_raw else now.month
    year = int(y_raw) if y_raw else now.year
    if not (1 <= month <= 12):
        raise ValueError("Month must be between 1 and 12.")
    if not (2000 <= year <= 2100):
        raise ValueError("Year must be between 2000 and 2100.")
    return month, year


def handle_create_user(tracker: ExpenseTracker) -> None:
    """Handle menu option 1: Create or update user profile."""
    print("\n--- Create / Update User Profile ---")
    name = input("Enter Full Name: ").strip()
    email = input("Enter Email Address: ").strip()
    currency = input("Enter Currency Symbol (default Rs.): ").strip() or "Rs."
    user = tracker.create_or_update_user(name=name, email=email, currency=currency)
    print("User profile saved successfully!")
    print(user.display_profile())


def handle_view_user(tracker: ExpenseTracker) -> None:
    """Handle menu option 2: Display user profile."""
    if tracker.user is None:
        print("\nNo user profile found. Please select Option 1 to create a profile.")
    else:
        print(tracker.user.display_profile())


def handle_add_income(tracker: ExpenseTracker) -> None:
    """Handle menu option 3: Add a new income record."""
    print("\n--- Add Income Record ---")
    print("Suggested Sources:", ", ".join(Income.DEFAULT_SOURCES))
    amount = float(input("Enter Income Amount: ").strip())
    source = input("Enter Income Source: ").strip()
    date = prompt_date()
    description = input("Enter Description (optional): ").strip()

    income = tracker.add_income(amount=amount, date=date, source=source, description=description)
    print(f"Income recorded successfully! ID: {income.transaction_id}")


def handle_add_expense(tracker: ExpenseTracker) -> None:
    """Handle menu option 4: Add a new expense record and check budget alert."""
    print("\n--- Add Expense Record ---")
    print("Categories:", ", ".join(Expense.FIXED_CATEGORIES))
    amount = float(input("Enter Expense Amount: ").strip())
    category = input("Enter Expense Category: ").strip()

    # Membership operator check (Module 2)
    if category.strip().title() not in Expense.FIXED_CATEGORIES:
        print(f"Note: '{category.strip().title()}' is a custom category and will be tracked.")

    date = prompt_date()
    description = input("Enter Description (optional): ").strip()

    expense = tracker.add_expense(amount=amount, date=date, category=category, description=description)
    print(f"Expense recorded successfully! ID: {expense.transaction_id}")

    # Check immediate budget warning/alert if budget applies to this expense's month/year
    exp_year, exp_month = expense.get_month_year()
    if tracker.budget.monthly_limit > 0 and tracker.budget.month == exp_month and tracker.budget.year == exp_year:
        status = tracker.get_budget_status()
        if status["utilization"] >= 80.0:
            print(f"[Budget Notice] {status['status_message']}")


def handle_view_incomes(tracker: ExpenseTracker) -> None:
    """Handle menu option 5: Display all income records."""
    print("\n--- All Income Records ---")
    if not tracker.incomes:
        print("No income records available.")
        return
    currency = tracker.get_currency()
    for inc in tracker.incomes:
        print(inc.display(currency))
    print(f"Total Income: {currency} {tracker.calculate_total_income():,.2f}")


def handle_view_expenses(tracker: ExpenseTracker) -> None:
    """Handle menu option 6: Display all expense records."""
    print("\n--- All Expense Records ---")
    if not tracker.expenses:
        print("No expense records available.")
        return
    currency = tracker.get_currency()
    for exp in tracker.expenses:
        print(exp.display(currency))
    print(f"Total Expenses: {currency} {tracker.calculate_total_expenses():,.2f}")


def handle_view_all_transactions(tracker: ExpenseTracker) -> None:
    """Handle menu option 7: View all transactions (with optional filter)."""
    print("\n--- All Transactions ---")
    all_tx = tracker.incomes + tracker.expenses
    if not all_tx:
        print("No transactions recorded yet.")
        return

    choice = input("Filter transactions? (y/n, default n): ").strip().lower()
    if choice == "y":
        tx_type = input("Filter by Type (INCOME / EXPENSE or blank for all): ").strip() or None
        category = input("Filter by Category/Source (or blank for all): ").strip() or None
        date = input("Filter by Date YYYY-MM-DD (or blank for all): ").strip() or None
        all_tx = tracker.filter_transactions(tx_type=tx_type, category=category, date=date)

    if not all_tx:
        print("No matching transactions found.")
        return

    currency = tracker.get_currency()
    # Using range() to iterate through collection (Module 1)
    for i in range(len(all_tx)):
        print(f"{i + 1}. {all_tx[i].display(currency)}")


def handle_search_transaction(tracker: ExpenseTracker) -> None:
    """Handle menu option 8: Search for a transaction by ID."""
    print("\n--- Search Transaction ---")
    tx_id = input("Enter Transaction ID (e.g., INC-1001 or EXP-1001): ").strip()
    record = tracker.search_transaction_by_id(tx_id)
    print("Transaction Found:")
    print(record.display(tracker.get_currency()))


def handle_update_transaction(tracker: ExpenseTracker) -> None:
    """Handle menu option 9: Update details of an existing transaction."""
    print("\n--- Update Transaction ---")
    tx_id = input("Enter Transaction ID to update: ").strip()
    record = tracker.search_transaction_by_id(tx_id)
    print("Current Record:", record.display(tracker.get_currency()))
    print("Leave any field blank to keep its current value.")

    amt_raw = input("Enter New Amount: ").strip()
    new_amount = float(amt_raw) if amt_raw else None
    new_date = input("Enter New Date (YYYY-MM-DD): ").strip() or None
    label_prompt = "Enter New Source: " if record.tx_type == "INCOME" else "Enter New Category: "
    new_label = input(label_prompt).strip() or None
    new_desc = input("Enter New Description: ").strip() or None

    updated = tracker.update_transaction(
        tx_id=tx_id,
        new_amount=new_amount,
        new_date=new_date,
        new_label=new_label,
        new_description=new_desc,
    )
    print("Transaction updated successfully!")
    print(updated.display(tracker.get_currency()))


def handle_delete_transaction(tracker: ExpenseTracker) -> None:
    """Handle menu option 10: Delete a transaction after user confirmation."""
    print("\n--- Delete Transaction ---")
    tx_id = input("Enter Transaction ID to delete: ").strip()
    record = tracker.search_transaction_by_id(tx_id)
    print("Record to delete:", record.display(tracker.get_currency()))
    confirm = input("Are you sure you want to delete this transaction? (yes/no): ").strip().lower()
    if confirm in ("yes", "y"):
        tracker.delete_transaction(tx_id)
        print(f"Transaction '{tx_id.upper()}' deleted successfully.")
    else:
        print("Deletion cancelled.")


def handle_set_budget(tracker: ExpenseTracker) -> None:
    """Handle menu option 11: Set or update monthly budget."""
    print("\n--- Set Monthly Budget ---")
    amount = float(input("Enter Monthly Budget Amount: ").strip())
    month, year = prompt_month_year()
    budget = tracker.set_monthly_budget(amount=amount, month=month, year=year)
    currency = tracker.get_currency()
    print(f"Monthly budget set to {currency} {budget.monthly_limit:,.2f} for {budget.month:02d}/{budget.year}.")


def handle_view_budget_status(tracker: ExpenseTracker) -> None:
    """Handle menu option 12: Display monthly budget status and utilization."""
    print("\n--- Monthly Budget Status ---")
    status = tracker.get_budget_status()
    currency = tracker.get_currency()
    if not status["is_set"]:
        print(status["status_message"])
        return

    print(f"Budget Period      : {status['month']:02d}/{status['year']}")
    print(f"Monthly Budget     : {currency} {status['limit']:,.2f}")
    print(f"Total Expenses     : {currency} {status['spent']:,.2f}")
    print(f"Remaining Budget   : {currency} {status['remaining']:,.2f}")
    print(f"Budget Utilization : {status['utilization']:.2f}%")
    print(f"Status             : {status['status_message']}")


def handle_view_financial_summary(tracker: ExpenseTracker) -> None:
    """Handle menu option 13: View overall and category-wise financial summary."""
    print("\n--- Financial Summary ---")
    currency = tracker.get_currency()
    total_income = tracker.calculate_total_income()
    total_expenses = tracker.calculate_total_expenses()
    balance = tracker.calculate_available_balance()

    print(f"Total Income       : {currency} {total_income:,.2f}")
    print(f"Total Expenses     : {currency} {total_expenses:,.2f}")
    print(f"Available Balance  : {currency} {balance:,.2f}")

    if tracker.budget.monthly_limit > 0:
        status = tracker.get_budget_status()
        print(f"Monthly Budget     : {currency} {status['limit']:,.2f} ({status['month']:02d}/{status['year']})")
        print(f"Remaining Budget   : {currency} {status['remaining']:,.2f}")
        print(f"Budget Utilization : {status['utilization']:.2f}%")
        print(f"Budget Status      : {status['status_message']}")

    print("\nCategory-Wise Expense Totals:")
    cat_summary = tracker.get_category_summary()
    if not cat_summary:
        print("  No expenses recorded.")
    else:
        for cat, amt in sorted(cat_summary.items(), key=lambda x: x[1], reverse=True):
            print(f"  - {cat:<15}: {currency} {amt:,.2f}")


def handle_generate_monthly_report(tracker: ExpenseTracker) -> None:
    """Handle menu option 14: Generate and save a monthly financial report."""
    print("\n--- Generate Monthly Financial Report ---")
    month, year = prompt_month_year()
    report = tracker.generate_and_save_monthly_report(month=month, year=year)
    print("\n" + report)
    print(f"Report appended to '{tracker.file_handler.reports_file}'.")


def placeholder_future_export() -> None:
    """Placeholder demonstrating the 'pass' statement for future export features (Module 1)."""
    pass


def main() -> None:
    """Run the main console menu loop with comprehensive exception handling."""
    tracker = ExpenseTracker(data_dir="data")
    print("Welcome to Personal Expense Tracker & Budget Management System (PETBMS)!")

    while True:
        display_menu()
        choice = input("\nEnter your choice: ").strip()

        try:
            if choice == "1":
                handle_create_user(tracker)
            elif choice == "2":
                handle_view_user(tracker)
            elif choice == "3":
                handle_add_income(tracker)
            elif choice == "4":
                handle_add_expense(tracker)
            elif choice == "5":
                handle_view_incomes(tracker)
            elif choice == "6":
                handle_view_expenses(tracker)
            elif choice == "7":
                handle_view_all_transactions(tracker)
            elif choice == "8":
                handle_search_transaction(tracker)
            elif choice == "9":
                handle_update_transaction(tracker)
            elif choice == "10":
                handle_delete_transaction(tracker)
            elif choice == "11":
                handle_set_budget(tracker)
            elif choice == "12":
                handle_view_budget_status(tracker)
            elif choice == "13":
                handle_view_financial_summary(tracker)
            elif choice == "14":
                handle_generate_monthly_report(tracker)
            elif choice == "15":
                print("\nThank you for using PETBMS. Goodbye!")
                break
            else:
                print("\n[Invalid Choice] Please enter a valid option between 1 and 15.")
        except (InvalidTransactionError, InvalidBudgetError, TransactionNotFoundError) as app_err:
            print(f"\n[Validation Error] {app_err}")
        except ValueError as val_err:
            print(f"\n[Input Error] Invalid numeric or format value: {val_err}")
        except (KeyError, TypeError, ZeroDivisionError) as op_err:
            print(f"\n[Operation Error] {op_err}")
        except Exception as unexpected_err:
            print(f"\n[Unexpected Error] Something went wrong: {unexpected_err}")
        else:
            # Executed when no exception occurs inside try block (Module 5)
            pass
        finally:
            # Executed on every iteration cleanup/separator (Module 5)
            pass


if __name__ == "__main__":
    main()

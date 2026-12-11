"""Custom exceptions for the Personal Expense Tracker & Budget Management System."""


class PETBMSError(Exception):
    """Base exception class for PETBMS application errors."""
    pass


class InvalidTransactionError(PETBMSError):
    """Raised when a transaction has invalid attributes (e.g., non-positive amount, invalid date)."""
    pass


class InvalidBudgetError(PETBMSError):
    """Raised when a budget value is zero, negative, or invalid."""
    pass


class TransactionNotFoundError(PETBMSError):
    """Raised when a requested Transaction ID does not exist."""
    pass

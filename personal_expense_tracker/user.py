"""User management module for PETBMS."""

from datetime import datetime


class User:
    """Represents an individual user profile in PETBMS."""

    def __init__(self, user_id: str, name: str, email: str, currency: str = "Rs.", created_at: str = None):
        """Initialize a User instance with profile details."""
        if not name or not name.strip():
            raise ValueError("User name cannot be empty.")
        if not email or "@" not in email:
            raise ValueError("Please provide a valid email address.")
        self.user_id = user_id.strip()
        self.name = name.strip()
        self.email = email.strip()
        self.currency = currency.strip() if currency else "Rs."
        self.created_at = created_at or datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def update_profile(self, name: str = None, email: str = None, currency: str = None) -> None:
        """Update user profile attributes if new valid values are provided."""
        if name is not None and name.strip():
            self.name = name.strip()
        if email is not None and email.strip():
            if "@" not in email:
                raise ValueError("Invalid email format.")
            self.email = email.strip()
        if currency is not None and currency.strip():
            self.currency = currency.strip()

    def display_profile(self) -> str:
        """Return a formatted string representing the user's profile."""
        return (
            f"\n--- User Profile ---\n"
            f"User ID    : {self.user_id}\n"
            f"Name       : {self.name}\n"
            f"Email      : {self.email}\n"
            f"Currency   : {self.currency}\n"
            f"Created At : {self.created_at}\n"
            f"--------------------"
        )

    def to_record(self) -> str:
        """Serialize user object to a pipe-delimited string for file storage."""
        return f"{self.user_id}|{self.name}|{self.email}|{self.currency}|{self.created_at}"

    @classmethod
    def from_record(cls, line: str) -> "User":
        """Deserialize a pipe-delimited string into a User object."""
        parts = line.strip().split("|")
        if len(parts) < 5:
            raise ValueError("Corrupted user record in file.")
        return cls(user_id=parts[0], name=parts[1], email=parts[2], currency=parts[3], created_at=parts[4])

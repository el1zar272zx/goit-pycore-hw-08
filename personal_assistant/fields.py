"""Field classes for contact records.

Every field validates its value in the constructor and raises
``ValueError`` with a human-readable message if the value is invalid.
"""

from __future__ import annotations

import re
from datetime import date, datetime
from typing import Any

DATE_FORMAT = "%d.%m.%Y"

EMAIL_PATTERN = re.compile(r"^[\w.+-]+@[\w-]+(\.[\w-]+)*\.[A-Za-z]{2,}$")


class Field:
    """Base class for all record fields."""

    def __init__(self, value: Any) -> None:
        self.value = value

    def __str__(self) -> str:
        return str(self.value)

    def __eq__(self, other: object) -> bool:
        if isinstance(other, Field):
            return self.value == other.value
        return self.value == other

    def __hash__(self) -> int:
        return hash(self.value)


class Name(Field):
    """Contact name: a non-empty string."""

    def __init__(self, value: str) -> None:
        value = value.strip() if isinstance(value, str) else ""
        if not value:
            raise ValueError("Name cannot be empty.")
        super().__init__(value)


class Phone(Field):
    """Phone number: exactly 10 digits.

    Spaces, dashes and brackets are ignored, and the "+38" prefix is
    removed, so "+38 (067) 123-45-67" is stored as "0671234567".
    """

    def __init__(self, value: str) -> None:
        super().__init__(self.normalize(value))

    @staticmethod
    def normalize(value: str) -> str:
        """Return the phone as 10 digits or raise ``ValueError``."""
        cleaned = re.sub(r"[\s\-()]", "", str(value))
        if cleaned.startswith("+38"):
            cleaned = cleaned[3:]
        if not (len(cleaned) == 10 and cleaned.isdigit()):
            raise ValueError(
                f"Invalid phone '{value}'. Phone must contain 10 digits, "
                "e.g. 0671234567 or +380671234567."
            )
        return cleaned


class Email(Field):
    """E-mail address in the form name@domain.tld."""

    def __init__(self, value: str) -> None:
        value = str(value).strip()
        if not EMAIL_PATTERN.match(value):
            raise ValueError(
                f"Invalid email '{value}'. Example of a valid email: "
                "user@example.com"
            )
        super().__init__(value.lower())


class Birthday(Field):
    """Birthday stored as ``datetime.date`` (input format DD.MM.YYYY)."""

    def __init__(self, value: str) -> None:
        try:
            text = str(value).strip()
            birthday = datetime.strptime(text, DATE_FORMAT).date()
        except ValueError:
            raise ValueError(
                f"Invalid date '{value}'. Use format DD.MM.YYYY, "
                "e.g. 23.11.1990."
            ) from None
        if birthday > date.today():
            raise ValueError("Birthday cannot be in the future.")
        super().__init__(birthday)

    def __str__(self) -> str:
        return self.value.strftime(DATE_FORMAT)


class Address(Field):
    """Postal address: free text, at least 3 characters."""

    def __init__(self, value: str) -> None:
        value = " ".join(str(value).split())
        if len(value) < 3:
            raise ValueError("Address is too short.")
        super().__init__(value)

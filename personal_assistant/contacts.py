"""Contacts: the ``Record`` class and the ``AddressBook`` container."""

from __future__ import annotations

from collections import UserDict
from datetime import date

from .fields import Address, Birthday, Email, Name, Phone


class Record:
    """A single contact: name, phones, email, birthday and address."""

    def __init__(self, name: str) -> None:
        self.name = Name(name)
        self.phones = []
        self.email = None
        self.birthday = None
        self.address = None

    # --- phones -----------------------------------------------------------

    def find_phone(self, phone: str) -> Phone | None:
        """Return the ``Phone`` object equal to ``phone`` or ``None``."""
        number = Phone.normalize(phone)
        for item in self.phones:
            if item.value == number:
                return item
        return None

    def add_phone(self, phone: str) -> None:
        """Add a phone; duplicates are not allowed."""
        new_phone = Phone(phone)
        if new_phone in self.phones:
            raise ValueError(
                f"Phone {new_phone} already exists for {self.name}."
            )
        self.phones.append(new_phone)

    def remove_phone(self, phone: str) -> None:
        """Remove a phone or raise ValueError if it is not found."""
        item = self.find_phone(phone)
        if item is None:
            raise ValueError(f"Phone {phone} not found for {self.name}.")
        self.phones.remove(item)

    def edit_phone(self, old_phone: str, new_phone: str) -> None:
        """Replace a phone; the new one is validated first."""
        item = self.find_phone(old_phone)
        if item is None:
            raise ValueError(f"Phone {old_phone} not found for {self.name}.")
        replacement = Phone(new_phone)  # validate before replacing
        self.phones[self.phones.index(item)] = replacement

    # --- other fields -----------------------------------------------------

    def set_email(self, email: str) -> None:
        """Set or replace the email (validated)."""
        self.email = Email(email)

    def set_birthday(self, birthday: str) -> None:
        """Set or replace the birthday (DD.MM.YYYY)."""
        self.birthday = Birthday(birthday)

    def set_address(self, address: str) -> None:
        """Set or replace the address."""
        self.address = Address(address)

    # --- helpers ----------------------------------------------------------

    def days_to_birthday(self, today: date | None = None) -> int | None:
        """Days until the next birthday (0 means today), or ``None``."""
        if self.birthday is None:
            return None
        today = today or date.today()
        next_birthday = _birthday_in_year(self.birthday.value, today.year)
        if next_birthday < today:
            next_birthday = _birthday_in_year(
                self.birthday.value, today.year + 1
            )
        return (next_birthday - today).days

    def matches(self, query: str) -> bool:
        """True if ``query`` occurs in any field of the contact."""
        query = query.lower()
        values = [self.name.value, *(p.value for p in self.phones)]
        for field in (self.email, self.birthday, self.address):
            if field is not None:
                values.append(str(field))
        return any(query in value.lower() for value in values)

    def __str__(self) -> str:
        phones = ", ".join(p.value for p in self.phones) or "-"
        return (
            f"Name:     {self.name}\n"
            f"Phones:   {phones}\n"
            f"Email:    {self.email or '-'}\n"
            f"Birthday: {self.birthday or '-'}\n"
            f"Address:  {self.address or '-'}"
        )


def _birthday_in_year(birthday: date, year: int) -> date:
    """Birthday date in ``year`` (29 Feb -> 28 Feb in non-leap years)."""
    try:
        return birthday.replace(year=year)
    except ValueError:
        return birthday.replace(year=year, day=28)


class AddressBook(UserDict):
    """Dictionary of ``Record`` objects keyed by lower-case name."""

    @staticmethod
    def _key(name: str) -> str:
        """Dictionary key for a name (case-insensitive)."""
        return name.strip().lower()

    def add_record(self, record: Record) -> None:
        """Add a record; names must be unique."""
        key = self._key(record.name.value)
        if key in self.data:
            raise ValueError(f"Contact '{record.name}' already exists.")
        self.data[key] = record

    def find(self, name: str) -> Record | None:
        """Return the record with this name (case-insensitive) or ``None``."""
        return self.data.get(self._key(name))

    def delete(self, name: str) -> None:
        """Delete a record or raise KeyError."""
        key = self._key(name)
        if key not in self.data:
            raise KeyError(f"Contact '{name}' not found.")
        del self.data[key]

    def rename(self, old_name: str, new_name: str) -> None:
        """Rename a contact, keeping names unique."""
        record = self.find(old_name)
        if record is None:
            raise KeyError(f"Contact '{old_name}' not found.")
        new = Name(new_name)
        new_key = self._key(new.value)
        if new_key != self._key(old_name) and new_key in self.data:
            raise ValueError(f"Contact '{new}' already exists.")
        del self.data[self._key(old_name)]
        record.name = new
        self.data[new_key] = record

    def search(self, query: str) -> list[Record]:
        """Records where ``query`` occurs in any field."""
        return [record for record in self.data.values()
                if record.matches(query)]

    def upcoming_birthdays(self, days: int) -> list[tuple[Record, int]]:
        """Pairs ``(record, days_left)`` for birthdays in the next ``days``.

        Today's birthdays are included; the list is sorted by date.
        """
        result = []
        for record in self.data.values():
            days_left = record.days_to_birthday()
            if days_left is not None and days_left <= days:
                result.append((record, days_left))
        return sorted(result, key=lambda item: item[1])

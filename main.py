"""Assistant bot: a command line address book saved to disk with pickle."""

from __future__ import annotations

import pickle
from collections import UserDict
from datetime import date, datetime, timedelta
from functools import wraps
from typing import Callable

DATE_FORMAT = "%d.%m.%Y"
DATA_FILE = "addressbook.pkl"
DEFAULT_BIRTHDAY_DAYS = 7


# ---------------------------------------------------------------------------
# Classes
# ---------------------------------------------------------------------------

class Field:
    """Base class for all record fields."""

    def __init__(self, value) -> None:
        self.value = value

    def __str__(self) -> str:
        return str(self.value)


class Name(Field):
    """Contact name: a non-empty string."""

    def __init__(self, value: str) -> None:
        if not value or not value.strip():
            raise ValueError("Name cannot be empty.")
        super().__init__(value.strip())


class Phone(Field):
    """Phone number: exactly 10 digits."""

    def __init__(self, value: str) -> None:
        if not (len(value) == 10 and value.isdigit()):
            raise ValueError("Phone number must contain exactly 10 digits.")
        super().__init__(value)


class Birthday(Field):
    """Birthday stored as `datetime.date` (input format DD.MM.YYYY)."""

    def __init__(self, value: str) -> None:
        try:
            birthday_date = datetime.strptime(value, DATE_FORMAT).date()
        except ValueError:
            raise ValueError("Invalid date format. Use DD.MM.YYYY") from None
        if birthday_date > date.today():
            raise ValueError("Birthday cannot be in the future.")
        super().__init__(birthday_date)

    def __str__(self) -> str:
        return self.value.strftime(DATE_FORMAT)


class Record:
    """A contact: a name, a list of phones and an optional birthday."""

    def __init__(self, name: str) -> None:
        self.name = Name(name)
        self.phones: list[Phone] = []
        self.birthday: Birthday | None = None

    def add_phone(self, phone: str) -> None:
        """Add a phone; duplicates are not allowed."""
        if self.find_phone(phone):
            raise ValueError(f"Phone {phone} already exists for {self.name}.")
        self.phones.append(Phone(phone))

    def remove_phone(self, phone: str) -> None:
        """Remove a phone or raise `ValueError` if it is not found."""
        phone_obj = self.find_phone(phone)
        if phone_obj is None:
            raise ValueError(f"Phone {phone} not found for {self.name}.")
        self.phones.remove(phone_obj)

    def edit_phone(self, old_phone: str, new_phone: str) -> None:
        """Replace `old_phone` with `new_phone` (the new one is validated)."""
        phone_obj = self.find_phone(old_phone)
        if phone_obj is None:
            raise ValueError(f"Phone {old_phone} not found for {self.name}.")
        new_phone_obj = Phone(new_phone)  # validate before replacing
        index = self.phones.index(phone_obj)
        self.phones[index] = new_phone_obj

    def find_phone(self, phone: str) -> Phone | None:
        """Return the `Phone` object with this number or `None`."""
        for phone_obj in self.phones:
            if phone_obj.value == phone:
                return phone_obj
        return None

    def add_birthday(self, birthday: str) -> None:
        """Set (or replace) the birthday."""
        self.birthday = Birthday(birthday)

    def __str__(self) -> str:
        phones = "; ".join(p.value for p in self.phones) or "no phones"
        birthday = str(self.birthday) if self.birthday else "not set"
        return (f"Contact name: {self.name.value}, phones: {phones}, "
                f"birthday: {birthday}")


class AddressBook(UserDict):
    """Dictionary of `Record` objects keyed by contact name."""

    def add_record(self, record: Record) -> None:
        """Add a record (an existing name is overwritten)."""
        self.data[record.name.value] = record

    def find(self, name: str) -> Record | None:
        """Return the record with exactly this name or `None`."""
        return self.data.get(name)

    def search(self, query: str) -> list[Record]:
        """Return records whose name or phone contains `query`
        (case-insensitive)."""
        query = query.lower()
        return [
            record for record in self.data.values()
            if query in record.name.value.lower()
            or any(query in phone.value for phone in record.phones)
        ]

    def delete(self, name: str) -> None:
        """Delete a record or raise `KeyError` if it is not found."""
        if name not in self.data:
            raise KeyError(f"Contact {name} not found.")
        del self.data[name]

    def get_upcoming_birthdays(
        self, days: int = DEFAULT_BIRTHDAY_DAYS
    ) -> list[dict[str, str]]:
        """Return contacts to congratulate during the next `days` days
        (today included). Weekend birthdays are moved to Monday."""
        today = date.today()
        upcoming = []

        for record in self.data.values():
            if record.birthday is None:
                continue

            birthday = record.birthday.value
            next_birthday = self._birthday_in_year(birthday, today.year)
            if next_birthday < today:
                next_birthday = self._birthday_in_year(birthday,
                                                       today.year + 1)

            if (next_birthday - today).days < days:
                congratulation_date = next_birthday
                if congratulation_date.weekday() == 5:      # Saturday
                    congratulation_date += timedelta(days=2)
                elif congratulation_date.weekday() == 6:    # Sunday
                    congratulation_date += timedelta(days=1)

                upcoming.append({
                    "name": record.name.value,
                    "congratulation_date":
                        congratulation_date.strftime(DATE_FORMAT),
                })

        upcoming.sort(key=lambda item: datetime.strptime(
            item["congratulation_date"], DATE_FORMAT))
        return upcoming

    @staticmethod
    def _birthday_in_year(birthday: date, year: int) -> date:
        """Birthday date in `year` (29 Feb -> 28 Feb in non-leap years)."""
        try:
            return birthday.replace(year=year)
        except ValueError:
            return birthday.replace(year=year, day=28)

    def __str__(self) -> str:
        if not self.data:
            return "Address book is empty."
        return "\n".join(str(record) for record in self.data.values())


# ---------------------------------------------------------------------------
# Serialization (pickle)
# ---------------------------------------------------------------------------

def save_data(book: AddressBook, filename: str = DATA_FILE) -> bool:
    """Save the address book; return False (and warn) on a disk error."""
    try:
        with open(filename, "wb") as f:
            pickle.dump(book, f)
        return True
    except OSError as error:
        print(f"Warning: could not save data to {filename}: {error}")
        return False


def load_data(filename: str = DATA_FILE) -> AddressBook:
    """Load the address book or return a new one if there is no data."""
    try:
        with open(filename, "rb") as f:
            return pickle.load(f)
    except (FileNotFoundError, EOFError, pickle.UnpicklingError):
        return AddressBook()


# ---------------------------------------------------------------------------
# Bot helpers
# ---------------------------------------------------------------------------

Handler = Callable[[list[str], AddressBook], str]


def input_error(func: Handler) -> Handler:
    """Turn expected errors into messages instead of crashing."""
    @wraps(func)
    def inner(*args, **kwargs) -> str:
        try:
            return func(*args, **kwargs)
        except ValueError as e:
            return f"Error: {e}"
        except KeyError as e:
            return f"Error: {e.args[0] if e.args else 'Contact not found.'}"
        except IndexError:
            return "Error: not enough arguments for this command."
    return inner


def parse_input(user_input: str) -> tuple[str, ...]:
    """Split input into a lower-case command and its arguments."""
    parts = user_input.split()
    if not parts:
        return ("",)
    cmd, *args = parts
    return cmd.strip().lower(), *args


def get_record(book: AddressBook, name: str) -> Record:
    """Return the record or raise `KeyError` with a clear message."""
    record = book.find(name)
    if record is None:
        raise KeyError(f"Contact '{name}' not found.")
    return record


# ---------------------------------------------------------------------------
# Command handlers
# All handlers have the same signature (args, book) -> str, so some of
# them do not use `args`; it is named `_args` there.
# ---------------------------------------------------------------------------

@input_error
def add_contact(args: list[str], book: AddressBook) -> str:
    """add [name] [phone]: add a contact or a phone to an existing one."""
    if len(args) < 2:
        raise ValueError("Usage: add [name] [phone]")
    name, phone, *_ = args
    record = book.find(name)
    if record is None:
        record = Record(name)
        record.add_phone(phone)  # validate phone before saving a new contact
        book.add_record(record)
        return "Contact added."
    record.add_phone(phone)
    return "Contact updated."


@input_error
def change_contact(args: list[str], book: AddressBook) -> str:
    """change [name] [old phone] [new phone]: change a phone."""
    if len(args) < 3:
        raise ValueError("Usage: change [name] [old phone] [new phone]")
    name, old_phone, new_phone, *_ = args
    record = get_record(book, name)
    record.edit_phone(old_phone, new_phone)
    return "Phone changed."


@input_error
def remove_phone(args: list[str], book: AddressBook) -> str:
    """remove-phone [name] [phone]: remove a phone from a contact."""
    if len(args) < 2:
        raise ValueError("Usage: remove-phone [name] [phone]")
    name, phone, *_ = args
    record = get_record(book, name)
    record.remove_phone(phone)
    return "Phone removed."


@input_error
def delete_contact(args: list[str], book: AddressBook) -> str:
    """delete [name]: delete a contact."""
    if len(args) < 1:
        raise ValueError("Usage: delete [name]")
    book.delete(args[0])
    return f"Contact {args[0]} deleted."


@input_error
def show_phone(args: list[str], book: AddressBook) -> str:
    """phone [name]: show the contact's phones."""
    if len(args) < 1:
        raise ValueError("Usage: phone [name]")
    record = get_record(book, args[0])
    if not record.phones:
        return f"{record.name.value} has no phones."
    phones = ", ".join(p.value for p in record.phones)
    return f"{record.name.value}: {phones}"


@input_error
def search_contacts(args: list[str], book: AddressBook) -> str:
    """search [text]: find contacts by part of the name or phone."""
    if len(args) < 1:
        raise ValueError("Usage: search [part of name or phone]")
    query = " ".join(args)
    found = book.search(query)
    if not found:
        return f"No contacts match '{query}'."
    return "\n".join(str(record) for record in found)


@input_error
def show_all(_args: list[str], book: AddressBook) -> str:
    """all: show all contacts."""
    return str(book)


@input_error
def add_birthday(args: list[str], book: AddressBook) -> str:
    """add-birthday [name] [DD.MM.YYYY]: set the contact's birthday."""
    if len(args) < 2:
        raise ValueError("Usage: add-birthday [name] [DD.MM.YYYY]")
    name, birthday, *_ = args
    record = get_record(book, name)
    record.add_birthday(birthday)
    return "Birthday added."


@input_error
def show_birthday(args: list[str], book: AddressBook) -> str:
    """show-birthday [name]: show the contact's birthday."""
    if len(args) < 1:
        raise ValueError("Usage: show-birthday [name]")
    record = get_record(book, args[0])
    if record.birthday is None:
        return f"{record.name.value} has no birthday set."
    return f"{record.name.value}'s birthday: {record.birthday}"


@input_error
def birthdays(args: list[str], book: AddressBook) -> str:
    """birthdays [days]: birthdays in the next `days` days (default 7)."""
    days = DEFAULT_BIRTHDAY_DAYS
    if args:
        if not args[0].isdigit():
            raise ValueError("Number of days must be a positive integer.")
        days = int(args[0])
    upcoming = book.get_upcoming_birthdays(days)
    if not upcoming:
        return f"No birthdays in the next {days} days."
    lines = ["Upcoming birthdays:"]
    for item in upcoming:
        lines.append(f"{item['congratulation_date']}: {item['name']}")
    return "\n".join(lines)


COMMANDS: dict[str, Handler] = {
    "add": add_contact,
    "change": change_contact,
    "remove-phone": remove_phone,
    "delete": delete_contact,
    "phone": show_phone,
    "search": search_contacts,
    "all": show_all,
    "add-birthday": add_birthday,
    "show-birthday": show_birthday,
    "birthdays": birthdays,
}


# ---------------------------------------------------------------------------
# Main loop
# ---------------------------------------------------------------------------

def main() -> None:
    """Run the bot: load data, process commands, save data on exit."""
    book = load_data()
    print("Welcome to the assistant bot!")
    while True:
        try:
            user_input = input("Enter a command: ")
        except (EOFError, KeyboardInterrupt):
            save_data(book)
            print("\nGood bye!")
            break

        command, *args = parse_input(user_input)

        if command in ["close", "exit"]:
            save_data(book)
            print("Good bye!")
            break
        elif command == "hello":
            print("How can I help you?")
        elif command in COMMANDS:
            print(COMMANDS[command](args, book))
        elif command == "":
            continue
        else:
            print("Invalid command.")


if __name__ == "__main__":
    main()

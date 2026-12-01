import pickle
from collections import UserDict
from datetime import datetime, date, timedelta
from functools import wraps


DATE_FORMAT = "%d.%m.%Y"
DATA_FILE = "addressbook.pkl"


# ---------------------------------------------------------------------------
# Classes
# ---------------------------------------------------------------------------

class Field:
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)


class Name(Field):
    def __init__(self, value):
        if not value or not value.strip():
            raise ValueError("Name cannot be empty.")
        super().__init__(value.strip())


class Phone(Field):
    def __init__(self, value):
        if not (len(value) == 10 and value.isdigit()):
            raise ValueError("Phone number must contain exactly 10 digits.")
        super().__init__(value)


class Birthday(Field):
    def __init__(self, value):
        try:
            birthday_date = datetime.strptime(value, DATE_FORMAT).date()
        except ValueError:
            raise ValueError("Invalid date format. Use DD.MM.YYYY")
        if birthday_date > date.today():
            raise ValueError("Birthday cannot be in the future.")
        super().__init__(birthday_date)

    def __str__(self):
        return self.value.strftime(DATE_FORMAT)


class Record:
    def __init__(self, name):
        self.name = Name(name)
        self.phones = []
        self.birthday = None

    def add_phone(self, phone):
        if self.find_phone(phone):
            raise ValueError(f"Phone {phone} already exists for {self.name}.")
        self.phones.append(Phone(phone))

    def remove_phone(self, phone):
        phone_obj = self.find_phone(phone)
        if phone_obj is None:
            raise ValueError(f"Phone {phone} not found for {self.name}.")
        self.phones.remove(phone_obj)

    def edit_phone(self, old_phone, new_phone):
        phone_obj = self.find_phone(old_phone)
        if phone_obj is None:
            raise ValueError(f"Phone {old_phone} not found for {self.name}.")
        new_phone_obj = Phone(new_phone)  # validate before replacing
        index = self.phones.index(phone_obj)
        self.phones[index] = new_phone_obj

    def find_phone(self, phone):
        for phone_obj in self.phones:
            if phone_obj.value == phone:
                return phone_obj
        return None

    def add_birthday(self, birthday):
        self.birthday = Birthday(birthday)

    def __str__(self):
        phones = "; ".join(p.value for p in self.phones) or "no phones"
        birthday = str(self.birthday) if self.birthday else "not set"
        return f"Contact name: {self.name.value}, phones: {phones}, birthday: {birthday}"


class AddressBook(UserDict):
    def add_record(self, record):
        self.data[record.name.value] = record

    def find(self, name):
        return self.data.get(name)

    def search(self, query):
        """Return records whose name or phone contains `query`
        (case-insensitive)."""
        query = query.lower()
        return [
            record for record in self.data.values()
            if query in record.name.value.lower()
            or any(query in phone.value for phone in record.phones)
        ]

    def delete(self, name):
        if name not in self.data:
            raise KeyError(f"Contact {name} not found.")
        del self.data[name]

    def get_upcoming_birthdays(self, days=7):
        """Return contacts to congratulate during the next `days` days
        (today included). Weekend birthdays are moved to Monday."""
        today = date.today()
        upcoming = []

        for record in self.data.values():
            if record.birthday is None:
                continue

            birthday = record.birthday.value
            birthday_this_year = self._birthday_in_year(birthday, today.year)
            if birthday_this_year < today:
                birthday_this_year = self._birthday_in_year(birthday, today.year + 1)

            if (birthday_this_year - today).days < days:
                congratulation_date = birthday_this_year
                if congratulation_date.weekday() == 5:      # Saturday
                    congratulation_date += timedelta(days=2)
                elif congratulation_date.weekday() == 6:    # Sunday
                    congratulation_date += timedelta(days=1)

                upcoming.append({
                    "name": record.name.value,
                    "congratulation_date": congratulation_date.strftime(DATE_FORMAT),
                })

        upcoming.sort(key=lambda item: datetime.strptime(item["congratulation_date"], DATE_FORMAT))
        return upcoming

    @staticmethod
    def _birthday_in_year(birthday, year):
        try:
            return birthday.replace(year=year)
        except ValueError:
            # 29 February in a non-leap year -> 28 February
            return birthday.replace(year=year, day=28)

    def __str__(self):
        if not self.data:
            return "Address book is empty."
        return "\n".join(str(record) for record in self.data.values())


# ---------------------------------------------------------------------------
# Serialization (pickle)
# ---------------------------------------------------------------------------

def save_data(book, filename=DATA_FILE):
    with open(filename, "wb") as f:
        pickle.dump(book, f)


def load_data(filename=DATA_FILE):
    try:
        with open(filename, "rb") as f:
            return pickle.load(f)
    except (FileNotFoundError, EOFError, pickle.UnpicklingError):
        return AddressBook()  # new address book if there is no saved data


# ---------------------------------------------------------------------------
# Bot helpers
# ---------------------------------------------------------------------------

def input_error(func):
    @wraps(func)
    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValueError as e:
            return f"Error: {e}"
        except KeyError as e:
            return f"Error: {e.args[0] if e.args else 'Contact not found.'}"
        except IndexError:
            return "Error: not enough arguments for this command."
    return inner


def parse_input(user_input):
    parts = user_input.split()
    if not parts:
        return ("",)
    cmd, *args = parts
    return cmd.strip().lower(), *args


def get_record(book, name):
    record = book.find(name)
    if record is None:
        raise KeyError(f"Contact '{name}' not found.")
    return record


# ---------------------------------------------------------------------------
# Command handlers
# ---------------------------------------------------------------------------

@input_error
def add_contact(args, book: AddressBook):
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
def change_contact(args, book: AddressBook):
    if len(args) < 3:
        raise ValueError("Usage: change [name] [old phone] [new phone]")
    name, old_phone, new_phone, *_ = args
    record = get_record(book, name)
    record.edit_phone(old_phone, new_phone)
    return "Phone changed."


@input_error
def remove_phone(args, book: AddressBook):
    if len(args) < 2:
        raise ValueError("Usage: remove-phone [name] [phone]")
    name, phone, *_ = args
    record = get_record(book, name)
    record.remove_phone(phone)
    return "Phone removed."


@input_error
def delete_contact(args, book: AddressBook):
    if len(args) < 1:
        raise ValueError("Usage: delete [name]")
    book.delete(args[0])
    return f"Contact {args[0]} deleted."


@input_error
def show_phone(args, book: AddressBook):
    if len(args) < 1:
        raise ValueError("Usage: phone [name]")
    record = get_record(book, args[0])
    if not record.phones:
        return f"{record.name.value} has no phones."
    phones = ", ".join(p.value for p in record.phones)
    return f"{record.name.value}: {phones}"


@input_error
def search_contacts(args, book: AddressBook):
    if len(args) < 1:
        raise ValueError("Usage: search [part of name or phone]")
    query = " ".join(args)
    found = book.search(query)
    if not found:
        return f"No contacts match '{query}'."
    return "\n".join(str(record) for record in found)


@input_error
def show_all(args, book: AddressBook):
    return str(book)


@input_error
def add_birthday(args, book: AddressBook):
    if len(args) < 2:
        raise ValueError("Usage: add-birthday [name] [DD.MM.YYYY]")
    name, birthday, *_ = args
    record = get_record(book, name)
    record.add_birthday(birthday)
    return "Birthday added."


@input_error
def show_birthday(args, book: AddressBook):
    if len(args) < 1:
        raise ValueError("Usage: show-birthday [name]")
    record = get_record(book, args[0])
    if record.birthday is None:
        return f"{record.name.value} has no birthday set."
    return f"{record.name.value}'s birthday: {record.birthday}"


@input_error
def birthdays(args, book: AddressBook):
    days = 7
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


# ---------------------------------------------------------------------------
# Main loop
# ---------------------------------------------------------------------------

def main():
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

        elif command == "add":
            print(add_contact(args, book))

        elif command == "change":
            print(change_contact(args, book))

        elif command == "remove-phone":
            print(remove_phone(args, book))

        elif command == "delete":
            print(delete_contact(args, book))

        elif command == "phone":
            print(show_phone(args, book))

        elif command == "search":
            print(search_contacts(args, book))

        elif command == "all":
            print(show_all(args, book))

        elif command == "add-birthday":
            print(add_birthday(args, book))

        elif command == "show-birthday":
            print(show_birthday(args, book))

        elif command == "birthdays":
            print(birthdays(args, book))

        elif command == "":
            continue

        else:
            print("Invalid command.")


if __name__ == "__main__":
    main()

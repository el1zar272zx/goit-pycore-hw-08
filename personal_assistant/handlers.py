"""Command handlers.

Each handler has the signature ``handler(args, book, notebook) -> str``
and returns the text that is shown to the user. Errors are turned into
friendly messages by the ``input_error`` decorator, so a wrong input
never stops the program.
"""

from __future__ import annotations

from functools import wraps
from typing import Any, Callable

from .contacts import AddressBook, Record
from .notes import Notebook
from .ui import confirm, contacts_table, notes_list


DEFAULT_BIRTHDAY_DAYS = 7

Handler = Callable[[list[str], AddressBook, Notebook], str]


class UsageError(Exception):
    """Raised when a command gets a wrong number of arguments."""


def input_error(func: Handler) -> Handler:
    """Convert expected errors into messages for the user."""

    @wraps(func)
    def inner(*args: Any, **kwargs: Any) -> str:
        try:
            return func(*args, **kwargs)
        except UsageError as error:
            return f"Usage: {error}"
        except (ValueError, KeyError) as error:
            message = error.args[0] if error.args else "Invalid input."
            return f"Error: {message}"

    return inner


def require(args: list[str], count: int, usage: str) -> None:
    """Raise ``UsageError`` if fewer than ``count`` arguments are given."""
    if len(args) < count:
        raise UsageError(usage)


def get_record(book: AddressBook, name: str) -> Record:
    """Return the record or raise KeyError with a hint."""
    record = book.find(name)
    if record is None:
        raise KeyError(f"Contact '{name}' not found. "
                       "Use 'all-contacts' to see all contacts.")
    return record


# ---------------------------------------------------------------------------
# Contacts
# ---------------------------------------------------------------------------

def _ask_field(prompt: str, setter: Callable[[str], None]) -> None:
    """Ask for an optional field until it is valid or left empty."""
    while True:
        value = input(f"  {prompt} (Enter to skip): ").strip()
        if not value:
            return
        try:
            setter(value)
            return
        except ValueError as error:
            print(f"  Error: {error}")


@input_error
def add_contact(
    args: list[str], book: AddressBook, notebook: Notebook
) -> str:
    """Step-by-step creation of a new contact."""
    name = " ".join(args) if args else input("  Name: ").strip()
    if book.find(name):
        raise ValueError(f"Contact '{name}' already exists. Use "
                         "'add-phone', 'set-email' etc. to update it.")
    record = Record(name)  # validates the name

    _ask_field("Phone", record.add_phone)
    _ask_field("Email", record.set_email)
    _ask_field("Birthday DD.MM.YYYY", record.set_birthday)
    _ask_field("Address", record.set_address)

    book.add_record(record)
    return f"Contact added:\n{record}"


@input_error
def add_phone(
    args: list[str], book: AddressBook, notebook: Notebook
) -> str:
    """add-phone <name> <phone>: add one more phone."""
    require(args, 2, "add-phone <name> <phone>")
    record = get_record(book, args[0])
    record.add_phone(args[1])
    return f"Phone added to {record.name}."


@input_error
def change_phone(
    args: list[str], book: AddressBook, notebook: Notebook
) -> str:
    """change-phone <name> <old> <new>: change a phone."""
    require(args, 3, "change-phone <name> <old phone> <new phone>")
    record = get_record(book, args[0])
    record.edit_phone(args[1], args[2])
    return f"Phone changed for {record.name}."


@input_error
def remove_phone(
    args: list[str], book: AddressBook, notebook: Notebook
) -> str:
    """remove-phone <name> <phone>: remove a phone."""
    require(args, 2, "remove-phone <name> <phone>")
    record = get_record(book, args[0])
    record.remove_phone(args[1])
    return f"Phone removed from {record.name}."


@input_error
def set_email(
    args: list[str], book: AddressBook, notebook: Notebook
) -> str:
    """set-email <name> <email>: add or change email."""
    require(args, 2, "set-email <name> <email>")
    record = get_record(book, args[0])
    record.set_email(args[1])
    return f"Email saved for {record.name}."


@input_error
def set_birthday(
    args: list[str], book: AddressBook, notebook: Notebook
) -> str:
    """set-birthday <name> <DD.MM.YYYY>: add or change birthday."""
    require(args, 2, "set-birthday <name> <DD.MM.YYYY>")
    record = get_record(book, args[0])
    record.set_birthday(args[1])
    return f"Birthday saved for {record.name}."


@input_error
def set_address(
    args: list[str], book: AddressBook, notebook: Notebook
) -> str:
    """set-address <name> <address>: add or change address."""
    require(args, 2, "set-address <name> <address>")
    record = get_record(book, args[0])
    record.set_address(" ".join(args[1:]))
    return f"Address saved for {record.name}."


@input_error
def rename_contact(
    args: list[str], book: AddressBook, notebook: Notebook
) -> str:
    """rename <old name> <new name>: rename a contact."""
    require(args, 2, "rename <old name> <new name>")
    book.rename(args[0], " ".join(args[1:]))
    return "Contact renamed."


@input_error
def delete_contact(
    args: list[str], book: AddressBook, notebook: Notebook
) -> str:
    """delete-contact <name>: delete after confirmation."""
    require(args, 1, "delete-contact <name>")
    record = get_record(book, " ".join(args))
    if not confirm(f"Delete contact '{record.name}'?"):
        return "Cancelled."
    book.delete(record.name.value)
    return f"Contact '{record.name}' deleted."


@input_error
def show_contact(
    args: list[str], book: AddressBook, notebook: Notebook
) -> str:
    """show-contact <name>: show one contact."""
    require(args, 1, "show-contact <name>")
    return str(get_record(book, " ".join(args)))


@input_error
def all_contacts(
    _args: list[str], book: AddressBook, notebook: Notebook
) -> str:
    """all-contacts: show all contacts as a table."""
    if not book:
        return "Address book is empty. Add a contact with 'add-contact'."
    records = sorted(book.values(), key=lambda r: r.name.value.lower())
    return contacts_table(records)


@input_error
def search_contacts(
    args: list[str], book: AddressBook, notebook: Notebook
) -> str:
    """search-contacts <text>: search in all contact fields."""
    require(args, 1, "search-contacts <text>")
    query = " ".join(args)
    found = book.search(query)
    if not found:
        return f"No contacts match '{query}'."
    return contacts_table(found)


@input_error
def birthdays(
    args: list[str], book: AddressBook, notebook: Notebook
) -> str:
    """birthdays [days]: birthdays in the next <days> days (default 7)."""
    try:
        days = int(args[0]) if args else DEFAULT_BIRTHDAY_DAYS
    except ValueError:
        raise ValueError("Number of days must be an integer.") from None
    if days < 0:
        raise ValueError("Number of days cannot be negative.")
    upcoming = book.upcoming_birthdays(days)
    if not upcoming:
        return f"No birthdays in the next {days} day(s)."
    lines = [f"Birthdays in the next {days} day(s):"]
    for record, days_left in upcoming:
        when = "today" if days_left == 0 else f"in {days_left} day(s)"
        lines.append(f"  {record.name} - {record.birthday} ({when})")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Notes
# ---------------------------------------------------------------------------

def split_text_and_tags(words: list[str]) -> tuple[str, list[str]]:
    """Separate '#tag' words from the note text."""
    tags = [word for word in words if word.startswith("#")]
    text = " ".join(word for word in words if not word.startswith("#"))
    return text, tags


@input_error
def add_note(
    args: list[str], book: AddressBook, notebook: Notebook
) -> str:
    """add-note <text> [#tag ...]: create a note with tags."""
    require(args, 1, "add-note <text> [#tag ...]")
    text, tags = split_text_and_tags(args)
    note = notebook.add_note(text, tags)
    return f"Note added:\n{note}"


@input_error
def all_notes(
    _args: list[str], book: AddressBook, notebook: Notebook
) -> str:
    """all-notes: show all notes."""
    if not notebook:
        return "No notes yet. Add one with 'add-note'."
    return notes_list(notebook.values())


@input_error
def search_notes(
    args: list[str], book: AddressBook, notebook: Notebook
) -> str:
    """search-notes <text>: search notes by text and tags."""
    require(args, 1, "search-notes <text>")
    query = " ".join(args)
    found = notebook.search(query)
    if not found:
        return f"No notes match '{query}'."
    return notes_list(found)


@input_error
def edit_note(
    args: list[str], book: AddressBook, notebook: Notebook
) -> str:
    """edit-note <id> <new text>: change note text."""
    require(args, 2, "edit-note <id> <new text>")
    note = notebook.get_note(args[0])
    note.edit(" ".join(args[1:]))
    return f"Note updated:\n{note}"


@input_error
def delete_note(
    args: list[str], book: AddressBook, notebook: Notebook
) -> str:
    """delete-note <id>: delete a note after confirmation."""
    require(args, 1, "delete-note <id>")
    note = notebook.get_note(args[0])
    if not confirm(f"Delete note {note.id}?"):
        return "Cancelled."
    notebook.delete_note(note.id)
    return f"Note {note.id} deleted."


@input_error
def add_tags(
    args: list[str], book: AddressBook, notebook: Notebook
) -> str:
    """add-tags <id> <tag> [tag ...]: add tags to a note."""
    require(args, 2, "add-tags <id> <tag> [tag ...]")
    note = notebook.get_note(args[0])
    for tag in args[1:]:
        note.add_tag(tag)
    return f"Tags updated:\n{note}"


@input_error
def remove_tag(
    args: list[str], book: AddressBook, notebook: Notebook
) -> str:
    """remove-tag <id> <tag>: remove a tag from a note."""
    require(args, 2, "remove-tag <id> <tag>")
    note = notebook.get_note(args[0])
    note.remove_tag(args[1])
    return f"Tag removed:\n{note}"


@input_error
def find_tag(
    args: list[str], book: AddressBook, notebook: Notebook
) -> str:
    """find-tag <tag>: show notes with this tag."""
    require(args, 1, "find-tag <tag>")
    found = notebook.find_by_tag(args[0])
    if not found:
        return f"No notes with tag '#{args[0].lstrip('#')}'."
    return notes_list(found)


@input_error
def sort_notes(
    _args: list[str], book: AddressBook, notebook: Notebook
) -> str:
    """sort-notes: show notes sorted by tags."""
    if not notebook:
        return "No notes yet. Add one with 'add-note'."
    return notes_list(notebook.sorted_by_tags())

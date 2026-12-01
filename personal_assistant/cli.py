"""Command line interface: the main loop of the assistant."""

from __future__ import annotations

import shlex

from .contacts import AddressBook
from .notes import Notebook
from .commands import (COMMANDS, EXIT_COMMANDS, help_text, is_confident,
                       suggest)
from .storage import data_dir, load_data, save_data
from .ui import confirm


def parse_input(user_input: str) -> tuple[str, list[str]]:
    """Split the input into a command and its arguments.

    Quotes are supported: show-contact "John Smith".
    """
    try:
        parts = shlex.split(user_input)
    except ValueError:  # an unclosed quote: ignore quotes
        parts = user_input.replace('"', " ").split()
    if not parts:
        return "", []
    return parts[0].lower(), parts[1:]


def handle_unknown(command: str, args: list[str], book: AddressBook,
                   notebook: Notebook) -> None:
    """Suggest the closest command and offer to run it."""
    suggestions = suggest(command, args)
    if not suggestions:
        print(f"Unknown command '{command}'. Type 'help' to see commands.")
        return
    best = suggestions[0]
    if best in COMMANDS and is_confident(command, best):
        if confirm(f"Unknown command '{command}'. Did you mean '{best}'?"):
            handler = COMMANDS[best][0]
            print(handler(args, book, notebook))
            save_data(book, notebook)
        return
    options = ", ".join(f"'{name}'" for name in suggestions)
    print(f"Unknown command '{command}'. Maybe you meant: {options}?")


def main() -> None:
    book, notebook = load_data()
    print("Welcome to your Personal Assistant!")
    print(f"Data folder: {data_dir()}")
    print(help_text())

    while True:
        try:
            user_input = input("\n>>> ")
        except (EOFError, KeyboardInterrupt):
            print()
            break

        command, args = parse_input(user_input)

        if not command:
            continue
        if command in EXIT_COMMANDS:
            break
        if command == "hello":
            print("Hi! How can I help you?")
        elif command == "help":
            print(help_text())
        elif command in COMMANDS:
            handler = COMMANDS[command][0]
            print(handler(args, book, notebook))
            save_data(book, notebook)  # save after every command
        else:
            handle_unknown(command, args, book, notebook)

    save_data(book, notebook)
    print("Data saved. Good bye!")


if __name__ == "__main__":
    main()

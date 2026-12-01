"""Command registry, help text and command suggestions."""

from __future__ import annotations

from collections import Counter
from difflib import SequenceMatcher, get_close_matches

from . import handlers

# name -> (handler, usage, description)
COMMANDS = {
    # contacts
    "add-contact": (handlers.add_contact, "add-contact [name]",
                    "create a contact step by step"),
    "add-phone": (handlers.add_phone, "add-phone <name> <phone>",
                  "add one more phone to a contact"),
    "change-phone": (handlers.change_phone,
                     "change-phone <name> <old> <new>", "change a phone"),
    "remove-phone": (handlers.remove_phone, "remove-phone <name> <phone>",
                     "remove a phone"),
    "set-email": (handlers.set_email, "set-email <name> <email>",
                  "add or change email"),
    "set-birthday": (handlers.set_birthday,
                     "set-birthday <name> <DD.MM.YYYY>",
                     "add or change birthday"),
    "set-address": (handlers.set_address, "set-address <name> <address>",
                    "add or change address"),
    "rename": (handlers.rename_contact, "rename <old name> <new name>",
               "rename a contact"),
    "delete-contact": (handlers.delete_contact, "delete-contact <name>",
                       "delete a contact"),
    "show-contact": (handlers.show_contact, "show-contact <name>",
                     "show one contact"),
    "all-contacts": (handlers.all_contacts, "all-contacts",
                     "show all contacts"),
    "search-contacts": (handlers.search_contacts, "search-contacts <text>",
                        "search by name, phone, email, birthday, address"),
    "birthdays": (handlers.birthdays, "birthdays [days]",
                  "birthdays in the next [days] days (default 7)"),
    # notes
    "add-note": (handlers.add_note, "add-note <text> [#tag ...]",
                 "create a note, words with # become tags"),
    "all-notes": (handlers.all_notes, "all-notes", "show all notes"),
    "search-notes": (handlers.search_notes, "search-notes <text>",
                     "search notes by text and tags"),
    "edit-note": (handlers.edit_note, "edit-note <id> <new text>",
                  "change note text"),
    "delete-note": (handlers.delete_note, "delete-note <id>",
                    "delete a note"),
    "add-tags": (handlers.add_tags, "add-tags <id> <tag> [tag ...]",
                 "add tags to a note"),
    "remove-tag": (handlers.remove_tag, "remove-tag <id> <tag>",
                   "remove a tag from a note"),
    "find-tag": (handlers.find_tag, "find-tag <tag>",
                 "show notes with this tag"),
    "sort-notes": (handlers.sort_notes, "sort-notes",
                   "show notes sorted by tags"),
}

EXIT_COMMANDS = ("exit", "close", "quit")
GENERAL_COMMANDS = ("hello", "help", *EXIT_COMMANDS)

# Keywords that hint at a command when the user types free text.
KEYWORDS = {
    "birthday": ["birthdays", "set-birthday"],
    "born": ["birthdays"],
    "phone": ["add-phone", "change-phone"],
    "number": ["add-phone", "change-phone"],
    "mail": ["set-email"],
    "address": ["set-address"],
    "contact": ["add-contact", "all-contacts", "search-contacts"],
    "person": ["add-contact", "search-contacts"],
    "note": ["add-note", "all-notes", "search-notes"],
    "tag": ["find-tag", "add-tags", "sort-notes"],
    "find": ["search-contacts", "search-notes", "find-tag"],
    "search": ["search-contacts", "search-notes"],
    "delete": ["delete-contact", "delete-note"],
    "remove": ["delete-contact", "delete-note", "remove-phone"],
    "edit": ["edit-note", "change-phone", "rename"],
    "change": ["change-phone", "edit-note", "rename"],
    "show": ["all-contacts", "all-notes", "show-contact"],
    "list": ["all-contacts", "all-notes"],
    "sort": ["sort-notes"],
    "bye": ["exit"],
}

ALL_NAMES = [*COMMANDS, *GENERAL_COMMANDS]


def suggest(command: str, words: list[str]) -> list[str]:
    """Guess what the user meant.

    Returns a list of command names, best match first. Similar spelling
    (typos like 'ad-note') is checked first, then keywords in the text.
    """
    typos = get_close_matches(command, ALL_NAMES, n=3, cutoff=0.6)

    # Each keyword found in the text gives a point to its commands;
    # commands mentioned by several keywords go first.
    scores = Counter()
    for word in [command, *words]:
        word = word.lower()
        for keyword, names in KEYWORDS.items():
            if keyword in word:
                scores.update(names)
    by_keywords = [name for name, _ in scores.most_common()]

    unique = []
    for name in typos + by_keywords:
        if name not in unique:
            unique.append(name)
    return unique[:3]


def is_confident(command: str, suggestion: str) -> bool:
    """True if ``command`` is most likely a typo of ``suggestion``."""
    return SequenceMatcher(None, command, suggestion).ratio() >= 0.8


def help_text() -> str:
    """Main menu: list of all commands grouped by topic."""
    width = max(len(usage) for _, usage, _ in COMMANDS.values()) + 2
    lines = ["", "Contacts:"]
    for name, (_, usage, description) in COMMANDS.items():
        if name == "add-note":
            lines += ["", "Notes:"]
        lines.append(f"  {usage:<{width}} {description}")
    lines += [
        "",
        "General:",
        f"  {'help':<{width}} show this menu",
        f"  {'hello':<{width}} greeting",
        f"  {'exit / close':<{width}} save and quit",
        "",
        'Tip: use quotes for names with spaces: show-contact "John Smith"',
    ]
    return "\n".join(lines)

# goit-pycore-hw-08 — Personal Assistant

A command line personal assistant that keeps an **address book** and
**notes**. All data is saved to your home folder, so nothing is lost
after a restart.

## Features

**Contacts**
- Contacts with name, several phones, email, birthday and address.
- Validation of every field: phone (10 digits, `+38`, spaces, dashes and
  brackets are allowed), email, birthday (`DD.MM.YYYY`, not in the
  future), address. An invalid value shows a clear message and the
  program keeps working.
- Search by any field: name, phone, email, birthday or address.
- Editing (phones, email, birthday, address, rename) and deleting.
- Contacts with a birthday in the next N days.

**Notes**
- Text notes with tags (`#tag`).
- Search by text and tags, editing and deleting.
- Search by tag and sorting notes by tags.

**Smart suggestions**
- A typo like `ad-note` → the assistant asks
  "Did you mean 'add-note'?" and runs it after `y`.
- Free text like `show me my notes` → the assistant suggests the
  closest commands (`all-notes`, ...).

## Requirements

- Python 3.9 or newer.
- No third-party libraries.

## Installation

```bash
git clone https://github.com/el1zar272zx/goit-pycore-hw-08.git
cd goit-pycore-hw-08
python -m venv venv
# Windows: venv\Scripts\activate   |   macOS/Linux: source venv/bin/activate
pip install -r requirements.txt   # no third-party packages
pip install .                     # optional: adds the `assistant` command
```

After installation the assistant starts from any folder with:

```bash
assistant
```

Without installation run it from the project folder:

```bash
python main.py
```

## Where the data is stored

Contacts and notes are saved with `pickle` to
`~/.personal_assistant/` (`contacts.pkl` and `notes.pkl`) after every
command and on exit. On Windows this is
`C:\Users\<user>\.personal_assistant\`.

To use another folder, set the `ASSISTANT_DATA_DIR` environment variable.

## Commands

The full menu is shown when the program starts and on the `help` command.

### Contacts

| Command | Description |
|---|---|
| `add-contact [name]` | Create a contact step by step (phone, email, birthday and address are optional, press Enter to skip) |
| `add-phone <name> <phone>` | Add one more phone |
| `change-phone <name> <old> <new>` | Change a phone |
| `remove-phone <name> <phone>` | Remove a phone |
| `set-email <name> <email>` | Add or change email |
| `set-birthday <name> <DD.MM.YYYY>` | Add or change birthday |
| `set-address <name> <address>` | Add or change address |
| `rename <old name> <new name>` | Rename a contact |
| `delete-contact <name>` | Delete a contact (asks for confirmation) |
| `show-contact <name>` | Show one contact |
| `all-contacts` | Show all contacts as a table |
| `search-contacts <text>` | Search in all fields |
| `birthdays [days]` | Birthdays in the next `[days]` days (7 by default) |

Names are case-insensitive. Use quotes for names with spaces:
`show-contact "John Smith"`.

### Notes

| Command | Description |
|---|---|
| `add-note <text> [#tag ...]` | Create a note; words starting with `#` become tags |
| `all-notes` | Show all notes |
| `search-notes <text>` | Search by text and tags |
| `edit-note <id> <new text>` | Change note text |
| `delete-note <id>` | Delete a note (asks for confirmation) |
| `add-tags <id> <tag> [tag ...]` | Add tags to a note |
| `remove-tag <id> <tag>` | Remove a tag |
| `find-tag <tag>` | Notes with this tag |
| `sort-notes` | Notes sorted by tags (notes without tags at the end) |

### General

| Command | Description |
|---|---|
| `help` | Show the menu |
| `hello` | Greeting |
| `exit` / `close` / `quit` | Save and exit (Ctrl+C / Ctrl+D also save) |

## Example session

```text
>>> add-contact John Smith
  Phone (Enter to skip): +38 (067) 123-45-67
  Email (Enter to skip): john@mail.com
  Birthday DD.MM.YYYY (Enter to skip): 26.11.1995
  Address (Enter to skip): Kyiv, Khreshchatyk 1
Contact added:
Name:     John Smith
Phones:   0671234567
...

>>> birthdays 7
Birthdays in the next 7 day(s):
  John Smith - 26.11.1995 (in 2 day(s))

>>> add-note Buy milk #shopping #home
Note added:
[1] Buy milk
    tags: #home #shopping | 24.11.2026 12:10

>>> ad-note Call mom
Unknown command 'ad-note'. Did you mean 'add-note'? (y/n): y
Note added:
[2] Call mom
```

## Project structure

```text
main.py           # entry point: python main.py
personal_assistant/
├── __main__.py   # entry point for "python -m personal_assistant"
├── cli.py        # main loop, input parsing, unknown commands
├── commands.py   # command list, help menu, command suggestions
├── handlers.py   # one function per command + error handling
├── contacts.py   # Record and AddressBook classes
├── fields.py     # fields with validation: Name, Phone, Email, ...
├── notes.py      # Note and Notebook classes
├── storage.py    # saving/loading data with pickle
└── ui.py         # tables and confirmation prompts
```

OOP design: every field inherits from `Field` and validates itself;
`Record` is composed of fields; `AddressBook` and `Notebook` inherit
from `UserDict`.

## Code quality

- PEP 8 (checked with `pycodestyle` and `pyflakes`).
- Type hints and docstrings for all classes, methods and functions.
- Every command handler has the same signature
  `(args, book, notebook) -> str`; errors are turned into messages by one
  `input_error` decorator, so wrong input never stops the program.
- Disk errors while saving show a warning instead of a crash.

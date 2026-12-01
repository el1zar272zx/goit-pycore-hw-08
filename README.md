# goit-pycore-hw-08

Assistant bot (CLI) with an address book that is saved to disk with `pickle`.

- On start the bot loads the address book from `addressbook.pkl`
  (a new empty book is created if the file does not exist).
- On `close` / `exit` (and on Ctrl+C / Ctrl+D) the address book is saved
  to `addressbook.pkl`, so no data is lost between sessions.
- If the file cannot be written (e.g. no permission), the bot shows a
  warning instead of crashing.

## Requirements

- Python 3.9 or newer
- No third-party packages (`requirements.txt` is empty on purpose)

## Installation

```bash
git clone https://github.com/el1zar272zx/goit-pycore-hw-08.git
cd goit-pycore-hw-08
python -m venv venv
# Windows: venv\Scripts\activate   |   macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
python main.py
```

The data file `addressbook.pkl` is created in the folder the bot is
started from.

## Commands

| Command | Description |
|---|---|
| `hello` | Greeting |
| `add [name] [phone]` | Add a new contact or a phone to an existing contact |
| `change [name] [old phone] [new phone]` | Change a contact's phone |
| `remove-phone [name] [phone]` | Remove a phone from a contact |
| `delete [name]` | Delete a contact |
| `phone [name]` | Show a contact's phones |
| `search [text]` | Find contacts by part of the name (case-insensitive) or phone |
| `all` | Show all contacts |
| `add-birthday [name] [DD.MM.YYYY]` | Add a birthday to a contact |
| `show-birthday [name]` | Show a contact's birthday |
| `birthdays [days]` | Birthdays in the next `days` days, 7 by default (weekends moved to Monday) |
| `close` / `exit` | Save the address book and exit |

## Validation

- Phone: exactly 10 digits.
- Birthday: `DD.MM.YYYY`, not in the future.
- Wrong input or a missing contact shows an error message; the bot keeps
  working.

## Example session

```text
Welcome to the assistant bot!
Enter a command: add John 1234567890
Contact added.
Enter a command: add-birthday John 03.12.2000
Birthday added.
Enter a command: birthdays 10
Upcoming birthdays:
03.12.2026: John
Enter a command: search jo
Contact name: John, phones: 1234567890, birthday: 03.12.2000
Enter a command: add John 123
Error: Phone number must contain exactly 10 digits.
Enter a command: exit
Good bye!
```

Restart the bot and run `all`: John is still in the address book.

## Project structure

```text
main.py
├── Field, Name, Phone, Birthday   # fields with validation
├── Record                         # one contact
├── AddressBook(UserDict)          # all contacts, search, birthdays
├── save_data / load_data          # pickle serialization
├── input_error                    # decorator: errors -> messages
├── command handlers + COMMANDS    # one function per command
└── main()                         # main loop
```

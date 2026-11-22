# goit-pycore-hw-08

Assistant bot (CLI) with an address book that is saved to disk with `pickle`.

- On start the bot loads the address book from `addressbook.pkl` (a new empty book is created if the file does not exist).
- On `close` / `exit` (and on Ctrl+C / Ctrl+D) the address book is saved to `addressbook.pkl`, so no data is lost between sessions.

## Run

```bash
python main.py
```

## Commands

| Command | Description |
|---|---|
| `add [name] [phone]` | Add a new contact or a phone to an existing contact |
| `change [name] [old phone] [new phone]` | Change a contact's phone |
| `phone [name]` | Show a contact's phones |
| `all` | Show all contacts |
| `add-birthday [name] [DD.MM.YYYY]` | Add a birthday to a contact |
| `show-birthday [name]` | Show a contact's birthday |
| `birthdays` | Show birthdays to celebrate in the next 7 days (weekends moved to Monday) |
| `hello` | Greeting |
| `close` / `exit` | Save the address book and exit |

## Validation

- Phone: exactly 10 digits.
- Birthday: `DD.MM.YYYY`, not in the future.

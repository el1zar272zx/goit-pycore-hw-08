"""Saving and loading data with ``pickle``.

Data is stored in the user's home folder: ``~/.personal_assistant/``.
The folder can be changed with the ``ASSISTANT_DATA_DIR`` environment
variable (useful for tests).
"""

from __future__ import annotations

import os
import pickle
from pathlib import Path
from typing import Callable, TypeVar

from .contacts import AddressBook
from .notes import Notebook


def data_dir() -> Path:
    """Folder for data files (created if missing)."""
    folder = os.environ.get("ASSISTANT_DATA_DIR")
    path = Path(folder) if folder else Path.home() / ".personal_assistant"
    path.mkdir(parents=True, exist_ok=True)
    return path


T = TypeVar("T")

CONTACTS_FILE = "contacts.pkl"
NOTES_FILE = "notes.pkl"


def _save(obj: object, filename: str) -> None:
    """Pickle an object to the data folder atomically."""
    path = data_dir() / filename
    tmp_path = path.with_suffix(".tmp")
    with open(tmp_path, "wb") as file:
        pickle.dump(obj, file)
    tmp_path.replace(path)  # atomic: a crash never leaves a broken file


def _load(filename: str, factory: Callable[[], T]) -> T:
    """Unpickle an object or create a new one if there is no file."""
    path = data_dir() / filename
    try:
        with open(path, "rb") as file:
            return pickle.load(file)
    except FileNotFoundError:
        return factory()
    except (pickle.UnpicklingError, EOFError, AttributeError):
        print(f"Warning: {path} is damaged, starting with empty data.")
        return factory()


def save_data(book: AddressBook, notebook: Notebook) -> bool:
    """Save contacts and notes; warn instead of crashing on disk errors."""
    try:
        _save(book, CONTACTS_FILE)
        _save(notebook, NOTES_FILE)
        return True
    except OSError as error:
        print(f"Warning: could not save data: {error}")
        return False


def load_data() -> tuple[AddressBook, Notebook]:
    """Load contacts and notes (empty ones if there is no data yet)."""
    return _load(CONTACTS_FILE, AddressBook), _load(NOTES_FILE, Notebook)

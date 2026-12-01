"""Notes: the ``Note`` class and the ``Notebook`` container."""

from __future__ import annotations

from collections import UserDict
from datetime import datetime
from typing import Iterable


class Note:
    """A text note with an id, tags and creation time."""

    def __init__(self, note_id: int, text: str,
                 tags: Iterable[str] | None = None) -> None:
        self.id = note_id
        self.text = self._validate_text(text)
        self.tags = set()
        self.created = datetime.now()
        for tag in tags or []:
            self.add_tag(tag)

    @staticmethod
    def _validate_text(text: str) -> str:
        """Return stripped text or raise ValueError if empty."""
        text = text.strip()
        if not text:
            raise ValueError("Note text cannot be empty.")
        return text

    @staticmethod
    def normalize_tag(tag: str) -> str:
        """Tag in lower case without the leading '#'."""
        tag = tag.strip().lstrip("#").lower()
        if not tag or not all(ch.isalnum() or ch in "_-" for ch in tag):
            raise ValueError(
                f"Invalid tag '{tag}'. Use letters, digits, '_' or '-'."
            )
        return tag

    def edit(self, text: str) -> None:
        """Replace the note text."""
        self.text = self._validate_text(text)

    def add_tag(self, tag: str) -> None:
        """Add a tag (stored in lower case without '#')."""
        self.tags.add(self.normalize_tag(tag))

    def remove_tag(self, tag: str) -> None:
        """Remove a tag or raise ValueError if it is missing."""
        tag = self.normalize_tag(tag)
        if tag not in self.tags:
            raise ValueError(f"Note {self.id} has no tag '#{tag}'.")
        self.tags.remove(tag)

    def matches(self, query: str) -> bool:
        """True if ``query`` occurs in the text or in a tag."""
        query = query.lower().lstrip("#")
        return (query in self.text.lower()
                or any(query in tag for tag in self.tags))

    def __str__(self) -> str:
        tags = " ".join(f"#{tag}" for tag in sorted(self.tags)) or "-"
        created = self.created.strftime("%d.%m.%Y %H:%M")
        return f"[{self.id}] {self.text}\n    tags: {tags} | {created}"


class Notebook(UserDict):
    """Dictionary of ``Note`` objects keyed by integer id."""

    def __init__(self) -> None:
        """Create an empty notebook; ids start from 1."""
        super().__init__()
        self.next_id = 1

    def add_note(self, text: str,
                 tags: Iterable[str] | None = None) -> Note:
        """Create a note with the next free id and return it."""
        note = Note(self.next_id, text, tags)
        self.data[note.id] = note
        self.next_id += 1
        return note

    def get_note(self, note_id: int | str) -> Note:
        """Return a note by id or raise ValueError/KeyError."""
        try:
            note_id = int(note_id)
        except (TypeError, ValueError):
            raise ValueError(f"Note id must be a number, got '{note_id}'.")
        if note_id not in self.data:
            raise KeyError(f"Note {note_id} not found.")
        return self.data[note_id]

    def delete_note(self, note_id: int | str) -> None:
        """Delete a note by id."""
        note = self.get_note(note_id)
        del self.data[note.id]

    def search(self, query: str) -> list[Note]:
        """Notes whose text or tags contain the query."""
        return [note for note in self.data.values() if note.matches(query)]

    def find_by_tag(self, tag: str) -> list[Note]:
        """Notes that have exactly this tag."""
        tag = Note.normalize_tag(tag)
        return [note for note in self.data.values() if tag in note.tags]

    def sorted_by_tags(self) -> list[Note]:
        """Notes sorted alphabetically by their tags.

        Notes without tags go to the end.
        """
        return sorted(
            self.data.values(),
            key=lambda note: (not note.tags, sorted(note.tags), note.id),
        )

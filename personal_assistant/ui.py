"""Helpers for console output and user confirmation."""

from __future__ import annotations

from typing import TYPE_CHECKING, Iterable, Sequence

if TYPE_CHECKING:
    from .contacts import Record
    from .notes import Note


def confirm(question: str) -> bool:
    """Ask a yes/no question; anything except 'y'/'yes' means no."""
    answer = input(f"{question} (y/n): ").strip().lower()
    return answer in ("y", "yes")


def _cut(text: str, width: int) -> str:
    """Shorten text to width characters."""
    return text if len(text) <= width else text[:width - 1] + "…"


def contacts_table(records: Iterable[Record]) -> str:
    """Format records as a text table."""
    headers = ("Name", "Phones", "Email", "Birthday", "Address")
    limits = (20, 24, 26, 10, 30)
    rows = []
    for record in records:
        row = (
            record.name.value,
            ", ".join(p.value for p in record.phones) or "-",
            str(record.email or "-"),
            str(record.birthday or "-"),
            str(record.address or "-"),
        )
        rows.append([_cut(value, limit) for value, limit in zip(row, limits)])

    widths = [
        max(len(headers[i]), *(len(row[i]) for row in rows))
        for i in range(len(headers))
    ]
    line = "+".join("-" * (w + 2) for w in widths)

    def format_row(values: Sequence[str]) -> str:
        return "|".join(f" {v:<{w}} " for v, w in zip(values, widths))

    output = [format_row(headers), line]
    output.extend(format_row(row) for row in rows)
    output.append(f"Total: {len(rows)}")
    return "\n".join(output)


def notes_list(notes: Iterable[Note]) -> str:
    """Format notes one under another."""
    notes = list(notes)
    lines = [str(note) for note in notes]
    lines.append(f"Total: {len(notes)}")
    return "\n".join(lines)

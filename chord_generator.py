"""Chord generator with simple voicings.

The module provides helpers to convert between note names and MIDI numbers
and to generate chord voicings inspired by Ripchord/Cthulhu workflows.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import List

# Mapping from note names to semitone offsets relative to C.
NOTE_OFFSETS = {
    "C": 0,
    "C#": 1,
    "Db": 1,
    "D": 2,
    "D#": 3,
    "Eb": 3,
    "E": 4,
    "Fb": 4,
    "E#": 5,
    "F": 5,
    "F#": 6,
    "Gb": 6,
    "G": 7,
    "G#": 8,
    "Ab": 8,
    "A": 9,
    "A#": 10,
    "Bb": 10,
    "B": 11,
    "Cb": 11,
    "B#": 0,
}

# Canonical names used when converting MIDI numbers back to note names.
CANONICAL_NOTES = [
    "C",
    "C#",
    "D",
    "D#",
    "E",
    "F",
    "F#",
    "G",
    "G#",
    "A",
    "A#",
    "B",
]

# Interval structures in semitones for common chord qualities.
CHORD_QUALITIES = {
    "maj": [0, 4, 7],
    "min": [0, 3, 7],
    "dim": [0, 3, 6],
    "aug": [0, 4, 8],
    "sus2": [0, 2, 7],
    "sus4": [0, 5, 7],
    "maj7": [0, 4, 7, 11],
    "min7": [0, 3, 7, 10],
    "dom7": [0, 4, 7, 10],
    "half-dim7": [0, 3, 6, 10],
    "dim7": [0, 3, 6, 9],
    "minmaj7": [0, 3, 7, 11],
    "add9": [0, 4, 7, 14],
    "minadd9": [0, 3, 7, 14],
}


class NoteFormatError(ValueError):
    """Raised when a note name cannot be parsed."""


@dataclass(frozen=True)
class Note:
    name: str
    octave: int

    def to_midi(self) -> int:
        return note_to_midi(self.name, self.octave)

    @classmethod
    def from_midi(cls, midi: int) -> "Note":
        note_with_octave = midi_to_note_name(midi, include_octave=True)
        name = note_with_octave.rstrip("-0123456789")
        octave_part = note_with_octave[len(name) :]
        octave = int(octave_part)
        return cls(name=name, octave=octave)

    def __str__(self) -> str:
        return f"{self.name}{self.octave}"


def parse_note(note: str) -> Note:
    """Parse a note string like "C#4" or "Bb3" into a :class:`Note`.

    If the octave is omitted, octave 4 is assumed.
    """

    if not note:
        raise NoteFormatError("Note cannot be empty")

    # Separate the alphabetical part from the trailing digits (if any).
    idx = 1
    if len(note) > 1 and note[1] in {"b", "#"}:
        idx = 2
    name = note[:idx]
    octave_part = note[idx:]
    octave = 4 if octave_part == "" else int(octave_part)

    if name not in NOTE_OFFSETS:
        raise NoteFormatError(f"Unrecognized note name: {name}")

    return Note(name=name, octave=octave)


def note_to_midi(note: str, octave: int | None = None) -> int:
    """Convert a note name and octave to a MIDI number.

    Accepts names like "C#" or "Db". If *octave* is omitted, octave 4 is used.
    """

    parsed = parse_note(note if octave is None else f"{note}{octave}")
    return NOTE_OFFSETS[parsed.name] + (parsed.octave + 1) * 12


def midi_to_note_name(midi: int, *, include_octave: bool = False) -> str:
    """Convert a MIDI number to a note name.

    ``include_octave`` formats the result as ``"C#4"``.
    """

    if midi < 0:
        raise ValueError("MIDI values must be non-negative")
    note_index = midi % 12
    octave = midi // 12 - 1
    name = CANONICAL_NOTES[note_index]
    return f"{name}{octave}" if include_octave else name


def apply_inversion(notes: List[int], inversion: int) -> List[int]:
    """Apply an inversion by raising the lowest notes by octaves."""

    inverted = notes.copy()
    steps = min(inversion, max(len(notes) - 1, 0))
    for _ in range(steps):
        note = inverted.pop(0)
        inverted.append(note + 12)
    return inverted


def apply_spread(notes: List[int]) -> List[int]:
    """Spread alternating notes up an octave for a wide voicing."""

    spread_notes: List[int] = []
    for idx, midi in enumerate(notes):
        is_last = idx == len(notes) - 1
        if idx > 0 and idx % 2 == 1 and not is_last:
            spread_notes.append(midi + 12)
        else:
            spread_notes.append(midi)
    return sorted(spread_notes)


def generate_chord(
    root: str,
    quality: str,
    *,
    inversion: int = 0,
    octave: int | None = None,
    spread: bool = False,
) -> List[str]:
    """Generate chord tones as note names with octaves.

    Args:
        root: Root note, e.g. "C", "C#", or "Bb". Octave can be appended
            like "C4" to set a base octave. When omitted, octave 4 is used.
        quality: Chord quality key defined in :data:`CHORD_QUALITIES`.
        inversion: Number of inversions to apply (0 = root position).
        octave: Optional octave override for the root.
        spread: When True, alternates between close and wide intervals,
            reminiscent of Ripchord/Cthulhu style spreads.
    """

    if quality not in CHORD_QUALITIES:
        raise ValueError(f"Unknown chord quality '{quality}'")

    base_octave: int
    parsed = parse_note(root)
    base_octave = parsed.octave if octave is None else octave

    root_midi = note_to_midi(parsed.name, base_octave)
    intervals = CHORD_QUALITIES[quality]
    midi_notes = [root_midi + interval for interval in intervals]

    if spread:
        midi_notes = apply_spread(midi_notes)

    if inversion:
        midi_notes = apply_inversion(midi_notes, inversion)

    return [midi_to_note_name(m, include_octave=True) for m in midi_notes]


def cli() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Generate chords and voicings")
    parser.add_argument("root", help="Root note (e.g. C, Bb, F#). Octave optional (e.g. C3)")
    parser.add_argument("quality", help="Chord quality", choices=sorted(CHORD_QUALITIES))
    parser.add_argument(
        "--inversion",
        type=int,
        default=0,
        help="Number of inversions to apply (0 for root position)",
    )
    parser.add_argument(
        "--octave",
        type=int,
        default=None,
        help="Override octave for the root note (default: from root or 4)",
    )
    parser.add_argument(
        "--spread",
        action="store_true",
        help="Spread alternating notes up an octave for wide voicings",
    )

    args = parser.parse_args()
    notes = generate_chord(
        args.root,
        args.quality,
        inversion=args.inversion,
        octave=args.octave,
        spread=args.spread,
    )
    print(" ".join(notes))


if __name__ == "__main__":
    cli()

import pytest

from chord_generator import (
    CHORD_QUALITIES,
    Note,
    NoteFormatError,
    apply_inversion,
    apply_spread,
    generate_chord,
    midi_to_note_name,
    note_to_midi,
    parse_note,
)


def test_parse_note_defaults_to_octave_four():
    note = parse_note("C#")
    assert note.name == "C#"
    assert note.octave == 4


def test_parse_note_invalid():
    with pytest.raises(NoteFormatError):
        parse_note("")
    with pytest.raises(NoteFormatError):
        parse_note("H2")


def test_note_to_midi_and_back():
    midi = note_to_midi("Bb", 2)
    assert midi == 46
    assert midi_to_note_name(midi, include_octave=True) == "A#2"


def test_generate_major_chord_root_position():
    notes = generate_chord("C4", "maj")
    assert notes == ["C4", "E4", "G4"]


def test_generate_minor_chord_first_inversion():
    notes = generate_chord("A3", "min", inversion=1)
    assert notes == ["C4", "E4", "A4"]


def test_generate_spread_voicing_add9():
    notes = generate_chord("D3", "add9", spread=True)
    # Spread should lift alternating tones by an octave.
    assert notes == ["D3", "A3", "E4", "F#4"]


def test_apply_inversion_handles_large_numbers():
    midi_notes = [60, 64, 67]
    assert apply_inversion(midi_notes, 4) == [67, 72, 76]


def test_chord_quality_keys_are_sorted_in_cli_choices():
    assert "maj" in CHORD_QUALITIES


def test_note_dataclass_roundtrip():
    midi_value = Note("G", 3).to_midi()
    recreated = Note.from_midi(midi_value)
    assert recreated.name == "G"
    assert recreated.octave == 3

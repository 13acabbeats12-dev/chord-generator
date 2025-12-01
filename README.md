# Chord Generator

A simple Ripchord/Cthulhu-inspired chord generator that converts note names to voicings, supports inversions, and offers a spread mode for wider textures.

## Features
- Common chord qualities (triads, sevenths, sus, add9, diminished/augmented)
- Inversions with octave wrapping
- Spread voicings that alternate close and wide intervals
- CLI for quick chord printing

## Usage
Run the CLI by passing a root and quality:

```bash
python chord_generator.py C maj
python chord_generator.py Bb maj7 --inversion 2
python chord_generator.py F# min --spread --octave 3
```

Example output:

```
$ python chord_generator.py D add9 --spread
D3 A3 F#4 E4
```

## Supported chord qualities
- Triads: `maj`, `min`, `dim`, `aug`, `sus2`, `sus4`
- Sevenths: `maj7`, `min7`, `dom7`, `half-dim7`, `dim7`, `minmaj7`
- Extensions: `add9`, `minadd9`

## Development
Install dependencies (tests use `pytest`):

```bash
python -m pip install -r requirements.txt  # if you add dependencies
python -m pip install pytest
```

Run the test suite:

```bash
python -m pytest
```

## Notes
- Note names can be provided with or without octave numbers (default is 4).
- Invalid note names raise `NoteFormatError`.

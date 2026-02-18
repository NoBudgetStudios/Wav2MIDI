# wav2midi_basicpitch (plug-n-play)

Converts **polyphonic WAV -> MIDI** using **BasicPitch**, and exports:
- MIDI (`.mid`)
- Piano-roll numpy (`_pianoroll.npy`)
- Piano-roll image (`_pianoroll.png`)
- Note events (`_notes.csv`)

## Windows: one-click
1) Install **Python 3.11 (x64)** (important).
2) Double-click `run_example.bat`.

Or run your own:
```bat
run.bat path\to\your.wav
```

Outputs go into `out/`.

## Options
```bat
run.bat input.wav -o out --fs 100
run.bat input.wav --no-plot
```

## Why Python 3.11?
Python 3.12 removed `pkgutil.ImpImporter`, which can break older build backends during dependency installs.

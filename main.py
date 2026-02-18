\
import argparse
from pathlib import Path
import csv

import numpy as np
import pretty_midi
import matplotlib
matplotlib.use("Agg")  # headless-safe for saving PNG
import matplotlib.pyplot as plt

from basic_pitch.inference import predict
from basic_pitch import ICASSP_2022_MODEL_PATH


def save_pianoroll_png(piano_roll: np.ndarray, out_png: Path) -> None:
    plt.figure(figsize=(12, 6))
    plt.imshow(
        piano_roll,
        aspect="auto",
        origin="lower",
        interpolation="nearest",
    )
    plt.xlabel("Time (frames)")
    plt.ylabel("MIDI Pitch")
    plt.title("Piano Roll")
    plt.colorbar(label="Velocity")
    plt.tight_layout()
    plt.savefig(out_png, dpi=200)
    plt.close()


def main() -> int:
    p = argparse.ArgumentParser(description="Polyphonic WAV -> MIDI + PianoRoll using BasicPitch")
    p.add_argument("input_wav", help="Path to input .wav")
    p.add_argument("-o", "--outdir", default="out", help="Output directory (default: out)")
    p.add_argument("--fs", type=int, default=100, help="Piano-roll frames per second (default: 100)")
    p.add_argument("--no-plot", action="store_true", help="Do not export piano-roll PNG")
    args = p.parse_args()

    input_wav = Path(args.input_wav)
    if not input_wav.exists():
        raise FileNotFoundError(f"Input wav not found: {input_wav}")

    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    midi_path = outdir / (input_wav.stem + ".mid")
    pr_npy_path = outdir / (input_wav.stem + "_pianoroll.npy")
    pr_png_path = outdir / (input_wav.stem + "_pianoroll.png")
    notes_csv_path = outdir / (input_wav.stem + "_notes.csv")

    # 1) Audio -> MIDI (BasicPitch)
    _, midi_data, note_events = predict(
        str(input_wav),
        ICASSP_2022_MODEL_PATH,
    )
    midi_data.write(str(midi_path))

    # 2) MIDI -> Piano roll
    pm = pretty_midi.PrettyMIDI(str(midi_path))
    piano_roll = pm.get_piano_roll(fs=args.fs)  # (128, T)
    np.save(pr_npy_path, piano_roll.astype(np.float32))

    # 3) Export note events
    with notes_csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["start_sec", "end_sec", "pitch_midi", "velocity"])
        for ev in note_events:
            try:
                start, end, pitch, vel = ev
                w.writerow([float(start), float(end), int(pitch), float(vel)])
            except Exception:
                w.writerow(["RAW", "", "", str(ev)])

    # 4) Optional PNG plot
    if not args.no_plot:
        save_pianoroll_png(piano_roll, pr_png_path)

    print("✅ Done")
    print("MIDI:", midi_path)
    print("PianoRoll .npy:", pr_npy_path)
    if not args.no_plot:
        print("PianoRoll .png:", pr_png_path)
    print("Notes CSV:", notes_csv_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

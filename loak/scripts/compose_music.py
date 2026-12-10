"""Música original y tranquila para el vídeo de Loak (piano suave + colchón de cuerdas), 15 s.

Uso: python3 loak/scripts/compose_music.py  ->  loak/audio/music.wav
Requiere: pretty_midi, fluidsynth y el banco de sonidos FluidR3_GM (licencia MIT).
"""
import subprocess
from pathlib import Path

import pretty_midi as pm

LOAK = Path(__file__).resolve().parent.parent
OUT = LOAK / "audio"
SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"

BPM = 66
BEAT = 60 / BPM
BAR = 4 * BEAT                       # 3,64 s
# Fmaj7 – Am7 – Dm7(9) – Bbmaj7: suave, de nana
CHORDS = [(41, [57, 60, 64, 69]), (45, [55, 60, 64, 67]), (38, [57, 60, 62, 65]), (46, [57, 62, 65, 69])]
MELODY = [  # (tiempo en compases, nota, duración en tiempos)
    (0.50, 72, 1.5), (0.875, 69, 1.0),
    (1.50, 72, 1.0), (1.75, 76, 1.5),
    (2.50, 74, 1.0), (2.75, 72, 1.5),
    (3.25, 69, 3.0),
]


def note(inst, p, s, d, v):
    inst.notes.append(pm.Note(velocity=int(v), pitch=int(p), start=s, end=s + d))


def main():
    mid = pm.PrettyMIDI(initial_tempo=BPM)
    piano = pm.Instrument(0, name="piano")
    pad = pm.Instrument(89, name="warm pad")
    for i, (root, ch) in enumerate(CHORDS):
        t = i * BAR
        note(piano, root, t, BAR, 38)
        for k, p in enumerate(ch):                      # arpegio lento
            note(piano, p, t + k * BEAT * 0.5 + BEAT, BAR - BEAT, 30 + 4 * k)
        for p in ch[:3]:
            note(pad, p - 12, t, BAR + 0.3, 26)
    for bar, p, d in MELODY:
        note(piano, p, bar * BAR, d * BEAT, 48)
    note(piano, 53, 4 * BAR - 0.4, 3.0, 34)              # nota final (Fa)
    mid.instruments += [piano, pad]
    OUT.mkdir(exist_ok=True)
    mpath = OUT / "music.mid"
    mid.write(str(mpath))
    raw = OUT / "_music_raw.wav"
    subprocess.run(["fluidsynth", "-ni", "-g", "0.9", "-r", "48000", "-F", str(raw), SF2, str(mpath)],
                   check=True, capture_output=True)
    # reverb suave, fundido de entrada/salida y recorte a 15 s
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af",
                    "aecho=0.8:0.6:60|140:0.25|0.18,afade=t=in:d=0.8,afade=t=out:st=13.0:d=2.1,"
                    "atrim=0:15.1,loudnorm=I=-20:TP=-2",
                    "-ar", "48000", str(OUT / "music.wav")], check=True)
    raw.unlink()


if __name__ == "__main__":
    main()

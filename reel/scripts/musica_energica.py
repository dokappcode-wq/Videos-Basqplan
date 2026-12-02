"""Música enérgica original (sin derechos de terceros) para el vídeo de Pagoeta y la mezcla final.

90 BPM, como la rejilla del montaje. La Am – F – C – G, folk-pop con toque vasco (trikitixa en la melodía).
  0 – 4,6 s    zoom: sube la tensión (bajo en corcheas, timbales que crecen, platillo invertido)
  4,6 s        «rompe» cuando entra el collage: bombo a negras, palmas, charles, guitarra, cuerdas y trikitixa
  18,6 s       último plano: golpe final y la música se deja sonar hasta el final

Uso:  python3 reel/scripts/musica_energica.py
      → reel/audio/musica_energica.wav y reel/output/basqplan_pagoeta_completo_musica.mp4
Requiere: pretty_midi, fluidsynth y FluidR3_GM (apt-get install fluidsynth fluid-soundfont-gm).
"""
import subprocess
from pathlib import Path
import pretty_midi as pm

ROOT = Path(__file__).resolve().parents[2]
AUDIO, OUT = ROOT / "reel" / "audio", ROOT / "reel" / "output"
SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
VIDEO = OUT / "basqplan_pagoeta_completo.mp4"
B = 60 / 90
DROP = 4.6                      # entra el collage (fin del zoom menos el fundido)
END_HIT = DROP + 21 * B         # último plano
TOTAL = 22.0

CH = {"Am": (45, [57, 60, 64]), "F": (41, [57, 60, 65]), "C": (48, [55, 60, 64]), "G": (43, [55, 59, 62])}
PROG = ["Am", "F", "C", "G"]
MEL = [[76, 74, 72, 74, 76, None, 79, 76], [77, 76, 74, 72, 74, None, 72, 69],
       [72, 74, 76, 79, 76, 74, 72, None], [74, None, 71, 74, 79, 77, 74, 71]]


def note(inst, p, s, d, v):
    if s >= 0:
        inst.notes.append(pm.Note(velocity=int(max(1, min(127, v))), pitch=p, start=s, end=s + d))


def main():
    m = pm.PrettyMIDI(initial_tempo=90)
    I = lambda prog, name, drum=False: pm.Instrument(program=prog, name=name, is_drum=drum)
    bass, gtr, strings, trik, drums, rev = I(33, "bass"), I(25, "guitar"), I(48, "strings"), I(21, "trikitixa"), \
        I(0, "drums", True), I(119, "reverse")
    # --- subida durante el zoom: corcheas de bajo y timbales que crecen
    t = DROP - 6 * B
    while t < DROP - 0.01:
        k = (t - (DROP - 6 * B)) / (6 * B)
        note(bass, 45, t, B / 2 * 0.9, 70 + 40 * k)
        note(bass, 45, t + B / 2, B / 2 * 0.9, 60 + 40 * k)
        note(drums, 45 if k < 0.5 else 47, t, 0.1, 50 + 60 * k)           # timbales
        if k > 0.5:
            note(drums, 50, t + B / 2, 0.1, 60 + 50 * k)
        t += B
    for i in range(8):                                                     # redoble final
        note(drums, 38, DROP - B + i * B / 8, 0.05, 60 + i * 8)
    note(rev, 60, DROP - 2.0, 2.0, 90)                                     # platillo invertido
    note(strings, 57, DROP - 6 * B, 6 * B, 60)
    # --- parte enérgica: desde el collage hasta el último plano
    bar, t = 0, DROP
    while t < END_HIT - 0.01:
        root, chord = CH[PROG[bar % 4]]
        for b in range(4):
            tb = t + b * B
            if tb >= END_HIT - 0.01:
                break
            note(drums, 36, tb, 0.1, 118)                                  # bombo a negras
            if b in (1, 3):
                note(drums, 39, tb, 0.1, 105)                              # palmas
                note(drums, 38, tb, 0.1, 85)
            for s in range(4):                                             # charles en semicorcheas
                note(drums, 42 if s % 2 == 0 else 44, tb + s * B / 4, 0.05, 75 if s == 0 else 55)
            note(bass, root, tb, B / 2 * 0.85, 105)                        # bajo en corcheas
            note(bass, root + (12 if b % 2 else 0), tb + B / 2, B / 2 * 0.85, 90)
            for s, v in ((0, 95), (0.5, 70), (0.75, 80)):                  # rasgueo de guitarra
                for k, p in enumerate(chord + [chord[0] + 12]):
                    note(gtr, p, tb + s * B + k * 0.012, B * 0.4, v)
        for p in chord:
            note(strings, p, t, 4 * B, 75)
        for i, p in enumerate(MEL[bar % 4]):                               # trikitixa
            if p:
                note(trik, p, t + i * B / 2, B / 2 * 0.95, 100)
        if bar % 2 == 1:
            note(drums, 49, t, 0.5, 100)                                   # platillo cada dos compases
        bar += 1
        t += 4 * B
    note(drums, 49, DROP, 1.0, 120)
    # --- golpe final en el último plano y cola
    for p in (45, 57, 60, 64, 69):
        note(strings, p, END_HIT, TOTAL - END_HIT, 95)
        note(trik, p + 12, END_HIT, 1.2, 90)
    note(bass, 33, END_HIT, 2.5, 120)
    note(drums, 36, END_HIT, 0.2, 127)
    note(drums, 49, END_HIT, 2.0, 127)
    note(drums, 57, END_HIT, 2.0, 110)
    m.instruments += [bass, gtr, strings, trik, drums, rev]
    AUDIO.mkdir(exist_ok=True)
    mid, raw, wav = AUDIO / "musica_energica.mid", AUDIO / "_raw.wav", AUDIO / "musica_energica.wav"
    m.write(str(mid))
    subprocess.run(["fluidsynth", "-ni", "-g", "0.9", "-r", "48000", "-F", str(raw), SF2, str(mid)],
                   check=True, capture_output=True)
    # mezcla: un poco de reverb, compresión y volumen; fundido de salida al final
    chain = f"aecho=0.8:0.5:60:0.15,acompressor=threshold=-14dB:ratio=2.5:attack=5:release=150,atrim=0:{TOTAL}"
    peak = subprocess.run(["ffmpeg", "-i", str(raw), "-af", chain + ",volumedetect", "-f", "null", "-"],
                          capture_output=True, text=True).stderr
    gain = -1.0 - float(peak.split("max_volume:")[1].split("dB")[0])   # pico a -1 dB, sin aplanar la dinámica
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af",
                    chain + f",volume={gain:.2f}dB,afade=t=out:st={TOTAL - 1.8}:d=1.8",
                    "-ar", "48000", str(wav)], check=True)
    raw.unlink()
    dest = OUT / "basqplan_pagoeta_completo_musica.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(VIDEO), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart",
                    str(dest)], check=True)
    print(wav.relative_to(ROOT), dest.relative_to(ROOT))


if __name__ == "__main__":
    main()

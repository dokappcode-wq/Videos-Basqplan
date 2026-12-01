"""Une el zoom de aterrizaje y el collage de Pagoeta en un solo clip (vertical 1080×1920, 30 fps, sin sonido).

  0 – 5,4 s   zoom desde Europa hasta el bosque de Pagoeta (versión de entrada: solo el pin, sin rótulo)
  5,0 s       fundido de 0,4 s mientras el pin se cierra
  5,0 – 22 s  collage por estaciones, que termina con «Pagoeta · PARQUE NATURAL · AIA, GIPUZKOA»

Necesita los dos clips ya generados:
  python3 reel/scripts/map_zoom.py --intro     → reel/output/basqplan_zoom_pagoeta_intro.mp4
  python3 reel/scripts/collage_pagoeta.py      → reel/output/basqplan_collage_pagoeta.mp4
Uso:  python3 reel/scripts/pagoeta_completo.py → reel/output/basqplan_pagoeta_completo.mp4
"""
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "reel" / "output"
ZOOM, COLLAGE = OUT / "basqplan_zoom_pagoeta_intro.mp4", OUT / "basqplan_collage_pagoeta.mp4"
FADE = 0.4


def duration(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                 str(path)], capture_output=True, text=True, check=True).stdout)


def main():
    offset = duration(ZOOM) - FADE
    dest = OUT / "basqplan_pagoeta_completo.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(ZOOM), "-i", str(COLLAGE), "-filter_complex",
                    f"[0:v]settb=AVTB,fps=30[a];[1:v]settb=AVTB,fps=30[b];"
                    f"[a][b]xfade=transition=fade:duration={FADE}:offset={offset:.3f},format=yuv420p[v]",
                    "-map", "[v]", "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-profile:v", "high",
                    "-movflags", "+faststart", str(dest)], check=True)
    print(dest.relative_to(ROOT), f"{duration(dest):.1f} s")


if __name__ == "__main__":
    main()

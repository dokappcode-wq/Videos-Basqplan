"""Collage de vídeos del Parque Natural de Pagoeta (vertical 1080×1920, 30 fps, 12 s, sin sonido).

Material: vídeos oficiales de Iturraran Parketxea (Gipuzkoa Natura), en reel/pagoeta_src/.
Solo planos de naturaleza, patrimonio y manos: sin caras de niños y sin los rótulos de los vídeos originales.

Estructura (rejilla de 90 BPM, 1 tiempo = 0,667 s):
  0 – 4 s      3 franjas que entran una por tiempo; en 2,67 s cambian los tres planos a la vez.
  4 – 6,67 s   2 mitades (arriba / abajo), dos cambios.
  6,67 – 12 s  planos de uno en uno, a todo el ancho, sobre una copia desenfocada de sí mismos.
               Al final, «PARQUE NATURAL DE PAGOETA».

Los originales son de 480×360, así que cada formato está pensado para ampliarlos poco (×2,25 como mucho):
antes de ampliar se limpia el ruido de compresión, y después se enfoca y se añade grano fino.

Uso:  python3 reel/scripts/collage_pagoeta.py   → reel/output/basqplan_collage_pagoeta.mp4
"""
import subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
SRC, OUT, FONTS = ROOT / "reel" / "pagoeta_src", ROOT / "reel" / "output", ROOT / "fonts"
W, H, FPS = 1080, 1920, 30
BEAT = 60 / 90
GOLD, CREAM, NAVY = (201, 168, 107), (247, 243, 236), (16, 24, 37)
GAP = 8                                   # separación entre franjas (navy)

# (vídeo, segundo de inicio en el original) — tramos comprobados sin texto, sin caras y sin fundidos
CLIPS = {
    "cascada":     ("elikadura", 55.6),
    "fuego":       ("agorregi", 25.1),
    "lavandera":   ("animaliak", 32.1),
    "puente":      ("elikadura", 68.1),
    "hierro":      ("agorregi", 30.0),
    "salamandra":  ("animaliak", 42.1),
    "caserio":     ("elikadura", 6.6),
    "amasar":      ("elikadura", 44.1),
    "molino":      ("elikadura", 65.6),
    "pan":         ("elikadura", 87.6),
    "tunel":       ("agorregi", 34.6),
    "pottokas":    ("animaliak", 92.8),
    "sapo":        ("animaliak", 65.6),
    "arroyo":      ("elikadura", 71.1),
}

# Guion: (inicio, fin, disposición, [planos]) — disposición: "3" franjas, "2" mitades, "1" plano único
BANDS3 = [(0, ["cascada", "fuego", "lavandera"]), (4 * BEAT, ["puente", "hierro", "salamandra"])]
A_END = 6 * BEAT                          # 4,0 s
HALVES = [(A_END, ["caserio", "amasar"]), (A_END + 2 * BEAT, ["molino", "pan"])]
B_END = A_END + 4 * BEAT                  # 6,67 s
SINGLES = ["tunel", "pottokas", "sapo", "arroyo"]
SINGLE_LEN = 2 * BEAT
DURATION = B_END + len(SINGLES) * SINGLE_LEN   # 12,0 s
LABEL_AT = DURATION - 1.6
LABEL = "PARQUE NATURAL DE PAGOETA"
CREDIT = "Imágenes: Iturraran Parketxea · Gipuzkoa Natura"
OUT_NAME = "basqplan_collage_pagoeta"


# ------------------------------------------------------------------ lectura de planos
class Clip:
    """Lee un tramo del vídeo ya recortado y ampliado al tamaño (w, h) de su hueco."""
    def __init__(self, name, w, h, length):
        src, start = CLIPS[name]
        n = round(length * FPS) + 2
        vf = (f"hqdn3d=3:2:4:4,crop='min(iw,ih*{w}/{h})':'min(ih,iw*{h}/{w})',"
              f"scale={w}:{h}:flags=lanczos,unsharp=5:5:0.7:5:5:0.0,fps={FPS}")
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{start}", "-i", str(SRC / f"{src}.mp4"),
                              "-frames:v", str(n), "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                             capture_output=True, check=True).stdout
        self.frames = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)

    def at(self, t):
        return self.frames[min(int(t * FPS), len(self.frames) - 1)]


def ease_out(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


# ------------------------------------------------------------------ acabado (como en build_reel.py)
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
_r2 = ((_xx - W / 2) / (W / 2)) ** 2 * 0.8 + ((_yy - H / 2) / (H / 2)) ** 2 * 0.6
VIGNETTE = (1 - 0.18 * np.clip(_r2, 0, 1.5))[..., None]
_rng = np.random.default_rng(7)


def grade(a):
    a = a.astype(np.float32) / 255
    lum = (a * [0.2126, 0.7152, 0.0722]).sum(-1, keepdims=True)
    a = a - 0.10 * (a - a ** 2) * (2 * a - 1)
    a = 0.5 + (a - 0.5) * 1.05
    a = a + np.array([-0.010, 0.004, 0.014]) * (1 - lum) ** 2
    a = a + np.array([0.020, 0.008, -0.014]) * lum ** 2
    g = (a * [0.2126, 0.7152, 0.0722]).sum(-1, keepdims=True)
    a = g + (a - g) * 0.96
    a = a * VIGNETTE + 0.012
    a = a + _rng.normal(0, 0.016, (H // 2, W // 2, 1)).repeat(2, 0).repeat(2, 1)   # grano: disimula la ampliación
    return (np.clip(a, 0, 1) * 255).astype(np.uint8)


def font(name, size):
    return ImageFont.truetype(str(FONTS / name), size)


F_LABEL = font("SpaceGrotesk_500Medium.ttf", 40)
F_CRED = font("SpaceGrotesk_400Regular.ttf", 22)


# ------------------------------------------------------------------ montaje
def build():
    bh3 = (H - 2 * GAP) // 3
    bands = [[Clip(n, W, bh3, (BANDS3[1][0] if k == 0 else A_END) - s + 0.1) for n in names]
             for k, (s, names) in enumerate(BANDS3)]
    bh2 = (H - GAP) // 2
    halves = [[Clip(n, W, bh2, 2 * BEAT + 0.1) for n in names] for s, names in HALVES]
    sh = round(W * 3 / 4)                                     # 4:3 a todo el ancho: 1080×810
    singles = [(Clip(n, W, sh, SINGLE_LEN + 0.1), Clip(n, W // 4, H // 4, SINGLE_LEN + 0.1)) for n in SINGLES]

    def frame(t):
        img = np.empty((H, W, 3), np.uint8)
        img[:] = NAVY
        if t < A_END:
            k = 0 if t < BANDS3[1][0] else 1
            s0 = BANDS3[k][0]
            for i, clip in enumerate(bands[k]):
                y = i * (bh3 + GAP)
                if k == 0:                                        # entrada: una franja por tiempo
                    e = ease_out((t - i * BEAT) / (0.6 * BEAT))
                    if e <= 0:
                        continue
                    dx = round((1 - e) * W * (1 if i % 2 == 0 else -1))
                else:
                    dx = 0
                f = clip.at(t - s0 if k else max(t - i * BEAT, 0))
                if dx >= 0:
                    img[y:y + bh3, dx:] = f[:, :W - dx]
                else:
                    img[y:y + bh3, :W + dx] = f[:, -dx:]
        elif t < B_END:
            k = 0 if t < HALVES[1][0] else 1
            for i, clip in enumerate(halves[k]):
                y = i * (bh2 + GAP)
                img[y:y + bh2] = clip.at(t - HALVES[k][0])
        else:
            k = min(int((t - B_END) / SINGLE_LEN), len(SINGLES) - 1)
            lt = t - B_END - k * SINGLE_LEN
            main, small = singles[k]
            bg = Image.fromarray(small.at(lt)).resize((W, H), Image.BILINEAR).filter(ImageFilter.GaussianBlur(18))
            bg = (np.asarray(bg, np.float32) * 0.55 + np.array(NAVY, np.float32) * 0.45).astype(np.uint8)
            img[:] = bg
            y = (H - sh) // 2 - 60
            img[y:y + sh] = main.at(lt)
        out = Image.fromarray(grade(img))
        d = ImageDraw.Draw(out, "RGBA")
        if t >= LABEL_AT:
            a = ease_out((t - LABEL_AT) / 0.6)
            y = (H - sh) // 2 - 60 + sh + 120 + 20 * (1 - a)
            d.line((W / 2 - 50 * a, y - 46, W / 2 + 50 * a, y - 46), fill=GOLD + (int(255 * a),), width=3)
            d.text((W / 2, y), LABEL, font=F_LABEL, fill=CREAM + (int(255 * a),), anchor="ms")
        d.text((W / 2, H - 36), CREDIT, font=F_CRED, fill=(255, 255, 255, 130), anchor="ms")
        return out

    return frame


def main():
    OUT.mkdir(exist_ok=True)
    print("Preparando planos…", flush=True)
    frame = build()
    dest = OUT / f"{OUT_NAME}.mp4"
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "17",
                            "-pix_fmt", "yuv420p", "-profile:v", "high", "-movflags", "+faststart", str(dest)],
                           stdin=subprocess.PIPE)
    for k in range(round(DURATION * FPS)):
        enc.stdin.write(np.asarray(frame(k / FPS), dtype=np.uint8).tobytes())
    enc.stdin.close()
    enc.wait()
    print(dest.relative_to(ROOT))


if __name__ == "__main__":
    main()

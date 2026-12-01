"""Collage del Parque Natural de Pagoeta por estaciones (vertical 1080×1920, 30 fps, 17,3 s, sin sonido).

Material: el documental «Pagoeta. Los colores de la vida» (Diputación Foral de Gipuzkoa), en
reel/pagoeta_src/colores_de_la_vida.mp4. Solo planos limpios: sin fundidos ni rótulos del original.

Guion (rejilla de 90 BPM, 1 tiempo = 0,667 s):
  0 – 4 s       OTOÑO      3 franjas que entran a ritmo: bosque desde el aire, amanita → petirrojo, hojas rojas
  4 – 8 s       INVIERNO   destello blanco → pottokas en la nieve · árbol nevado + acebo · pottoka entre la argoma
  8 – 12 s      PRIMAVERA  3 franjas: cascada, lavandera cascadeña, salamandra · libélula + mariposa
  12 – 14,7 s   VERANO     hayedo a contraluz · valle con sol
  14,7 – 17,3 s CIERRE     árboles al atardecer con acercamiento lento + «Pagoeta · PARQUE NATURAL · AIA, GIPUZKOA»

Calidad: el original es de 480×360. Cada plano se recorta a su hueco y se amplía con Real-ESRGAN
(red neuronal de superresolución, en ONNX): ×4 en los planos a pantalla completa y ×2 en franjas y mitades,
donde la ampliación final es pequeña. Después se estabiliza el parpadeo entre fotogramas y se añade grano fino.
El escalado es lento (≈15 s por fotograma ×4 en CPU), así que se guarda en reel/sr_cache/ (no se sube al
repositorio): solo se calcula la primera vez o cuando cambia un plano.

Modelos (se descargan solos a reel/sr_models/ desde Hugging Face):
  ×4  imgdesignart/realesrgan-x4-onnx (RealESRGAN_x4plus)    ×2  JoPmt/Real_Esrgan_x2_Onnx_Tflite_Tfjs
Requisitos: pip install onnxruntime; Pillow, NumPy y ffmpeg.

Uso:  python3 reel/scripts/collage_pagoeta.py   → reel/output/basqplan_collage_pagoeta.mp4
"""
import hashlib, subprocess, sys, time, urllib.request
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "reel" / "pagoeta_src" / "colores_de_la_vida.mp4"
OUT, FONTS = ROOT / "reel" / "output", ROOT / "fonts"
CACHE, MODELS = ROOT / "reel" / "sr_cache", ROOT / "reel" / "sr_models"
W, H, FPS, SRC_FPS = 1080, 1920, 30, 25
SW, SH = 480, 360                                   # tamaño del original
SAFE = (7, 3, 471, 357)                             # zona con imagen: el original trae bordes negros (x0, y0, x1, y1)
B = 60 / 90                                         # un tiempo
GOLD, CREAM, NAVY = (201, 168, 107), (247, 243, 236), (16, 24, 37)

MODEL_URLS = {
    "x4": "https://huggingface.co/imgdesignart/realesrgan-x4-onnx/resolve/main/onnx/model.onnx",
    "x2": "https://huggingface.co/JoPmt/Real_Esrgan_x2_Onnx_Tflite_Tfjs/resolve/main/model.onnx",
}

# ------------------------------------------------------------------ planos del documental
# nombre: (segundo de inicio en el original, centro del recorte en x, en y (0–1), balance de color R,G,B)
SHOTS = {
    "otono_aereo":    (65.0, 0.5, 0.5, None),
    "amanita":        (832.0, 0.5, 0.45, None),
    "petirrojo":      (861.0, 0.5, 0.45, None),
    "rojo":           (985.0, 0.5, 0.5, None),
    "pottoka_nieve":  (154.3, 0.47, 0.5, (0.95, 1.0, 1.05)),      # la nieve del original tira a rosa
    "arbol_nieve":    (144.8, 0.5, 0.5, (0.95, 1.0, 1.05)),
    "acebo":          (211.9, 0.5, 0.55, (0.95, 1.0, 1.05)),
    "pottoka_argoma": (207.0, 0.52, 0.5, (0.96, 1.0, 1.04)),
    "cascada":        (628.0, 0.5, 0.5, None),
    "lavandera":      (503.2, 0.55, 0.5, None),
    "salamandra":     (492.0, 0.5, 0.5, None),
    "libelula":       (598.5, 0.42, 0.5, None),
    "mariposa":       (600.9, 0.5, 0.5, None),
    "hayedo_sol":     (612.0, 0.5, 0.5, None),
    "valle":          (781.0, 0.42, 0.5, None),
    "arboles_ocaso":  (520.5, 0.55, 0.5, None),
}

# ------------------------------------------------------------------ huecos
GAP = 9
BANDS = [(0, 0, W, 634), (0, 643, W, 634), (0, 1286, W, 634)]
HALVES = [(0, 0, W, 956), (0, 964, W, 956)]
FULL = (0, 0, W, H)

# (plano, hueco, desde, hasta, entrada, modelo, acercamiento final)
TILES = [
    # OTOÑO
    ("otono_aereo", BANDS[0], 0 * B, 6 * B, "right", "x2", 1.0),
    ("amanita", BANDS[1], 1 * B, 4 * B, "left", "x2", 1.0),
    ("petirrojo", BANDS[1], 4 * B, 6 * B, None, "x2", 1.0),
    ("rojo", BANDS[2], 2 * B, 6 * B, "right", "x2", 1.0),
    # INVIERNO
    ("pottoka_nieve", FULL, 6 * B, 8 * B, None, "x4", 1.03),
    ("arbol_nieve", HALVES[0], 8 * B, 10 * B, None, "x2", 1.0),
    ("acebo", HALVES[1], 8 * B, 10 * B, None, "x2", 1.0),
    ("pottoka_argoma", FULL, 10 * B, 12 * B, None, "x4", 1.03),
    # PRIMAVERA
    ("cascada", BANDS[0], 12 * B, 15 * B, "right", "x2", 1.0),
    ("lavandera", BANDS[1], 12.5 * B, 15 * B, "left", "x2", 1.0),
    ("salamandra", BANDS[2], 13 * B, 15 * B, "right", "x2", 1.0),
    ("libelula", HALVES[0], 15 * B, 18 * B, None, "x2", 1.0),
    ("mariposa", HALVES[1], 15 * B, 18 * B, None, "x2", 1.0),
    # VERANO
    ("hayedo_sol", FULL, 18 * B, 20 * B, None, "x4", 1.03),
    ("valle", FULL, 20 * B, 22 * B, None, "x4", 1.03),
    # CIERRE
    ("arboles_ocaso", FULL, 22 * B, 26 * B, None, "x4", 1.08),
]
DURATION = 26 * B                                   # 17,33 s
FLASH_AT = 6 * B                                    # destello blanco al entrar en el invierno
SEASONS = [(0.9, 3.65, "OTOÑO", "Udazkena"), (4.35, 7.65, "INVIERNO", "Negua"),
           (8.45, 11.65, "PRIMAVERA", "Udaberria"), (12.35, 14.45, "VERANO", "Uda")]
TITLE_AT = 15.25
TITLE, SUBTITLE = "Pagoeta", "PARQUE NATURAL · AIA, GIPUZKOA"
CREDIT = "Imágenes: «Pagoeta. Los colores de la vida» · Diputación Foral de Gipuzkoa"
PREVIEW = "--preview" in sys.argv                   # borrador rápido: ampliación normal en vez de Real-ESRGAN
OUT_NAME = "basqplan_collage_pagoeta" + ("_borrador" if PREVIEW else "")


# ------------------------------------------------------------------ superresolución
_sessions = {}


def session(model):
    if model not in _sessions:
        import onnxruntime as ort
        path = MODELS / f"realesrgan_{model}.onnx"
        if not path.exists():
            MODELS.mkdir(parents=True, exist_ok=True)
            print(f"  descargando modelo {model}…", flush=True)
            urllib.request.urlretrieve(MODEL_URLS[model], path)
        so = ort.SessionOptions()
        _sessions[model] = ort.InferenceSession(str(path), so, providers=["CPUExecutionProvider"])
    return _sessions[model]


def sr_x2(img):
    s = session("x2")
    x = img.astype(np.float32).transpose(2, 0, 1)[None] / 255
    y = s.run(None, {s.get_inputs()[0].name: x})[0][0]
    return (np.clip(y.transpose(1, 2, 0), 0, 1) * 255 + 0.5).astype(np.uint8)


def sr_x4(img, T=64, P=8):
    """El modelo ×4 trabaja en teselas fijas de 64×64: se solapan 8 px para que no se noten las juntas."""
    s = session("x4")
    name = s.get_inputs()[0].name
    h, w, _ = img.shape
    x = img.astype(np.float32) / 255
    xp = np.pad(x, ((P, P + T), (P, P + T), (0, 0)), mode="reflect")
    out = np.zeros((h * 4, w * 4, 3), np.float32)
    S = T - 2 * P
    for y0 in range(0, h, S):
        for x0 in range(0, w, S):
            r = s.run(None, {name: xp[y0:y0 + T, x0:x0 + T].transpose(2, 0, 1)[None]})[0][0].transpose(1, 2, 0)
            hh, ww = min(S, h - y0), min(S, w - x0)
            out[y0 * 4:(y0 + hh) * 4, x0 * 4:(x0 + ww) * 4] = r[P * 4:(P + hh) * 4, P * 4:(P + ww) * 4]
    return (np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)


def crop_box(name, w, h):
    """Recorte del original (en píxeles enteros) con la proporción del hueco, centrado donde indica SHOTS."""
    _, cx, cy, _ = SHOTS[name]
    l, t, r, b = SAFE
    a = w / h
    cw = min(r - l, (b - t) * a)
    ch = cw / a
    x0 = min(max(l + cx * (r - l) - cw / 2, l), r - cw)
    y0 = min(max(t + cy * (b - t) - ch / 2, t), b - ch)
    return int(x0), int(y0), int(cw) // 2 * 2, int(ch) // 2 * 2       # ffmpeg recorta en tamaños pares


class Clip:
    """Fotogramas de un plano, recortados, ampliados con Real-ESRGAN y estabilizados, al tamaño del hueco."""
    def __init__(self, name, rect, length, model):
        start, _, _, wb = SHOTS[name]
        _, _, w, h = rect
        n = int(np.ceil(length * SRC_FPS)) + 2
        x0, y0, cw, ch = crop_box(name, w, h)
        key = hashlib.md5(f"{name}{start}{n}{model}{w}x{h}{x0},{y0},{cw},{ch},v2".encode()).hexdigest()[:12]
        self.dir = CACHE / f"{name}_{model}_{key}"
        self.n, self.w, self.h = n, w, h
        if not (self.dir / "done").exists():
            self.dir.mkdir(parents=True, exist_ok=True)
            raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{start}", "-i", str(SRC), "-frames:v", str(n),
                                  "-vf", f"crop={cw}:{ch}:{x0}:{y0}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                                 capture_output=True, check=True).stdout
            frames = np.frombuffer(raw, np.uint8).reshape(-1, ch, cw, 3)
            prev, t0 = None, time.time()
            for i, f in enumerate(frames):
                if model == "lanczos":
                    up = f
                else:
                    up = sr_x4(f) if model == "x4" else sr_x2(f)
                im = np.asarray(Image.fromarray(up).resize((w, h), Image.LANCZOS), np.float32)
                if wb:
                    im = im * np.array(wb, np.float32)
                if prev is not None:                                   # menos parpadeo donde no hay movimiento
                    d = np.abs(im - prev).mean(-1, keepdims=True)
                    k = 0.45 * np.clip(1 - d / 14, 0, 1)
                    im = im * (1 - k) + prev * k
                prev = im
                Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).save(self.dir / f"{i:04d}.jpg", quality=95)
                if i % 10 == 0:
                    print(f"    {name} ({model}) {i + 1}/{len(frames)}  {time.time() - t0:.0f} s", flush=True)
            (self.dir / "done").write_text("ok")
        self.count = len(list(self.dir.glob("*.jpg")))
        self._last = (None, None)

    def at(self, t):
        i = min(int(t * SRC_FPS), self.count - 1)
        if self._last[0] != i:
            self._last = (i, np.asarray(Image.open(self.dir / f"{i:04d}.jpg").convert("RGB")))
        return self._last[1]


# ------------------------------------------------------------------ acabado
def smooth(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def ease_out(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
_r2 = ((_xx - W / 2) / (W / 2)) ** 2 * 0.8 + ((_yy - H / 2) / (H / 2)) ** 2 * 0.6
VIGNETTE = (1 - 0.18 * np.clip(_r2, 0, 1.5))[..., None]
LOWER = np.clip((_yy - 1250) / 670, 0, 1)[..., None] ** 1.5          # degradado para los rótulos de abajo
_rng = np.random.default_rng(7)


def grade(a, shade):
    a = a.astype(np.float32) / 255
    lum = (a * [0.2126, 0.7152, 0.0722]).sum(-1, keepdims=True)
    a = a - 0.08 * (a - a ** 2) * (2 * a - 1)
    a = 0.5 + (a - 0.5) * 1.04
    a = a + np.array([-0.008, 0.003, 0.012]) * (1 - lum) ** 2
    a = a + np.array([0.016, 0.006, -0.012]) * lum ** 2
    a = a * VIGNETTE + 0.01
    if shade > 0:
        a = a * (1 - 0.62 * shade * LOWER) + np.array(NAVY) / 255 * 0.62 * shade * LOWER
    a = a + _rng.normal(0, 0.011, (H // 2, W // 2, 1)).repeat(2, 0).repeat(2, 1)
    return (np.clip(a, 0, 1) * 255).astype(np.uint8)


def font(name, size):
    return ImageFont.truetype(str(FONTS / name), size)


F_SEASON = font("Fraunces_400Regular_Italic.ttf", 92)
F_SMALL = font("SpaceGrotesk_500Medium.ttf", 32)
F_TITLE = font("Fraunces_400Regular_Italic.ttf", 150)
F_SUB = font("SpaceGrotesk_500Medium.ttf", 36)
F_CRED = font("SpaceGrotesk_400Regular.ttf", 21)


def spaced(d, xy, text, fnt, fill, track=6):
    """Texto centrado con espaciado entre letras (versalitas de la marca)."""
    widths = [d.textlength(c, font=fnt) for c in text]
    total = sum(widths) + track * (len(text) - 1)
    x = xy[0] - total / 2
    for c, w_ in zip(text, widths):
        d.text((x, xy[1]), c, font=fnt, fill=fill, anchor="ls")
        x += w_ + track


def label_alpha(t, t0, t1):
    return min(ease_out((t - t0) / 0.45), 1 - smooth((t - (t1 - 0.35)) / 0.35)) if t0 <= t <= t1 else 0.0


# ------------------------------------------------------------------ montaje
def main():
    OUT.mkdir(exist_ok=True)
    print("Ampliando planos con Real-ESRGAN (la primera vez tarda)…", flush=True)
    clips = []
    for name, rect, t0, t1, enter, model, push in TILES:
        clips.append(Clip(name, rect, t1 - t0 + 0.1, "lanczos" if PREVIEW else model))

    def frame(t):
        img = np.empty((H, W, 3), np.uint8)
        img[:] = NAVY
        for (name, (x, y, w, h), t0, t1, enter, model, push), clip in zip(TILES, clips):
            if not (t0 <= t < t1):
                continue
            f = clip.at(t - t0)
            if push > 1.0:                                     # acercamiento lento y continuo
                z = 1 + (push - 1) * smooth((t - t0) / (t1 - t0))
                cw, ch = w / z, h / z
                f = np.asarray(Image.fromarray(f).resize((w, h), Image.BICUBIC,
                                                         box=((w - cw) / 2, (h - ch) / 2, (w + cw) / 2, (h + ch) / 2)))
            dx = 0
            if enter:
                e = ease_out((t - t0) / (0.55 * B))
                dx = round((1 - e) * W * (1 if enter == "right" else -1))
            if dx >= 0:
                img[y:y + h, x + dx:x + w] = f[:, :w - dx]
            else:
                img[y:y + h, x:x + w + dx] = f[:, -dx:]
        # rótulos
        sa = max([label_alpha(t, a, b) for a, b, _, _ in SEASONS] + [0.0])
        ta = ease_out((t - TITLE_AT) / 0.7) if t >= TITLE_AT else 0.0
        out = Image.fromarray(grade(img, max(sa, ta)))
        d = ImageDraw.Draw(out, "RGBA")
        k = t - FLASH_AT                                        # destello blanco: la nieve
        if -0.1 <= k <= 0.35:
            fa = smooth((k + 0.1) / 0.1) if k < 0 else 1 - smooth(k / 0.35)
            d.rectangle((0, 0, W, H), fill=(255, 255, 255, int(230 * fa)))
        for a, b, small, big in SEASONS:
            al = label_alpha(t, a, b)
            if al > 0:
                rise = 18 * (1 - ease_out((t - a) / 0.45))
                spaced(d, (W / 2, 1626 + rise), small, F_SMALL, GOLD + (int(255 * al),))
                d.text((W / 2, 1738 + rise), big, font=F_SEASON, fill=CREAM + (int(255 * al),), anchor="ms")
        if ta > 0:
            y = 1660 + 30 * (1 - ta)
            d.text((W / 2, y), TITLE, font=F_TITLE, fill=CREAM + (int(255 * ta),), anchor="ms")
            a2 = ease_out((t - TITLE_AT - 0.3) / 0.6)
            d.line((W / 2 - 60 * a2, y + 46, W / 2 + 60 * a2, y + 46), fill=GOLD + (int(255 * a2),), width=3)
            if a2 > 0:
                spaced(d, (W / 2, y + 112), SUBTITLE, F_SUB, GOLD + (int(255 * a2),), track=3)
        d.text((W / 2, H - 30), CREDIT, font=F_CRED, fill=(255, 255, 255, 120), anchor="ms")
        return out

    dest = OUT / f"{OUT_NAME}.mp4"
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "16",
                            "-pix_fmt", "yuv420p", "-profile:v", "high", "-movflags", "+faststart", str(dest)],
                           stdin=subprocess.PIPE)
    print("Montando…", flush=True)
    for i in range(round(DURATION * FPS)):
        enc.stdin.write(np.asarray(frame(i / FPS), dtype=np.uint8).tobytes())
    enc.stdin.close()
    enc.wait()
    print(dest.relative_to(ROOT))


if __name__ == "__main__":
    sys.exit(main())

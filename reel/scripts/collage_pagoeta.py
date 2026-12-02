"""Collage de las experiencias de Iturraran en el Parque Natural de Pagoeta (vertical 1080×1920, 30 fps, 17,3 s).

Vende las tres experiencias (apicultura, taller de pan y ferrería y molino de Agorregi) además del sitio:
  0 – 4 s       EL SITIO      3 franjas que entran a ritmo: bosque desde el aire, hayedo a contraluz, cascada
  4 – 6,7 s     APICULTURA    apicultor sacando un cuadro (vídeo) · cuadro lleno de abejas (4K)
  6,7 – 10 s    PAN           manos amasando (4K) · hogazas artesanas (4K)
  10 – 14 s     OFICIOS       fragua al rojo · martinete forjando una barra · molino de Agorregi en el bosque
  14 – 17,3 s   CIERRE        caserío Iturraran + logotipo + «Iturraran · APICULTURA · PAN · OFICIOS»
Sin sonido. Ver pagoeta_completo.py para unirlo al zoom de entrada.

Material (reel/pagoeta_src/):
  colores_de_la_vida.mp4   documental «Pagoeta. Los colores de la vida» (Diputación Foral de Gipuzkoa)
  erleak, elikadura, agorregi.mp4   vídeos de las visitas de Iturraran Parketxea (Gipuzkoa Natura)
Solo se usan tramos sin rótulos ni fundidos, y ninguno con caras de niños.

Calidad: los originales son de 480×360. Hay dos tipos de plano:
  - vídeo: cada fotograma se recorta a su hueco y se amplía con Real-ESRGAN ×2 (franjas y mitades);
  - foto fija (muchas imágenes de Iturraran son fotos): se amplía una sola vez con Real-ESRGAN ×4 y se anima
    con un acercamiento lento, así puede ir a pantalla completa con nitidez.
Después se reduce el parpadeo entre fotogramas y se añade grano fino. Todo lo ampliado se guarda en
reel/sr_cache/ (no se sube): solo se calcula la primera vez o cuando cambia un plano.

Modelos (se descargan solos a reel/sr_models/ desde Hugging Face):
  ×4  imgdesignart/realesrgan-x4-onnx (RealESRGAN_x4plus)    ×2  JoPmt/Real_Esrgan_x2_Onnx_Tflite_Tfjs
Requisitos: pip install onnxruntime; Pillow, NumPy y ffmpeg.

Uso:  python3 reel/scripts/collage_pagoeta.py             → reel/output/basqplan_collage_pagoeta.mp4
      python3 reel/scripts/collage_pagoeta.py --preview   → borrador rápido sin IA (_borrador.mp4)
"""
import hashlib, subprocess, sys, time, urllib.request
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from logo import render_logo  # noqa: E402

SRC, OUT, FONTS = ROOT / "reel" / "pagoeta_src", ROOT / "reel" / "output", ROOT / "fonts"
CACHE, MODELS = ROOT / "reel" / "sr_cache", ROOT / "reel" / "sr_models"
LOGO_SVG = ROOT / "brand/web/assets/logo/basqplan-symbol-duo.svg"   # versión oficial para fondo oscuro
W, H, FPS, SRC_FPS = 1080, 1920, 30, 25
B = 60 / 90                                         # un tiempo (rejilla de 90 BPM, como el Reel)
GOLD, CREAM, NAVY = (201, 168, 107), (247, 243, 236), (16, 24, 37)
PREVIEW = "--preview" in sys.argv                   # borrador rápido: ampliación normal en vez de Real-ESRGAN

MODEL_URLS = {
    "x4": "https://huggingface.co/imgdesignart/realesrgan-x4-onnx/resolve/main/onnx/model.onnx",
    "x2": "https://huggingface.co/JoPmt/Real_Esrgan_x2_Onnx_Tflite_Tfjs/resolve/main/model.onnx",
}

# ------------------------------------------------------------------ planos
# nombre: (vídeo, segundo, "video" o "foto", centro del encuadre x, y (0–1))
DOC = "colores_de_la_vida"
SHOTS = {
    # el sitio (documental)
    "otono_aereo":  (DOC, 65.0, "video", 0.5, 0.5),
    "otono_aereo4": (DOC, 65.0, "video4", 0.5, 0.5),         # pantalla completa: Real-ESRGAN ×4 por fotograma
    "cascada":      (DOC, 627.85, "video", 0.5, 0.5),
    "hayedo_sol":   (DOC, 612.0, "video", 0.5, 0.45),
    # apicultura
    "apicultores":  ("erleak", 32.5, "foto", 0.5, 0.5),       # caras tapadas por el velo
    "abeja":        ("erleak", 23.25, "foto", 0.55, 0.5),
    "panal":        ("erleak", 69.6, "foto", 0.4, 0.4),      # se limpia con panal_limpio()
    "bosque_hd":    ("pexels/bosque_17388064.mp4", 1.0, "hd", 0.5, 0.5),
    # apicultura y forja (vídeos verticales de Pexels, licencia Pexels: uso comercial libre)
    "apicultor_hd": ("pexels/apicultor_17277692.mp4", 2.2, "hd", 0.5, 0.5),
    "abejas_hd":    ("pexels/abejas_12965676.mp4", 0.3, "hd", 0.5, 0.5),
    "fragua_hd":    ("pexels/fragua_5846395.mp4", 2.0, "hd", 0.5, 0.5),
    "martinete_hd": ("pexels/martinete_5846318.mp4", 3.5, "hd", 0.5, 0.5),
    # pan (vídeos 4K verticales de Pexels, licencia Pexels: uso comercial libre)
    "amasar_hd":    ("pexels/pan_5952083.mp4", 12.0, "hd", 0.5, 0.5),
    "panes_hd":     ("pexels/pan_5757795.mp4", 1.0, "hd", 0.5, 0.5),
    # pan (material anterior de Iturraran, ya no se usa)
    "amasar":       ("elikadura", 43.9, "video", 0.45, 0.5),
    "grano":        ("agorregi", 32.4, "video", 0.35, 0.5),
    "panes":        ("elikadura", 48.5, "foto", 0.5, 0.5),
    "mesa_pan":     ("elikadura", 88.5, "foto", 0.42, 0.55),
    # ferrería y molino de Agorregi
    "herrero":      ("agorregi", 26.8, "video", 0.55, 0.5),
    "reja_agua":    ("agorregi", 15.85, "video", 0.5, 0.5),
    "tunel":        ("agorregi", 34.35, "video", 0.5, 0.5),
    "hierro":       ("agorregi", 30.22, "video", 0.5, 0.5),
    "fuego":        ("agorregi", 24.85, "video", 0.5, 0.5),
    "molino":       ("elikadura", 66.0, "foto", 0.3, 0.6),
    # cierre
    "molino_final": ("fotos/molino_arroyo.png", 0, "local", 0.5, 0.5),   # foto aportada; se amplía ×4
    "caserio":      ("elikadura", 8.0, "foto", 0.6, 0.45),     # encuadre que deja fuera al grupo de visitantes
}

GAIN = {"herrero": 1.3, "fuego": 1.25}             # planos que se aclaran (el interior de la ferrería es muy oscuro)
DROP_DARK = {"hierro"}                              # planos con un corte a negro en medio: se quitan esos fotogramas

# ------------------------------------------------------------------ huecos y guion
GAP = 9
BANDS = [(0, 0, W, 634), (0, 643, W, 634), (0, 1286, W, 634)]
HALVES = [(0, 0, W, 956), (0, 964, W, 956)]
FULL = (0, 0, W, H)

# (plano, hueco, desde, hasta, entrada, acercamiento (inicio, fin))
TILES = [
    # EL SITIO: 3 franjas que entran a ritmo (en franjas, el original de baja resolución se nota menos)
    ("otono_aereo", BANDS[0], 0 * B, 6 * B, "right", (1, 1)),
    ("hayedo_sol", BANDS[1], 1 * B, 6 * B, "left", (1, 1)),
    ("cascada", BANDS[2], 2 * B, 6 * B, "right", (1, 1)),
    # APICULTURA
    ("apicultor_hd", FULL, 6 * B, 8 * B, None, (1, 1)),
    ("abejas_hd", FULL, 8 * B, 10 * B, None, (1, 1)),
    # PAN
    ("amasar_hd", FULL, 10 * B, 12.5 * B, None, (1, 1)),
    ("panes_hd", FULL, 12.5 * B, 15 * B, None, (1, 1)),
    # OFICIOS
    ("fragua_hd", FULL, 15 * B, 17 * B, None, (1, 1)),
    ("martinete_hd", FULL, 17 * B, 19 * B, None, (1, 1)),
    ("bosque_hd", FULL, 19 * B, 21 * B, None, (1.0, 1.06)),      # el arroyo, donde estaba el molino
    # CIERRE
    ("molino_final", FULL, 21 * B, 26 * B, None, (1.12, 1.0)),
]
DURATION = 26 * B                                   # 17,3 s
LABELS = [(0.9, 3.65, "PARQUE NATURAL", "Pagoeta"), (4.3, 6.45, "APICULTURA", "Erleen sekretuak"),
          (6.95, 9.8, "TALLER DE PAN", "Ogia egin"), (10.3, 13.8, "FERRERÍA Y MOLINO", "Agorregi")]
END_AT = 21 * B + 0.45                              # entra el bloque final
TITLE, TAGLINE, PLACE = "Iturraran", "APICULTURA · PAN · OFICIOS", "Parque Natural de Pagoeta · Aia"
CREDIT = "Imágenes: Iturraran Parketxea – Gipuzkoa Natura · «Pagoeta. Los colores de la vida», Diputación Foral de Gipuzkoa"
SOLO_TITULO = True                                  # sin rótulos, créditos ni logotipo: solo TITLE_ONLY al final
TITLE_ONLY, TITLE_ONLY_AT = "", 21 * B + 0.3        # vacío: el título va en el zoom de entrada (map_zoom.py --intro)
OUT_NAME = "basqplan_collage_pagoeta" + ("_borrador" if PREVIEW else "")


# ------------------------------------------------------------------ lectura del original
def grab(src, t, n=1):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t}", "-i", str(SRC / f"{src}.mp4"), "-frames:v", str(n),
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, 360, 480, 3)


def safe_box(src, t):
    """Zona con imagen: los originales traen bordes negros (y las fotos verticales, franjas a los lados)."""
    if src == DOC:
        return 7, 3, 471, 357
    f = grab(src, t)[0].astype(np.float32).mean(-1)
    cols, rows = np.where(f.mean(0) > 18)[0], np.where(f.mean(1) > 18)[0]
    x0, x1, y0, y1 = cols[0] + 3, cols[-1] - 2, rows[0] + 3, rows[-1] - 2
    return int(x0), int(y0), int(x0 + (x1 - x0) // 2 * 2), int(y0 + (y1 - y0) // 2 * 2)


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
        _sessions[model] = ort.InferenceSession(str(path), providers=["CPUExecutionProvider"])
    return _sessions[model]


def sr_x2(img):
    s = session("x2")
    y = s.run(None, {s.get_inputs()[0].name: img.astype(np.float32).transpose(2, 0, 1)[None] / 255})[0][0]
    return (np.clip(y.transpose(1, 2, 0), 0, 1) * 255 + 0.5).astype(np.uint8)


def sr_x4(img, T=64, P=8):
    """El modelo ×4 trabaja en teselas fijas de 64×64: se solapan 8 px para que no se noten las juntas."""
    s = session("x4")
    name = s.get_inputs()[0].name
    h, w, _ = img.shape
    xp = np.pad(img.astype(np.float32) / 255, ((P, P + T), (P, P + T), (0, 0)), mode="reflect")
    out = np.zeros((h * 4, w * 4, 3), np.float32)
    S = T - 2 * P
    for y0 in range(0, h, S):
        for x0 in range(0, w, S):
            r = s.run(None, {name: xp[y0:y0 + T, x0:x0 + T].transpose(2, 0, 1)[None]})[0][0].transpose(1, 2, 0)
            hh, ww = min(S, h - y0), min(S, w - x0)
            out[y0 * 4:(y0 + hh) * 4, x0 * 4:(x0 + ww) * 4] = r[P * 4:(P + hh) * 4, P * 4:(P + ww) * 4]
    return (np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)


def fit_box(iw, ih, w, h, cx, cy, z=1.0):
    """Recorte con la proporción del hueco (w×h) dentro de una imagen iw×ih, centrado en (cx, cy), ampliado z."""
    a = w / h
    cw = min(iw, ih * a) / z
    ch = cw / a
    x0 = min(max(cx * iw - cw / 2, 0), iw - cw)
    y0 = min(max(cy * ih - ch / 2, 0), ih - ch)
    return x0, y0, x0 + cw, y0 + ch


class VideoClip:
    """Tramo de vídeo recortado a su hueco, ampliado ×2 con Real-ESRGAN y estabilizado."""
    def __init__(self, name, rect, length):
        src, start, _, cx, cy = SHOTS[name]
        _, _, w, h = rect
        n = int(np.ceil(length * SRC_FPS)) + (10 if name in DROP_DARK else 2)
        l, t, r, b = safe_box(src, start)
        x0, y0, x1, y1 = fit_box(r - l, b - t, w, h, cx, cy)
        crop = (l + int(x0), t + int(y0), int(x1 - x0) // 2 * 2, int(y1 - y0) // 2 * 2)
        model = "lanczos" if PREVIEW else ("x4" if SHOTS[name][2] == "video4" else "x2")
        key = hashlib.md5(f"{src}{start}{n}{model}{w}x{h}{crop}v3".encode()).hexdigest()[:12]
        self.dir = CACHE / f"{name}_{model}_{key}"
        if not (self.dir / "done").exists():
            self.dir.mkdir(parents=True, exist_ok=True)
            frames = grab(src, start, n)[:, crop[1]:crop[1] + crop[3], crop[0]:crop[0] + crop[2]]
            if name in DROP_DARK:
                frames = [f for f in frames if f.mean() > 12]
            prev, t0 = None, time.time()
            for i, f in enumerate(frames):
                up = f if PREVIEW else (sr_x4 if model == "x4" else sr_x2)(np.ascontiguousarray(f))
                im = np.asarray(Image.fromarray(up).resize((w, h), Image.LANCZOS), np.float32)
                if prev is not None:                                   # menos parpadeo donde no hay movimiento
                    d = np.abs(im - prev).mean(-1, keepdims=True)
                    k = 0.45 * np.clip(1 - d / 14, 0, 1)
                    im = im * (1 - k) + prev * k
                prev = im
                Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).save(self.dir / f"{i:04d}.jpg", quality=95)
                if i % 10 == 0:
                    print(f"    {name} (vídeo {model}) {i + 1}/{len(frames)}  {time.time() - t0:.0f} s", flush=True)
            (self.dir / "done").write_text("ok")
        self.count = len(list(self.dir.glob("*.jpg")))
        self._last = (None, None)

    def at(self, t, z=1.0):
        i = min(int(t * SRC_FPS), self.count - 1)
        if self._last[0] != i:
            self._last = (i, np.asarray(Image.open(self.dir / f"{i:04d}.jpg").convert("RGB")))
        f = self._last[1]
        if z == 1.0:
            return f
        h, w = f.shape[:2]
        cw, ch = w / z, h / z
        return np.asarray(Image.fromarray(f).resize((w, h), Image.BICUBIC,
                                                    box=((w - cw) / 2, (h - ch) / 2, (w + cw) / 2, (h + ch) / 2)))


class LocalStill:
    """Foto local (reel/...): se amplía una vez ×4 con Real-ESRGAN y se anima con un acercamiento lento."""
    def __init__(self, name, rect, length):
        path, _, _, cx, cy = SHOTS[name]
        out = CACHE / f"{name}_local_x4.png"
        if not out.exists():
            CACHE.mkdir(parents=True, exist_ok=True)
            f = np.asarray(Image.open(ROOT / "reel" / path).convert("RGB"))
            Image.fromarray(sr_x4(np.ascontiguousarray(f))).save(out)
        self.img = Image.open(out).convert("RGB")
        self.size, self.c = rect[2:], (cx, cy)

    def at(self, t, z=1.0):
        w, h = self.size
        return np.asarray(self.img.resize((w, h), Image.LANCZOS,
                                          box=fit_box(self.img.width, self.img.height, w, h, *self.c, z)))


class HDClip:
    """Vídeo ya en alta resolución (p. ej. 4K de Pexels): se recorta y reduce a su hueco, sin superresolución."""
    def __init__(self, name, rect, length):
        path, start, _, cx, cy = SHOTS[name]
        _, _, w, h = rect
        vf = (f"scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,"
              f"crop={w}:{h}:(iw-{w})*{cx}:(ih-{h})*{cy},fps={FPS}")
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{start}", "-i", str(ROOT / "reel" / path),
                              "-t", f"{length + 0.2}", "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                             capture_output=True, check=True).stdout
        self.frames = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
        print(f"    {name} (HD) {len(self.frames)} fotogramas", flush=True)

    def at(self, t, z=1.0):
        f = self.frames[min(int(t * FPS), len(self.frames) - 1)]
        if z == 1.0:
            return f
        h, w = f.shape[:2]
        cw, ch = w / z, h / z
        return np.asarray(Image.fromarray(f).resize((w, h), Image.BICUBIC,
                                                    box=((w - cw) / 2, (h - ch) / 2, (w + cw) / 2, (h + ch) / 2)))


def panal_limpio():
    """La foto del panal nunca sale limpia: «Sentitu» se desvanece mientras entra «eta zaindu ditzagun», en la
    misma zona. Se toma la forma exacta de cada texto (del fotograma en que se ve fuerte) y cada píxel se coge
    del fotograma en que su texto no está; donde se cruzan, del punto medio, en que los dos son casi invisibles."""
    from PIL import ImageFilter
    g = lambda tt: grab("erleak", tt)[0].astype(np.float32)

    def soft(m):
        im = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))
        return np.asarray(im.filter(ImageFilter.GaussianBlur(1.5)), np.float32)[..., None] / 255
    late, mid, early = g(69.6), g(69.44), g(69.28)
    md = soft(np.abs(g(70.6) - late).max(-1) > 22)              # «ditzagun»
    ms = soft(np.abs(g(68.85) - early).max(-1) > 22)            # «Sentitu»
    both = md * ms
    return np.clip(late * (1 - md) + early * (md - both) + mid * both, 0, 255).astype(np.uint8)


CLEAN = {"panal": panal_limpio}


class StillClip:
    """Foto fija: se amplía una vez ×4 con Real-ESRGAN y se anima con un acercamiento lento."""
    def __init__(self, name, rect, length):
        src, start, _, cx, cy = SHOTS[name]
        l, t, r, b = safe_box(src, start)
        model = "lanczos" if PREVIEW else "x4"
        key = hashlib.md5(f"{src}{start}{(l, t, r, b)}{model}{name in CLEAN}v3".encode()).hexdigest()[:12]
        path = CACHE / f"{name}_foto_{model}_{key}.png"
        if not path.exists():
            CACHE.mkdir(parents=True, exist_ok=True)
            f = CLEAN[name]() if name in CLEAN else grab(src, start)[0]
            f = np.ascontiguousarray(f[t:b, l:r])
            t0 = time.time()
            up = np.asarray(Image.fromarray(f).resize((f.shape[1] * 4, f.shape[0] * 4), Image.LANCZOS)) \
                if PREVIEW else sr_x4(f)
            Image.fromarray(up).save(path)
            print(f"    {name} (foto ×4) {time.time() - t0:.0f} s", flush=True)
        self.img = Image.open(path).convert("RGB")
        self.size, self.c = rect[2:], (cx, cy)

    def at(self, t, z=1.0):
        w, h = self.size
        box = fit_box(self.img.width, self.img.height, w, h, *self.c, z)
        return np.asarray(self.img.resize((w, h), Image.LANCZOS, box=box))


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
LOWER = np.clip((_yy - 1180) / 740, 0, 1)[..., None] ** 1.4          # degradado para los rótulos de abajo
_rng = np.random.default_rng(7)


def grade(a, shade):
    a = a.astype(np.float32) / 255
    lum = (a * [0.2126, 0.7152, 0.0722]).sum(-1, keepdims=True)
    a = a - 0.08 * (a - a ** 2) * (2 * a - 1)                         # curva en S suave
    a = 0.5 + (a - 0.5) * 1.04
    a = a + np.array([-0.008, 0.003, 0.012]) * (1 - lum) ** 2          # sombras frías
    a = a + np.array([0.016, 0.006, -0.012]) * lum ** 2                # luces cálidas
    a = a * VIGNETTE + 0.01
    if shade > 0:
        a = a * (1 - 0.8 * shade * LOWER) + np.array(NAVY) / 255 * 0.8 * shade * LOWER
    a = a + _rng.normal(0, 0.011, (H // 2, W // 2, 1)).repeat(2, 0).repeat(2, 1)
    return (np.clip(a, 0, 1) * 255).astype(np.uint8)


def font(name, size):
    return ImageFont.truetype(str(FONTS / name), size)


F_LABEL_BIG = font("Fraunces_400Regular_Italic.ttf", 88)
F_SMALL = font("SpaceGrotesk_500Medium.ttf", 32)
F_TITLE = font("Fraunces_400Regular_Italic.ttf", 150)
F_TAG = font("SpaceGrotesk_500Medium.ttf", 34)
F_PLACE = font("Fraunces_400Regular_Italic.ttf", 42)
F_CRED = font("SpaceGrotesk_400Regular.ttf", 17)
F_NEUTRAL = font("Montserrat_500Medium.ttf", 92)      # letra neutra para el título
LOGO = render_logo(150, svg=LOGO_SVG)


def spaced(d, xy, text, fnt, fill, track=6):
    """Texto centrado con espaciado entre letras (versalitas de la marca)."""
    widths = [d.textlength(c, font=fnt) for c in text]
    x = xy[0] - (sum(widths) + track * (len(text) - 1)) / 2
    for c, w_ in zip(text, widths):
        d.text((x, xy[1]), c, font=fnt, fill=fill, anchor="ls")
        x += w_ + track


def label_alpha(t, t0, t1):
    return min(ease_out((t - t0) / 0.45), 1 - smooth((t - (t1 - 0.35)) / 0.35)) if t0 <= t <= t1 else 0.0


# ------------------------------------------------------------------ montaje
def main():
    OUT.mkdir(exist_ok=True)
    print("Preparando planos (la primera vez se amplían con Real-ESRGAN y tarda)…", flush=True)
    kinds = {"foto": StillClip, "hd": HDClip, "video": VideoClip, "video4": VideoClip, "local": LocalStill}
    clips = [kinds[SHOTS[n][2]](n, rect, t1 - t0 + 0.1) for n, rect, t0, t1, _, _ in TILES]

    def frame(t):
        img = np.empty((H, W, 3), np.uint8)
        img[:] = NAVY
        for (name, (x, y, w, h), t0, t1, enter, (z0, z1)), clip in zip(TILES, clips):
            if not (t0 <= t < t1):
                continue
            f = clip.at(t - t0, z0 + (z1 - z0) * smooth((t - t0) / (t1 - t0)))
            if name in GAIN:
                f = np.clip(f.astype(np.float32) * GAIN[name], 0, 255).astype(np.uint8)
            dx = 0
            if enter:
                e = ease_out((t - t0) / (0.55 * B))
                dx = round((1 - e) * W * (1 if enter == "right" else -1))
            if dx >= 0:
                img[y:y + h, x + dx:x + w] = f[:, :w - dx]
            else:
                img[y:y + h, x:x + w + dx] = f[:, -dx:]
        if SOLO_TITULO:                                                # versión sin textos: solo «Pagoeta basoa»
            ta = ease_out((t - TITLE_ONLY_AT) / 0.8) if t >= TITLE_ONLY_AT else 0.0
            out = Image.fromarray(grade(img, 0.55 * ta if TITLE_ONLY else 0.0))
            if ta > 0 and TITLE_ONLY:
                d = ImageDraw.Draw(out, "RGBA")
                d.text((W / 2, 1640 + 24 * (1 - ta)), TITLE_ONLY, font=F_NEUTRAL, fill=(255, 255, 255, int(255 * ta)),
                       anchor="ms")
            return out
        la = max([label_alpha(t, a, b) for a, b, _, _ in LABELS] + [0.0])
        ea = ease_out((t - END_AT) / 0.7) if t >= END_AT else 0.0
        out = Image.fromarray(grade(img, max(la, ea * 1.1)))
        d = ImageDraw.Draw(out, "RGBA")
        for a, b, small, big in LABELS:
            al = label_alpha(t, a, b)
            if al > 0:
                rise = 18 * (1 - ease_out((t - a) / 0.45))
                spaced(d, (W / 2, 1636 + rise), small, F_SMALL, GOLD + (int(255 * al),))
                d.text((W / 2, 1746 + rise), big, font=F_LABEL_BIG, fill=CREAM + (int(255 * al),), anchor="ms")
        if ea > 0:                                                     # bloque final: marca + experiencias
            lg = LOGO.copy()
            lg.putalpha(lg.getchannel("A").point(lambda v: int(v * ea)))
            out = out.convert("RGBA")
            out.alpha_composite(lg, ((W - lg.width) // 2, int(1268 + 24 * (1 - ea))))
            out = out.convert("RGB")
            d = ImageDraw.Draw(out, "RGBA")
            y = 1570 + 30 * (1 - ea)
            d.text((W / 2, y), TITLE, font=F_TITLE, fill=CREAM + (int(255 * ea),), anchor="ms")
            a2 = ease_out((t - END_AT - 0.35) / 0.6)
            if a2 > 0:
                d.line((W / 2 - 60 * a2, y + 44, W / 2 + 60 * a2, y + 44), fill=GOLD + (int(255 * a2),), width=3)
                spaced(d, (W / 2, y + 112), TAGLINE, F_TAG, GOLD + (int(255 * a2),), track=4)
            a3 = ease_out((t - END_AT - 0.7) / 0.6)
            if a3 > 0:
                d.text((W / 2, y + 180), PLACE, font=F_PLACE, fill=CREAM + (int(235 * a3),), anchor="ms")
        d.text((W / 2, H - 28), CREDIT, font=F_CRED, fill=(255, 255, 255, 115), anchor="ms")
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

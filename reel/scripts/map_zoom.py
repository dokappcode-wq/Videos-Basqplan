"""Zoom desde el espacio hasta el bosque de Pagoeta (efecto «Google Earth»), vertical 1080×1920, 30 fps.

La cámara cae en vertical sobre el destino: empieza viendo media Europa y termina sobre las copas del
bosque del Parque Natural de Pagoeta (Aia, Gipuzkoa). Al final aparece un pin dorado y el rótulo.

Imágenes (las dos con licencia CC BY 4.0, que permite el uso comercial con atribución):
  - Hasta el nivel 13: Sentinel-2 cloudless 2016 de EOX (s2maps.eu), datos Copernicus Sentinel modificados.
  - Del nivel 14 en adelante: ortofoto PNOA © Instituto Geográfico Nacional (www.ign.es).
  Donde el PNOA no tiene imagen (el mar) se usa Sentinel-2 ampliado.
La atribución va escrita en pequeño en el propio vídeo.

Las teselas se guardan en reel/tiles_cache/ (no se sube al repositorio), así que solo se descargan la primera vez.

Uso:  python3 reel/scripts/map_zoom.py      → reel/output/basqplan_zoom_pagoeta.mp4 (sin sonido)
Requisitos: Python 3 con Pillow y NumPy, y ffmpeg. Red: tiles.maps.eox.at y www.ign.es.
"""
import io, math, subprocess, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
FONTS, OUT, CACHE = ROOT / "fonts", ROOT / "reel" / "output", ROOT / "reel" / "tiles_cache"
W, H, FPS = 1080, 1920, 30

# ------------------------------------------------------------------ guion (cámbialo aquí)
TARGET = (43.2377, -2.1712)      # centro del bosque de Pagoeta (lat, lon)
Z_START, Z_END = 4.6, 16.2       # 4.6 ≈ media Europa en vertical · 16.2 ≈ 1,4 km de ancho de pantalla
ZOOM_LEN = 3.0                   # segundos que dura la caída
DURATION = 4.4                   # total (el resto es el plano final con el rótulo)
TITLE_AT = 2.7                   # entra el rótulo
LANDING = 3.5                      # curva de «aterrizaje»: sale a toda velocidad y frena (más alto = frenada más larga)
INTRO = "--intro" in sys.argv    # versión de entrada para el collage: solo el pin, sin rótulo
if INTRO:
    DURATION = 5.0                    # plano final con el punto y «Pagoeta basoa» algo más largo
TITLE = "Pagoeta"
SUBTITLE = "PARQUE NATURAL · AIA, GIPUZKOA"
SUBFRAMES = 1                    # >1 añade desenfoque de movimiento (sub-fotogramas promediados)
OUT_NAME = "basqplan_zoom_pagoeta" + ("_intro" if INTRO else "")

GOLD, CREAM, NAVY = (201, 168, 107), (247, 243, 236), (16, 24, 37)

# ------------------------------------------------------------------ fuentes de teselas
EOX_URL = "https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless_3857/default/g/{z}/{y}/{x}.jpg"
IGN_URL = ("https://www.ign.es/wmts/pnoa-ma?request=GetTile&service=WMTS&VERSION=1.0.0"
           "&Layer=OI.OrthoimageCoverage&Style=default&Format=image/jpeg"
           "&TileMatrixSet=GoogleMapsCompatible&TileMatrix={z}&TileRow={y}&TileCol={x}")
EOX_MAX, IGN_FROM, IGN_MAX = 13, 14, 17     # EOX_MAX: más allá se amplía su tesela (tono homogéneo en el mar)
UA = {"User-Agent": "basqplan-video-map-zoom/1.0"}


def fetch(url, path):
    if path.exists():
        return path.read_bytes()
    for i in range(5):
        try:
            data = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            return data
        except Exception:
            if i == 4:
                raise
            time.sleep(2 * (i + 1))


def eox_tile(z, x, y):
    if z > EOX_MAX:                    # más allá de su resolución: recorta y amplía la tesela del nivel máximo
        d = z - EOX_MAX
        parent = eox_tile(EOX_MAX, x >> d, y >> d)
        k = 256 >> d
        ox, oy = (x - ((x >> d) << d)) * k, (y - ((y >> d) << d)) * k
        return parent.crop((ox, oy, ox + k, oy + k)).resize((256, 256), Image.BICUBIC)
    data = fetch(EOX_URL.format(z=z, x=x, y=y), CACHE / "eox" / f"{z}/{x}_{y}.jpg")
    return Image.open(io.BytesIO(data)).convert("RGB")


def tile(z, x, y):
    if z >= IGN_FROM:
        data = fetch(IGN_URL.format(z=z, x=x, y=y), CACHE / "ign" / f"{z}/{x}_{y}.jpg")
        im = Image.open(io.BytesIO(data)).convert("RGBA")
        a = np.asarray(im, dtype=np.float32)
        # El PNOA solo cubre el agua junto a la costa y corta en línea recta (transparente o casi negro).
        # Toda el agua se rellena con Sentinel-2, con borde suave en la costa.
        r, g, b = a[..., 0], a[..., 1], a[..., 2]
        lum = r * 0.3 + g * 0.6 + b * 0.1
        water = np.clip((b - r - 6) / 12, 0, 1) * np.clip((b - g + 10) / 12, 0, 1)   # agua: más azul que roja/verde
        land = np.clip((lum - 22) / 16, 0, 1) * (1 - water)
        land = np.asarray(Image.fromarray((land * 255).astype(np.uint8)).filter(ImageFilter.BoxBlur(6)),
                          dtype=np.float32) / 255
        w = land * (a[..., 3] / 255)
        if w.min() > 0.999:
            return im.convert("RGB")
        if w.max() < 0.001:
            return eox_tile(z, x, y)
        base = np.asarray(eox_tile(z, x, y), dtype=np.float32)
        return Image.fromarray((a[..., :3] * w[..., None] + base * (1 - w[..., None])).astype(np.uint8))
    return eox_tile(z, x, y)


# ------------------------------------------------------------------ geometría (Web Mercator)
def world_px(lat, lon, z):
    n = 256 * 2 ** z
    return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n


def smooth(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def ease_out(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def zoom_at(t):
    """Nivel de zoom continuo. Arranca a toda velocidad y frena poco a poco hasta posarse, como un aterrizaje."""
    u = min(max(t / ZOOM_LEN, 0.0), 1.0)
    e = 1 - (1 - u) ** LANDING
    return Z_START + (Z_END - Z_START) * e


def source(level):
    return "ign" if level >= IGN_FROM else "eox"


def layers(z):
    """Qué niveles de teselas componen el fotograma con zoom z, y con qué peso.
    Se usa el nivel inmediatamente superior (imagen reducida, nítida). Donde cambia la fuente de imagen
    (Sentinel-2 → PNOA) se funden los dos niveles para que el salto de color no se note."""
    L = min(max(math.ceil(z - 1e-9), math.ceil(Z_START)), IGN_MAX)
    out = [(L, 1.0)]
    if L + 1 <= IGN_MAX and source(L + 1) != source(L):
        w = smooth((z - (L - 1) - 0.25) / 0.75)
        if w > 0:
            out = [(L, 1 - w), (L + 1, w)]
    return out


# ------------------------------------------------------------------ mosaicos por nivel
def frame_times():
    n = round(DURATION * FPS)
    return [(k + j / SUBFRAMES) / FPS for k in range(n) for j in range(SUBFRAMES)]


def build_mosaics():
    need = {}                                         # nivel → semiancho/semialto máximo en píxeles de ese nivel
    for t in frame_times():
        z = zoom_at(t)
        for L, _ in layers(z):
            s = 2 ** (L - z)
            hw, hh = need.get(L, (0, 0))
            need[L] = (max(hw, W / 2 * s + 2), max(hh, H / 2 * s + 2))
    mosaics = {}
    for L in sorted(need):
        cx, cy = world_px(*TARGET, L)
        hw, hh = need[L]
        n = 2 ** L
        x0, x1 = int((cx - hw) // 256), int((cx + hw) // 256)
        y0, y1 = max(int((cy - hh) // 256), 0), min(int((cy + hh) // 256), n - 1)
        coords = [(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)]
        print(f"  nivel {L:2d} ({source(L)}): {len(coords)} teselas", flush=True)
        with ThreadPoolExecutor(8) as ex:
            tiles = list(ex.map(lambda c: tile(L, c[0] % n, c[1]), coords))
        im = Image.new("RGB", ((x1 - x0 + 1) * 256, (y1 - y0 + 1) * 256), (8, 14, 26))
        for (x, y), t in zip(coords, tiles):
            im.paste(t, ((x - x0) * 256, (y - y0) * 256))
        mosaics[L] = (im, cx - x0 * 256, cy - y0 * 256)   # imagen + posición del destino dentro de ella
    return mosaics


def render(mosaics, z):
    acc = None
    for L, w in layers(z):
        im, px, py = mosaics[L]
        s = 2 ** (L - z)
        box = (px - W / 2 * s, py - H / 2 * s, px + W / 2 * s, py + H / 2 * s)
        a = np.asarray(im.resize((W, H), Image.LANCZOS, box=box, reducing_gap=2.0), dtype=np.float32)
        acc = a * w if acc is None else acc + a * w
    return acc


# ------------------------------------------------------------------ acabado
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
_r2 = ((_xx - W / 2) / (W / 2)) ** 2 * 0.8 + ((_yy - H / 2) / (H / 2)) ** 2 * 0.6
VIGNETTE = (1 - 0.22 * np.clip(_r2, 0, 1.5))[..., None]
HAZE = np.clip(_r2 / 1.4, 0, 1)[..., None]
_rng = np.random.default_rng(7)


def grade(a, z):
    a = a / 255
    # atmósfera: al principio un velo azul en los bordes (curvatura de la Tierra), desaparece al bajar
    h = 1 - smooth((z - Z_START) / 3.5)
    if h > 0:
        a = a * (1 - 0.55 * h * HAZE) + np.array([0.30, 0.48, 0.78]) * 0.55 * h * HAZE
        a = a * (1 - 0.10 * h) + 0.10 * h * np.array([0.62, 0.74, 0.90])
    lum = (a * [0.2126, 0.7152, 0.0722]).sum(-1, keepdims=True)
    a = a - 0.10 * (a - a ** 2) * (2 * a - 1)                     # curva en S suave
    a = 0.5 + (a - 0.5) * 1.08
    a = a + np.array([-0.010, 0.004, 0.014]) * (1 - lum) ** 2      # sombras frías
    a = a + np.array([0.020, 0.008, -0.014]) * lum ** 2            # luces cálidas
    a = a * VIGNETTE + 0.01
    a = a + _rng.normal(0, 0.009, (H // 2, W // 2, 1)).repeat(2, 0).repeat(2, 1)
    return np.clip(a * 255, 0, 255)


def font(name, size):
    return ImageFont.truetype(str(FONTS / name), size)


F_TITLE = font("Fraunces_400Regular_Italic.ttf", 150)
F_SUB = font("SpaceGrotesk_500Medium.ttf", 36)
F_CRED = font("SpaceGrotesk_400Regular.ttf", 20)
CREDIT = "Sentinel-2 cloudless 2016 © EOX (s2maps.eu), datos Copernicus · PNOA CC BY 4.0 © IGN"
INTRO_TITLE = "Pagoeta basoa"
F_NEUTRAL = font("Montserrat_500Medium.ttf", 92)   # letra neutra


def overlay(img, t):
    k = (t - TITLE_AT)
    d = ImageDraw.Draw(img, "RGBA")
    cx, cy = W / 2, H / 2
    if k > -0.35:
        # pin: anillo dorado que se cierra sobre el destino + onda que se expande
        p = ease_out((k + 0.35) / 0.5)
        r = 26 + 60 * (1 - p)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=GOLD + (int(255 * p),), width=5)
        d.ellipse((cx - 9, cy - 9, cx + 9, cy + 9), fill=CREAM + (int(255 * p),))
        w = ((k + 0.35) % 1.4) / 1.4
        rw = 30 + 140 * ease_out(w)
        d.ellipse((cx - rw, cy - rw, cx + rw, cy + rw), outline=GOLD + (int(170 * (1 - w) * p),), width=3)
    if k > 0 and INTRO:
        # versión de entrada: solo «Pagoeta basoa» en letra neutra, cuando aparece el punto
        a = ease_out(k / 0.7)
        grad = np.linspace(0, 1, 760, dtype=np.float32)[:, None, None] ** 1.6 * 0.5 * a
        arr = np.asarray(img, dtype=np.float32)
        arr[H - 760:] = arr[H - 760:] * (1 - grad) + np.array(NAVY, dtype=np.float32) * grad
        img = Image.fromarray(arr.astype(np.uint8))
        d = ImageDraw.Draw(img, "RGBA")
        d.text((W / 2, H * 0.745 + 24 * (1 - a)), INTRO_TITLE, font=F_NEUTRAL, fill=(255, 255, 255, int(255 * a)),
               anchor="ms")
    if k > 0 and not INTRO:
        # degradado oscuro abajo para que el texto se lea
        a = ease_out(k / 0.6)
        grad = np.linspace(0, 1, 760, dtype=np.float32)[:, None, None] ** 1.6 * 0.72 * a
        arr = np.asarray(img, dtype=np.float32)
        arr[H - 760:] = arr[H - 760:] * (1 - grad) + np.array(NAVY, dtype=np.float32) * grad
        img = Image.fromarray(arr.astype(np.uint8))
        d = ImageDraw.Draw(img, "RGBA")
        y = H * 0.745 + 40 * (1 - a)
        d.text((W / 2, y), TITLE, font=F_TITLE, fill=CREAM + (int(255 * a),), anchor="ms")
        a2 = ease_out((k - 0.25) / 0.6)
        d.line((W / 2 - 60 * a2, y + 48, W / 2 + 60 * a2, y + 48), fill=GOLD + (int(255 * a2),), width=3)
        d.text((W / 2, y + 112), SUBTITLE, font=F_SUB, fill=GOLD + (int(255 * a2),), anchor="ms")
    if not INTRO:                                       # la versión de entrada va sin textos
        d.text((W / 2, H - 36), CREDIT, font=F_CRED, fill=(255, 255, 255, 120), anchor="ms")
    return img


def main():
    OUT.mkdir(exist_ok=True)
    print("Descargando teselas…", flush=True)
    mosaics = build_mosaics()
    dest = OUT / f"{OUT_NAME}.mp4"
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "17",
                            "-pix_fmt", "yuv420p", "-profile:v", "high", "-movflags", "+faststart", str(dest)],
                           stdin=subprocess.PIPE)
    n = round(DURATION * FPS)
    print("Renderizando…", flush=True)
    for k in range(n):
        t = k / FPS
        subs = [render(mosaics, zoom_at(t + j / (SUBFRAMES * FPS))) for j in range(SUBFRAMES)]
        img = Image.fromarray(grade(sum(subs) / len(subs), zoom_at(t)).astype(np.uint8))
        enc.stdin.write(np.asarray(overlay(img, t), dtype=np.uint8).tobytes())
        if k % 30 == 0:
            print(f"  {t:4.1f} s  (zoom {zoom_at(t):5.2f})", flush=True)
    enc.stdin.close()
    enc.wait()
    print(dest.relative_to(ROOT))


if __name__ == "__main__":
    sys.exit(main())

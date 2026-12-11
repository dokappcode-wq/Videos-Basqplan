"""Vídeo para Loak — «¿Cuándo fue la última vez que descansaste bien?»  (vertical 1080×1920, 24 fps, 15 s)

Un solo plano, cámara fija, vista cenital entre ramas: un perro tricolor duerme en el centro del césped, se despierta,
se levanta y se va; queda la hierba aplastada donde dormía. El plano está generado con IA en Canva
(footage/canva_ia_perro_tricolor.mp4, 768×1344); este script solo lo escala y le pone los textos y el sonido.

Escaleta:
  0,5 – 4,9 s   «¿Cuándo fue la última vez / que descansaste bien?» aparece y desaparece (el perro duerme)
  0 – 15 s      «15 / de / diciembre» está escrito en el suelo DEBAJO del perro desde el principio: no aparece,
                el perro lo tapa mientras duerme y se va descubriendo cuando se levanta y se va (5 – 11 s)
  14,4 – 15,08  fundido a negro

El perro se recorta en cada fotograma (diferencia con el césped vacío del final + color del pelo) y se pinta
por encima del texto.

Uso: python3 loak/scripts/compose_music.py && python3 loak/scripts/build_loak.py
     python3 loak/scripts/build_loak.py --still 3.0   (guarda un fotograma de prueba)
"""
import subprocess, sys

import cv2
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

LOAK = Path(__file__).resolve().parent.parent
ROOT = LOAK.parent
FOOT, AUDIO, OUT = LOAK / "footage", LOAK / "audio", LOAK / "output"
FONTS = ROOT / "fonts"

CLIP = FOOT / "canva_ia_perro_tricolor.mp4"
W, H, FPS = 1080, 1920, 24

# ------------------------------------------------------------------ textos
QUESTION = ["¿Cuándo fue la última vez", "que descansaste bien?"]
# texto en el suelo bajo el perro: (línea, tamaño). Tamaño, centro y giro calculados para que el perro
# lo tape entero mientras duerme (si cambias el texto, comprueba con --still 2.5 que no asoma)
ANSWER = [("15", 136), ("de", 64), ("diciembre", 76)]
A_CENTER, A_ANGLE = (533, 1226), 0           # grados, positivo = antihorario
FONT_Q = FONTS / "Fraunces_400Regular.ttf"
FONT_A = FONTS / "Fraunces_600SemiBold.ttf"
Q_Y = 1720                     # centro vertical de la pregunta

# ------------------------------------------------------------------ tiempos (segundos)
Q_IN, Q_OUT = 0.5, (4.1, 4.9)
FADE_BLACK = 0.7               # fundido a negro al final


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def read_clip():
    """Fotogramas del plano escalados a 1097×1920, recortados al centro a 1080×1920, con grano suave."""
    cmd = ["ffmpeg", "-v", "error", "-i", str(CLIP), "-vf",
           f"scale=-2:{H}:flags=lanczos,crop={W}:{H},unsharp=5:5:0.3,"
           "eq=saturation=0.94,noise=alls=4:allf=t",   # grano suave de cámara real
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, check=True, capture_output=True).stdout
    n = len(raw) // (W * H * 3)
    return np.frombuffer(raw, np.uint8)[: n * W * H * 3].reshape(n, H, W, 3)


def text_layer(lines, font, size, y_center, alphas, rises, spacing=1.18, extra=None):
    """Máscara del texto (líneas centradas, cada una con su opacidad y desplazamiento) y su sombra suave."""
    f = ImageFont.truetype(str(font), size)
    txt = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(txt)
    lh = size * spacing
    top = y_center - lh * len(lines) / 2
    for k, line in enumerate(lines):
        a = alphas[k]
        if a <= 0:
            continue
        w = d.textlength(line, font=f)
        extra_w = sum(d.textlength(ch, font=f) for ch, _ in extra) if extra else 0
        x = (W - w - extra_w) / 2          # centrado contando los puntos, para que no se mueva al aparecer
        y = top + k * lh + rises[k]
        d.text((x, y), line, font=f, fill=int(255 * a))
        if extra and k == len(lines) - 1:
            ex = x + w
            for ch, ca in extra:
                if ca > 0:
                    d.text((ex, y), ch, font=f, fill=int(255 * a * ca))
                ex += d.textlength(ch, font=f)
    shadow = txt.filter(ImageFilter.GaussianBlur(16))
    return np.asarray(txt, np.float32) / 255, np.asarray(shadow, np.float32) / 255


def apply_text(img, layer, shadow_strength=0.6):
    a, sh = layer
    img *= (1 - shadow_strength * np.clip(sh * 1.6, 0, 1))[..., None]
    img += (255 - img) * a[..., None]
    return img


def clean_plate(frames):
    """Césped vacío: mediana de los últimos segundos, cuando el perro ya se ha ido."""
    n = len(frames)
    return np.median(np.stack([frames[k] for k in range(n - 36, n - 4, 8)]), axis=0).astype(np.float32)


def dog_mask(frames, plate, i):
    """Máscara suave (0–1) del perro en el fotograma i: lo que difiere del césped vacío y tiene color de pelo
    (negro, fuego o blanco, y no verde de hierba)."""
    f = frames[min(i, len(frames) - 1)]
    diff = np.abs(cv2.GaussianBlur(f.astype(np.float32), (0, 0), 3) - cv2.GaussianBlur(plate, (0, 0), 3)).sum(-1)
    hsv = cv2.cvtColor(cv2.GaussianBlur(f, (0, 0), 2), cv2.COLOR_RGB2HSV).astype(np.int32)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    green = (h >= 24) & (h <= 55) & (s > 60)
    fur = (((v < 80) & ~green)                          # negro
           | ((h >= 3) & (h <= 20) & (s > 110) & (v > 70))  # fuego
           | ((s < 55) & (v > 165)))                     # blanco
    m = ((diff > 70) & fur).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if n <= 1:
        return np.zeros(m.shape, np.float32)
    m = (lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])).astype(np.uint8)
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cv2.drawContours(m, cs, -1, 1, cv2.FILLED)            # rellena huecos
    m = cv2.dilate(m, np.ones((7, 7), np.uint8))          # cubre el borde del pelo
    return cv2.GaussianBlur(m.astype(np.float32), (0, 0), 2.0)


def ground_text():
    """Capa fija del texto escrito en el suelo (máscara y sombra), girada A_ANGLE grados."""
    img = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(img)
    lines = []
    for txt, size in ANSWER:
        f = ImageFont.truetype(str(FONT_A), size)
        lines.append((txt, f, d.textbbox((0, 0), txt, font=f)))
    gap = 12
    y = A_CENTER[1] - (sum(bb[3] - bb[1] for _, _, bb in lines) + gap * (len(lines) - 1)) / 2
    for txt, f, bb in lines:
        d.text((A_CENTER[0] - (bb[2] - bb[0]) / 2 - bb[0], y - bb[1]), txt, font=f, fill=255)
        y += bb[3] - bb[1] + gap
    rot = cv2.getRotationMatrix2D(A_CENTER, A_ANGLE, 1.0)
    a = cv2.warpAffine(np.asarray(img), rot, (W, H), flags=cv2.INTER_CUBIC)
    sh = cv2.GaussianBlur(a, (0, 0), 12)
    return a.astype(np.float32) / 255 * 0.95, sh.astype(np.float32) / 255


def render(i, frames, plate, ground):
    t = i / FPS
    dur = len(frames) / FPS
    img = frames[min(i, len(frames) - 1)].astype(np.float32)

    if Q_IN <= t < Q_OUT[1]:
        out = 1 - ease((t - Q_OUT[0]) / (Q_OUT[1] - Q_OUT[0]))
        al = [ease((t - Q_IN - 0.45 * k) / 0.9) * out for k in range(len(QUESTION))]
        ri = [18 * (1 - ease((t - Q_IN - 0.45 * k) / 0.9)) - 10 * (1 - out) for k in range(len(QUESTION))]
        img = apply_text(img, text_layer(QUESTION, FONT_Q, 84, Q_Y, al, ri))

    # texto en el suelo, solo donde no está el perro
    a, sh = ground
    dog = dog_mask(frames, plate, i)
    img = apply_text(img, (a * (1 - dog), sh * (1 - dog)), 0.5)

    if t > dur - FADE_BLACK:
        img *= 1 - ease((t - (dur - FADE_BLACK)) / FADE_BLACK)
    return np.clip(img, 0, 255).astype(np.uint8)


def main():
    OUT.mkdir(exist_ok=True)
    frames = read_clip()
    plate, ground = clean_plate(frames), ground_text()
    if "--still" in sys.argv:
        t = float(sys.argv[sys.argv.index("--still") + 1])
        Image.fromarray(render(int(t * FPS), frames, plate, ground)).save(OUT / f"_still_{t:05.2f}.jpg", quality=90)
        return

    video = OUT / "_video.mp4"
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                            "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow",
                            "-crf", "20", "-maxrate", "10M", "-bufsize", "20M", "-pix_fmt", "yuv420p", str(video)], stdin=subprocess.PIPE)
    for i in range(len(frames)):
        enc.stdin.write(render(i, frames, plate, ground).tobytes())
    enc.stdin.close()
    enc.wait()

    dur = len(frames) / FPS
    # sonido ambiente del plano (pájaros, hojas), subido porque viene muy bajo, + música suave
    amb = f"[1:a]volume=18dB,afade=t=out:st={dur - 1.0}:d=1.0[amb]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-i", str(CLIP),
                    "-i", str(AUDIO / "music.wav"), "-filter_complex",
                    f"{amb};[2:a]volume=0.9[mus];[amb][mus]amix=inputs=2:duration=first:normalize=0[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-t", f"{dur}", "-movflags", "+faststart", str(OUT / "loak_descansaste_bien.mp4")], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-i", str(CLIP), "-filter_complex", amb,
                    "-map", "0:v", "-map", "[amb]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-t", f"{dur}", "-movflags", "+faststart",
                    str(OUT / "loak_descansaste_bien_sin_musica.mp4")], check=True)
    video.unlink()
    Image.fromarray(render(int(2.5 * FPS), frames, plate, ground)).save(OUT / "loak_portada.jpg", quality=92)


if __name__ == "__main__":
    main()

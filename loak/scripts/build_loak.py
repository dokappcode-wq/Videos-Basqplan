"""Vídeo para Loak — «¿Cuándo fue la última vez que descansaste bien?»  (vertical 1080×1920, 30 fps, 14 s)

Metraje real de Pexels (licencia Pexels: uso comercial gratuito, sin atribución obligatoria):
  1. pexels_11562570_cachorro_cenital.mp4    cachorro durmiendo, plano cenital entre tréboles
  2. pexels_11562573_cachorro_se_levanta.mp4 el mismo cachorro levanta la cabeza y se pone de pie

Escaleta:
  0,0 – 6,0 s   plano cenital, acercamiento lento. Texto: «¿Cuándo fue la última vez / que descansaste bien?»
                aparece (0,6 s) y desaparece (4,6 – 5,4 s)
  5,85 – 14,0 s fundido corto al cachorro que se despierta y se levanta. Debajo aparece «1 semana» y los
                puntos «...» uno a uno (desde 10,2 s)
  13,3 – 14,0   fundido a negro

Uso: python3 loak/scripts/compose_music.py && python3 loak/scripts/build_loak.py
     python3 loak/scripts/build_loak.py --still 3.0   (guarda un fotograma de prueba)
"""
import subprocess, sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

LOAK = Path(__file__).resolve().parent.parent
ROOT = LOAK.parent
FOOT, AUDIO, OUT = LOAK / "footage", LOAK / "audio", LOAK / "output"
FONTS = ROOT / "fonts"

W, H, FPS = 1080, 1920, 30
DURATION = 14.0

# ------------------------------------------------------------------ textos
QUESTION = ["¿Cuándo fue la última vez", "que descansaste bien?"]
ANSWER = "1 semana"
FONT_Q = FONTS / "Fraunces_400Regular.ttf"
FONT_A = FONTS / "Fraunces_600SemiBold.ttf"

# ------------------------------------------------------------------ planos
# (archivo, segundo de inicio en el clip, inicio en el vídeo, fin en el vídeo, zoom inicial, zoom final, centro del zoom)
SHOT1 = ("pexels_11562570_cachorro_cenital.mp4", 0.0, 0.0, 6.0, 1.00, 1.06, (0.45, 0.60))
SHOT2 = ("pexels_11562573_cachorro_se_levanta.mp4", 1.6, 5.85, 14.0, 1.04, 1.00, (0.5, 0.35))
XFADE = (5.85, 6.0)          # fundido entre los dos planos

Q_IN, Q_OUT = 0.6, (4.6, 5.4)
A_IN = 10.2                  # «1 semana»; cada punto entra 0,45 s después del anterior
FADE_BLACK = (13.3, 14.0)


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def read_clip(name, start, dur):
    """Fotogramas del clip a 1080×1920 y 30 fps (lista de arrays uint8)."""
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{start}", "-i", str(FOOT / name), "-t", f"{dur + 0.2}",
           "-vf", f"fps={FPS},scale={W}:{H}:flags=lanczos", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, check=True, capture_output=True).stdout
    n = len(raw) // (W * H * 3)
    return np.frombuffer(raw, np.uint8)[: n * W * H * 3].reshape(n, H, W, 3)


def zoom(frame, z, cx, cy):
    if abs(z - 1) < 1e-4:
        return frame
    im = Image.fromarray(frame)
    cw, ch = W / z, H / z
    x0 = min(max(cx * W - cw / 2, 0), W - cw)
    y0 = min(max(cy * H - ch / 2, 0), H - ch)
    return np.asarray(im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch)))


def shot_frame(frames, shot, t):
    _, _, t0, t1, z0, z1, (cx, cy) = shot
    i = min(len(frames) - 1, max(0, int(round((t - t0) * FPS))))
    p = (t - t0) / (t1 - t0)
    return zoom(frames[i], z0 + (z1 - z0) * p, cx, cy).astype(np.float32)


def text_layer(lines, font, size, y_center, alphas, rises, spacing=1.18, extra=None):
    """Capa RGBA con las líneas centradas, cada una con su opacidad y desplazamiento; sombra suave."""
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
        x = (W - w) / 2
        y = top + k * lh + rises[k]
        d.text((x, y), line, font=f, fill=int(255 * a))
        if extra and k == len(lines) - 1:            # puntos suspensivos con su propia opacidad
            ex = x + w
            for ch, ca in extra:
                if ca > 0:
                    d.text((ex, y), ch, font=f, fill=int(255 * a * ca))
                ex += d.textlength(ch, font=f)
    shadow = txt.filter(ImageFilter.GaussianBlur(14))
    return np.asarray(txt, np.float32) / 255, np.asarray(shadow, np.float32) / 255


def apply_text(img, layer, shadow_strength=0.55):
    a, sh = layer
    img *= (1 - shadow_strength * np.clip(sh * 1.6, 0, 1))[..., None]
    img += (255 - img) * a[..., None]
    return img


def render(t, clips):
    f1, f2 = clips
    if t < XFADE[0]:
        img = shot_frame(f1, SHOT1, t)
    elif t >= XFADE[1]:
        img = shot_frame(f2, SHOT2, t)
    else:
        m = ease((t - XFADE[0]) / (XFADE[1] - XFADE[0]))
        img = shot_frame(f1, SHOT1, t) * (1 - m) + shot_frame(f2, SHOT2, t) * m

    # pregunta: cada línea entra con un pequeño retraso; sale todo junto
    if Q_IN <= t < Q_OUT[1]:
        out = 1 - ease((t - Q_OUT[0]) / (Q_OUT[1] - Q_OUT[0]))
        al = [ease((t - Q_IN - 0.45 * k) / 0.9) * out for k in range(len(QUESTION))]
        ri = [18 * (1 - ease((t - Q_IN - 0.45 * k) / 0.9)) - 10 * (1 - out) for k in range(len(QUESTION))]
        img = apply_text(img, text_layer(QUESTION, FONT_Q, 84, 290, al, ri))

    # respuesta debajo del cachorro: «1 semana» y luego «.», «.», «.»
    if t >= A_IN:
        a = ease((t - A_IN) / 0.8)
        dots = [(".", ease((t - A_IN - 0.9 - 0.45 * k) / 0.35)) for k in range(3)]
        img = apply_text(img, text_layer([ANSWER], FONT_A, 136, 1630, [a], [16 * (1 - a)], extra=dots), 0.6)

    if t > FADE_BLACK[0]:
        img *= 1 - ease((t - FADE_BLACK[0]) / (FADE_BLACK[1] - FADE_BLACK[0]))
    return np.clip(img, 0, 255).astype(np.uint8)


def load_clips():
    return [read_clip(s[0], s[1], s[3] - s[2]) for s in (SHOT1, SHOT2)]


def main():
    OUT.mkdir(exist_ok=True)
    clips = load_clips()
    if "--still" in sys.argv:
        t = float(sys.argv[sys.argv.index("--still") + 1])
        Image.fromarray(render(t, clips)).save(OUT / f"_still_{t:05.2f}.jpg", quality=90)
        return

    video = OUT / "_video.mp4"
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                            "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow",
                            "-crf", "18", "-pix_fmt", "yuv420p", str(video)], stdin=subprocess.PIPE)
    for i in range(int(DURATION * FPS)):
        enc.stdin.write(render(i / FPS, clips).tobytes())
    enc.stdin.close()
    enc.wait()

    # con música y sin música
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-i", str(AUDIO / "music.wav"),
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                    str(OUT / "loak_descansaste_bien.mp4")], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-c:v", "copy", "-an",
                    "-movflags", "+faststart", str(OUT / "loak_descansaste_bien_sin_musica.mp4")], check=True)
    video.unlink()
    Image.fromarray(render(3.0, clips)).save(OUT / "loak_portada.jpg", quality=92)


if __name__ == "__main__":
    main()

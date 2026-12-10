# Loak — «¿Cuándo fue la última vez que descansaste bien?»

Vídeo vertical para Reels/TikTok (1080 × 1920, 24 fps, 15 s). **Un solo plano, cámara fija**, visto desde arriba
entre las ramas: un perro duerme en el centro del césped, se despierta, se levanta y se va; donde dormía queda
la hierba aplastada y ahí aparece la respuesta.

| Archivo | Para qué |
|---|---|
| [`output/loak_descansaste_bien.mp4`](output/loak_descansaste_bien.mp4) | Vídeo final: sonido ambiente (pájaros, hojas) + música original suave de piano |
| [`output/loak_descansaste_bien_sin_musica.mp4`](output/loak_descansaste_bien_sin_musica.mp4) | Solo sonido ambiente, para poner una canción desde la app de Instagram/TikTok |
| [`output/loak_portada.jpg`](output/loak_portada.jpg) | Portada |

## Escaleta

| Tiempo | Imagen | Texto |
|---|---|---|
| 0 – 5 s | El perro duerme en el centro; hojas desenfocadas alrededor | «¿Cuándo fue la última vez / que descansaste bien?» aparece (0,5 s) y desaparece (4,1 – 4,9 s) |
| 5 – 11 s | Se despierta, se levanta y sale por arriba | — |
| 11 – 15 s | Queda la hierba aplastada donde dormía | En ese hueco: «1 semana» (11,8 s) y los puntos «...» uno a uno |
| 14,4 – 15 s | Fundido a negro | |

## De dónde sale la imagen

El plano está **generado con IA en Canva** (H3 Max, 768 × 1344) a partir de un guion de un solo plano con la
cámara fija, pedido con aspecto de grabación real (luz de día normal, césped corriente con calvas, colores naturales):
[`footage/canva_ia_perro_cenital_realista.mp4`](footage/canva_ia_perro_cenital_realista.mp4). También está en
Canva: <https://www.canva.com/V/VAHdXaLo7DY> (la primera versión, más dorada, es <https://www.canva.com/V/VAHdWFP5FtM>).
Los textos, el sonido y el fundido se añaden con [`scripts/build_loak.py`](scripts/build_loak.py), que además
escala el plano a 1080 × 1920, baja un poco la saturación y le pone un grano suave de cámara real.

## Cambiar textos o tiempos

Al principio de [`scripts/build_loak.py`](scripts/build_loak.py): `QUESTION`, `ANSWER`, su posición vertical
(`Q_Y`, `A_Y`) y sus tiempos (`Q_IN`, `Q_OUT`, `A_IN`).

```bash
python3 loak/scripts/compose_music.py     # loak/audio/music.wav
python3 loak/scripts/build_loak.py        # loak/output/*.mp4 y la portada
```

Requisitos: Python 3 con Pillow y NumPy, ffmpeg; para la música, `pretty_midi`, fluidsynth y FluidR3_GM.
Tipografía: Fraunces (SIL Open Font License).

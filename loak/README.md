# Loak — «¿Cuándo fue la última vez que descansaste bien?»

Vídeo vertical para Reels/TikTok (1080 × 1920, 30 fps, 14 s), montado con **metraje real** de Pexels.

| Archivo | Para qué |
|---|---|
| [`output/loak_descansaste_bien.mp4`](output/loak_descansaste_bien.mp4) | Vídeo final con música original suave (piano), sin derechos de terceros |
| [`output/loak_descansaste_bien_sin_musica.mp4`](output/loak_descansaste_bien_sin_musica.mp4) | Sin audio, para poner un sonido desde la app de Instagram/TikTok |
| [`output/loak_portada.jpg`](output/loak_portada.jpg) | Portada |

## Escaleta

| Tiempo | Imagen | Texto |
|---|---|---|
| 0 – 5,9 s | Cachorro durmiendo, **plano cenital** entre tréboles, acercamiento lento | «¿Cuándo fue la última vez / que descansaste bien?» entra en 0,6 s y desaparece entre 4,6 y 5,4 s |
| 5,9 – 14 s | El mismo cachorro se despierta y **se levanta** | Debajo, desde 10,2 s: «1 semana» y los puntos «...» uno a uno |
| 13,3 – 14 s | Fundido a negro | |

## Metraje (licencia Pexels: uso comercial gratuito, sin atribución obligatoria)

- [Puppy sleeping in grass](https://www.pexels.com/video/puppy-sleeping-in-grass-11562570/) — `footage/pexels_11562570_cachorro_cenital.mp4`
- [Puppy lying in grass](https://www.pexels.com/video/puppy-lying-in-grass-11562573/) — `footage/pexels_11562573_cachorro_se_levanta.mp4`

Los dos clips son de la misma serie (mismo cachorro, mismo trébol), por eso el corte no se nota como un cambio de perro.
Ningún clip gratuito tiene el perro visto desde arriba **y** levantándose en el mismo plano: el segundo plano es a ras de suelo.

## Cambiar textos o tiempos

Todo está al principio de [`scripts/build_loak.py`](scripts/build_loak.py): `QUESTION`, `ANSWER`, los planos
(`SHOT1`, `SHOT2`: clip, segundo de inicio, zoom y encuadre) y los momentos de cada texto (`Q_IN`, `Q_OUT`, `A_IN`).

```bash
python3 loak/scripts/compose_music.py     # loak/audio/music.wav
python3 loak/scripts/build_loak.py        # loak/output/*.mp4 y la portada
```

Requisitos: Python 3 con Pillow y NumPy, ffmpeg; para la música, `pretty_midi`, fluidsynth y FluidR3_GM.
Tipografía: Fraunces (SIL Open Font License).

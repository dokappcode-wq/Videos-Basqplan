# Reel BASQPLAN — «Vivir en Euskadi suena así...»

Reel promocional vertical (1080 × 1920, 30 fps, 30 s) para Instagram Reels y TikTok.
Sin voz en off. Concepto: el sonido de Euskadi → las experiencias reales de BASQPLAN → «¿Preparados para descubrir Euskadi?».

![Storyboard](storyboard.jpg)

## Entregables

| # | Entregable | Archivo |
|---|---|---|
| 1 | Reel final (latido + **pista musical temporal**) | [`output/basqplan_reel_musica_temporal.mp4`](output/basqplan_reel_musica_temporal.mp4) |
| 2 | Versión sin música (solo el latido inicial) | [`output/basqplan_reel_sin_musica.mp4`](output/basqplan_reel_sin_musica.mp4) |
| 3 | Versión con música licenciada | **Pendiente**: requiere la licencia de «Pathos» (ver *Música*) |
| 4 | Logotipo y textos integrados | En ambos vídeos (logotipo oficial de la web, sin modificar) |
| 5 | Portada vertical para Instagram | [`output/basqplan_reel_portada.jpg`](output/basqplan_reel_portada.jpg) |
| 6 | Recursos visuales | `reel/assets/` (planos), `brand/web/assets/` (originales de la web) |
| 7 | Proyecto editable | `reel/scripts/` + [`escaleta.csv`](escaleta.csv) + [`storyboard.jpg`](storyboard.jpg) + esta guía |

## Estructura

| Tiempo | Escena | Qué se ve | Sonido |
|---|---|---|---|
| 0:00–0:03.3 | 1 · Gancho | Negro. «Vivir en Euskadi / suena así...» aparece letra a letra | Tres latidos (0:00.25 · 0:01.05 · 0:01.85) |
| 0:03.3–0:06 | 1 · Gancho | Fundido desde negro: el mar rompe contra el Flysch (cenital) → Bakio y Gaztelugatxe desde el aire → detalle de las rocas del Flysch | La música entra en 0:02.00 (piano solo) |
| 0:06–0:10 | 2 · Costa y pueblos | Aéreo del Flysch, Gaztelugatxe, puerto de Getaria, viñedos frente al mar, Elantxobe (el logotipo se reserva para el cierre) | Arpegio, entran las cuerdas |
| 0:10–0:23.3 | 3 · Experiencias | Sin títulos. El Flysch desde el mar, colinas de Pagoeta, caserío, hayedo de Otzarreta, monte Anboto, costa del Urola, playa de Itzurun, Getaria, taller de cerámica, artesano cestero, persona frente al mar. Desde 0:20.3 los cortes pasan a medio tiempo: Pasaia, Bilbao, Urkiola, Zumaia, Gaztelugatxe, viñedos | Crece: chelo, timbal, redoble en 0:22 |
| 0:23.3–0:26 | 4 · Clímax | 8 planos aéreos de dron de 1/3 s, cortes secos | Clímax en 0:23.33 (platillo) |
| 0:26–0:30 | 4 · Cierre | Fundido a navy `#101825` → logotipo → basq*plan* → «Una reserva única, llena de experiencias.» → **«¿Preparados para descubrir Euskadi?»** (desde 0:27.3, en pantalla 2,7 s) | Acorde final en Do mayor, nota de piano en 0:27.2 |

Las fotos son **estáticas** (sin zoom ni movimiento) y los cortes son secos; los planos de dron son vídeo con su movimiento natural.

Escaleta plano a plano, con fuentes y transiciones: [`escaleta.csv`](escaleta.csv) (se abre en Excel o Sheets).

## Música — la canción definitiva es «Pathos»

**Canción definitiva: «Pathos» — Ludovico Einaudi & Robert Ames.** Todo el montaje está pensado para ella.

La pista de este vídeo (`audio/music_temp.wav`) es **temporal**: es una composición original de piano y cuerdas hecha para este montaje, sin derechos de terceros. **No es «Pathos»** ni la imita.

Para la versión definitiva con «Pathos» (Ludovico Einaudi & Robert Ames):

1. **Licencia.** Una marca no puede usar la canción desde la biblioteca de Instagram o TikTok: las cuentas de empresa solo tienen acceso a música libre de derechos comerciales. Hace falta una **licencia de sincronización** de la editorial (composición) y una **licencia de master** del sello (grabación), o pedirla a través de una plataforma de licencias que la tenga en catálogo. Sin eso, no la publiques en el anuncio.
2. **Montaje.** Abre `output/basqplan_reel_sin_musica.mp4` en tu editor (CapCut, Premiere, DaVinci) y coloca la canción para que coincidan estos puntos:

| Momento del vídeo | Qué debe pasar en la música |
|---|---|
| **0:02.00** | Primera nota (entrada suave). Antes solo suena el latido |
| 0:06.00 | Fundido al aéreo del Flysch: buen sitio para el primer cambio de intensidad |
| 0:10.00 | Empiezan las experiencias: la música empieza a crecer |
| 0:20.67 | Los cortes se aceleran a medio tiempo |
| **0:23.33** | **Clímax** (el momento más intenso de la canción) |
| **0:26.00** | Resolución: fundido a navy y logotipo |
| 0:27.30 | Entra «¿Preparados para descubrir Euskadi?» |
| 0:28.5–0:30 | Fundido de salida de la música |

Si el tempo de la canción no encaja con los cortes, ajusta los tiempos en `SHOTS` (en `scripts/build_reel.py`) y vuelve a renderizar. El montaje está en una rejilla de 90 BPM (1 tiempo = 0,667 s).

## Versiones con «Pathos»

- `output/basqplan_reel_pathos.mp4` (30 s) y `output/basqplan_reel_15s_pathos.mp4` (15 s), con el MP3 de «Pathos» que facilitó BASQPLAN.
- **Sincronía:** la canción empieza en el **2:16** del tema justo cuando entra la música en el vídeo (0:02,00 en el de 30 s y 0:01,33 en el de 15 s), después del latido sobre negro.
- **Para regenerarlas:** `python3 reel/scripts/add_song.py ruta/a/Pathos.mp3 [segundo de inicio, por defecto 136]`. El MP3 no se guarda en el repositorio.
- **Licencia:** para publicarlas en una cuenta de empresa o como publicidad hace falta licencia comercial de la canción (sincronización + master).

## Versión corta de 15 s

`output/basqplan_reel_15s_musica_temporal.mp4` y `output/basqplan_reel_15s_sin_musica.mp4`. Solo los mejores planos, con el mismo lenguaje: imágenes fijas y cortes secos.

| Tiempo | Qué se ve | Música («Pathos») |
|---|---|---|
| 0:00–0:02 | Negro, dos latidos y «Vivir en Euskadi suena así...» | **0:01.33** primera nota |
| 0:02–0:09.3 | Flysch cenital → Bakio desde el aire → Gaztelugatxe → acantilados del Flysch → Elantxobe → Otzarreta → costa del Urola → persona frente al mar → manos en la cerámica → viñedos sobre el mar | Crece |
| 0:09.3–0:12 | 8 planos de 1/3 s: Flysch, Gaztelugatxe, Pasaia, Itzurun… | **Clímax** |
| 0:12–0:15 | Navy, logotipo, basq*plan*, «Una reserva única, llena de experiencias.» y «¿Preparados para descubrir Euskadi?» (desde 0:12.8) | **0:12.00** resolución |

Se genera con `python3 reel/scripts/build_reel_15.py` (los planos están en `SHOTS`, al principio del script).

## Identidad visual (sacada de basqplan.com)

- **Logotipo:** `brand/web/assets/logo/basqplan-symbol-duo.svg`, la versión oficial de la web para fondo oscuro (crema `#F7F3EC` y dorado `#C6A466`). Se usa tal cual. Para fondo claro existe `basqplan-symbol.svg` (navy y dorado).
- **Nombre:** «basq*plan*» en minúsculas; Fraunces SemiBold, con «plan» en cursiva dorada, como en la cabecera de la web.
- **Colores:** navy `#101825` · dorado `#C9A86B` · dorado claro `#D4C4A8` · crema `#F7F3EC`.
- **Tipografías:** Fraunces (titulares) y Space Grotesk (etiquetas), las de la web. Licencia SIL OFL.
- **Lema:** «Una reserva única, llena de experiencias.», tal como aparece en la web.
- **Color del vídeo:** curva en S suave, sombras ligeramente frías (azules del Cantábrico), luces cálidas, saturación contenida, viñeta suave y grano fino. Está en la función `grade()`.

## Recursos visuales utilizados

Todo el material sale de **basqplan.com**:

- **Metraje aéreo:** `brand/web/assets/video/web/portada.mp4` (83 s, 1080p), el vídeo de portada de la web. Planos usados (segundo de inicio): 0,6 · 5,6 · 14,6 · 45,4 · 80,0 · 15,8 · 19,6 · 21,5 · 29,6 · 31,0 · 43,9 · 52,6 · 54,4 · 55,6 · 57,8 · 62,8 · 68,3 · 77,6.
- **Fotos de experiencias:** `brand/web/assets/img/`. Las de 1400×875 y 800×1000 son dípticos, y `scripts/prepare_assets.py` los separa en dos planos (`reel/assets/*_L/_R/_T/_B.jpg`).
- **Paisajes del País Vasco (Wikimedia Commons)**, en `photos/`. Las licencias CC BY y CC BY-SA obligan a citar al autor: poned en la descripción del post «Algunas fotos: Wikimedia Commons» o cambiadlas por fotos propias.
  - `aereo_bakio.jpg`: Adam Cli · CC BY-SA 4.0 · [File:Bakio 44.jpg](https://commons.wikimedia.org/wiki/File:Bakio_44.jpg)
  - `gaztelugatxe1.jpg`: Diego Delso · CC BY-SA 4.0 · [File:Gaztelugache, Bermeo, País Vasco, España, 2019-08-13, DD 14.jpg](https://commons.wikimedia.org/wiki/File:Gaztelugache,_Bermeo,_Pa%C3%ADs_Vasco,_Espa%C3%B1a,_2019-08-13,_DD_14.jpg)
  - `elantxobe.jpg`: Ander Abadia Zallo · CC BY-SA 4.0 · [File:27032018-Elantxobe-general.jpg](https://commons.wikimedia.org/wiki/File:27032018-Elantxobe-general.jpg)
  - `otzarreta_vert.jpg`: Mikipons · CC BY-SA 4.0 · [File:Hayedo de Otzarreta Gorbeia.jpg](https://commons.wikimedia.org/wiki/File:Hayedo_de_Otzarreta_Gorbeia.jpg)
  - `anboto.jpg`: Tiia Monto · CC BY-SA 3.0 · [File:Anboto 3.jpg](https://commons.wikimedia.org/wiki/File:Anboto_3.jpg)
  - `zumaia_vert.jpg`: Txo · CC BY-SA 3.0 · [File:Zumaia Itzurun 6.JPG](https://commons.wikimedia.org/wiki/File:Zumaia_Itzurun_6.JPG)
  - `aereo_urola.jpg`: Adam Cli · CC BY-SA 4.0 · [File:Urola kosta.jpg](https://commons.wikimedia.org/wiki/File:Urola_kosta.jpg)
  - `getaria_ilun.jpg`: Euskalduna · CC BY 3.0 · [File:Getaria iluntzean. Euskal Herria.JPG](https://commons.wikimedia.org/wiki/File:Getaria_iluntzean._Euskal_Herria.JPG)
  - `pasaia.jpg`: FreeCat · CC BY 3.0 · [File:Pasai Donibane, Euskal Herria.jpg](https://commons.wikimedia.org/wiki/File:Pasai_Donibane,_Euskal_Herria.jpg)
  - `guggenheim_vert.jpg`: Basotxerri · CC BY-SA 4.0 · [File:Bilbao - Puente La Salve, Guggenheim, Torre Iberdrola 01.jpg](https://commons.wikimedia.org/wiki/File:Bilbao_-_Puente_La_Salve,_Guggenheim,_Torre_Iberdrola_01.jpg)
  - `urkiola_cruces.jpg`: Zarateman · CC0 · [File:Urkiola - Mirador de Las Tres Cruces 09.jpg](https://commons.wikimedia.org/wiki/File:Urkiola_-_Mirador_de_Las_Tres_Cruces_09.jpg)
  - `costa_zumaia.jpg`: Jörg Braukmann · CC BY-SA 4.0 · [File:Basque coast near Zumaia.jpg](https://commons.wikimedia.org/wiki/File:Basque_coast_near_Zumaia.jpg)
  - `gaztelugatxe_vert.jpg`: Giorgio Galeotti · CC BY-SA 4.0 · [File:Gaztelugatxe - Bakio, Spain - July 20, 2024.jpg](https://commons.wikimedia.org/wiki/File:Gaztelugatxe_-_Bakio,_Spain_-_July_20,_2024.jpg)

**Antes de publicar, confirmad que BASQPLAN tiene derechos de uso publicitario sobre ese vídeo y esas fotos** (si son propios, de colaboradores como el barco o el obrador, o de banco de imágenes). Lo mismo con las personas que aparecen: el obrador de anchoas, la ceramista, el artesano y los clientes en el viñedo.

No he usado imágenes generadas con IA. El vídeo no lleva títulos de experiencias: las imágenes hablan solas.

## Mejoras con rodaje propio (opcional)

El material de la web es fotográfico en su mayoría. Para el nivel de «campaña» conviene grabar estos planos en vídeo vertical 4K, 25–50 fps, con luz de mañana o atardecer:

1. Vertido de txakoli «escanciado» desde altura, en cámara lenta, en una de las bodegas de Aia o Getaria.
2. Manos sacando anchoas de la lata en el obrador de Getaria (plano detalle).
3. Proa del barco abriendo la estela frente al Flysch, desde la popa y con gente señalando.
4. Torno o pincel en el taller de cerámica de Zumaia (macro).
5. Niebla sobre Pagoeta al amanecer, con dron y movimiento lateral.
6. Un brindis entre amigos en el viñedo con el mar detrás, al contraluz del atardecer.

Si no hay rodaje y aun así queréis probar con IA (no recomendado para personas), estos son prompts para paisajes y detalles sin rostros. Revisad siempre el realismo antes de usarlos:

- *«Cinematic vertical 9:16 drone shot at sunrise, low fog rolling over green hills of Pagoeta natural park, Basque Country, soft warm light, realistic, 4K, natural colors, no people»*
- *«Macro slow motion vertical shot of white txakoli wine being poured from height into a glass, wooden table, soft window light, shallow depth of field, realistic»*
- *«Vertical aerial shot of turquoise waves breaking over the layered flysch rock strata of Zumaia at golden hour, cinematic, realistic textures»*

## Cómo regenerar o editar

```bash
pip install pretty_midi numpy pillow
apt-get install fluidsynth fluid-soundfont-gm ffmpeg
python3 reel/scripts/prepare_assets.py   # separa los dípticos de la web en planos
python3 reel/scripts/compose_music.py    # pista temporal + latido
python3 reel/scripts/build_reel.py       # vídeos (≈7 min) + portada
python3 reel/scripts/make_storyboard.py  # escaleta.csv + storyboard.jpg
```

- **Textos:** `TEXT_OPEN`, `TAGLINE` y `QUESTION` al principio de `scripts/build_reel.py`.
- **Planos:** la lista `SHOTS`, con `(segundo de entrada, fuente, opciones)`. La fuente `"v@52.6"` es el vídeo de la web desde el segundo 52,6; cualquier otro nombre es una foto de `reel/assets/` (web) o de `photos/` (Wikimedia). Opciones: `pos` (encuadre fijo x, y entre 0 y 1) y `tr` (`cut` o `fade`).
- **Cambiar un plano:** pon la foto o el vídeo nuevo en `reel/assets/` (o cambia el segundo `v@…`) y vuelve a ejecutar `build_reel.py`.
- **Editor externo:** `escaleta.csv` tiene los tiempos exactos de entrada y salida de cada plano para rehacerlo en Premiere, DaVinci o CapCut.

## Zoom desde el espacio hasta Pagoeta

[`output/basqplan_zoom_pagoeta.mp4`](output/basqplan_zoom_pagoeta.mp4): clip vertical de 6 s, sin sonido, con el efecto de zoom tipo «Google Earth».
Empieza viendo Europa, cae sobre el Cantábrico, Zarautz y Orio, y termina sobre las copas del bosque del Parque Natural de Pagoeta (Aia).
Al final aparecen un pin dorado y el rótulo «*Pagoeta* · PARQUE NATURAL · AIA, GIPUZKOA».

- **Imágenes reales de satélite y ortofoto**, ambas con licencia CC BY 4.0, que permite el uso comercial con atribución:
  Sentinel-2 cloudless 2016 de EOX (s2maps.eu, datos Copernicus) en el vuelo alto y PNOA © IGN en el final, con un detalle de hasta 25 cm.
  El mar siempre es de Sentinel-2. La atribución va escrita en pequeño en la parte de abajo del vídeo.
  No se usan imágenes de Google Maps ni de Google Earth, porque sus condiciones no permiten usarlas así.
- **Para cambiarlo**, edita el principio de [`scripts/map_zoom.py`](scripts/map_zoom.py): `TARGET` (destino en lat/lon),
  `Z_START`/`Z_END` (altura de salida y de llegada), `ZOOM_LEN`, `DURATION`, `TITLE` y `SUBTITLE`.
- **Para generarlo:** `python3 reel/scripts/map_zoom.py`. La primera vez descarga unas 2.500 teselas de `tiles.maps.eox.at` y `www.ign.es`, que se guardan en `reel/tiles_cache/` (no se sube al repositorio).

## Collage de Pagoeta: experiencias de Iturraran

[`output/basqplan_collage_pagoeta.mp4`](output/basqplan_collage_pagoeta.mp4): clip vertical de 17,3 s, sin sonido, que vende las experiencias de Iturraran
(apicultura, taller de pan y ferrería y molino de Agorregi) además del sitio. [`output/basqplan_pagoeta_completo.mp4`](output/basqplan_pagoeta_completo.mp4)
es el mismo collage precedido del zoom de entrada (`map_zoom.py --intro`), unido con `scripts/pagoeta_completo.py`.

| Tiempo | Bloque | Formato y planos |
|---|---|---|
| 0 – 4 s | El sitio · *Pagoeta* | 3 franjas que entran a ritmo: bosque desde el aire, hayedo a contraluz, cascada |
| 4 – 6,7 s | Apicultura · *Erleen sekretuak* | apicultores junto a la colmena (pantalla completa) · abeja + panal |
| 6,7 – 10 s | Taller de pan · *Ogia egin* | manos amasando + grano en el molino · panes formados · panes en la mesa |
| 10 – 14 s | Ferrería y molino · *Agorregi* | herrero en la forja + reja con agua · túnel, hierro al rojo, fuego · molino en el bosque |
| 14 – 17,3 s | Cierre | caserío Iturraran + logotipo + «*Iturraran* · APICULTURA · PAN · OFICIOS · Parque Natural de Pagoeta · Aia» |

- **Material** (`pagoeta_src/`): vídeos de las visitas de Iturraran Parketxea (Gipuzkoa Natura) y el documental «Pagoeta. Los colores de la vida»
  (Diputación Foral de Gipuzkoa). Solo tramos sin rótulos ni fundidos y **sin caras de niños**: los apicultores llevan el velo puesto y el
  encuadre del caserío deja fuera al grupo de visitantes. La atribución va en pequeño en la parte de abajo.
- **Calidad:** los originales son de 480×360. Muchas imágenes de Iturraran son fotos fijas: se amplían una vez con **Real-ESRGAN ×4**
  (red neuronal de superresolución) y se animan con un acercamiento lento, por eso pueden ir a pantalla completa. Los vídeos van en franjas
  y mitades, ampliados fotograma a fotograma con Real-ESRGAN ×2. Después se reduce el parpadeo y se añade grano fino.
- **Para generarlo:** `pip install onnxruntime` y `python3 reel/scripts/collage_pagoeta.py` (unos 30 min la primera vez; los modelos se
  descargan a `sr_models/` y lo ampliado se guarda en `sr_cache/`, que no se suben). Después, `python3 reel/scripts/pagoeta_completo.py`.
  Con `--preview` sale en un par de minutos un borrador sin IA para revisar el montaje.
- **Para cambiar planos o textos:** `SHOTS` (vídeo, segundo y encuadre), `TILES` (hueco y momento), `LABELS` y el bloque final, al principio del script.

# ROMA

A 40-second flight through the Colosseum on the day of a procession. Built with Python, Blender and OpenAI Codex. Rendered in Cycles at **1920 × 1080 · 40 fps**.

**[Download the film](https://github.com/Leonxlnx/roma/releases/download/v1.0.0/ROMA.mp4)** · [Blender scene](https://github.com/Leonxlnx/roma/releases/download/v1.0.0/ROMA-40fps.blend) · [Laptop edition](https://github.com/Leonxlnx/roma/releases/download/v1.0.0/ROMA-40fps-Laptop.blend) · [Build guide](src/Build.md)

[![Morning sunlight on the Colosseum and the tiled rooftops of Rome](docs/colosseum.jpg)](https://github.com/Leonxlnx/roma/releases/tag/v1.0.0)

## Explore the scene

Open either `.blend` in Blender 5.2.3 LTS. All 13 texture maps are packed into the file. The laptop edition simplifies the viewport and keeps the full geometry for renders. Both scenes are silent. The film includes the final color grade and stereo mix.

Use the timeline markers to jump between nine shots. Try **frame 449** for the first view of the arena or **833** to watch the drummers cross the sand.

![Nine shots from the film, from the morning approach through the arches to the evening aerial](docs/shots.jpg)

## How it works

| In the film | In the code |
| --- | --- |
| 2,660 buildings around the amphitheatre | [Street layout](src/siting.py) · [Homes and rooftops](src/tenements.py) |
| 26,947 seated spectators | [Seat assignment and crowd animation](src/tribune.py) |
| 3,790 thread paths on the red standard | [Embroidery](src/embroidery.py) · [Stitches that follow the cloth](src/threadwork.py) |
| 40 marchers leaving footprints as each sandal lands | [Gaits and drum strikes](src/musicians.py) · [Sandal impressions](src/imprints.py) |
| 40 linen panels moving above the stands | [Canopy](src/velarium.py) · [Rigging](src/tackle.py) |
| 1,600 individually rendered frames | [Camera paths](src/flight.py) · [Render queue](src/queue_render.py) · [Color grade](src/finish.py) |

Start with [the scene builder](src/build.py) or follow the [rebuild instructions](src/Build.md). The [scene checks](reports/scene.json) cover the camera paths, packed textures, drum strikes and 3,933 timed footprints.

## References and sound

This is an artistic reconstruction. The [photographs and historical sources](Credits.md) guided the modeling. All geometry, textures and sky were made for this project without downloaded models or AI-generated images.

The soundtrack features *Epical Drums 05* by Grigoriy Nuzhny and seven sound effects from Mixkit. The [track list](audio/README.md) and [cue sheet](audio/cue-sheet.json) document the mix. The licensed recordings are included only in the finished film.

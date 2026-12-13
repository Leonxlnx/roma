# Rebuild ROMA

The [full scene](https://github.com/Leonxlnx/roma/releases/download/v1.0.0/ROMA-40fps.blend) has the geometry, keyframes, camera cuts, materials and packed textures. It opens without third-party add-ons, startup scripts, asset libraries or an internet connection. The crowd uses Geometry Nodes, with the original actors linked through collection inputs. For a laptop, start with the [laptop edition](https://github.com/Leonxlnx/roma/releases/download/v1.0.0/ROMA-40fps-Laptop.blend). It draws simpler houses, statues and trees in the viewport. It hides the dense crowds, distant groves, smoke and herbs while editing. Camera renders still use all the original models. This copy opens at frame 62. The text editor has a short guide in German.

The 40-second production has 1,600 frames. Build the original 25 fps animation first. The timeline conversion below changes the Blender scene before rendering. Everything from the camera shutter to the contact times in the sand then runs on a 40 fps edit. The color pass and soundtrack are separate from the Blender scene.

## Rebuild from source

The working environment used Blender 5.2.3 LTS, Python 3.13 and FFmpeg 8. The scene builder uses Blender’s bundled Python. The surface and finishing tools use the separate Python environment. Run the PowerShell commands below from the repository root with `python`, `blender`, `ffmpeg` and `ffprobe` on PATH. The scripts run Blender in the background. The names with spaces below are the local output names. Release downloads use hyphens.

```powershell
python -m pip install -r src/requirements.txt
New-Item -ItemType Directory -Force -Path Film,work/audio,work/maps,work/frames40,work/samples,work/graded40,work/check40 | Out-Null
Copy-Item Credits.md Film/Credits.md
python src/quarry.py
python src/sediment.py
python src/cumulus.py
python src/embroidery.py
blender -b --factory-startup --python-exit-code 1 -t 1 -P src/build.py -- city sails royal people film
Copy-Item work/ROMA.blend Film/ROMA.blend
```

The build constructs the arches, columns, statuary, city, seating, crowd, parade, sails and birds. The district solver checks all 2,660 rotated roof footprints against one another and the reserved courts. It places trees on the remaining ground. The district has 138 different elevations and roof forms. Shutters turn about real hinges, and the distant balconies, window sills and beams cast shadows on the plaster. The near roofs have overlapping pans and curved cover tiles, with 235,500 pans across 231 instances.

The four Python generators create every texture and light field from mathematical functions. The morning sky uses a stack of three-dimensional vapour slices. The solver traces the sun through them, then integrates the scattered light along each view direction. Its three output channels hold sunlight, diffuse sky light and extinction. The Blender world shader adds colour and moves the clouds over time. Reference photographs are never passed to these scripts.

The revised exterior uses separate material coordinates for linked arcade meshes, relief on the faces of the voussoirs, different roof forms, rooftop terraces and planted street edges. The editable crowns in the city keep their level of detail throughout each take. The planting survey checks the distance between all 1,433 trunks. Four separate ranges have sculpted gullies, flanks and saddles, with changes in pasture and exposed rock across the slopes. The distant woods and low herbs use separate geometry node collections. The cooking smoke is a thin, moving shell with view-dependent transparency. The clay pass hides these optical surfaces.

## Street life and seating

The clothing library in **via.py** has 21 walkers at each of four speeds. The route and the scale of a pedestrian determine which gait to use. The other 49 residents stand on terraces, in the arcades and on balconies. **textores.py** builds a range of 12 booths and dresses their owners. Each of the 35 shops sells pottery, fruit, bread or woven cloth.

In **tribune.py** the camera paths guide seating. The projected height of each spectator determines which 6,510 of the 26,947 seats receive the most detailed figures. The selected seats keep the same actor for the entire film. The 132 additional figures have separate finger shapes, hems and gestures. **via_check.py** verifies the loops in both crowds across 1,000 frames. It checks the spacing between adjacent upper bodies using a horizontal ellipse. Sleeves may touch and this test does not measure waving hands. For the people in the street and on the terraces it also checks leg geometry against tunics in 3,472 poses, including the interpolated halfway poses.

**rooftops.py** and **portae.py** provide six extra lenses each for stills. With the full project open, import either module from the source directory in Blender's Python console and call its `place(index)` function with an integer from 0 to 5. This temporarily assigns the lens to the first camera marker and jumps to frame 39. Reopen the file without saving to return to the original edit.

## Optional laptop copy

The first command builds the lighter editing view. The second one reopens it and verifies which objects appear in the viewport and which appear in a camera render. Both commands keep the original file intact.

```powershell
blender -b --factory-startup --python-exit-code 1 Film/ROMA.blend -t 1 -P src/laptop.py -- "Film/ROMA - Laptop.blend"
blender -b --factory-startup --python-exit-code 1 "Film/ROMA - Laptop.blend" -t 1 -P src/laptop.py -- test
```

The simple forms in collection 90 are stationary guides for navigating the original layout. To edit an individual house, hide collection 90 and enable the eye for collection 15. When changing the layout, regenerate the guides from the full model. The laptop copy sets Cycles to one CPU thread. The two files have comparable memory requirements. The saving comes from how much geometry the editor draws.

## Check the animation without rendering

The following command verifies camera positions, cloth seams, moving fittings, drum contacts, footprints and embedded maps. It checks the camera curves and the distance between the centres of 2,039 pedestrians at all 1,000 exposure times. It also checks the separation of trees in the city, the 76 numbered gates, four unnumbered passages, roof layout, flock separation and wing spans. It tests all 160 robed marble figures against the arcade openings and the tops of their plinths. It writes a JSON report without rendering or modifying the project.

```powershell
blender -b --factory-startup --python-exit-code 1 Film/ROMA.blend -t 1 -P src/audit.py -- work/scene-report.json
```

The optional wardrobe check samples a full cycle of the procession. It tests the cloth meshes against the moving legs and nearby parts of the drums and standards in 1,040 poses.

```powershell
blender -b --factory-startup --python-exit-code 1 Film/ROMA.blend -t 1 -P src/clearance.py
```

## Native 40 fps edit

The next step retimes all the stored animation and writes a new project alongside the original. It refuses to overwrite an existing 40 fps project. The conversion updates 663 actions, 4,582 curves, 125,949 keys and the per-face time attributes used by the sand impressions. The lighting stays on the outgoing take until each cut. The second command reopens the result to check the lens paths at the centre and edges of every exposure. It tests the drum contacts and the footprint times against the new frame rate.

```powershell
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -t 2 "Film/ROMA.blend" -P src/retime40.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -t 1 "Film/ROMA 40fps.blend" -P src/audit40.py -- work/check40/audit.json
```

For the optional laptop version, convert and check the editing copy too.

```powershell
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -t 1 "Film/ROMA - Laptop.blend" -P src/retime40.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -t 1 "Film/ROMA 40fps - Laptop.blend" -P src/audit40.py -- work/check40/audit-laptop.json
```

## Picture

For a quick check at frame 62, run the following command. If you downloaded the full scene, save it as `Film/ROMA 40fps.blend` before using these commands. The packed scene needs no separate map generation. The first frame number is inclusive and the second is exclusive.

```powershell
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -t 1 "Film/ROMA 40fps.blend" -P src/render.py -- 62 63 12 work/test 1920
```

For the 1,600-frame sequence, run the following commands. The queue opens one worker at a time and skips complete frames. By default it uses up to eight threads, capped at half the logical CPUs. Set the ROMA_THREADS environment variable to use fewer. The queue checks available memory and battery charge. It pauses its own worker when power or memory runs low and retries the interrupted frame when resources are available. On Windows the worker can return to normal process priority during a timed render when CPU contention is high. The script never sets elevated priority. Set the BLENDER environment variable if the executable is installed at a different location. The path count can vary from the original render, which adjusted to available time.

```powershell
python src/queue_render.py --40
python src/master.py develop 1 1601 --40
```

For a one-thread color pass alongside Blender, run `python src/develop.py --40` in a separate terminal instead of the second command. Each finished picture uses the current exposure and its adjacent frames for motion-compensated noise reduction. Hard cuts are filtered separately. The grade applies a print-style tone curve, warm highlights, cool shadow tones, optical diffusion, grain and gentle edge falloff.

The standard queue uses ten paths per pixel. For a timed run, copy reports/pace.json to work/frames40/pace.json and append a future ISO 8601 date and time with a UTC offset to the queue command. In that mode the render worker checks a rolling median of recent exposure times. It adjusts the path count within each shot and keeps the resolution, frame times and animation intact. The saved settings describe the final configuration of the render. The queue writes the actual path counts to a local frame log. Results can vary with CPU speed and system load.

## Sound and release

See the [track list](../audio/README.md) and [cue sheet](../audio/cue-sheet.json) for the eight Mixkit recordings. To recreate the mix, obtain the original recordings under their applicable terms. Put them in `work/audio/` with the names from `audio/receipts/` minus the final `.json`. For example, `music-680.mp3.json` corresponds to `work/audio/music-680.mp3`. The script checks the SHA-256 hash of each recording. The film checks below also require the render and grading logs from your own run.

```powershell
python src/soundtrack.py
python src/master.py video 1 1601 web ROMA.mp4 --40
python src/verify40.py
python src/master.py video 1 1601 master ROMA-HQ.mp4 --40
python src/verify40.py Film/ROMA-HQ.mp4
python src/package_film.py frames sources --40
```

To start the export while the color pass is still running, make the soundtrack first, then append `--follow` to the video command. The encoder reads the finished PNGs in sequence, waiting for each new exposure. Frames always arrive at 40 fps on the video timeline, regardless of how long the machine spends rendering each one. The final file appears in Film only after a full decode check. On Windows this background export is limited to two logical processors at below-normal priority.

Both MP4 editions contain the licensed audio. The repository contains no standalone sound recordings. The second encode uses a slower preset and a higher bitrate ceiling for the fine details in the crowd. After building both Blender editions and running the commands above, run `python src/package_film.py offline --40` to make the portable player archive. This archive contains the compact MP4 and excludes the larger files. The player can optionally compare the first draft to the film when the initial still is present at Review/Original.png.

## Gallery

The four JPEGs in **ROMA - Bilder.zip** come directly from the 40 fps film before MP4 compression. For optional 3840 × 2160 studies, open the 25 fps working master. Motion blur is disabled for these stills. For a matched opening pair, use the same frame and lens with the clay material override on the second render.

```powershell
blender -b --factory-startup --python-exit-code 1 Film/ROMA.blend -t 1 -P src/stills.py -- 16 39 154 211 287 478 601 694 860 985
blender -b --factory-startup --python-exit-code 1 Film/ROMA.blend -t 1 -P src/stills.py -- 12 39 --clay
python src/prints.py
```

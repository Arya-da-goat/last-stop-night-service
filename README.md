# Last Stop · Dead Air

Mara has been missing for thirty years. At 00:13 she calls you from the closed station where your dad once counted twelve passengers and filed a report for eleven.

[Download LastStop.apk](https://github.com/Arya-da-goat/last-stop-night-service/releases/latest/download/LastStop.apk)

Move with the left thumb and look with the right. Tune Mara’s receiver, operate the signal interlock, search the platform by her description and choose what to do with the master recording. Walking softly lets you cross a lit platform during an inspection. Getting caught returns you to your most recent completed objective. Desktop controls are WASD, mouse look, E to interact, C to toggle soft steps and Escape to pause.

## Development

Open project.godot in Godot 4.4.1 or newer. The compatibility renderer targets mobile hardware. The four original Blender models are in tools/StationModels.blend. Their lightweight glTF exports are in art. To regenerate them, run `blender -b -P tools/model_station.py` from the project root.

The Android workflow builds from the official Godot template, verifies the APK signature and publishes an ARM APK. Each hosted runner uses a debug signing key. A subsequent build may require uninstalling the previous build before installation.

## Version 1.1

The four platform cells share a material atlas. Original Blender meshes, tiled walls, tactile paving and station artwork are baked before packaging. Lantern and uniform details are editable in the inspector model. Each inspection changes a shared colour tint and the instanced fluorescent tubes. Audio cues are precomputed.

To rebuild assets after editing: run the Blender script above, then `python tools/bake_platform.py`. To regenerate the artwork, run `python tools/station_atlas.py` with Pillow and DejaVu fonts installed. `python tools/bake_cues.py` rebuilds the sound files. The checked-in assets are ready to import directly in Godot.

The build renders three fixed camera views of version 1.0 and the current commit with software OpenGL at 960 × 540. The Actions log records median draw calls, median frame time and 95th-percentile frame time over 100 frames per shot after warmup. Measurements apply to that runner. The APK uses a release-mode engine with a development signature.

## Model collection · version 1.2

[Open the model sheet](images/StationModels.jpg) or download the [editable Blender file](https://github.com/Arya-da-goat/last-stop-night-service/releases/latest/download/StationModels.blend). The master scene keeps separately editable parts and named collections. The game uses joined geometry for the inspector and bakes the carriage, bench and ticket validator into the platform cells. CI rebuilds the models and their studio renders when the modelling scripts change.

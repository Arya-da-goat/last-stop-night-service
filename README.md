# Last Stop · Night Service

A short original first-person horror game for Android. The clock at Kestrel Quay reads 00:13. Punch your ticket at three machines and board the last train. An inspection bell sounds before the lights turn amber. Release the movement pad while the inspector watches. Looking around is safe.

[Download the Android APK](https://github.com/Arya-da-goat/last-stop-night-service/releases/latest/download/LastStop.apk)

Play in landscape. Drag the left half to move and the right half to look. Use Punch or Board near the amber destination. On desktop use WASD, mouse or arrow keys, E to interact, and Esc to pause.

## Development

Open project.godot in Godot 4.4.1 or newer. The compatibility renderer targets mobile hardware. The four original Blender models are in tools/StationModels.blend. Their lightweight glTF exports are in art. To regenerate them, run `blender -b -P tools/model_station.py` from the project root.

The Android workflow builds from the official Godot template, verifies the APK signature and publishes an ARM APK. Each hosted runner uses a debug signing key. A subsequent build may require uninstalling the previous build before installation.

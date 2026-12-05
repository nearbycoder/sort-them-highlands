# The trailer

The game films its own trailer. `shots.txt` lists every shot: where the camera goes, and what happens in the shop while it rolls (see the top of `game/Assets/Scripts/Dev/Film.cs` for every command). Build the Mac app, then film the shots at 1440p with motion blur:

```sh
"build/Sort Them Highlands.app/Contents/MacOS/Sort Them Highlands" -screen-fullscreen 0 -screen-width 640 -screen-height 360 \
  -film trailer/shots.txt -out build/trailer/clips
```

Add `-draft` for quick, low-quality takes while you change shots. Each shot is saved as an `.mp4` with a `.wav` of what the game sounded like.

`edit.py` then cuts the shots to the score, with Hamish's welcome over the opening and the words and logo on top, and writes `build/trailer/trailer.mp4`:

```sh
uv run --with numpy --with pillow --with librosa --with soundfile --with pyloudnorm python trailer/edit.py
```

The score comes from `audio/eleven.py trailer`. Every cut in `edit.py` lands on one of its beats, so if you record a new score, check the cut times again. The website plays the trailer from the `trailer` release, so upload a new one with `gh release upload trailer build/trailer/trailer.mp4 --clobber`.

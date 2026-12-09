<p align="center"><img src="site/img/logo.png" width="560" alt="Sort Them Highlands"></p>

A lorry has tipped 3,251 wee Highland coos all over Hamish's shop floor. Every one has its own shelf. Pick them up, find where they live, and earn enough to buy bigger arms, a longer reach and a sheepdog whistle on the way.

**[Play it in your browser](https://nearbycoder.github.io/sort-them-highlands/#play)** · **[Download the Android APK](https://github.com/nearbycoder/sort-them-highlands/releases/download/v1.1/SortThemHighlands-Android.apk)** · **[Download it for Mac, Windows or Linux](https://github.com/nearbycoder/sort-them-highlands/releases/latest)** · **[Watch the trailer](https://nearbycoder.github.io/sort-them-highlands/#trailer)** · **[Website](https://nearbycoder.github.io/sort-them-highlands/)**

It is free and open source. If you enjoy it, you can [buy me a coffee](https://buymeacoffee.com/nearbycoder).

It recreates the mechanics of *Sort Them Ducks* with its own shop, coos, art, writing and sound, and has no connection to the makers of that game.

- 3,251 coos in 296 kinds across 25 themed shelves, from Folklore and Pirates to Sweets and Space
- Hamish, the shop's owner, talks you through it in his own voice
- A guided first few minutes, then nine upgrades and three abilities to work towards
- Ten golden bells to find, five legendary coos for the Hall of Hooves, a Highland oatcake counter, bagpipes with a temper, and a record player with five folk tunes
- Plays with a keyboard and mouse, a controller, or touch on Android, iPhone and iPad, with graphics presets from low-power laptops to big screens

## Controls

The game shows the right buttons for a keyboard, a controller or a touch screen and switches as soon as you use another one.

| Action | Keyboard and mouse | Controller | Touch |
| --- | --- | --- | --- |
| Walk, jump | W A S D, Space | Left stick, A | Drag on the left of the screen, Jump button |
| Look around | Mouse | Right stick | Drag on the right of the screen |
| Run, crouch (once you own them) | Shift, Ctrl or C | Click the left stick, click the right stick | Push the stick past its edge, Crouch button |
| Pick up a coo, or shelve one | Left mouse button | Right trigger | Tap it, or hold the hand button |
| Throw | Right mouse button | Left trigger | Throw button |
| Put one down | Q | B | Drop button |
| Switch which coo you're holding | Mouse wheel | Bumpers | Tap it in the row at the bottom |
| Talk, browse, ring | E | X | Tap it |
| Abilities | 1, 2, 3 | D-pad left, up, right | Tap the ability |
| Upgrades | Tab | View | Upgrades button |
| Pause and settings | Esc | Menu | Pause button |

If a coo gets stuck somewhere silly, **Respawn Coos** in the pause menu puts it back on the heap.

## Change the game

You need [Unity 6000.3.29f1](https://unity.com/releases/editor/archive). Open the `game` folder in Unity Hub, open `Assets/Scenes/Shop.unity` and press Play. The **Highlands** menu rebuilds the scene and builds the game.

Each coo is modelled with several materials. **Highlands > 1b. Merge coo meshes** (`Editor/CooMerge.cs`) folds every coo into one mesh that draws with one material (`Shaders/Coo.shader`), which cuts the shop's draw calls about six times over. The merged meshes go in `game/Assets/Generated`, which isn't kept in git; every build makes them if they're missing.

The models are made by Python scripts for [Blender 5](https://www.blender.org/download/):

```sh
blender -b -P blender/shop.py     # the shop, its shelves and props
```

| Where | What |
| --- | --- |
| `blender/` | Scripts for every model, the coos and their icons |
| `audio/eleven.py` | Records the sound effects, Hamish's voice and the soundtrack with ElevenLabs |
| `audio/sfx.py`, `audio/music.py` | The synthesised sounds and tunes the game started with |
| `game/Assets/Scripts/Core/Upgrades.cs` | Every upgrade, value and price |
| `game/Assets/Scripts/Game/Tutorial.cs` | The guided first few minutes |
| `game/Assets/Editor/Build.cs` | Puts the shop scene together and builds the game |
| `trailer/` | The trailer's shot list, filmed by the game itself, and the script that cuts it together |
| `site/` | The website |

To record new sounds, put an [ElevenLabs](https://elevenlabs.io) API key in `ELEVENLABS_API_KEY` and run, for example:

```sh
uv run --with numpy --with librosa --with soundfile --with torch --with transformers python audio/eleven.py sfx moo
uv run --with numpy --with librosa --with soundfile python audio/eleven.py voice
```

Hamish's lines are read from the scripts, so change a line in `Props/Hamish.cs` and run `voice` again to record it.

## Release a version

Build on the Mac with **Highlands > 3. Build Mac app**, **3. Build Windows**, **3. Build Linux** and **3. Build Web**, or build all four and pack them with `build/unity.sh Highlands.EditorTools.Build.Release`. The Mac app is signed and notarized with `macos/release.sh`, using a notarytool keychain profile or an App Store Connect API key:

```sh
export MAC_SIGN_IDENTITY='Developer ID Application: Your Name (TEAMID)'
bash macos/release.sh 'build/Sort Them Highlands.app' build/mac-dist --keychain-profile YOUR_PROFILE
# or: ... build/mac-dist --key AuthKey_XXXX.p8 --key-id XXXX --issuer YOUR-ISSUER-ID
gh release create v1.1 build/mac-dist/SortThemHighlands-Mac.{dmg,zip} build/SortThemHighlands-{Windows.zip,Linux.tar.gz,Web.zip}
```

For Android, install the editor's **Android Build Support** module with its SDK, NDK and OpenJDK. Set `HIGHLANDS_ANDROID_KEYSTORE` to the path of the release keystore (alias `highlands`) and `HIGHLANDS_ANDROID_PASSWORD_FILE` to a private file containing the store and key password. Use the same signing key and increase the Android bundle version code for updates. From the repository root, run the editor to create `build/SortThemHighlands-Android.apk`:

```sh
Unity -batchmode -quit -projectPath "$PWD/game" -buildTarget Android -executeMethod Highlands.EditorTools.Build.Android
```

The iPhone and iPad version builds an Xcode project with **3. Build iPhone and iPad** (switch the editor to iOS in **File > Build Profiles** first), then `ios/release.sh` archives it and uploads it to App Store Connect for TestFlight, signing with your team's automatic signing and an App Store Connect API key:

```sh
HIGHLANDS_BUILD=3 build/unity.sh Highlands.EditorTools.Build.IOS     # starts the editor on iOS; the build number must go up every upload
bash ios/release.sh --key AuthKey_XXXX.p8 --key-id XXXX --issuer YOUR-ISSUER-ID
```

The website publishes itself from `site/` whenever it changes on `main` or a version is released. It plays the browser version from the latest release and the trailer from the `trailer` release. The browser version keeps its save in the browser's storage for the site, saves every 15 seconds and whenever it is paused or put away, and loads one tune at a time to save memory.

## Licence

The code is under the [MIT licence](LICENSE). The models, textures and pictures are under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), so you can use them anywhere if you credit Sort Them Highlands. Some things have their own terms:

- **The recorded soundtrack** was made with [ElevenLabs](https://elevenlabs.io/terms-of-use), which allows it in the game but not as separate files, so it is not in this repository. Without it the game plays the four synthesised tunes in `game/Assets/Resources/Music`. `audio/eleven.py music` records a new one.
- **Sound effects and Hamish's voice** in `game/Assets/Resources/Audio` and `Voice` were made with [ElevenLabs](https://elevenlabs.io/terms-of-use). Use them in this game and versions of it, not as a separate sound library.
- **Fonts**: Fredoka and Nunito are under the [Open Font License](https://openfontlicense.org).

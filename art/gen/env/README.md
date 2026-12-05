# Environment textures

Made by `blender/env_textures.py`:

```
uv run --with numpy --with pillow --with scipy python blender/env_textures.py
```

Every texture is built from wrap-around noise, so it tiles with no seam.

- **Detail maps** (greyscale, 0.5 = neutral) go to `game/Assets/Textures/<Name>.png`. They plug straight into the `_Detail` slot of `Highlands/Prop` and `Highlands/Floor`. They are linear and Repeat, which is what `Build.Textures()` already gives any name it doesn't list.
- **Spare maps** for a future shader live in this folder: `<Name>_N` is an OpenGL (+Y) normal map, `<Name>_R` is roughness (white = rough), and `<Name>_H` is height. Today's shaders don't sample them, and nothing copies them into the game.

## Proposed wiring in `Build.Materials()`

| Material | Detail | Amount | Scale | Notes |
| --- | --- | --- | --- | --- |
| Stone | Plaster | 1.0 | 1 | The walls' UVs are 0.5 per metre, so one repeat covers 2 m. The gables match. |
| Wood | WoodGrain | 0.8 | 1 | 1 m repeat; the grain runs along each part's long axis. |
| Paint | PaintBrush | 0.5 | 1 | spec stays 0.12 |
| Plastic | PaintBrush | 0.2 | 1 | spec stays 0.35 |
| Metal | PaintBrush | 0.35 | 1 | spec 0.6, metal 1 (brushed brass) |
| TartanRed / TartanGreen / TartanPurple | Twill | 0.4 | 3 | `_MainTex` stays the same |
| Floor (Highlands/Floor) | FloorTile | fixed 0.6 in the shader | world xz × 0.35 | Swap `Tile` for `FloorTile`. |
| Grass | Grass | 0.9 | 40 | The yard quad's UVs run 0 to 1 over 160 m, so scale 40 gives a 4 m repeat. Keep the tint. |
| Cloth, Knit | unchanged | | | The coo wardrobe uses Cloth about 650 times. |

Paint, Plastic, Metal and Wood are shared with the coo models. At coo scale a 1 m repeat shows only a smooth patch of it, so they should be unaffected.

# Cahaya Mahligai logo (recreated vector)

No original source file existed, so this logo was redrawn as a vector by tracing the only available copy, `logo.jpg` (a 402×337 photo of the logo on a navy poster, cropped at the ribbon ends).

## Files
| File | Use |
|---|---|
| `cahaya-mahligai-logo.svg` | Master vector, transparent background. All text is converted to outlines, so no fonts are needed. |
| `cahaya-mahligai-logo-navy.svg` | Same on the navy background from the original artwork. |
| `cahaya-mahligai-logo-{512,1024,2048}.png` | Transparent PNGs (width in px). |
| `cahaya-mahligai-logo-white-1024.png`, `-navy-1024.png` | Solid-background PNGs. |
| `cahaya-mahligai-logo-square*.svg/png` | Square canvas with padding, safe for circular crops (site badge, avatars, app icons). |

## Colours
- Red `#EF3340` (Singapore flag red), white `#FFFFFF`
- Lettering yellow `#F4E34C` with near-black outline `#111111`
- Navy outline/background `#0F2A3D`

## What was guessed
- **Fonts**: the originals are unknown. Archivo Black (condensed for the ribbon) stands in for the heavy lettering, and Nunito Black for "Belia Kudrat Singapura". Both are free (SIL OFL).
- **Exact colours**: the photo is dim and washed out, so colours are normalised; red is the official flag red.
- **Ribbon ends**: both ends were cut off in the photo. The folded swallow-tail ends are a redesign in the style of the visible parts.
- **Bottom of the diamond**: hidden behind the ribbon in the original, kept hidden here.
- "gapura" in "Belia Kudrat Singapura" turns red over the red half, as in the original.

## Editing
`source/gen.py` builds the SVG from `source/params.json` (positions, sizes, colours). `source/build_all.sh` regenerates every file; it needs Python with `fonttools`, Node with Playwright, and the two fonts (from the `@fontsource/archivo-black` and `@fontsource/nunito` npm packages) in `/tmp/logo/`.

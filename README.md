# Wudaokou · 五道口

[中文说明](README_zh.md) · [Interactive 360° Tour (52 spots)](https://spatiaos.github.io/Wudaokou/#a03) · [Original Prompt](PROMPT.md) · [Making of (中文)](MAKING_OF.md) · [Download .blend](https://github.com/SpatiaOS/Wudaokou/releases/download/v1.0.0/Wudaokou.blend) · [Render Examples](examples/README.md)

![Looking across Chengfu Road from above U-Center](images/frommap.jpg)

*Frame 1136, looking northwest across Chengfu Road from a test camera placed above U-Center (outside the main film edit).*

A procedural 3D reconstruction of Wudaokou, Beijing (~2.38 km²) in Blender 4.5, covering Line 13 Wudaokou Station, Chengfu Road, U-Center, Huaqing Jiayuan, TusPark, and the approach to Tsinghua University. Built with Codex (`GPT-6.3-Astra` in persistent mode) starting from a single [Chinese prompt](PROMPT.md), followed by street-level verification, revisions, and multi-pass Cycles rendering.

Two 60-second 4K films are shot inside the same scene:
- **Wudaokou** — a 12-shot edit following the neighborhood from daylight into dusk.
- **Along Chengfu Road** — a single continuous ~976 m camera flight descending from U-Center, passing beneath the elevated metro bridge, and turning north toward Tsinghua University.

| Platform view from a departing train | Storefronts below Huaqing Jiayuan |
| --- | --- |
| ![Train at Wudaokou](images/a14.jpg) | ![Storefronts](images/b08.jpg) |

## Watch Online & Downloads

Web preview (720p films and 4096 × 2048 panoramas): [Watch the 12-shot film](https://spatiaos.github.io/Wudaokou/#a03/feature/1) · [Watch the continuous take](https://spatiaos.github.io/Wudaokou/#a03/route/1) · [Browse 52 panoramas](https://spatiaos.github.io/Wudaokou/#a03)

| File | Size | Contents |
| --- | ---: | --- |
| [Wudaokou.blend](https://github.com/SpatiaOS/Wudaokou/releases/download/v1.0.0/Wudaokou.blend) | 403 MiB | Packed Blender 4.5.17 LTS scene with 65 cameras, embedded textures, animation, and audio |
| [SourceKit.zip](https://github.com/SpatiaOS/Wudaokou/releases/download/v1.0.0/SourceKit.zip) | 192 MiB | Offline rebuild kit: frozen map/elevation extracts, textures, vehicle meshes, code, checks, and licenses |
| [Wudaokou.mp4](https://github.com/SpatiaOS/Wudaokou/releases/download/v1.0.0/Wudaokou.mp4) | 577 MiB | 4K (3840 × 2160, 24 fps) 12-shot film with stereo score mix and an alternate city-ambience audio track |
| [AlongChengfu.mp4](https://github.com/SpatiaOS/Wudaokou/releases/download/v1.0.0/AlongChengfu.mp4) | 540 MiB | 4K (3840 × 2160, 24 fps) continuous ~976 m flight |

This Git repository contains the Python generator, verification outputs, and web tour, without the binary texture, audio, and map bundles (GitHub's auto-generated source archives omit them as well). For an offline rebuild from source, download `SourceKit.zip` from the [v1.0.0 release](https://github.com/SpatiaOS/Wudaokou/releases). See [SHA-256 checksums](examples/RELEASE.sha256), [rebuild instructions (中文)](REPRODUCE.md), and [credits & sources (中文)](CREDITS.md).

## Exploring Scene & Code

- **Explore or reshoot in Blender:** Open `Wudaokou.blend` in Blender 4.5.17 LTS (no add-ons or script auto-execution needed). Start in Solid viewport shading to frame your shot before switching to Cycles preview. For headless CLI rendering and custom camera poses, see [examples/README.md](examples/README.md).
- **Read the generator:** `rebuild.py` orchestrates full scene assembly. Key modules include [`src/siteplan.py`](src/siteplan.py) (local metric coordinates and street layout), [`src/metro.py`](src/metro.py) (elevated station and rolling stock), [`src/urban.py`](src/urban.py) (surrounding blocks), [`src/assemble.py`](src/assemble.py) (Blender scene assembly), [`src/film.py`](src/film.py) (12-shot edit), and [`src/through.py`](src/through.py) (continuous camera path).

## Viewpoint Check & Limitations

| Initial camera estimate | Adjusted camera |
| --- | --- |
| ![Residential building blocks the view](images/FirstPosition.jpg) | ![Revised view of the intersection](images/p29.jpg) |

When matching a reference photograph near the AI Origin Community, our initial camera estimate landed behind a residential block (left). Keeping the building geometry intact and shifting the camera ~34 m east, ~39 m north, and ~1 m lower—with updated focal length and tilt—recovered the intersection view at the exact same frame (right).

This scene is an artistic reconstruction built for filmmaking rather than surveying or navigation: storefronts combine references across several years, while building interiors, rear facades, and distant blocks are simplified. If you spot inaccuracies on a familiar corner, feel free to open an issue with the camera ID, viewing direction, and approximate reference year.

## License

[Component licenses](LICENSES.md) · Original code under [GPL-3.0-or-later](LICENSE) · Original artwork and films under CC BY 4.0 · Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

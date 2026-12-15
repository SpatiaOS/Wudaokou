# Wudaokou · 五道口

[中文](README_zh.md) · [Explore 52 panoramas](https://spatiaos.github.io/Wudaokou/#a03) · [Prompt](PROMPT.md) · [Making of (中文)](MAKING_OF.md) · [Download Blender scene](https://github.com/SpatiaOS/Wudaokou/releases/download/v1.0.0/Wudaokou.blend) · [Shoot a frame](examples/README.md)

![Looking across Chengfu Road from above U-Center](images/frommap.jpg)

*Frame 1136. A train crosses Chengfu Road in Beijing. This view was shot from a new camera above U-Center, outside the film edit.*

One editable Blender city, two one-minute films. **Wudaokou** uses twelve cuts to follow the neighborhood from daylight into dusk. **Along Chengfu Road** takes a single camera about 976 metres from U-Center, under the railway and toward Tsinghua University. Both use the same streets, trains, traffic and light.

| On a departing train | Shops below Huaqing Jiayuan |
| --- | --- |
| ![Train at Wudaokou](images/a14.jpg) | ![Storefronts](images/b08.jpg) |

## Watch or download

[Watch the twelve-shot film](https://spatiaos.github.io/Wudaokou/#a03/feature/1) · [Watch the continuous take](https://spatiaos.github.io/Wudaokou/#a03/route/1) · [Stand under the railway bridge](https://spatiaos.github.io/Wudaokou/#a03)

| Download | Size | What you get |
| --- | ---: | --- |
| [Wudaokou.blend](https://github.com/SpatiaOS/Wudaokou/releases/download/v1.0.0/Wudaokou.blend) | 403 MiB | Packed Blender 4.5.17 LTS scene with 65 cameras |
| [SourceKit.zip](https://github.com/SpatiaOS/Wudaokou/releases/download/v1.0.0/SourceKit.zip) | 192 MiB | Frozen production inputs, code, tests, credits and asset licenses |
| [Wudaokou.mp4](https://github.com/SpatiaOS/Wudaokou/releases/download/v1.0.0/Wudaokou.mp4) | 577 MiB | 4K, 24 fps, twelve shots, stereo mix and alternate city ambience |
| [AlongChengfu.mp4](https://github.com/SpatiaOS/Wudaokou/releases/download/v1.0.0/AlongChengfu.mp4) | 540 MiB | 4K, 24 fps, continuous camera flight |

The web tour serves 720p previews and 4096 × 2048 panoramas. For a complete rebuild, use SourceKit.zip instead of GitHub’s automatically generated archive. [SHA-256 checksums](examples/RELEASE.sha256) · [Credits and sources](CREDITS.md)

## Start with a question

- **What did you ask Codex?** Read the [original Chinese prompt](PROMPT.md). The session used GPT-6.3-Astra in persistent mode. The results also reflect subsequent reviews, revisions and rendering decisions.
- **Can I move the camera?** Open Wudaokou.blend from the [release](https://github.com/SpatiaOS/Wudaokou/releases) in Blender 4.5.17 LTS. Use solid view first. The scene includes packed textures, camera markers and sound. No add-on or script auto-execution is required.
- **How do I build it?** Download SourceKit.zip from the same release. The Workshop folder includes code and frozen inputs. Git alone omits the texture, sound and map bundles. See [reproduction instructions](REPRODUCE.md).
- **Where is the geometry?** Start with [street layout](src/siteplan.py), [the elevated station and train](src/metro.py), [buildings](src/urban.py), [Blender assembly](src/assemble.py) and [the continuous camera path](src/through.py).

## When the building disappears

| Initial camera | Revised camera |
| --- | --- |
| ![Residential building blocks the view](images/FirstPosition.jpg) | ![Revised view of the intersection](images/p29.jpg) |

The first attempt to match a photograph of the AI community put a residential building across the view. We kept the building, moved the camera roughly 34 m east, 39 m north and 1 m down, then adjusted the lens and tilt. Both pictures show the same instant.

The detailed area covers about 2.38 km². Storefronts reflect several years of references. Interiors, rear elevations and distant neighborhoods are simplified. This is an artistic reconstruction for filmmaking. Do not rely on it for surveying or navigation. If you recognize a corner that needs work, include the viewpoint, direction and year in an issue.

[Licenses by component](LICENSES.md) · Code GPL-3.0-or-later · Original artwork CC BY 4.0 · Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0.

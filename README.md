# Wudaokou · 五道口

[中文](README_zh.md) · [Original prompt](PROMPT.md) · [Downloads](https://github.com/SpatiaOS/Wudaokou/releases) · [Rebuild guide](REPRODUCE.md) · [Credits](CREDITS.md)

![Looking across Chengfu Road from above U-Center](images/frommap.jpg)

*Frame 1136. A train crosses Chengfu Road in Beijing. This view was shot from a new camera above U-Center, outside the film edit.*

One editable Blender city, two one-minute films. **Wudaokou** uses twelve cuts to follow the neighborhood from daylight into dusk. **Along Chengfu Road** takes a single camera about 976 metres from U-Center, under the railway and toward Tsinghua University. Both use the same streets, trains, traffic and light.

| Leaving the station | Shops below Huaqing Jiayuan |
| --- | --- |
| ![Train at Wudaokou](images/a14.jpg) | ![Storefronts](images/b08.jpg) |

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

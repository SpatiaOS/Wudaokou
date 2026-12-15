# 五道口 · 可编辑制作源文件

这是 Blender 城市场景的制作包。直接打开交付目录的 `Wudaokou.blend` 即可改动或渲染原工程。希望修改片区生成规则、镜头曲线、材质或声音合成时，再按本文从源文件重新组装。

> 注：本文目录与命令对应 [Releases](https://github.com/SpatiaOS/Wudaokou/releases) 中 `SourceKit.zip` 解压后的 `Workshop/` 目录结构。Git 仓库仅保留源码、校验记录和网页预览，不含 `geo/`、`art/`、`sound/`、`tracks/` 等制作输入包；Release 下载文件的 SHA-256 见仓库内的 [examples/RELEASE.sha256](examples/RELEASE.sha256)。若仅用已打包的 `Wudaokou.blend` 命令行拍单帧，可直接在 Git 仓库根目录运行，见 [examples/README.md](examples/README.md)。

公开版工程清除了内部工作目录记录。公开版 SHA-256 为 `f6e618d1e99678552a4d1fed5ed7833330fd3f1cbc8b28d8a53cb7d67b559fef`。

正片、连续航线、全景及 A、B、C 系列照片使用同一城市的拍摄版，SHA-256 为 `1f0df6bdfb3c8442bf27d3e999132e3f302c12faf7b2b583792aa2db71d65a52`。交付前将「色彩平衡」与「椭圆遮罩」分别放入 Blender 原生合成节点组，解决 4.5.17 载入后链接复制场景时的保存问题。按 Tab 可进入节点组编辑。物体、材质、灯光、相机和时间线保持原状。可选的 S 系列步行样片直接由交付工程拍摄。两版的相同设置抽拍及保存检查见 `checks/editing/`。

公开版移除了地图里与建模无关的属性。公开版工程与原交付版、过滤后重建与原交付版的语义对照分别见 [工程检查](checks/public-scene.json) 和 [重建检查](checks/public-rebuild.json)。其余历史检查中的摘要对应当时版本。请阅读[分项许可](LICENSES.md)。

## 文件分工

| 目录或文件 | 可以改什么 |
| --- | --- |
| `src/build.py`、`src/model.py`、`src/assemble.py` | 片区构造、网格批次、局部变换与 Blender 数据块装配 |
| `src/siteplan.py`、`streets.py`、`streetlife.py` | 局部坐标、成府路等道路中心线、断面、标线、路口及街道家具 |
| `src/metro.py`、`heritage.py` | 13 号线曲线、站体、列车与开门量，京张铁路遗址及老站 |
| `src/tech.py`、`dong.py`、`jiayuan.py`、`heqing.py` | 西区地标、商场、住宅和周边街区 |
| `src/urban.py`、`precinct.py`、`skyline.py` 等 | 周边建筑和远景。道路与地块的边界来自 `siteplan.py` |
| `src/nursery.py`、`flora.py`、`mobility.py`、`traffic.py` | 植物、车辆、两轮车与交通动画 |
| `src/shaders.py`、`daylight.py`、`optics.py` | 材质节点、太阳、天空、曝光和画面合成 |
| `src/film.py`、`through.py`、`scout.py` | 12 段主镜头、连续航线 R01 和 A、B、C 取景相机 |
| `geo/` | OSM 裁剪数据、局部坐标、外围楼群、远景地形、52 个取景机位和 29 组实景方向 |
| `art/` | 20 组材质源图、11 个 GLB 车辆原型、Noto Sans SC 字体和署名清单 |
| `tracks/` | 正片和连续航线逐帧 CSV，另有车流和沿途声音的 NPZ 输入。坐标为米，方向角从北顺时针计算 |
| `sound/` | 两条工程分轨、正片混音、连续航线环境声，共四个 48 kHz 双声道 24 位 WAV |
| `post/` | 两条章节轨、编码和视频对齐、声音核对脚本 |
| `Tools/` | Blender 取景侧栏及命令行拍照工具，均可选 |
| `study/`、`checks/` | 地图核对代码、横断面、外部参照链接、工程结构与验证数据 |
| `study/objects.csv`、`study/slots.csv` | 原工程第一帧的 4,463 个物体与 22,806 个材质槽。点阵通过渲染原型名称关联材质 |
| `CREDITS.md` | 开放地图、地形、字体、车辆及材质来源 |

## 原工程与组装

命令从解压后的 `Workshop` 运行。示例使用 macOS 或 Linux 的 shell。请把 Blender 路径设为 4.5.17 LTS 版本的实际可执行文件。文件名含空格时保留双引号。

```bash
python3 rebuild.py --only-check
```

这一步核对 172 个制作输入和 6 个编辑工具输入。`SHA256SUMS.txt` 另覆盖本包内的说明、工具和检查记录。原工程可以直接使用。需要全量重建时，用与 Blender 相同架构的 Python 3.11 准备四个包。`libs`、`work` 和 `build` 都是本地目录。Blender 自带 NumPy，下方用 `--no-deps` 避免把第二份 NumPy 装进 `libs`。

```bash
BLENDER="/Applications/Blender.app/Contents/MacOS/Blender"
python3.11 -m pip install --target libs --no-deps -r dependencies.txt
python3 rebuild.py --blender "$BLENDER" --threads 8 --compare ../Wudaokou.blend
```

`--compare` 可选，指向交付的原版工程。省略时依然会校验组装前后的一致性。程序保持原工程不变，要求 `build` 尚不存在。生成的 `build/Wudaokou.blend` 已打包声音和材质。日志放在 `build` 中，`work/geometry` 存放中间几何。首次重建建议在磁盘空间较充足的目录中进行。

本次重建使用 Linux x86_64、Blender 4.5.17 LTS。四组语义哈希比对见 `checks/rebuild.json`。不同软件版本、系统、浮点运算和文件内部顺序可能改变结果。修改输入后请使用新工作目录并运行 `python3 rebuild.py --blender "$BLENDER" --modified`。这会跳过冻结输入检查，仍进行重建和打包检查。

## 从原工程拍摄

使用下面的命令时，`CITY` 可以指向原始工程或重建结果，`BLENDER` 替换为本机路径。脚本中的临时相机切换只作用于当前后台会话。建议每次用新输出目录，以免覆盖自己的照片。

```bash
CITY="../Wudaokou.blend"
"$BLENDER" -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/shoot.py -- \
  --file "$CITY" --device CPU --threads 6 --width 960 --spp 14 --min-samples 4 \
  --threshold .026 --quality 98 --frames 316 --out review/frame
```

只拍取景点时，用 `--views a03 b08 c16` 取代 `--frames 316`。建议快门和曝光会从相机属性读取。C16 使用 96 帧的快门区间，即 4 秒。还可以从任意位置拍一张照片，以下取自优盛楼顶。输出路径需为新文件名，工具同时写出同名 JSON。

```bash
"$BLENDER" -b --factory-startup --disable-autoexec "$CITY" --python-exit-code 1 -P Tools/map_photo.py -- \
  --pose 'WDK1 156 -98 62 296.7 -20.5 29 1136' --out review/roof.jpg --level 25 --threads 6
```

WDK1 的七个数依次为东、北、标高、正北顺时针方位、向上为正的俯仰、焦距毫米数、整数帧号。标高以模型地面基准为零。`--level` 支持 25、50、100。

也可以沿步行路径拍摄。把 `--pose` 和整行参数替换为 `--walk W01 --frame 601` 即可拍摄列车停靠的站台。W01 到 W07 的帧号范围都是 1 至 1440。每次指定新的 JPG 文件名，脚本会同时保存拍摄参数和图像摘要。

```bash
"$BLENDER" -b --factory-startup --disable-autoexec "$CITY" --python-exit-code 1 -P Tools/map_photo.py -- \
  --walk W01 --frame 601 --out review/platform.jpg --level 50 --threads 6
```

W01 至 W07 的路线在 `Tools/WDK_Walks.json` 中。每条记录里五组曲线分别控制东、北、标高、方位和俯仰。每一个控制点保存帧号、取值和每帧导数。侧栏把它们写成 Blender 贝塞尔曲线，存盘后相机不再依赖这份 JSON。通过命令行拍照时，这些相机只在当前会话存在。位置、朝向和净空检查见 `checks/walks/`。

S 系列沿一条 992 米的连续路线取景，起点在五道口站东侧，终点在清华东南门内。以站桥附近为例，把上一条命令里的 `--walk W01 --frame 601` 换成 `--walk S100F --frame 397`，输出改成新文件名。镜头从 100 米处走向 180 米处，拍到 122 米处的画面。改为 `--walk S064R --frame 397`，就会从 144 米处向 64 米处行进，拍到同一位置的反向画面。两段共用同一份光照和交通动画。

S 后面的三位数是区间下界，取 000 至 912。F 向校门走，R 向车站走。每段长 80 米，每前进 1 米用 18 帧。第 1 至 1440 帧用于播放，第 1441 帧的额外控制点定义了终点与末帧快门时的运动。路线数据 `Tools/WDK_Street.json` 每隔 0.5 米记录东、北、标高、去程方位及俯仰、返程方位及俯仰，以及这七个值对里程的导数。脚下表面、近轴遮挡、动态车流距离与两台机器实际保存前后的检查都在 `checks/street/`。

若编辑了工程，在主城市场景中保存，以下命令可重新生成两张索引。命令将首帧的集合路径、物体名称、世界坐标、原型、材质槽和关键帧来源写到新目录。点阵包围盒记录点位范围。命令不保存工程。

```bash
"$BLENDER" -b --factory-startup --disable-autoexec "$CITY" --python-exit-code 1 -P study/catalog.py -- review/objects
```

其他参考机位命令如下。

```bash
"$BLENDER" -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/field_photography.py -- \
  --file "$CITY" --cameras geo/observations.json --single p29 --samples 196 --minimum 38 \
  --threshold .0104 --width 1920 --out review/comparison

"$BLENDER" -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/panorama.py -- \
  --file "$CITY" --spots geo/views.json --names a03 --width 8192 --spp 336 --min-samples 48 \
  --threshold .008 --device CPU --threads 6 --out review/spheres
```

## 输出完整序列

下列命令计算量很大。先试一帧来确定设备可用性。示例中的 `OPTIX` 供兼容的 NVIDIA GPU 使用，也可按本机条件改成 `METAL`、`CUDA` 或 `CPU`。`--seq` 遵循 Python 的半开区间，包含第 1 帧和第 1440 帧。`--skip` 会跳过已有的大文件，仅适用于同一工程和相同设置的断点续算。

```bash
"$BLENDER" -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/shoot.py -- \
  --file "$CITY" --device OPTIX --threads 14 --width 3840 --bits 16 --seq 1 1441 1 \
  --spp 672 --min-samples 96 --threshold .0054 --skip --out frames/feature

"$BLENDER" -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/shoot.py -- \
  --file "$CITY" --device OPTIX --threads 14 --width 3840 --bits 16 --seq 1 1441 1 \
  --route --spp 672 --min-samples 96 --threshold .0054 --skip --out frames/route
```

## 声音和视频

音频源文件已提供。若要从头合成，使用独立 Python 环境。合成版在 Python 3.11、NumPy 1.26.4、SciPy 1.17.1、SoundFile 0.14.0 下核对过。请显式指定 `--routes` 和 `--field`，脚本早期开发目录不随包分发。

```bash
python3 src/score.py --routes tracks/vehicles.npz --out new-sound
python3 src/ride_sound.py --field tracks/ride_field.npz --out new-sound
```

`BeforeTheChange.wav` 为原创配乐，`City.wav` 为正片环境声，`Wudaokou.wav` 是完整混音，`AlongChengfu.wav` 是按 R01 合成的独立声场。上述命令会在 `new-sound` 写新文件。若改动了行车或拍摄路线，原轨迹所计算的声像也需要相应重算。

编码需可用的 `ffmpeg`、`ffprobe`、zscale、libx264、AAC、prores_ks 和 prores_metadata。输出通过新文件名写入。输入为完整的 4K 16 位 RGB PNG 序列和 60 秒音频。ProRes 为 4444 档，三通道 4∶4∶4，编码输入为 10 位，无透明通道。解码器可能报告 12 位容器精度。

```bash
python3 post/encode.py --images frames/feature --chapters post/feature.meta \
  --mix sound/Wudaokou.wav --city sound/City.wav --out movie/Wudaokou.mp4
python3 post/encode.py --images frames/feature --chapters post/feature.meta \
  --mix sound/Wudaokou.wav --prores --out movie/Wudaokou_4444.mov
python3 post/encode.py --images frames/route --chapters post/route.meta \
  --mix sound/AlongChengfu.wav --out movie/AlongChengfu.mp4

python3 post/image_check.py --master movie/Wudaokou.mp4 --images frames/feature --out review/film
python3 post/audio_check.py --master movie/Wudaokou.mp4 --mix sound/Wudaokou.wav \
  --city sound/City.wav --out review/film/audio_check.json
```

## 核对范围和外部资料

- 组装程序在打包声音后调用 `src/portable_lens.py`，复用取景侧栏的 `group_static_optics`。这一步检查两个节点的类型和连接。若另行修改 `src/optics.py` 的结构或动画，需要同步检查此步骤和拍摄侧栏中的镜头设置。
- `checks/editing/changes.json` 为拍摄版和编辑版的几何、物体、动画与材质比对。`pixels.json` 记录 15 个时刻的 RGB 16 位逐像素比较。`saved-darwin.json`、`saved-linux.json` 记录两端实际另存和复开的结果。系统「链接复制」保留时间线相机绑定，副本默认不带剪辑器里的两个音频条。

- 读取 `checks/packed.json` 可见工程逐项内嵌媒体的哈希。`checks/film.json`、`checks/route.json` 和 `checks/scouts.json` 包括相机中心附近的几何检查。`checks/traffic.json` 与 `checks/ground.json` 分别检查车辆包络和所选地面采样。
- `study/observations.csv` 列出实景方向、预估坐标、机位参数、链接和可见差异。`geo/observations.json` 只含拍摄参数。外部实景不随包分发，模型不读取照片像素。测量是在来源不同、年份不同的资料上做的，结果不可用于测绘或导航。
- 需要核对路网时，在包含 NumPy、Shapely、mapbox-earcut 的 Python 3.11 环境运行 `python3 study/metrics.py --out review/axes`。若另有对应的 3600 × 3000 版本东侧俯视图，可用装有 OpenCV 的 Python 运行 `python3 study/roof.py east.jpg review/roof`。所需边界与影像链接见 `CREDITS.md`。影像可能随时间更新。
- 日常重建只读 `geo/map.json`、`geo/dem.npz`、`geo/distant.npz` 等既有文件。重新提取地理数据需另备北京的 PBF 文件及对应瓦片。处理方法见 `src/extract.py` 和 `study/context.py`。请在副本中处理，地图改版可能需要同步更新道路 ID、布局、楼脚和拍摄路线。
- 建模时曾在独立工作目录运行局部预览和研究脚本。少数源码注释提到的实验图、历史路径和早期采样记录没有作为依赖打包。本文列出的路径与命令适用于当前制作包。

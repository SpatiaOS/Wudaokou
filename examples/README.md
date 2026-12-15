# Photograph the city · 在五道口取景

Download [Wudaokou.blend](https://github.com/SpatiaOS/Wudaokou/releases/download/v1.0.0/Wudaokou.blend). Run from the repository root or the extracted Workshop folder. Adjust the two paths below for your system. These shots use the packed city and a CPU. Use an empty output folder.

下载 [Blender 工程](https://github.com/SpatiaOS/Wudaokou/releases/download/v1.0.0/Wudaokou.blend)，在仓库根目录或制作包的 Workshop 下运行。按本机实际位置修改前两行。下列例子无需集群或地图下载。每次使用新的输出目录。

~~~bash
BLENDER="/Applications/Blender.app/Contents/MacOS/Blender"
CITY="$HOME/Downloads/Wudaokou.blend"
mkdir -p review

"$BLENDER" -b --factory-startup --disable-autoexec --python-exit-code 1 \
  -P src/shoot.py -- --file "$CITY" --device CPU --threads 8 \
  --width 960 --spp 14 --min-samples 4 --threshold .026 --quality 98 \
  --frames 316 --out review/frame
~~~

![Frame 316 · 成府路](../images/frame-0316.jpg)

This is the actual 960 × 540 test render from the release file. Compare the train, signal arm and building at the right. Small noise and denoising differences vary across hardware.

Replace `--frames 316` with `--views a03 b08 c16` to try three fixed viewpoints. To put the camera above U-Center at frame 1136, use the following independent pose.

要看三个预设机位，可将 `--frames 316` 换为 `--views a03 b08 c16`。若想自由取景，下例在第 1136 帧从优盛广场上方向西北拍摄。

~~~bash
"$BLENDER" -b --factory-startup --disable-autoexec "$CITY" --python-exit-code 1 \
  -P Tools/map_photo.py -- --pose 'WDK1 156 -98 62 296.7 -20.5 29 1136' \
  --out review/roof.jpg --level 25 --threads 6
~~~

After WDK1, enter east, north and elevation in metres, clockwise bearing from north, pitch in degrees, focal length in millimetres and frame number. More paths and full-resolution rendering settings are in [REPRODUCE.md](../REPRODUCE.md).

参数顺序为东、北、标高（米），从正北顺时针的方位角、俯仰角（度）、焦距（毫米）和帧号。[制作指南](../REPRODUCE.md)还包含步行路线与完整序列参数。

# 五道口 · Wudaokou

[English](README.md) · [在线漫游（52 个全景）](https://spatiaos.github.io/Wudaokou/#a03) · [原始提示词](PROMPT.md) · [制作手记](MAKING_OF.md) · [下载 Blender 工程](https://github.com/SpatiaOS/Wudaokou/releases/download/v1.0.0/Wudaokou.blend) · [命令行取景示例](examples/README.md)

![从优盛广场上方望向五道口站，一列地铁横跨成府路](images/frommap.jpg)

*第 1136 帧，从优盛广场上方朝西北拍摄（独立测试机位，未收入成片剪辑）。*

这是一个用 Python 脚本在 Blender 里程序化重建的北京五道口三维场景，重点建模区域约 2.38 平方千米，覆盖 13 号线五道口站、成府路、华清嘉园、优盛广场、清华科技园、原点大厦到清华东南门一带。项目从一条[中文提示词](PROMPT.md)出发，在 Codex（GPT-6.3-Astra，persistent 模式）中完成地理数据处理、建模脚本编写、材质灯光与声音合成，期间结合实景资料做了核对、修改与重拍。

基于同一个场景渲染了两部 60 秒 4K 短片：《五道口》由 12 个镜头剪辑而成，从白天过渡到暮色；《沿成府路》不切镜头，单机从优盛广场下降穿过高架站桥，在中关村东路右转飞抵清华东南门前，全程约 976 米。

| 13 号线站台与列车 | 华清嘉园底商 |
| --- | --- |
| ![A14 站台](images/a14.jpg) | ![B08 底商](images/b08.jpg) |

## 在线观看与文件下载

在线预览（720p 视频与 4096 × 2048 全景）：[12 镜头正片](https://spatiaos.github.io/Wudaokou/#a03/feature/1) · [沿成府路一镜到底](https://spatiaos.github.io/Wudaokou/#a03/route/1) · [52 个全景机位漫游](https://spatiaos.github.io/Wudaokou/#a03)

| 文件 | 大小 | 说明 |
| --- | ---: | --- |
| [Wudaokou.blend](https://github.com/SpatiaOS/Wudaokou/releases/download/v1.0.0/Wudaokou.blend) | 403 MiB | Blender 4.5.17 LTS 工程，含 65 台相机，贴图、动画与声音均已打包内嵌 |
| [SourceKit.zip](https://github.com/SpatiaOS/Wudaokou/releases/download/v1.0.0/SourceKit.zip) | 192 MiB | 离线重建包，含裁剪后的地理输入、贴图与车辆源素材、源码、检查记录和许可文件 |
| [Wudaokou.mp4](https://github.com/SpatiaOS/Wudaokou/releases/download/v1.0.0/Wudaokou.mp4) | 577 MiB | 《五道口》4K（3840 × 2160，24 fps），含配乐混音轨与纯城市环境声轨 |
| [AlongChengfu.mp4](https://github.com/SpatiaOS/Wudaokou/releases/download/v1.0.0/AlongChengfu.mp4) | 540 MiB | 《沿成府路》4K（3840 × 2160，24 fps），约 976 米连续飞行 |

Git 仓库只保留源码、校验记录和网页预览，不含贴图、音频与地图数据包（GitHub 自动生成的 Source code 压缩包同样不含）。如需从头组装 `.blend` 工程，请下载上表的 `SourceKit.zip`，解压后在 `Workshop/` 目录先运行 `python3 rebuild.py --only-check`。完整依赖与渲染命令见[重建指南](REPRODUCE.md)，校验值见 [RELEASE.sha256](examples/RELEASE.sha256)。

## 使用与代码入口

- **直接打开取景**：用 Blender 4.5.17 LTS 打开 `Wudaokou.blend`（修改前建议另存副本），无需安装插件或开启脚本自动执行。场景面数较多，建议先在实体模式下选好机位，再切到渲染预览；命令行抽拍单帧见 [examples/README.md](examples/README.md)。
- **阅读或修改生成逻辑**：组装总入口是 `rebuild.py`。道路中心线与局部米制坐标在 [`src/siteplan.py`](src/siteplan.py)，高架车站与列车在 [`src/metro.py`](src/metro.py)，周边建筑在 [`src/urban.py`](src/urban.py)，Blender 场景装配在 [`src/assemble.py`](src/assemble.py)，12 镜头分镜与连续航线分别在 [`src/film.py`](src/film.py) 和 [`src/through.py`](src/through.py)。
- **制作过程与提示词**：[PROMPT.md](PROMPT.md) 保存了开场提示词原文，[MAKING_OF.md](MAKING_OF.md) 记录了路网处理、机位校对与渲染细节。

## 空间校对与场景局限

| 初始估算机位 | 调整后机位 |
| --- | --- |
| ![住宅遮挡视线](images/FirstPosition.jpg) | ![原点大厦和路口](images/p29.jpg) |

对照 [FTA 的原点大厦项目实拍与图纸](https://www.archina.com/index.php?a=show&g=works&id=160462&m=index)测试取景时，按照片初次估算的相机位置恰好被近处住宅楼挡住（左图）。保留这栋住宅不动，把相机向东移约 34 米、向北移约 39 米、降低约 1 米并重调焦距与俯角后，在同一时刻拍到了右图的路口。

场景为短片拍摄而建，楼体背面、室内与远景做了简化，沿街店招、车流与光线综合了不同年份的公开参考并有艺术加工，不可用于测绘或导航。如果你发现某处熟悉的街角与现实有出入，欢迎在 Issue 中附上机位编号、朝向和大致年份。

## 许可与致谢

- 原创代码：[GPL-3.0-or-later](LICENSE)
- 原创三维美术、音频、成片与文档：[CC BY 4.0](LICENSES.md)
- 地图数据：© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，按 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) 提供

分项授权说明见 [LICENSES.md](LICENSES.md)，第三方地图、地形、贴图、车辆与字体来源见 [CREDITS.md](CREDITS.md)。

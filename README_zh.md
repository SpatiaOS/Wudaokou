# 五道口 Wudaokou · 在 Blender 里重拍北京的一条街

[English](README.md) · [在线漫游](https://spatiaos.github.io/Wudaokou/#a03) · [原始提示词](PROMPT.md) · [制作手记](MAKING_OF.md) · [下载工程](https://github.com/SpatiaOS/Wudaokou/releases/download/v1.0.0/Wudaokou.blend) · [取景示例](examples/README.md)

![从优盛广场上方望向五道口站，一列地铁横跨成府路](images/frommap.jpg)

*第 1136 帧，从优盛广场上方朝西北看。这是为测试自由取景另拍的一张照片。*

如果你在五道口下过地铁，大概能从这座桥认出成府路。把相机移到桥下，朝东看是优盛广场，回头往西走，能一路走到原点大厦。

同一个 Blender 工程拍了两部 60 秒的 4K 短片。《五道口》用 12 个镜头，从白天拍到暮色。《沿成府路》只用一台相机，从优盛广场下降，穿过站桥，在中关村东路右转，飞到清华东南门前。全程约 976 米。

| 从列车看站台 | 从街上看华清嘉园底商 |
| --- | --- |
| ![A14 站台](images/a14.jpg) | ![B08 底商](images/b08.jpg) |

## 下载与观看

[看 12 镜头正片](https://spatiaos.github.io/Wudaokou/#a03/feature/1) · [沿成府路一镜到底](https://spatiaos.github.io/Wudaokou/#a03/route/1) · [浏览 52 个全景机位](https://spatiaos.github.io/Wudaokou/#a03)

| 下载 | 大小 | 用途 |
| --- | ---: | --- |
| [Wudaokou.blend](https://github.com/SpatiaOS/Wudaokou/releases/download/v1.0.0/Wudaokou.blend) | 403 MiB | 直接用 Blender 4.5.17 LTS 打开，贴图与声音已内嵌 |
| [SourceKit.zip](https://github.com/SpatiaOS/Wudaokou/releases/download/v1.0.0/SourceKit.zip) | 192 MiB | 可离线重建的制作输入、源码、检查结果和素材许可 |
| [《五道口》](https://github.com/SpatiaOS/Wudaokou/releases/download/v1.0.0/Wudaokou.mp4) | 577 MiB | 3840 × 2160，24 fps，含混音和纯环境声轨 |
| [《沿成府路》](https://github.com/SpatiaOS/Wudaokou/releases/download/v1.0.0/AlongChengfu.mp4) | 540 MiB | 3840 × 2160，24 fps，约 976 米连续飞行 |

网页使用 720p 影片和 4096 × 2048 全景。GitHub 自动生成的源码压缩包不含全部制作输入。需要重建时，请下载上表的 SourceKit，解压后先在 Workshop 中执行 `python3 rebuild.py --only-check`。详见[制作指南](REPRODUCE.md)、[文件校验](examples/RELEASE.sha256)和[分项许可](LICENSES.md)。

## 原点大厦去哪了

第一次按现场照片估算机位，近处的住宅正好挡住了原点大厦。我们保留了住宅，把相机向东移约 34 米、向北移约 39 米，降低约 1 米，再调焦距和俯角，就在同一帧看到了路口。

| 最初的机位 | 调整后的机位 |
| --- | --- |
| ![住宅遮挡视线](images/FirstPosition.jpg) | ![原点大厦和路口](images/p29.jpg) |

两张都是模型渲染图。取景参考了 [FTA 的项目实拍和图纸](https://www.archina.com/index.php?a=show&g=works&id=160462&m=index)。这也是检查三维场景的一种办法，换个位置，看看建筑之间的遮挡关系是否仍然合理。

## 从哪里改起

- **想试同一个任务**　[原始提示词](PROMPT.md)保留了最初发给 Codex 的文字。制作会话使用 GPT-6.3-Astra 和 persistent 模式，后续还经历了实景核对、修改与重拍。重复提示词会产生不同结果。
- **想自己拍一张**　使用 Blender 4.5.17 LTS 打开 `Wudaokou.blend`，先另存副本。贴图、动画和声音已打包，浏览原场景无需安装插件。建议先用实体显示，框定取景范围后再切换到渲染预览。
- **想改这条街**　从 `src/siteplan.py` 看道路和地块怎样定位，再读 `src/metro.py` 的站桥和列车、`src/film.py` 的分镜以及 `src/through.py` 的连续航线。制作包的入口是 `rebuild.py`。

重点建模区约 2.38 平方千米。楼体背面、室内与远景有简化，店铺、车流和光线取自不同时间或经过艺术处理。欢迎指出你熟悉的街角有什么不同，附上机位、朝向和大致年份尤其有用。

地图数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，按 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) 提供。场景仅供创作与取景参考，不用于测绘或导航。

原创代码采用 GPL-3.0-or-later，原创美术及影片采用 CC BY 4.0。第三方资源详见[来源](CREDITS.md)。
